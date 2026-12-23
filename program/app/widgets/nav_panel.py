"""Right-side navigation panel with runtime language switching."""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton
from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from ..i18n import t, i18n

from ..styles import C, FONT_NAV
from .touch_scroll import touch_scroll

_NAV_FONT = FONT_NAV
# Twelve navigation targets must remain readable at the supported 768 px
# minimum height.  The touch target stays at least 44 px; compact padding gives
# two-line translations enough room without clipping their second line.
_NAV_PAD_V = 0
_NAV_PAD_H = 5
_NAV_ICON_SIZE = 24
NAV_ITEMS = [
    ("main", "nav_main"),
    ("patient", "nav_patient"),
    ("analysis", "nav_analysis"),
    ("trends", "nav_trends"),
    ("eit_settings", "nav_eit_settings"),
    ("service", "nav_service"),
    ("system", "nav_system"),
    ("export", "nav_export"),
    ("reports", "nav_reports"),
    ("debug", "nav_debug"),
    ("express_monitoring", "nav_express_monitoring"),
    ("peep", "nav_peep"),
]


class NavPanel(QWidget):
    """Vertical navigation panel with one touch target per application screen."""

    screen_requested = Signal(str)   # emits screen key on click

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("nav_panel")
        self.setFixedWidth(195)
        self.setStyleSheet(f"""
            QWidget#nav_panel {{
                background-color: {C['bg_nav']};
                border: none;
            }}
        """)

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(0, 6, 5, 6)
        layout.setSpacing(0)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self._scroll = touch_scroll(content)
        outer.addWidget(self._scroll)

        self._buttons:  dict[str, QPushButton] = {}
        self._item_frames: dict[str, QWidget] = {}
        self._item_keys: list[tuple[str, str]]  = list(NAV_ITEMS)  # for retranslate

        for key, i18n_key in NAV_ITEMS:
            btn = self._make_btn(key, t(i18n_key))
            frame = QWidget(content)
            frame.setObjectName("nav_item_surround")
            frame_layout = QVBoxLayout(frame)
            frame_layout.setContentsMargins(4, 1, 4, 1)
            frame_layout.setSpacing(0)
            frame_layout.addWidget(btn)
            layout.addWidget(frame, stretch=1)
            self._buttons[key] = btn
            self._item_frames[key] = frame

        self._current = "main"
        self._set_active("main")

        i18n.language_changed.connect(self.retranslate)

    # ── Public ───────────────────────────────────────────────────────────────

    def set_active(self, key: str):
        self._set_active(key)

    def set_item_visible(self, key: str, visible: bool) -> None:
        if key in self._item_frames:
            self._item_frames[key].setVisible(visible)

    def is_item_visible(self, key: str) -> bool:
        return key in self._item_frames and not self._item_frames[key].isHidden()

    def retranslate(self):
        for key, i18n_key in self._item_keys:
            if key in self._buttons:
                self._set_button_label(self._buttons[key], t(i18n_key))

    # ── Internals ─────────────────────────────────────────────────────────────

    def _make_btn(self, key: str, text: str) -> QPushButton:
        btn = QPushButton()
        btn.setObjectName("nav_btn")
        btn.setMinimumHeight(44)
        btn.setCursor(Qt.PointingHandCursor)
        self._set_button_label(btn, text)
        btn.setStyleSheet(self._btn_style(False))
        btn.clicked.connect(lambda _, k=key: self._on_click(k))
        return btn

    @staticmethod
    def _set_button_label(button: QPushButton, translated: str) -> None:
        glyph, separator, label = translated.partition("  ")
        button.setText(label if separator else translated)
        if not separator:
            button.setIcon(QIcon())
            return

        scale = button.devicePixelRatioF()
        icon_size = round(_NAV_ICON_SIZE * scale)
        image = QPixmap(icon_size, icon_size)
        image.setDevicePixelRatio(scale)
        image.fill(Qt.transparent)
        painter = QPainter(image)
        font = painter.font()
        font.setPixelSize(_NAV_FONT)
        painter.setFont(font)
        painter.setPen(QColor(C["text"]))
        painter.drawText(QRectF(0, 0, _NAV_ICON_SIZE, _NAV_ICON_SIZE), Qt.AlignCenter, glyph)
        painter.end()
        button.setIconSize(QSize(_NAV_ICON_SIZE, _NAV_ICON_SIZE))
        button.setIcon(QIcon(image))

    def _on_click(self, key: str):
        self._set_active(key)
        self.screen_requested.emit(key)

    def _set_active(self, key: str):
        if self._current != key and self._current in self._buttons:
            self._buttons[self._current].setStyleSheet(self._btn_style(False))
            self._set_surround_active(self._current, False)
        self._current = key
        if key in self._buttons:
            self._buttons[key].setStyleSheet(self._btn_style(True))
            self._set_surround_active(key, True)

    def _set_surround_active(self, key: str, active: bool) -> None:
        frame = self._item_frames[key]
        frame.setProperty("active", active)
        if active:
            frame.setStyleSheet(f"""
                QWidget#nav_item_surround {{
                    background-color: {C['nav_active_surround']};
                    border: 2px solid {C['nav_active_surround_edge']};
                    border-left: none;
                    border-top-left-radius: 0;
                    border-bottom-left-radius: 0;
                    border-top-right-radius: 10px;
                    border-bottom-right-radius: 10px;
                }}
            """)
        else:
            frame.setStyleSheet("""
                QWidget#nav_item_surround {
                    background-color: transparent;
                    border: 1px solid transparent;
                    border-radius: 10px;
                }
            """)

    def _btn_style(self, active: bool) -> str:
        if active:
            return f"""
                QPushButton {{
                    background-color: {C['nav_active']};
                    color: white;
                    border: 1px solid {C['blue_light']};
                    border-radius: 6px;
                    text-align: left;
                    padding: {_NAV_PAD_V}px {_NAV_PAD_H}px;
                    font-size: {_NAV_FONT}px;
                    font-weight: bold;
                }}
            """
        return f"""
            QPushButton {{
                background-color: {C['bg_nav']};
                color: {C['text_dim']};
                border: 1px solid {C['border']};
                border-radius: 4px;
                text-align: left;
                padding: {_NAV_PAD_V}px {_NAV_PAD_H}px;
                font-size: {_NAV_FONT}px;
            }}
            QPushButton:hover {{
                background-color: {C['nav_hover']};
                color: {C['text']};
            }}
        """
