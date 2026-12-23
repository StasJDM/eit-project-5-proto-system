"""Demonstration view of a decremental PEEP titration."""

import math

import numpy as np
from PySide6.QtCore import QPointF, QRectF, QTimer, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import (
    QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QScroller, QVBoxLayout, QWidget,
)

from ..application import DEFAULT_DISPLAY_DECIMAL_PLACES
from ..application.pixel_compliance import analyze_pixel_compliance
from ..data_sources.peep_demo import load_peep_demo
from ..i18n import t
from ..styles import C, FONT_MEDICAL_VALUE, FONT_SMALL
from ..ui_text import format_display_number
from ..waveform_draw import draw_filled_waveform


_COLLAPSE_COLOR = "#56c9fa"
_OVERDISTENSION_COLOR = "#c8bddb"
_COMPLIANCE_COLOR = "#ffc45c"
_METRIC_CONTROL_HEIGHT = 44
_REFERENCE_COLOR = "#c8a9ff"
_SELECTED_COLOR = "#56c9fa"


class _DemoPlot(QWidget):
    def __init__(
        self, pressures, ticks, *, waveform=None, color=None, traces=(), right_max=None,
        crossing=None, step_duration=None,
    ):
        super().__init__()
        self._pressures = pressures
        self._ticks = ticks
        self._waveform = waveform
        self._color = color
        self._traces = traces
        self._right_max = right_max
        self._crossing = crossing
        self._step_duration = step_duration
        self._step = 0
        self._reference_step = None
        self._first_step = 0
        self._last_step = len(pressures) - 1
        self.setMinimumHeight(104 if waveform is not None else 146)

    def set_step(self, step: int) -> None:
        self._step = step
        self.update()

    def set_comparison(self, reference: int, selected: int, *, zoomed: bool) -> None:
        self._reference_step = reference
        self._first_step = min(reference, selected) if zoomed else 0
        self._last_step = max(reference, selected) if zoomed else len(self._pressures) - 1
        self.set_step(selected)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor(C["bg_wave"]))
        metrics = painter.fontMetrics()
        tick_width = max(metrics.horizontalAdvance(str(value)) for value in self._ticks)
        tick_height = metrics.height()
        titration = self._waveform is None
        if not titration:
            tick_width = max(tick_width, metrics.horizontalAdvance("-00"))
        right_margin = tick_width + 10 if self._right_max is not None else 8
        plot = QRectF(
            tick_width + 10, tick_height / 2 + 2,
            self.width() - tick_width - 10 - right_margin,
            self.height() - tick_height * 1.7 - 5,
        )
        if plot.width() <= 0 or plot.height() <= 0:
            return

        lo, hi = self._ticks[0], self._ticks[-1]

        def y_at(value):
            return plot.bottom() - (value - lo) / (hi - lo) * plot.height()

        first, last = self._first_step, self._last_step
        pressures = self._pressures[first:last + 1]
        spacing = plot.width() / len(pressures)
        step_centers = [plot.left() + (step + 0.5) * spacing for step in range(len(pressures))]
        current_x = step_centers[self._step - first]
        painter.fillRect(
            QRectF(current_x - spacing / 2, plot.top(), spacing, plot.height()),
            QColor("#18344b"),
        )
        if self._reference_step is not None and self._reference_step != self._step:
            reference_x = step_centers[self._reference_step - first]
            painter.fillRect(
                QRectF(reference_x - spacing / 2, plot.top(), spacing, plot.height()),
                QColor("#302941"),
            )
        for y_tick in self._ticks:
            y = y_at(y_tick)
            painter.setPen(QColor(C["border"]))
            painter.drawLine(QPointF(plot.left(), y), QPointF(plot.right(), y))
            if titration or self._reference_step is not None or y_tick in (lo, hi):
                painter.setPen(QColor(C["text_dim"]))
                painter.drawText(
                    QRectF(0, y - tick_height / 2, tick_width + 3, tick_height),
                    Qt.AlignRight | Qt.AlignVCenter, str(y_tick),
                )
            if self._right_max is not None:
                painter.setPen(QColor(_COMPLIANCE_COLOR))
                painter.drawText(
                    QRectF(plot.right() + 6, y - tick_height / 2, right_margin - 6, tick_height),
                    Qt.AlignLeft | Qt.AlignVCenter, str(y_tick * self._right_max // hi),
                )

        tick_stride = max(1, math.ceil((tick_width + 6) / spacing))
        for index, (peep, x) in enumerate(zip(pressures, step_centers)):
            painter.setPen(QColor(C["border"]))
            grid_x = x if titration else x - spacing / 2
            painter.drawLine(QPointF(grid_x, plot.top()), QPointF(grid_x, plot.bottom()))
            if titration and index % tick_stride == 0:
                painter.setPen(QColor(C["text"] if index == self._step else C["text_dim"]))
                painter.drawText(
                    QRectF(x - spacing * tick_stride / 2, plot.bottom() + 2,
                           spacing * tick_stride, tick_height),
                    Qt.AlignCenter, str(peep),
                )

        painter.setClipRect(plot.adjusted(-4, -4, 4, 4))
        if not titration:
            painter.setClipping(False)
            painter.setPen(QColor(C["text_dim"]))
            time_labels = [
                t("sys_engineering_graph_period_value").format(
                    seconds=f"{(first + step) * self._step_duration:g}",
                )
                for step in range(len(pressures))
            ]
            time_width = max(metrics.horizontalAdvance(label) for label in time_labels)
            time_stride = max(1, math.ceil((time_width + 6) / spacing))
            for step in range(0, len(time_labels), time_stride):
                x = plot.left() + step * spacing + 2
                if x + time_width > self.width():
                    break
                painter.drawText(
                    QRectF(x, plot.bottom() + 2, time_width + 2, tick_height),
                    Qt.AlignLeft | Qt.AlignVCenter, time_labels[step],
                )
            painter.setClipRect(plot.adjusted(-4, -4, 4, 4))
            samples_per_step = len(self._waveform) // len(self._pressures)
            waves = self._waveform[first * samples_per_step:(last + 1) * samples_per_step]
            xs = [plot.left() + index * plot.width() / len(waves)
                  for index in range(len(waves))]
            draw_filled_waveform(
                painter, xs, [y_at(value) for value in waves],
                QColor(self._color), plot.bottom(), fill_alpha=34,
            )
            if self._reference_step is not None:
                marker_x = step_centers[self._reference_step - first]
                for x, color, style in (
                    (marker_x, _REFERENCE_COLOR, Qt.DashLine),
                    (current_x, _SELECTED_COLOR, Qt.DotLine),
                ):
                    painter.setPen(QPen(QColor(color), 2, style))
                    painter.drawLine(QPointF(x, plot.top()), QPointF(x, plot.bottom()))
            return

        for values, color, style, right_axis in self._traces:
            scale = hi / self._right_max if right_axis else 1.0
            points = QPolygonF([
                QPointF(x, y_at(value * scale)) for x, value in zip(step_centers, values)
            ])
            painter.setPen(QPen(QColor(color), 2, style))
            painter.drawPolyline(points)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(color))
            for index, point in enumerate(points):
                radius = 4 if index == self._step else 2.5
                painter.drawEllipse(point, radius, radius)
        if self._crossing is not None:
            pressure, percent = self._crossing
            x = np.interp(pressure, self._pressures[::-1], step_centers[::-1])
            y = y_at(percent)
            painter.setBrush(QColor(C["bg_wave"]))
            painter.setPen(QPen(QColor(C["text"]), 2))
            painter.drawEllipse(QPointF(x, y), 6, 6)


def demo_waveform_plots(data) -> tuple[_DemoPlot, _DemoPlot]:
    impedance, pressure = data.waveforms()
    return (
        _DemoPlot(
            data.peep_cm_h2o, (-60, -15, 30), waveform=impedance,
            color=_COLLAPSE_COLOR, step_duration=data.step_duration_seconds,
        ),
        _DemoPlot(
            data.peep_cm_h2o, (0, 20, 40), waveform=pressure,
            color=_COMPLIANCE_COLOR, step_duration=data.step_duration_seconds,
        ),
    )


def _style_panel(widget: QWidget, name: str) -> None:
    widget.setObjectName(name)
    widget.setStyleSheet(
        f"QWidget#{name} {{background:{C['bg_panel']};"
        f"border:1px solid {C['border']};border-radius:5px;}}"
        f"QWidget#{name} QLabel {{background:transparent;}}"
    )


def _panel_layout(widget, layout_type):
    layout = layout_type(widget)
    layout.setContentsMargins(10, 4, 10, 4)
    layout.setSpacing(4)
    return layout


def _metric_column(parent, caption):
    column = QVBoxLayout()
    column.setSpacing(0)
    caption.setAlignment(Qt.AlignCenter)
    column.addWidget(caption, 1)
    parent.addLayout(column, 1)
    return column


def _metric_value(layout):
    value = QLabel(alignment=Qt.AlignCenter)
    value.setStyleSheet(f"font-size:{FONT_MEDICAL_VALUE}px;font-weight:bold;")
    value.setMinimumHeight(_METRIC_CONTROL_HEIGHT)
    layout.addWidget(value)
    return value


class PeepCrossingCard(QWidget):
    def __init__(self, pressure: float | None):
        super().__init__()
        self._crossing_pressure = pressure
        _style_panel(self, "peep_crossing")
        self.setAttribute(Qt.WA_StyledBackground)
        self.setMinimumHeight(120)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 8)
        layout.setSpacing(2)

        self._title = QLabel(wordWrap=True)
        self._title.setStyleSheet(f"font-size:{FONT_SMALL}px;font-weight:bold;")
        layout.addWidget(self._title)
        layout.addStretch(1)
        if pressure is None:
            self._status = QLabel(wordWrap=True, alignment=Qt.AlignCenter)
            layout.addWidget(self._status)
        else:
            self._pressure = QLabel(alignment=Qt.AlignCenter)
            self._pressure_caption = QLabel(wordWrap=True, alignment=Qt.AlignCenter)
            self._pressure.setStyleSheet(
                f"font-size:{FONT_MEDICAL_VALUE + 10}px;font-weight:bold;"
            )
            self._pressure_caption.setStyleSheet(
                f"color:{C['text_dim']};font-size:{FONT_SMALL}px;"
            )
            layout.addWidget(self._pressure)
            layout.addWidget(self._pressure_caption)
        layout.addStretch(1)
        self.set_decimal_places(DEFAULT_DISPLAY_DECIMAL_PLACES)
        self.retranslate()

    def set_decimal_places(self, decimal_places: int) -> None:
        if self._crossing_pressure is not None:
            self._pressure.setText(
                format_display_number(self._crossing_pressure, max(1, decimal_places))
            )

    def retranslate(self) -> None:
        self._title.setText(t("peep_crossing_title"))
        if self._crossing_pressure is None:
            self._status.setText(t("peep_demo_no_crossing"))
        else:
            self._pressure_caption.setText(t("peep_demo_pressure_value"))


def _heatmap_image(
    values: np.ndarray, mask: np.ndarray, maximum: float, color: str, *, negative_color=None,
) -> QImage:
    low = np.array((15, 40, 67))
    high = np.array(QColor(color).getRgb()[:3])
    if negative_color is not None:
        negative = np.array(QColor(negative_color).getRgb()[:3])
        high = np.where(values[..., None] < 0, negative, high)
        values = np.abs(values)
    strength = np.clip(values / maximum, 0, 1)
    pixels = np.empty((*values.shape, 4), dtype=np.uint8)
    pixels[..., :3] = low + strength[..., None] * (high - low)
    pixels[..., 3] = mask * 255
    height, width = values.shape
    return QImage(pixels.data, width, height, pixels.strides[0], QImage.Format_RGBA8888).copy()


class _DemoMap(QWidget):
    def __init__(self, images: tuple[QImage, ...], *, crosshairs: bool = False):
        super().__init__()
        self._images = images
        self._crosshairs = crosshairs
        self._step = 0
        self.setMinimumHeight(94)

    def set_step(self, step: int) -> None:
        self._step = step
        self.update()

    def set_image(self, image: QImage) -> None:
        self._images = (image,)
        self.set_step(0)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        font = painter.font()
        font.setPixelSize(FONT_SMALL)
        painter.setFont(font)
        text_height = painter.fontMetrics().height()
        scale = max(1, min((self.width() - 42) / 2, (self.height() - 2 * text_height) / 1.6))
        center = QPointF(self.width() / 2, self.height() / 2)
        section = QRectF(center.x() - scale, center.y() - 0.8 * scale, 2 * scale, 1.6 * scale)
        painter.setPen(QPen(QColor("#6685a0"), 2))
        painter.setBrush(QColor("#253a50"))
        painter.drawEllipse(section)
        self._draw_pixels(painter, section)

        if self._crosshairs:
            painter.setPen(QPen(QColor("#b2cadb"), 1, Qt.DotLine))
            painter.drawLine(QPointF(section.left(), center.y()), QPointF(section.right(), center.y()))
            painter.drawLine(QPointF(center.x(), section.top()), QPointF(center.x(), section.bottom()))
        painter.setPen(QColor(C["text_dim"]))
        for text, rect in (
            ("V", QRectF(0, section.top() - text_height, self.width(), text_height)),
            ("D", QRectF(0, section.bottom(), self.width(), text_height)),
            ("L", QRectF(section.left() - 21, center.y() - text_height / 2, 20, text_height)),
            ("R", QRectF(section.right() + 1, center.y() - text_height / 2, 20, text_height)),
        ):
            painter.drawText(rect, Qt.AlignCenter, text)

    def _draw_pixels(self, painter: QPainter, section: QRectF) -> None:
        painter.drawImage(section, self._images[self._step])


class _DynamicDemoMap(_DemoMap):
    def __init__(self, images, expiratory_image, breath_fraction, sample_rate_hz):
        super().__init__(images)
        self._expiratory_image = expiratory_image
        self._breath_fraction = breath_fraction
        self._sample = 0
        self._timer = QTimer(self)
        self._timer.setInterval(round(1000 / sample_rate_hz))
        self._timer.timeout.connect(self._advance)

    def _advance(self) -> None:
        self._sample = (self._sample + 1) % len(self._breath_fraction)
        self.update()

    def set_step(self, step: int) -> None:
        self._sample = 0
        super().set_step(step)

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._timer.start()

    def hideEvent(self, event) -> None:
        self._timer.stop()
        super().hideEvent(event)

    def _draw_pixels(self, painter: QPainter, section: QRectF) -> None:
        painter.drawImage(section, self._expiratory_image)
        painter.save()
        painter.setOpacity(float(self._breath_fraction[self._sample]))
        super()._draw_pixels(painter, section)
        painter.restore()


class PeepComplianceTab(QWidget):
    def __init__(self, parent=None, *, data=None):
        super().__init__(parent)
        self._data = load_peep_demo() if data is None else data
        pressures = self._data.peep_cm_h2o
        self._result = analyze_pixel_compliance(
            pressures,
            self._data.plateau_cm_h2o,
            self._data.tidal_impedance_au,
            ml_per_impedance_unit=self._data.ml_per_impedance_unit,
        )
        self._traces = (
            (self._result.collapse_percent, _COLLAPSE_COLOR, Qt.SolidLine, False),
            (self._result.overdistension_percent, _OVERDISTENSION_COLOR, Qt.DashLine, False),
            (self._result.compliance_ml_per_cm_h2o, _COMPLIANCE_COLOR, Qt.DotLine, True),
        )
        self._step = 0
        if self._result.crossing is not None:
            pressure, _ = self._result.crossing
            self._step = min(range(len(pressures)), key=lambda index: abs(pressures[index] - pressure))
        self._decimal_places = DEFAULT_DISPLAY_DECIMAL_PLACES
        self._labels: list[tuple[QLabel, str]] = []
        self._blocks: dict[str, QWidget] = {}
        self._comparison = None
        self._comparison_visibility = lambda _key: True

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        QScroller.grabGesture(scroll.viewport(), QScroller.TouchGesture)
        root.addWidget(scroll)
        body = QWidget()
        scroll.setWidget(body)
        layout = QVBoxLayout(body)
        layout.setContentsMargins(14, 8, 14, 8)
        layout.setSpacing(8)

        metrics = self._panel("demo_metrics", layout, QHBoxLayout)
        metrics.setContentsMargins(10, 1, 10, 1)
        pressure = self._metric(metrics, "peep_demo_pressure_value")
        self._lower_pressure = QPushButton("−")
        self._higher_pressure = QPushButton("+")
        for button, shift in ((self._lower_pressure, 1), (self._higher_pressure, -1)):
            button.setMinimumSize(48, _METRIC_CONTROL_HEIGHT)
            button.clicked.connect(lambda checked=False, delta=shift: self._select_step(self._step + delta))
        pressure_row = QHBoxLayout()
        pressure.addLayout(pressure_row)
        pressure_row.addWidget(self._lower_pressure)
        self._pressure_value = _metric_value(pressure_row)
        pressure_row.addWidget(self._higher_pressure)
        self._step_value = _metric_value(self._metric(metrics, "peep_demo_step"))
        self._collapse_value = _metric_value(self._metric(metrics, "peep_demo_collapse"))
        self._duration_value = _metric_value(self._metric(metrics, "peep_demo_step_duration"))
        self._duration_value.setWordWrap(True)

        columns = QHBoxLayout()
        layout.addLayout(columns, 1)
        self._charts, charts = self._column(columns, 3)
        self._maps, maps = self._column(columns, 1)
        self._comparison_button = QPushButton()
        self._comparison_button.setMinimumHeight(44)
        self._comparison_button.clicked.connect(self._open_comparison)
        maps.addWidget(self._comparison_button)
        self._blocks["peep.comparison"] = self._comparison_button
        self._crossing_card = PeepCrossingCard(
            self._result.crossing[0] if self._result.crossing is not None else None,
        )
        maps.addWidget(self._crossing_card, 1)
        self._blocks["peep.demo_summary"] = self._crossing_card
        self._impedance_plot, self._pressure_plot = demo_waveform_plots(self._data)
        titration = self._panel("demo_titration", charts, QVBoxLayout, stretch=1)
        titration.addWidget(self._label("peep_demo_titration", bold=True))
        legend = QHBoxLayout()
        titration.addLayout(legend)
        self._legend_values = []
        for _, color, _, _ in self._traces:
            label = self._label(color=color)
            legend.addWidget(label, 1)
            self._legend_values.append(label)
        right_max = 20 * math.ceil(self._result.compliance_ml_per_cm_h2o.max() / 20)
        self._titration_plot = _DemoPlot(
            pressures, (0, 25, 50, 75, 100), traces=self._traces, right_max=right_max,
            crossing=self._result.crossing,
        )
        titration.addWidget(self._titration_plot, 1)
        axis_title = self._label("peep_demo_pressure_value")
        axis_title.setAlignment(Qt.AlignCenter)
        titration.addWidget(axis_title)

        for block, title, plot in (
            ("demo_impedance", "peep_demo_aeration", self._impedance_plot),
            ("demo_pressure", "peep_demo_pressure", self._pressure_plot),
        ):
            panel = self._panel(block, charts, QVBoxLayout)
            panel.addWidget(self._label(title, bold=True))
            panel.addWidget(plot)

        mask = self._result.lung_mask
        collapse_images = tuple(
            _heatmap_image(values, mask, 100, _COLLAPSE_COLOR)
            for values in self._result.collapse_map_percent
        )
        tidal = self._data.tidal_impedance_au
        tidal_max = float(tidal.max())
        ventilation_images = tuple(
            _heatmap_image(values, mask, tidal_max, _COLLAPSE_COLOR) for values in tidal
        )
        expiratory_image = _heatmap_image(np.zeros_like(tidal[0]), mask, tidal_max, _COLLAPSE_COLOR)
        self._map_widgets = (
            _DemoMap(collapse_images),
            _DemoMap(ventilation_images, crosshairs=True),
            _DynamicDemoMap(
                ventilation_images, expiratory_image, self._data.breath_fraction,
                self._data.sample_rate_hz,
            ),
        )
        for kind, view in zip(("collapse", "ventilation", "dynamic"), self._map_widgets):
            panel = self._panel(f"demo_{kind}_map", maps, QVBoxLayout, stretch=1)
            panel.addWidget(self._label(f"peep_demo_{kind}_map", bold=True))
            panel.addWidget(view, 1)
        distribution = self._panel("demo_distribution", maps, QGridLayout)
        self._distribution_values = []
        for row, key in enumerate(("peep_demo_ap", "peep_demo_lr")):
            distribution.addWidget(self._label(key), row, 0)
            label = self._label(bold=True)
            distribution.addWidget(label, row, 1, Qt.AlignRight)
            self._distribution_values.append(label)
        self._plots = (self._impedance_plot, self._pressure_plot, self._titration_plot)
        self._select_step(self._step)

    def _label(self, key=None, *, color=C["text"], bold=False):
        label = QLabel()
        label.setWordWrap(True)
        weight = "bold" if bold else "normal"
        label.setStyleSheet(f"color:{color};font-size:{FONT_SMALL}px;font-weight:{weight};")
        if key is not None:
            self._labels.append((label, key))
        return label

    @staticmethod
    def _column(parent, stretch):
        widget = QWidget()
        column = QVBoxLayout(widget)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(8)
        parent.addWidget(widget, stretch)
        return widget, column

    def _panel(self, key, parent, layout_type, *, stretch=0):
        widget = QWidget()
        _style_panel(widget, key)
        layout = _panel_layout(widget, layout_type)
        parent.addWidget(widget, stretch)
        self._blocks["peep." + key] = widget
        return layout

    def _metric(self, parent, key):
        return _metric_column(parent, self._label(key))

    def _select_step(self, step: int) -> None:
        self._step = step
        self._lower_pressure.setEnabled(step < len(self._data.peep_cm_h2o) - 1)
        self._higher_pressure.setEnabled(step > 0)
        for widget in (*self._plots, *self._map_widgets):
            widget.set_step(step)
        self._update_values()

    def _update_values(self) -> None:
        step = self._step
        pressures = self._data.peep_cm_h2o
        self._pressure_value.setText(format_display_number(pressures[step], self._decimal_places))
        collapse = format_display_number(self._result.collapse_percent[step], self._decimal_places)
        self._collapse_value.setText(f"{collapse}%")
        self._duration_value.setText(t("peep_demo_duration_cycles").format(
            seconds=f"{self._data.step_duration_seconds:g}",
            cycles=self._data.breaths_per_step,
        ))
        self._step_value.setText(f"{step + 1}/{len(pressures)}")
        for label, key, (values, _, _, _), unit in zip(
            self._legend_values,
            ("peep_demo_collapse", "peep_demo_overdistension", "peep_demo_compliance"),
            self._traces,
            ("%", "%", " " + t("peep_demo_compliance_unit")),
        ):
            number = format_display_number(values[step], self._decimal_places)
            label.setText(f"{t(key)} · {number}{unit}")

        tidal = self._data.tidal_impedance_au[step]
        height, width = tidal.shape
        total = tidal.sum()
        for label, partial in zip(
            self._distribution_values, (tidal[:height // 2, :].sum(), tidal[:, :width // 2].sum()),
        ):
            if total <= 0:
                label.setText("—")
            else:
                first = 100 * partial / total
                first_text = format_display_number(first, self._decimal_places)
                second_text = format_display_number(100 - first, self._decimal_places)
                label.setText(f"{first_text}% / {second_text}%")

    def apply_visibility(self, visible) -> None:
        self._comparison_visibility = visible
        for key, widget in self._blocks.items():
            widget.setVisible(visible(key))
        if self._comparison is not None:
            if visible("peep.comparison"):
                self._comparison.apply_visibility(visible)
            else:
                self._comparison.reject()
        for column in (self._charts, self._maps):
            column.setVisible(any(
                not child.isHidden() for child in self._blocks.values() if child.parent() is column
            ))

    def set_decimal_places(self, decimal_places: int) -> None:
        self._decimal_places = decimal_places
        self._crossing_card.set_decimal_places(decimal_places)
        self._update_values()
        if self._comparison is not None:
            self._comparison.set_decimal_places(decimal_places)

    def _open_comparison(self) -> None:
        from .peep_comparison_dialog import PeepComparisonDialog

        if self._comparison is not None:
            return
        dialog = PeepComparisonDialog(self._data, self._result, self._step, parent=self)
        self._comparison = dialog
        dialog.setAttribute(Qt.WA_DeleteOnClose)
        dialog.finished.connect(self._close_comparison)
        dialog.set_decimal_places(self._decimal_places)
        dialog.apply_visibility(self._comparison_visibility)
        host = self.window()
        dialog.resize(host.width() - 24, host.height() - 48)
        dialog.open()

    def _close_comparison(self) -> None:
        self._comparison = None

    def retranslate(self) -> None:
        self._comparison_button.setText(t("peep_compare_open"))
        self._crossing_card.retranslate()
        for label, key in self._labels:
            label.setText(t(key))
        for button, key in ((self._lower_pressure, "peep_demo_lower_pressure"),
                            (self._higher_pressure, "peep_demo_higher_pressure")):
            button.setAccessibleName(t(key))
            button.setToolTip(t(key))
        for plot, key in zip(self._plots, ("peep_demo_aeration", "peep_demo_pressure",
                                          "peep_demo_titration")):
            plot.setAccessibleName(t(key))
        self._update_values()
