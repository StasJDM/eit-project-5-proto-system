"""Top status bar — always visible across all screens.

Supports runtime language switching via i18n.language_changed.
"""

from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton, QFrame, QSizePolicy
from PySide6.QtCore import Qt, QTimer, QDateTime, QRectF
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap
from ..application.breathing_classification import BreathingClass, BreathingClassificationResult
from ..application.neonatal_breathing import NEONATAL_ALGORITHM_VERSION
from ..styles import C, FONT_HEADER, FONT_SMALL, FONT_VALUE
from ..i18n import t, i18n
from ..ui_text import breathing_result_text, breathing_type_text

_HDR_STATUS_MIN_H = 36
_ALARM_BLINK_INTERVAL_MS = 500
_LIVE_MODE_COLOR = "#40c4ff"


def _sep(parent=None):
    f = QFrame(parent)
    f.setFrameShape(QFrame.VLine)
    f.setStyleSheet(f"color: {C['border']}; min-width: 1px; max-width: 1px;")
    return f


def _newborn_pictogram() -> QPixmap:
    pixmap = QPixmap(56, 56)
    pixmap.setDevicePixelRatio(2)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    pen = QPen(QColor(_LIVE_MODE_COLOR), 1.8)
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    painter.setPen(pen)
    painter.drawEllipse(QRectF(9.5, 2.5, 9, 9))

    swaddle = QPainterPath()
    swaddle.moveTo(9, 11)
    swaddle.cubicTo(5, 13, 6, 19, 9, 23)
    swaddle.cubicTo(11.5, 26.5, 16.5, 26.5, 19, 23)
    swaddle.cubicTo(22, 19, 23, 13, 19, 11)
    swaddle.moveTo(7, 14)
    swaddle.quadTo(13, 15, 20, 21)
    swaddle.moveTo(21, 14)
    swaddle.quadTo(17, 15.5, 14, 17)
    painter.drawPath(swaddle)
    painter.end()
    return pixmap


class HeaderBar(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(60)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {C['bg_header']};
                border-bottom: 2px solid {C['border']};
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 0, 8, 0)
        layout.setSpacing(6)

        # ── Hamburger menu ───────────────────────────────────────────────────
        self.btn_menu = QPushButton("≡")
        self.btn_menu.setFixedSize(36, 36)
        self.btn_menu.setStyleSheet(self._icon_btn_style())
        layout.addWidget(self.btn_menu)

        layout.addWidget(_sep())

        # ── Mode indicator ───────────────────────────────────────────────────
        self.lbl_mode = QLabel()
        self._playback_mode = False
        self._live_mode_icon = _newborn_pictogram()
        self._live_mode_icon_visible = True
        self.lbl_mode.setMinimumSize(62, 34)
        self.lbl_mode.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.lbl_mode.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.lbl_mode)

        self._mode_separator = _sep()
        layout.addWidget(self._mode_separator)
        self._render_mode_indicator()

        # ── Breathing type display ───────────────────────────────────────────
        self._breathing_result: BreathingClassificationResult | None = None
        self._identifying_breathing_type = False
        self.lbl_breath_type = QLabel(breathing_type_text(BreathingClass.UNDETERMINED))
        self.lbl_breath_type.setAlignment(Qt.AlignCenter)
        self.lbl_breath_type.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.lbl_breath_type.setWordWrap(True)
        self.lbl_breath_type.setStyleSheet(self._breath_style(False))
        layout.addWidget(self.lbl_breath_type, stretch=1)

        self._breath_separator = _sep()
        layout.addWidget(self._breath_separator)

        # ── Alarm button ─────────────────────────────────────────────────────
        self._alarm_active = False
        self._alarm_dimmed = False
        self._alarm_text = ""
        self._alarm_text_keys: tuple[str, ...] = ()
        self.btn_alarm = QPushButton(t("hdr_alarm"))
        self.btn_alarm.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        self.btn_alarm.setStyleSheet(self._alarm_style(False))
        layout.addWidget(self.btn_alarm)

        self._alarm_blink_timer = QTimer(self)
        self._alarm_blink_timer.setInterval(_ALARM_BLINK_INTERVAL_MS)
        self._alarm_blink_timer.timeout.connect(self._toggle_alarm_brightness)

        self._alarm_separator = _sep()
        layout.addWidget(self._alarm_separator)

        # ── Battery ──────────────────────────────────────────────────────────
        batt_col = QWidget()
        batt_col.setFixedWidth(90)
        batt_layout = QHBoxLayout(batt_col)
        batt_layout.setContentsMargins(0, 0, 0, 0)
        batt_layout.setSpacing(4)
        batt_icon = QLabel("🔋")
        batt_icon.setStyleSheet("background: transparent; font-size: 18px;")
        self.lbl_battery = QLabel("95 %")
        self.lbl_battery.setStyleSheet(
            f"color: {C['ok_hover']}; font-size: {FONT_HEADER}px; font-weight: bold; background: transparent;"
        )
        batt_layout.addWidget(batt_icon)
        batt_layout.addWidget(self.lbl_battery)
        layout.addWidget(batt_col)

        layout.addWidget(_sep())

        # ── Time ─────────────────────────────────────────────────────────────
        self.lbl_time = QLabel("00:00")
        self.lbl_time.setMinimumWidth(70)
        self.lbl_time.setAlignment(Qt.AlignCenter)
        self.lbl_time.setStyleSheet(
            f"color: {C['text']}; font-size: {FONT_VALUE}px; font-weight: bold; background: transparent;"
        )
        layout.addWidget(self.lbl_time)

        # ── Clock timer ──────────────────────────────────────────────────────
        self._clock = QTimer(self)
        self._clock.timeout.connect(self._tick_clock)
        self._clock.start(1000)
        self._tick_clock()

        i18n.language_changed.connect(self.retranslate)

    # ── Public ───────────────────────────────────────────────────────────────

    def retranslate(self):
        self.btn_menu.setToolTip(t("hdr_menu_tooltip"))
        self._render_alarm_text()
        self._render_breath_type()
        self._render_mode_indicator()

    def set_playback_mode(self, active: bool) -> None:
        self._playback_mode = active
        self._render_mode_indicator()

    def set_live_mode_icon_visible(self, visible: bool) -> None:
        self._live_mode_icon_visible = visible
        self._sync_mode_visibility()

    def _sync_mode_visibility(self) -> None:
        visible = self._playback_mode or self._live_mode_icon_visible
        self.lbl_mode.setVisible(visible)
        self._mode_separator.setVisible(visible)

    def _render_mode_indicator(self) -> None:
        playback = self._playback_mode
        label = t("hdr_playback" if playback else "hdr_live")
        if playback:
            self.lbl_mode.setText(label)
        else:
            self.lbl_mode.setPixmap(self._live_mode_icon)
        self.lbl_mode.setAccessibleName(label)
        color = C['warn'] if playback else _LIVE_MODE_COLOR
        background = "#3a2200" if playback else "#0d3a7a"
        self.lbl_mode.setStyleSheet(f"""
            background-color: {background};
            color: {color};
            border: 1px solid {C['border_light']};
            border-radius: 4px;
            font-size: {FONT_SMALL}px;
            font-weight: bold;
            padding: 0 6px;
        """)
        self._sync_mode_visibility()

    def set_alarm(self, active: bool, text: str = "", *, text_keys: tuple[str, ...] = ()) -> None:
        self._alarm_active = active
        self._alarm_text = text
        self._alarm_text_keys = text_keys
        self._sync_alarm_blink()
        self._render_alarm_text()

    def set_alarm_visible(self, visible: bool) -> None:
        self.btn_alarm.setVisible(visible)
        self._alarm_separator.setVisible(visible)
        self._sync_alarm_blink()

    def showEvent(self, event):
        super().showEvent(event)
        self._sync_alarm_blink()

    def hideEvent(self, event):
        self._alarm_blink_timer.stop()
        super().hideEvent(event)

    def _sync_alarm_blink(self) -> None:
        if (
            (self._alarm_active and self.btn_alarm.isVisible())
            or (self.pathological_breathing and self.lbl_breath_type.isVisible())
        ):
            if not self._alarm_blink_timer.isActive():
                self._alarm_dimmed = False
                self._alarm_blink_timer.start()
        else:
            self._alarm_blink_timer.stop()
            self._alarm_dimmed = False
        self._update_warning_styles()

    def _toggle_alarm_brightness(self) -> None:
        self._alarm_dimmed = not self._alarm_dimmed
        self._update_warning_styles()

    def _update_warning_styles(self) -> None:
        for widget, style in (
            (self.btn_alarm, self._alarm_style(self._alarm_active)),
            (self.lbl_breath_type, self._breath_style(self.pathological_breathing)),
        ):
            if widget.styleSheet() != style:
                widget.setStyleSheet(style)

    def _render_alarm_text(self) -> None:
        text = t("hdr_alarm")
        if self._alarm_active:
            details = tuple(t(key) for key in self._alarm_text_keys) or (self._alarm_text,)
            text = "\n".join(f"⚠  {detail}" for detail in details if detail) or text
        self.btn_alarm.setText(text)

    def set_breathing_result(
        self, result: BreathingClassificationResult | None, *, identifying: bool = False,
    ) -> None:
        if result != self._breathing_result or identifying != self._identifying_breathing_type:
            self._breathing_result = result
            self._identifying_breathing_type = identifying
            self._render_breath_type()
            self._sync_alarm_blink()

    def set_breath_type_visible(self, visible: bool) -> None:
        self.lbl_breath_type.setVisible(visible)
        self._breath_separator.setVisible(visible)
        self._sync_alarm_blink()

    # ── Private ───────────────────────────────────────────────────────────────

    @property
    def pathological_breathing(self) -> bool:
        return (
            not self._identifying_breathing_type
            and self._breathing_result is not None
            and self._breathing_result.algorithm_version != NEONATAL_ALGORITHM_VERSION
            and self._breathing_result.breathing_class not in {
                BreathingClass.UNDETERMINED, BreathingClass.EUPNEA,
            }
        )

    def _render_breath_type(self) -> None:
        text = (
            t("hdr_breath_identifying") if self._identifying_breathing_type
            else breathing_result_text(self._breathing_result)
        )
        if self.lbl_breath_type.text() != text:
            self.lbl_breath_type.setText(text)

    def _tick_clock(self):
        self.lbl_time.setText(QDateTime.currentDateTime().toString("HH:mm"))

    def _breath_style(self, is_pathological: bool) -> str:
        if is_pathological:
            return self._warning_style()
        return f"""
            background-color: #0a1e0a;
            color: #69f0ae;
            border: 1px solid #1b5e20;
            border-radius: 4px;
            font-size: {FONT_HEADER}px; font-weight: 600;
            padding: 0 12px; min-height: {_HDR_STATUS_MIN_H}px;
        """

    def _alarm_style(self, active: bool) -> str:
        if active:
            return self._warning_style()
        return f"""
            QPushButton {{
                background-color: #1a0a0a;
                color: #555;
                border: 1px solid #3a1a1a;
                border-radius: 4px;
                font-size: {FONT_HEADER}px; font-weight: bold;
                padding: 0 12px;
                min-height: {_HDR_STATUS_MIN_H}px;
            }}
        """

    def _warning_style(self) -> str:
        background = "#651818" if self._alarm_dimmed else C["alarm"]
        return f"""
            background-color: {background};
            color: white;
            border: 1px solid #b71c1c;
            border-radius: 4px;
            font-size: {FONT_HEADER}px; font-weight: bold;
            padding: 0 12px;
            min-height: {_HDR_STATUS_MIN_H}px;
        """

    def _icon_btn_style(self) -> str:
        return f"""
            QPushButton {{
                background-color: {C['bg_nav']};
                color: {C['text']};
                border: 1px solid {C['border']};
                border-radius: 4px;
                font-size: 20px;
                padding: 0;
            }}
            QPushButton:hover {{ background-color: {C['blue_hover']}; }}
        """

