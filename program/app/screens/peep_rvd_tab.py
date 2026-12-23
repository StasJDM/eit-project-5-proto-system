"""Regional ventilation delay curves, map and summary."""

import math
from enum import Enum
from statistics import mean, pstdev

import numpy as np
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QLinearGradient, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QScroller, QSizePolicy,
    QVBoxLayout, QWidget,
)

from ..application import DEFAULT_DISPLAY_DECIMAL_PLACES
from ..application.rvd import RVD_THRESHOLD_PERCENT, RvdResult
from ..i18n import t
from ..reconstruction.geometry import GeometryProfile, geometry_profile
from ..styles import C, FONT_MEDICAL_VALUE, FONT_SMALL
from ..ui_text import format_display_number
from ..waveform_draw import draw_filled_waveform
from ..widgets.lung_viz import section_rotation


class RvdMode(str, Enum):
    REAL = "REAL"
    DEMO = "DEMO"


# Anatomical order: ventral L/R, then dorsal L/R.
_REGIONS = (
    ("peep_rvd_ventral_left", "#56c9fa"),
    ("peep_rvd_ventral_right", "#81d8cb"),
    ("peep_rvd_dorsal_left", "#c8a9ff"),
    ("peep_rvd_dorsal_right", "#ffbd80"),
)
_DEMO_DELAYS = (27.0, 35.0, 49.0, 61.0)
_MAP_COLORS = ("#165476", "#ffb663")


def _demo_result() -> RvdResult:
    times = tuple(sample / 100 for sample in range(101))
    curves = tuple(
        tuple(time ** (math.log(RVD_THRESHOLD_PERCENT / 100) / math.log(delay / 100))
              for time in times)
        for delay in _DEMO_DELAYS
    )
    return RvdResult(times, curves, _DEMO_DELAYS, mean(_DEMO_DELAYS), pstdev(_DEMO_DELAYS))


class _RvdCurves(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(190)
        self.selected_region = 0
        self.result: RvdResult | None = None

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor(C["bg_wave"]))
        metrics = painter.fontMetrics()
        tick_height = metrics.height()
        gutter = metrics.horizontalAdvance("100%") + 12
        plot = QRectF(
            gutter, tick_height / 2 + 5, self.width() - gutter * 1.5,
            self.height() - tick_height * 1.5 - 10,
        )
        if plot.isEmpty():
            return

        result = self.result
        curves = result.regional_curves if result is not None else ()
        minimum = min((min(curve) for curve in curves if curve), default=0)
        floor = min(0, 20 * math.floor(minimum * 5))

        def y_at(percent):
            return plot.bottom() - (percent - floor) / (100 - floor) * plot.height()

        ticks = [floor] if floor < 0 else []
        ticks.extend((0, 20, RVD_THRESHOLD_PERCENT, 60, 80, 100))
        threshold_y = y_at(RVD_THRESHOLD_PERCENT)
        last_label_y = plot.bottom() + tick_height
        for value in ticks:
            y = y_at(value)
            threshold = value == RVD_THRESHOLD_PERCENT
            grid_color = C["text_dim"] if threshold else C["border"]
            painter.setPen(QPen(QColor(grid_color), 1, Qt.DashLine if threshold else Qt.SolidLine))
            painter.drawLine(QPointF(plot.left(), y), QPointF(plot.right(), y))
            if not threshold and (last_label_y - y < tick_height or abs(y - threshold_y) < tick_height):
                continue
            painter.setPen(QColor(C["text"] if threshold else C["text_dim"]))
            painter.drawText(
                QRectF(0, y - tick_height / 2, gutter - 7, tick_height),
                Qt.AlignRight | Qt.AlignVCenter, f"{value}%",
            )
            last_label_y = y
        for value in (0, 25, 50, 75, 100):
            x = plot.left() + value / 100 * plot.width()
            painter.setPen(QColor(C["border"]))
            painter.drawLine(QPointF(x, plot.top()), QPointF(x, plot.bottom()))
            painter.setPen(QColor(C["text_dim"]))
            painter.drawText(
                QRectF(x - gutter / 2, plot.bottom() + 2, gutter, tick_height),
                Qt.AlignCenter, f"{value}%",
            )

        if result is None:
            painter.setPen(QColor(C["text"]))
            painter.drawText(plot, Qt.AlignCenter | Qt.TextWordWrap, t("peep_rvd_unavailable"))
            return

        selected = self.selected_region
        curve_order = [i for i in range(len(_REGIONS)) if i != selected] + [selected]
        xs = [plot.left() + time * plot.width() for time in result.time_fraction]
        painter.setClipRect(plot.adjusted(-5, -5, 5, 5))
        for index in curve_order:
            delay = result.regional_delays[index]
            if delay is None:
                continue
            _, color = _REGIONS[index]
            active = index == selected
            x = plot.left() + delay / 100 * plot.width()
            painter.setPen(QPen(QColor(color), 1, Qt.DotLine))
            painter.drawLine(QPointF(x, threshold_y), QPointF(x, plot.bottom()))
            draw_filled_waveform(
                painter, xs, [y_at(value * 100) for value in result.regional_curves[index]],
                QColor(color), plot.bottom(), line_width=3 if active else 1.5, fill_enabled=False,
            )
            painter.setPen(QPen(QColor(C["bg_wave"]), 1))
            painter.setBrush(QColor(color))
            radius = 5 if active else 3.5
            painter.drawEllipse(QPointF(x, threshold_y), radius, radius)


class _RvdMap(QWidget):
    def __init__(self, mode: RvdMode):
        super().__init__()
        self.setMinimumHeight(190)
        self._mode = mode
        self.selected_region = 0
        self.decimal_places = DEFAULT_DISPLAY_DECIMAL_PLACES
        self._profile = geometry_profile("adult_ellipse")
        self._patient_tilt_degrees = 0
        self._result: RvdResult | None = None
        self._image = QImage()

    def set_patient_tilt(self, degrees: int) -> None:
        if self._patient_tilt_degrees != degrees:
            self._patient_tilt_degrees = degrees
            self.update()

    def set_result(self, profile: GeometryProfile, result: RvdResult | None) -> None:
        self._profile = profile
        self._result = result
        self._image = QImage()
        if result is not None and result.pixel_delays is not None:
            values = result.pixel_delays[:, ::-1]  # Patient left is on screen left.
            valid = np.isfinite(values)
            weight = np.where(valid, values / 100, 0)
            low, high = (np.array(QColor(color).getRgb()[:3]) for color in _MAP_COLORS)
            height, width = values.shape
            pixels = np.empty((height, width, 4), dtype=np.uint8)
            pixels[..., :3] = low + weight[..., None] * (high - low)
            pixels[..., 3] = valid * 255
            self._image = QImage(
                pixels.data, width, height, pixels.strides[0], QImage.Format_RGBA8888
            ).copy()
        self.update()

    def _draw_reconstruction(self, painter, section):
        profile = self._profile
        scale = section.width() / (2 * profile.map_extent())
        center = section.center()

        def display_point(x, y):
            return QPointF(center.x() - x * scale, center.y() - y * scale)

        angles = [index * math.tau / 64 for index in range(64)]
        boundary = QPainterPath()
        boundary.addPolygon(QPolygonF([
            display_point(profile.radius_at(angle) * math.cos(angle),
                          profile.radius_at(angle) * math.sin(angle))
            for angle in angles
        ]))
        boundary.closeSubpath()
        painter.fillPath(boundary, QColor("#253a50"))
        if not self._image.isNull():
            painter.drawImage(section, self._image)
        painter.setPen(QPen(QColor("#6685a0"), 2))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(boundary)
        if self._image.isNull():
            return

        side = ("left", "right")[self.selected_region % 2]
        selected = QPainterPath()
        selected.addPolygon(QPolygonF([display_point(x, y) for x, y in profile.lung_polygon(side)]))
        selected.closeSubpath()
        half = QPainterPath()
        half.addRect(QRectF(section.left(),
                           section.top() if self.selected_region < 2 else center.y(),
                           section.width(), section.height() / 2))
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(QColor(C["text"]), 2))
        painter.drawPath(selected.intersected(half))

    def _draw_scale(self, painter, section, text_height):
        bar = QRectF(section.left(), section.bottom() + text_height,
                     section.width(), 6)
        gradient = QLinearGradient(bar.topLeft(), bar.topRight())
        for index, color in enumerate(_MAP_COLORS):
            gradient.setColorAt(index, QColor(color))
        painter.fillRect(bar, gradient)
        painter.setPen(QColor(C["text_dim"]))
        scale_labels = QRectF(section.left(), bar.bottom(), section.width(), text_height)
        painter.drawText(scale_labels, Qt.AlignLeft | Qt.AlignVCenter, "0%")
        painter.drawText(scale_labels, Qt.AlignRight | Qt.AlignVCenter, "100%")

    def _draw_demo(self, painter, section):
        profile = self._profile
        center = section.center()
        scale = section.width() / 2
        lungs = tuple(
            tuple((-x / profile.radius_m, -y / profile.radius_m) for x, y in profile.lung_polygon(side))
            for side in ("left", "right")
        )
        painter.setPen(QPen(QColor("#6685a0"), 2))
        painter.setBrush(QColor("#253a50"))
        painter.drawEllipse(section)

        regions = []
        for index, (_, color) in enumerate(_REGIONS):
            lung = lungs[index % 2]
            path = QPainterPath()
            path.addPolygon(QPolygonF([
                QPointF(center.x() + x * 1.45 * scale, center.y() + y * 1.24 * scale)
                for x, y in lung
            ]))
            path.closeSubpath()
            half = QPainterPath()
            top = section.top() if index < 2 else section.center().y() + 1
            half.addRect(QRectF(section.left(), top, section.width(), section.height() / 2 - 1))
            region = path.intersected(half)
            painter.fillPath(region, QColor(color))
            regions.append(region)

        painter.setPen(QPen(QColor(C["text"]), 3))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(regions[self.selected_region])

        for region, delay in zip(regions, self._result.regional_delays):
            painter.setPen(QColor(C["bg_wave"]))
            painter.drawText(
                region.boundingRect(), Qt.AlignCenter,
                f"{format_display_number(delay, self.decimal_places)}%",
            )

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        text_height = painter.fontMetrics().height() + 4
        if self._mode is RvdMode.REAL:
            size = min(self.width() - 3 * text_height, self.height() - 4 * text_height - 6)
            if size <= 0:
                return
            section = QRectF((self.width() - size) / 2, text_height, size, size)
        else:
            scale = min((self.width() - 3 * text_height) / 2, (self.height() - 3 * text_height) / 1.6)
            if scale <= 0 or self._result is None:
                return
            section = QRectF(self.width() / 2 - scale, self.height() / 2 - 0.8 * scale,
                             2 * scale, 1.6 * scale)
        viewport = QRectF(self.rect()).adjusted(3, 0, -3, -3)
        if self._mode is RvdMode.REAL and not self._image.isNull():
            viewport.setBottom(section.bottom() + text_height - 1)
        painter.save()
        painter.setWorldTransform(section_rotation(
            section.center(), section.adjusted(-text_height, -text_height, text_height, text_height),
            viewport, self._patient_tilt_degrees,
        ), combine=True)
        if self._mode is RvdMode.REAL:
            self._draw_reconstruction(painter, section)
        else:
            self._draw_demo(painter, section)
        center = section.center()
        painter.setPen(QColor(C["text_dim"]))
        for label, rect in (
            ("V", QRectF(0, section.top() - text_height, self.width(), text_height)),
            ("D", QRectF(0, section.bottom(), self.width(), text_height)),
            ("L", QRectF(section.left() - text_height, center.y() - text_height / 2,
                         text_height, text_height)),
            ("R", QRectF(section.right(), center.y() - text_height / 2,
                         text_height, text_height)),
        ):
            painter.drawText(rect, Qt.AlignCenter, label)
        painter.restore()
        if self._mode is RvdMode.REAL and not self._image.isNull():
            self._draw_scale(painter, section, text_height)


class PeepRvdTab(QWidget):
    def __init__(self, parent=None, *, mode: RvdMode):
        super().__init__(parent)
        self._result: RvdResult | None = None
        self._decimal_places = DEFAULT_DISPLAY_DECIMAL_PLACES
        self._labels: list[tuple[QLabel, str]] = []
        self._blocks: dict[str, QFrame] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        QScroller.grabGesture(scroll.viewport(), QScroller.TouchGesture)
        root.addWidget(scroll)
        content = QWidget()
        scroll.setWidget(content)
        layout = QVBoxLayout(content)
        layout.setContentsMargins(14, 8, 14, 8)
        layout.setSpacing(8)

        metrics = QHBoxLayout(self._card("peep.rvd_metrics"))
        metrics.setContentsMargins(10, 4, 10, 4)
        self._metrics = []
        for key in ("peep_rvd_mean", "peep_rvd_sd", "peep_rvd_threshold"):
            metric = QVBoxLayout()
            caption = self._label(key)
            caption.setAlignment(Qt.AlignCenter)
            metric.addWidget(caption, 1)
            value = self._label(bold=True, size=FONT_MEDICAL_VALUE)
            value.setAlignment(Qt.AlignCenter)
            metric.addWidget(value)
            metrics.addLayout(metric, 1)
            self._metrics.append(value)
        layout.addWidget(self._blocks["peep.rvd_metrics"])

        self._curves = _RvdCurves()
        self._map = _RvdMap(mode)
        charts = QHBoxLayout()
        for key, title, view, stretch in (
            ("peep.rvd_curves", "peep_rvd_curves", self._curves, 3),
            ("peep.rvd_map", "peep_rvd_map", self._map, 2),
        ):
            panel = self._card(key)
            panel_layout = QVBoxLayout(panel)
            panel_layout.setContentsMargins(10, 6, 10, 6)
            panel_layout.addWidget(self._label(title, bold=True))
            panel_layout.addWidget(view, 1)
            if view is self._curves:
                axis_label = self._label("peep_rvd_inspiration")
                axis_label.setAlignment(Qt.AlignCenter)
                panel_layout.addWidget(axis_label)
            charts.addWidget(panel, stretch)
        layout.addLayout(charts, 1)

        regions = self._card("peep.rvd_regions")
        region_layout = QHBoxLayout(regions)
        region_layout.setContentsMargins(6, 6, 6, 6)
        self._region_buttons = []
        for index in range(len(_REGIONS)):
            button = QPushButton()
            button.setCheckable(True)
            button.setMinimumHeight(64)
            button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
            button.clicked.connect(lambda checked=False, region=index: self._select_region(region))
            region_layout.addWidget(button, 1)
            self._region_buttons.append(button)
        layout.addWidget(regions)
        self._select_region(0)
        if mode is RvdMode.DEMO:
            self.update_result(geometry_profile("adult_ellipse"), _demo_result())
        self.retranslate()

    def _label(self, key=None, *, bold=False, size=FONT_SMALL) -> QLabel:
        label = QLabel()
        label.setWordWrap(True)
        weight = "bold" if bold else "normal"
        label.setStyleSheet(
            f"background:transparent;color:{C['text']};font-size:{size}px;font-weight:{weight};"
        )
        if key is not None:
            self._labels.append((label, key))
        return label

    def _card(self, key: str) -> QFrame:
        card = QFrame()
        card.setObjectName(key.replace(".", "_"))
        card.setStyleSheet(
            f"QFrame#{card.objectName()} {{background:{C['bg_panel']};"
            f"border: 1px solid {C['border']};border-radius:5px;}}"
        )
        self._blocks[key] = card
        return card

    def _select_region(self, selected: int) -> None:
        for index, (button, (_, color)) in enumerate(zip(self._region_buttons, _REGIONS)):
            active = index == selected
            button.setChecked(active)
            background = C["nav_hover"] if active else C["bg_wave"]
            border = color if active else C["border_light"]
            button.setStyleSheet(
                f"QPushButton {{color:{color};background:{background};border:2px solid {border};"
                f"border-radius:4px;padding:4px 8px;}}"
                f"QPushButton:focus {{border-color:{C['text']};}}"
            )
        for view in (self._curves, self._map):
            view.selected_region = selected
            view.update()

    def set_patient_tilt(self, degrees: int) -> None:
        self._map.set_patient_tilt(degrees)

    def set_decimal_places(self, decimal_places: int) -> None:
        self._decimal_places = decimal_places
        self._map.decimal_places = decimal_places
        self._map.update()
        self._update_values()

    def update_result(self, profile: GeometryProfile, result: RvdResult | None) -> None:
        if self._result is result and self._map._profile is profile:
            return
        self._result = result
        self._curves.result = result
        self._curves.update()
        self._map.set_result(profile, result)
        self._update_values()

    def _update_values(self) -> None:
        result = self._result
        average = result.mean_percent if result is not None else None
        spread = result.sd_percentage_points if result is not None else None
        for label, number, unit in zip(
            self._metrics,
            (average, spread, RVD_THRESHOLD_PERCENT),
            ("%", " " + t("peep_rvd_percentage_points"), "%"),
        ):
            value = format_display_number(number, self._decimal_places)
            if number is not None:
                value += unit
            label.setText(value)
        delays = result.regional_delays if result is not None else (None,) * len(_REGIONS)
        for button, (key, _), delay in zip(self._region_buttons, _REGIONS, delays):
            value = format_display_number(delay, self._decimal_places)
            if delay is not None:
                value += "%"
            button.setText(f"{t(key)}\n{value}")

    def retranslate(self) -> None:
        for label, key in self._labels:
            label.setText(t(key))
        self._curves.setAccessibleName(t("peep_rvd_curves"))
        self._map.setAccessibleName(t("peep_rvd_map"))
        self._update_values()
        self._curves.update()

    def apply_visibility(self, visible) -> None:
        for key, widget in self._blocks.items():
            widget.setVisible(visible(key))
