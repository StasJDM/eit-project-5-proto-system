"""Electrode contact diagnostics on the debug and testing screen."""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSizePolicy
from PySide6.QtCore import Qt, QRectF, QTimer
from PySide6.QtGui import QPainter, QPen, QBrush, QColor, QFont, QFontMetrics

from ..styles import C, FONT_BASE, FONT_BTN_START, FONT_SMALL, interface_font
from ..i18n import t, i18n
from ..session_timers import SessionTimers
from ..widgets.duration_counters import DurationCounterBar
from ..widgets.chart_zoom import attach_chart_zoom
from ..widgets.lung_viz import LungVizWidget, section_rotation
from ..application import DEFAULT_DISPLAY_DECIMAL_PLACES, ElectrodeQualityService
from ..application.signal_quality import USABLE_LEVEL
from ..ui_text import format_display_number

_EMPTY_SIGNAL: list[float] = [0.0] * 16
_FONT_INCREASE = 2

_USABLE_COLOR = "#2e7d32"
_UNUSABLE_COLOR = "#c62828"


def _sig_color(level: float) -> str:
    return _USABLE_COLOR if level >= USABLE_LEVEL else _UNUSABLE_COLOR


class _ElectrodeDiagram(LungVizWidget):
    """Render the common section contours with numbered contact indicators."""

    def __init__(self):
        super().__init__()
        self._signals = _EMPTY_SIGNAL
        self.setMinimumSize(270, 270)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_signals(self, signals: list[float]) -> None:
        if signals != self._signals:
            self._signals = signals
            self.update()

    def _update_tooltip(self) -> None:
        self.setToolTip(t("sys_element_debug_diagram"))

    @staticmethod
    def _orientation_font_size(map_width: float, compact: bool) -> int:
        return LungVizWidget._orientation_font_size(map_width, compact) + _FONT_INCREASE

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        size = min(self.width() - 64, self.height() - 64)
        rect = QRectF(0, 0, size, size)
        rect.moveCenter(QRectF(self.rect()).center())
        painter.setWorldTransform(section_rotation(
            rect.center(), rect.adjusted(-30, -30, 30, 30),
            QRectF(self.rect()).adjusted(3, 3, -3, -3), self._patient_tilt_degrees,
        ), combine=True)
        lungs, thorax, electrodes = self._section_geometry(rect)
        self._draw_section_contours(painter, rect, lungs, thorax)
        self._draw_orientation(painter, rect, compact=True)

        font = interface_font(FONT_SMALL + _FONT_INCREASE, QFont.Bold)
        painter.setFont(font)
        metrics = QFontMetrics(font, self)
        diameter = max(metrics.horizontalAdvance("16"), metrics.height()) + 4
        # The debug diagram numbers contacts clockwise from the sternum.
        for index, (electrode, level) in enumerate(
            zip(electrodes[8:] + electrodes[:8], self._signals), start=1,
        ):
            marker = QRectF(0, 0, diameter, diameter)
            marker.moveCenter(electrode.center())
            painter.setBrush(QColor(_sig_color(level)))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(marker)
            painter.setPen(QColor("white"))
            painter.drawText(marker, Qt.AlignCenter, str(index))


class _BarChart(QWidget):
    """Signal quality bar chart for 16 electrodes."""

    def __init__(self, signals: list[float], parent=None):
        super().__init__(parent)
        self._signals = signals
        self.setMinimumHeight(120)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setStyleSheet(
            f"background-color:{C['bg_wave']};"
            f"border:1px solid {C['border']};border-radius:4px;"
        )
        attach_chart_zoom(self)

    def set_signals(self, signals: list[float]) -> None:
        self._signals = list(signals)
        self.update()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()
        axis_font = interface_font(FONT_SMALL + _FONT_INCREASE)
        metrics = QFontMetrics(axis_font, self)
        ml, mr, mt, mb = 6, 6, 6, metrics.height() + 6

        chart_w = w - ml - mr
        chart_h = h - mt - mb
        n = len(self._signals)
        gap = 3
        bar_w = max(4, (chart_w - gap * (n - 1)) // n)

        for i, sig in enumerate(self._signals):
            bx = ml + i * (bar_w + gap)
            bh = max(1, int((1.0 - sig) * chart_h))
            by = mt + chart_h - bh
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(QColor(_sig_color(sig))))
            p.drawRect(bx, by, bar_w, bh)

        # Threshold dashed line
        ty = mt + int(chart_h * (1 - USABLE_LEVEL))
        p.setPen(QPen(QColor(C['text_dim']), 1, Qt.DashLine))
        p.drawLine(ml, ty, w - mr, ty)

        # Baseline
        p.setPen(QPen(QColor(C['border_light']), 1))
        p.drawLine(ml, mt + chart_h, w - mr, mt + chart_h)

        # X-axis labels
        p.setFont(axis_font)
        p.setPen(QColor(C['text_dim']))
        for i in range(n):
            bx = ml + i * (bar_w + gap)
            label = str(i + 1)
            tw = metrics.horizontalAdvance(label)
            p.drawText(bx + (bar_w - tw) // 2, h - metrics.descent() - 3, label)


# ── Debug screen ──────────────────────────────────────────────────────────────

class DebugScreen(QWidget):
    """Отладка и тестирование — electrode signal quality check."""

    def __init__(
        self, quality_service: ElectrodeQualityService | None = None, parent=None,
        *, section_profile_provider=None,
    ):
        super().__init__(parent)
        self._quality_service = quality_service
        self._section_profile_provider = section_profile_provider
        self._display_decimal_places = DEFAULT_DISPLAY_DECIMAL_PLACES
        self.setStyleSheet(f"background-color:{C['bg_main']};")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 10, 16, 10)
        outer.setSpacing(8)

        # ── Duration row ──────────────────────────────────────────────────────
        self._dur_bar = DurationCounterBar(font_increase=_FONT_INCREASE)
        outer.addWidget(self._dur_bar)

        timers = SessionTimers.instance(self)
        timers.updated.connect(self._dur_bar.set_values)
        self._dur_bar.set_values(*timers.values())

        # ── Electrode diagram ─────────────────────────────────────────────────
        diag_row = QHBoxLayout()
        self._diagram = _ElectrodeDiagram()
        diag_row.addStretch()
        diag_row.addWidget(self._diagram)
        diag_row.addStretch()
        outer.addLayout(diag_row, stretch=3)

        self._chart = _BarChart(_EMPTY_SIGNAL)
        outer.addWidget(self._chart, stretch=2)

        quality_row = QHBoxLayout()
        self._quality_status = QLabel(t("sq_status_waiting"))
        self._quality_status.setStyleSheet(
            f"color:{C['text']};font-size:{FONT_SMALL + _FONT_INCREASE}px;background:transparent;"
        )
        quality_row.addWidget(self._quality_status, stretch=1)
        self._quality_status.setWordWrap(True)
        outer.addLayout(quality_row)

        # ── Bottom: Start + legend ────────────────────────────────────────────
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(14)

        self._btn_start = QPushButton(t("btn_start"))
        self._btn_start.setObjectName("btn_start")
        self._btn_start.setMinimumHeight(54)
        self._btn_start.setMinimumWidth(130)
        self._btn_start.setStyleSheet(f"font-size:{FONT_BTN_START + _FONT_INCREASE}px;")
        bottom_row.addWidget(self._btn_start)

        bottom_row.addSpacing(20)

        self._legend_lbls: list[tuple[str, QLabel]] = []
        for color, key in (
            (_USABLE_COLOR, "sq_contact_usable"),
            (_UNUSABLE_COLOR, "sq_contact_unusable"),
        ):
            box = QLabel()
            box.setFixedSize(24, 24)
            box.setStyleSheet(
                f"background-color:{color};border:1px solid #ffffff33;border-radius:3px;"
            )
            txt = QLabel(t(key))
            txt.setWordWrap(True)
            txt.setStyleSheet(
                f"color:{C['text']};font-size:{FONT_BASE + _FONT_INCREASE}px;background:transparent;"
            )
            self._legend_lbls.append((key, txt))

            item = QWidget()
            item.setStyleSheet("background:transparent;")
            item_lay = QHBoxLayout(item)
            item_lay.setContentsMargins(0, 0, 0, 0)
            item_lay.setSpacing(6)
            item_lay.addWidget(box)
            item_lay.addWidget(txt)
            bottom_row.addWidget(item)

        bottom_row.addStretch()
        outer.addLayout(bottom_row)

        self._quality_timer = QTimer(self)
        self._quality_timer.timeout.connect(self.refresh_quality)
        self._quality_timer.start(500)
        self.refresh_quality()

        i18n.language_changed.connect(self.retranslate)

    def retranslate(self):
        self._dur_bar.retranslate()
        self._btn_start.setText(t("btn_start"))
        for key, lbl in self._legend_lbls:
            lbl.setText(t(key))
        self.refresh_quality()

    def set_decimal_places(self, decimal_places: int) -> None:
        self._display_decimal_places = decimal_places

    def set_patient_tilt(self, degrees: int) -> None:
        self._diagram.set_patient_tilt(degrees)

    def refresh_quality(self) -> None:
        if self._section_profile_provider is not None:
            self._diagram.set_section_profile(self._section_profile_provider())
        if self._quality_service is None:
            return
        snapshot = self._quality_service.refresh()
        levels = [0.0 if item.level is None else item.level for item in snapshot.contacts]
        self._diagram.set_signals(levels)
        self._chart.set_signals(levels)
        if snapshot.connection_verified:
            self._quality_status.setText(t("sq_status_connection_verified"))
            return
        percent = format_display_number(
            snapshot.usable_measurement_ratio * 100, self._display_decimal_places,
        )
        key = "sq_status_ready" if snapshot.start_allowed else "sq_status_blocked"
        self._quality_status.setText(t(key).format(percent=percent))
