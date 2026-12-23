"""Окно СЛУЖЕБНАЯ ИНФОРМАЦИЯ — протоколирование неблагоприятных событий.

Алгоритм (блок-схема рис. 7.8):
  Загрузка журнала → отображение протокола → действие пользователя:
    - Добавить событие: ввод через текстовые поля → сохранение записи → обновление списка
    - Фильтр: выбор фильтра (по типу) → обновление списка
    - Навигация: переход в выбранное окно (обрабатывается NavPanel)
"""

from datetime import datetime, timezone

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QComboBox, QDialog, QTextEdit, QLineEdit, QDateTimeEdit, QLayout,
    QSizePolicy, QMessageBox, QTabBar, QStyledItemDelegate, QScroller,
)
from PySide6.QtCore import Qt, QSize, Signal

from ..widgets.wrapped_label import WrappedLabel
from ..widgets.wrapped_combo import WrappedComboBox
from ..application import (
    DEFAULT_OPERATOR_NAME, AdverseEventError, AdverseEventService,
    EventMarkerError, EventMarkerService,
)
from ..application.adverse_events import ADVERSE_CLASSIFICATION_CODES, classification_label
from ..domain import Event, EventCategory
from ..styles import C, FONT_BASE, FONT_SMALL, FONT_TITLE, FONT_LABEL, FONT_BTN, monospace_font_style
from ..i18n import t, i18n
from .event_marker_dialog import EventMarkerDialog, _format_position

# ── Event type keys (i18n) ────────────────────────────────────────────────────

_EVENT_TYPES = [
    "marker_type_cough",
    "marker_type_procedure",
    "marker_type_position",
    "marker_type_suction",
    "marker_type_note",
    "svc_type_tech_error",
    "svc_type_adverse_event",
    "svc_type_adverse_phenom",
    "svc_type_operator_note",
]
_SERVICE_TYPES = {
    "svc_type_tech_error": "technical_error",
    "svc_type_adverse_event": "adverse_event",
    "svc_type_adverse_phenom": "adverse_phenomenon",
    "svc_type_operator_note": "operator_note",
}
_ADVERSE_TYPE_KEYS = ("svc_type_adverse_event", "svc_type_adverse_phenom")
_ADVERSE_TAB_LABEL = "sys_element_service_adverse_tab"

# ── Add-event dialog ──────────────────────────────────────────────────────────

class AddEventDialog(QDialog):
    """Модальный диалог ввода сведений о событии через текстовые поля."""

    def __init__(
        self, parent=None, *, default_author: str = DEFAULT_OPERATOR_NAME, original=None,
        event_types=None, default_occurred_at_utc: datetime | None = None,
    ):
        super().__init__(parent)
        self.setWindowTitle(t("svc_dlg_title"))
        available = self.screen().availableGeometry()
        self.resize(min(660, available.width()), min(560, available.height()))
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {C['bg_panel']};
                color: {C['text']};
            }}
            QLabel {{
                background: transparent;
                color: {C['text']};
                font-size: {FONT_BASE}px;
            }}
            QLineEdit, QTextEdit {{
                background-color: {C['bg_card']};
                color: {C['text']};
                border: 1px solid {C['border_light']};
                border-radius: 4px;
                padding: 6px 8px;
                font-size: {FONT_BASE}px;
            }}
            QLineEdit:focus, QTextEdit:focus {{
                border-color: {C['blue_light']};
            }}
            QComboBox {{
                background-color: {C['bg_card']};
                color: {C['text']};
                border: 1px solid {C['border_light']};
                border-radius: 4px;
                padding: 6px 8px;
                font-size: {FONT_BASE}px;
                min-height: 44px;
            }}
            QComboBox::drop-down {{
                border: none;
                width: 24px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {C['bg_panel']};
                color: {C['text']};
                border: 1px solid {C['border']};
                selection-background-color: {C['blue']};
            }}
        """)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 20, 24, 20)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        QScroller.grabGesture(scroll.viewport(), QScroller.TouchGesture)
        form = QWidget()
        scroll.setWidget(form)
        outer.addWidget(scroll, stretch=1)
        lay = QVBoxLayout(form)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(14)

        # Title
        lbl_title = QLabel(t("svc_dlg_title"))
        lbl_title.setAlignment(Qt.AlignCenter)
        lbl_title.setStyleSheet(f"font-size:18px;font-weight:bold;color:{C['text']};background:transparent;")
        lay.addWidget(lbl_title)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"color:{C['border']};")
        lay.addWidget(sep)

        # Date/time row
        row_dt = QHBoxLayout()
        lbl_dt = QLabel(t("svc_dlg_datetime"))
        default_occurred = (
            default_occurred_at_utc.astimezone()
            if default_occurred_at_utc is not None else datetime.now().astimezone()
        )
        self._edit_dt = QLineEdit(default_occurred.strftime("%d.%m.%Y  %H:%M:%S"))
        row_dt.addWidget(lbl_dt)
        row_dt.addWidget(self._edit_dt)
        lay.addLayout(row_dt)

        # Type row
        row_type = QHBoxLayout()
        lbl_type = QLabel(t("svc_dlg_type"))
        self._combo_type = QComboBox()
        self._combo_type.setItemDelegate(QStyledItemDelegate(self._combo_type))
        for index, key in enumerate(event_types or _EVENT_TYPES):
            self._combo_type.addItem(t(key), key)
            self._combo_type.setItemData(index, QSize(0, 48), Qt.SizeHintRole)
        row_type.addWidget(lbl_type)
        row_type.addWidget(self._combo_type)
        lay.addLayout(row_type)

        self._classification = QWidget()
        classification_layout = QVBoxLayout(self._classification)
        classification_layout.setContentsMargins(0, 0, 0, 0)
        self._lbl_classification = QLabel()
        self._lbl_classification.setWordWrap(True)
        self._combo_classification = WrappedComboBox()
        self._combo_classification.setAccessibleName(t("svc_classification_select"))
        self._lbl_classification.setBuddy(self._combo_classification)
        classification_layout.addWidget(self._lbl_classification)
        classification_layout.addWidget(self._combo_classification)
        lay.addWidget(self._classification)

        # Description
        lbl_desc = QLabel(t("svc_dlg_desc"))
        lay.addWidget(lbl_desc)
        self._edit_desc = QTextEdit()
        self._edit_desc.setPlaceholderText(t("svc_dlg_desc_hint"))
        self._edit_desc.setMinimumHeight(90)
        lay.addWidget(self._edit_desc)

        row_author = QHBoxLayout()
        lbl_author = QLabel(t("marker_author"))
        self._edit_author = QLineEdit(default_author)
        row_author.addWidget(lbl_author)
        row_author.addWidget(self._edit_author)
        lay.addLayout(row_author)

        if original is not None:
            self._edit_dt.setText(original.occurred_at_utc.astimezone().strftime("%d.%m.%Y  %H:%M:%S"))
            self._edit_dt.setReadOnly(True)
            self._edit_desc.setPlainText(original.text)
            original_keys = {value: key for key, value in _SERVICE_TYPES.items()}
            index = self._combo_type.findData(original_keys.get(original.event_type))
            if index >= 0:
                self._combo_type.setCurrentIndex(index)

        lay.addStretch()

        sep2 = QFrame()
        sep2.setFrameShape(QFrame.HLine)
        sep2.setStyleSheet(f"color:{C['border']};")
        lay.addWidget(sep2)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self._btn_cancel = QPushButton(t("svc_dlg_cancel"))
        self._btn_cancel.setStyleSheet(f"""
            QPushButton {{
                background-color: {C['bg_nav']};
                color: {C['text']};
                border: 1px solid {C['border']};
                border-radius: 4px;
                padding: 8px 20px;
                font-size: {FONT_BASE}px;
            }}
            QPushButton:hover {{ background-color: {C['nav_hover']}; }}
        """)
        self._btn_cancel.clicked.connect(self.reject)

        self._btn_save = QPushButton(t("svc_dlg_save"))
        self._btn_save.setStyleSheet(f"""
            QPushButton {{
                background-color: {C['ok']};
                color: white;
                border: 1px solid #1b5e20;
                border-radius: 4px;
                padding: 8px 20px;
                font-size: {FONT_BASE}px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background-color: {C['ok_hover']}; }}
            QPushButton:pressed {{ background-color: #1b5e20; }}
        """)
        self._btn_save.clicked.connect(self._save)
        self._btn_cancel.setMinimumHeight(48)
        self._btn_save.setMinimumHeight(48)

        btn_row.addWidget(self._btn_cancel)
        btn_row.addWidget(self._btn_save)
        outer.addLayout(btn_row)
        self._original = original
        self._default_time_text = default_occurred.strftime("%d.%m.%Y  %H:%M:%S")
        self._default_occurred_at_utc = default_occurred_at_utc
        self._combo_type.currentIndexChanged.connect(self._update_classification)
        self._combo_classification.currentIndexChanged.connect(self._update_save_enabled)
        self._update_classification()

    def _update_classification(self):
        event_type = _SERVICE_TYPES.get(self._combo_type.currentData())
        codes = ADVERSE_CLASSIFICATION_CODES.get(event_type, ())
        original = self._original
        self._classification.setVisible(bool(codes))
        self._combo_classification.clear()
        if codes:
            label = "svc_classification_gost" if event_type == "adverse_event" else "svc_classification_imdrf"
            self._lbl_classification.setText(t(label))
            self._combo_classification.addItem(t("svc_classification_select"), None)
            for code in codes:
                self._combo_classification.addItem(f"{code} — {t(f'svc_code_{code}')}", code)
            if original is not None and original.event_type == event_type and original.classification_code:
                index = self._combo_classification.findData(original.classification_code)
                if index < 0:
                    self._combo_classification.addItem(
                        f"{original.classification_code} — {original.classification_name}",
                        original.classification_code,
                    )
                    index = self._combo_classification.count() - 1
                self._combo_classification.setCurrentIndex(index)
            for index in range(self._combo_classification.count()):
                self._combo_classification.setItemData(index, QSize(0, 48), Qt.SizeHintRole)
        self._update_save_enabled()

    def _update_save_enabled(self):
        event_type = _SERVICE_TYPES.get(self._combo_type.currentData())
        original = self._original
        legacy = original is not None and original.event_type == event_type and not original.classification_code
        self._btn_save.setEnabled(
            event_type not in ADVERSE_CLASSIFICATION_CODES
            or bool(self._combo_classification.currentData())
            or legacy
        )

    def _save(self):
        desc = self._edit_desc.toPlainText().strip()
        if not desc or not self._edit_author.text().strip():
            self._edit_desc.setStyleSheet(
                self._edit_desc.styleSheet() +
                f"border-color:{C['alarm']};"
            )
            return
        self.accept()

    def result_event(self) -> dict:
        return {
            "dt":   self._edit_dt.text().strip(),
            "type": self._combo_type.currentData(),
            "desc": self._edit_desc.toPlainText().strip(),
            "author": self._edit_author.text().strip(),
            "classification_code": self._combo_classification.currentData(),
        }

    def occurred_at_utc(self) -> datetime:
        value = self._edit_dt.text().strip()
        if value == self._default_time_text and self._default_occurred_at_utc is not None:
            return self._default_occurred_at_utc
        return datetime.strptime(value, "%d.%m.%Y  %H:%M:%S").astimezone(timezone.utc)


# ── Event row widget ──────────────────────────────────────────────────────────

_ROW_H   = 58
_NUM_W   = 48
_DT_W    = 210
_TYPE_W  = 270
_SVC_LABEL_FONT = round(FONT_BASE * 1.2)   # +20 % для подзаголовка и фильтра


class _EventRow(QFrame):
    """One row in the event log."""

    correction_requested = Signal(object)

    def __init__(self, num: int, event: dict, even: bool, parent=None):
        super().__init__(parent)
        bg = C['bg_card'] if even else C['bg_panel']
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg};
                border-left: 1px solid {C['border']};
                border-right: 1px solid {C['border']};
                border-bottom: 1px solid {C['border']};
            }}
        """)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        lay.addWidget(self._cell(str(num), width=_NUM_W, center=True, dim=True))
        lay.addWidget(self._vsep())
        date_time = self._cell(event["dt"].replace("  ", "\n", 1), width=_DT_W, mono=True)
        lay.addWidget(date_time)
        lay.addWidget(self._vsep())

        type_lbl = self._type_badge(event["type"])
        type_lbl.setFixedWidth(_TYPE_W)
        type_lbl.setWordWrap(True)
        lay.addWidget(type_lbl)
        lay.addWidget(self._vsep())

        desc_lbl = WrappedLabel(event["desc"])
        desc_lbl.setTextFormat(Qt.PlainText)
        desc_lbl.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        desc_lbl.setStyleSheet(
            f"color:{C['text']};background:transparent;font-size:{FONT_BASE}px;"
        )
        desc_lbl.setToolTip(event["desc"])
        desc_lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        desc_lbl.setContentsMargins(10, 4, 10, 4)
        lay.addWidget(desc_lbl, stretch=1)
        source_event = event.get("event")
        if source_event is not None and event.get("can_correct", True):
            correction = QPushButton(t("marker_correction"))
            correction.setMinimumHeight(44)
            correction.clicked.connect(
                lambda _checked=False, item=source_event: self.correction_requested.emit(item)
            )
            lay.addWidget(correction)

    def minimumSizeHint(self):
        hint = super().minimumSizeHint()
        return QSize(hint.width(), max(_ROW_H, hint.height()))

    # ── Badge colours by event type ──────────────────────────────────────────

    _TYPE_COLORS = {
        "svc_type_tech_error":     (C['alarm'],  "#1a0505"),
        "svc_type_adverse_event":  (C['warn'],   "#1a1205"),
        "svc_type_adverse_phenom": (C['warn'],   "#1a1205"),
        "svc_type_operator_note":  (C['blue_light'], C['blue_dark']),
        "marker_type_cough":       (C['warn'], C['bg_main']),
        "marker_type_procedure":   (C['blue_light'], C['blue_dark']),
        "marker_type_position":    (C['ok_hover'], C['bg_main']),
        "marker_type_suction":     (C['warn'], C['bg_main']),
        "marker_type_note":        (C['text'], C['bg_main']),
    }

    def _type_badge(self, type_key: str) -> QLabel:
        fg, bg = self._TYPE_COLORS.get(type_key, (C['text'], C['bg_main']))
        lbl = QLabel(t(type_key))
        lbl.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        lbl.setContentsMargins(10, 6, 10, 6)
        lbl.setStyleSheet(
            f"color:{fg};background:transparent;font-size:{FONT_BASE}px;font-weight:bold;"
        )
        return lbl

    def _cell(self, text: str, width: int = -1,
              center: bool = False, dim: bool = False, mono: bool = False) -> QLabel:
        lbl = QLabel(text)
        lbl.setTextFormat(Qt.PlainText)
        if width > 0:
            lbl.setFixedWidth(width)
        lbl.setAlignment(Qt.AlignCenter if center else Qt.AlignVCenter | Qt.AlignLeft)
        lbl.setContentsMargins(10, 6, 10, 6)
        color = C['text_dim'] if dim else C['text']
        mono_style = monospace_font_style() if mono else ""
        lbl.setStyleSheet(
            f"color:{color};background:transparent;font-size:{FONT_BASE}px;{mono_style}"
        )
        return lbl

    def _vsep(self) -> QWidget:
        line = QWidget()
        line.setFixedWidth(1)
        line.setStyleSheet(f"background-color:{C['border']};")
        return line


# ── Service info screen ───────────────────────────────────────────────────────

class ServiceInfoScreen(QWidget):
    """Протоколирование неблагоприятных событий текущего сеанса."""

    def __init__(
        self,
        marker_service: EventMarkerService | None = None,
        adverse_event_service: AdverseEventService | None = None,
        parent=None,
    ):
        super().__init__(parent)
        self._marker_service = marker_service
        self._adverse_event_service = adverse_event_service
        self._all_studies = False
        self._adverse_only = False
        self._event_list_visible = True
        self.setStyleSheet(f"background-color:{C['bg_main']};")

        self._events: list[dict] = self._load_events()
        self._filter_type: str | None = None   # None = all
        self._search_text = ""

        outer = QVBoxLayout(self)
        outer.setContentsMargins(40, 24, 40, 24)
        outer.setSpacing(14)

        # ── Title ─────────────────────────────────────────────────────────────
        self._lbl_title = QLabel(t("screen_service"))
        self._lbl_title.setAlignment(Qt.AlignCenter)
        self._lbl_title.setStyleSheet(
            f"color:{C['text']};font-size:26px;font-weight:bold;background:transparent;"
        )
        outer.addWidget(self._lbl_title)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"color:{C['border']};")
        outer.addWidget(sep)

        self._tabs = QTabBar()
        self._tabs.setExpanding(False)
        self._tabs.setUsesScrollButtons(True)
        self._tabs.setElideMode(Qt.ElideNone)
        self._tabs.setStyleSheet("QTabBar::tab { min-height: 48px; padding: 0 16px; }")
        self._tabs.addTab(t("svc_tab_general"))
        self._adverse_tab = self._tabs.addTab(t(_ADVERSE_TAB_LABEL))
        self._tabs.currentChanged.connect(self._on_tab_changed)
        outer.addWidget(self._tabs)

        # ── Session label ────────────────────────────────────────────────────
        self._scope_row = QWidget()
        scope_lay = QHBoxLayout(self._scope_row)
        scope_lay.setContentsMargins(0, 0, 0, 0)
        scope_lay.setSpacing(12)
        self._lbl_session = QLabel(t("svc_session_label"))
        self._lbl_session.setStyleSheet(
            f"color:{C['text_dim']};font-size:{_SVC_LABEL_FONT}px;background:transparent;"
        )
        scope_lay.addWidget(self._lbl_session)
        scope_lay.addStretch()
        self._combo_scope = QComboBox()
        self._combo_scope.setSizeAdjustPolicy(QComboBox.AdjustToContents)
        self._combo_scope.addItem(t("svc_scope_current"), False)
        self._combo_scope.addItem(t("svc_scope_all"), True)
        self._combo_scope.currentIndexChanged.connect(self._on_scope_changed)
        scope_lay.addWidget(self._combo_scope)
        outer.addWidget(self._scope_row)

        # ── Toolbar (filter + add button) ─────────────────────────────────────
        self._toolbar = QWidget()
        toolbar = QVBoxLayout(self._toolbar)
        toolbar.setContentsMargins(0, 0, 0, 0)
        toolbar.setSpacing(10)
        filters = QHBoxLayout()
        filters.setSpacing(12)
        toolbar.addLayout(filters)
        period = QHBoxLayout()
        period.setSpacing(12)
        toolbar.addLayout(period)

        self._lbl_filter = QLabel(t("svc_filter_type"))
        self._lbl_filter.setStyleSheet(
            f"color:{C['text_dim']};font-size:{_SVC_LABEL_FONT}px;background:transparent;"
        )
        filters.addWidget(self._lbl_filter)

        self._combo_filter = QComboBox()
        self._combo_filter.setSizeAdjustPolicy(QComboBox.AdjustToContents)
        self._combo_filter.setStyleSheet(f"""
            QComboBox {{
                background-color: {C['bg_card']};
                color: {C['text']};
                border: 1px solid {C['border_light']};
                border-radius: 4px;
                padding: 4px 4px;
                font-size: {FONT_BASE}px;
                min-height: 28px;
            }}
            QComboBox::drop-down {{ border: none; width: 20px; }}
            QComboBox QAbstractItemView {{
                background-color: {C['bg_panel']};
                color: {C['text']};
                border: 1px solid {C['border']};
                selection-background-color: {C['blue']};
            }}
        """)
        self._rebuild_combo()
        self._combo_filter.currentIndexChanged.connect(self._on_filter_changed)
        filters.addWidget(self._combo_filter)

        self._edit_search = QLineEdit()
        self._edit_search.setPlaceholderText(t("svc_search_placeholder"))
        self._edit_search.textChanged.connect(self._on_search_changed)
        filters.addWidget(self._edit_search, stretch=1)

        self._lbl_period = QLabel(t("svc_filter_period"))
        self._lbl_period.setStyleSheet(
            f"color:{C['text_dim']};font-size:{FONT_BASE}px;background:transparent;"
        )
        period.addWidget(self._lbl_period)

        self._date_from = QDateTimeEdit()
        self._date_from.setDisplayFormat("dd.MM.yyyy HH:mm")
        self._date_from.setCalendarPopup(True)
        self._date_from.setMinimumWidth(210)
        self._date_from.setDateTime(datetime(2000, 1, 1))
        self._date_from.dateTimeChanged.connect(lambda _value: self._rebuild_list())
        period.addWidget(self._date_from)
        self._lbl_date_to = QLabel(t("svc_filter_to"))
        self._lbl_date_to.setAlignment(Qt.AlignCenter)
        self._lbl_date_to.setStyleSheet(
            f"color:{C['text_dim']};font-size:{FONT_BASE}px;background:transparent;"
        )
        period.addWidget(self._lbl_date_to)
        self._date_to = QDateTimeEdit()
        self._date_to.setDisplayFormat("dd.MM.yyyy HH:mm")
        self._date_to.setCalendarPopup(True)
        self._date_to.setMinimumWidth(210)
        self._date_to.setDateTime(datetime.now().replace(hour=23, minute=59, second=59))
        self._date_to.dateTimeChanged.connect(lambda _value: self._rebuild_list())
        period.addWidget(self._date_to)
        period.addStretch()

        self._btn_reset = QPushButton(t("svc_btn_reset_filter"))
        self._btn_reset.setMinimumHeight(44)
        self._btn_reset.setStyleSheet(f"""
            QPushButton {{
                background-color: {C['bg_nav']};
                color: {C['text']};
                border: 1px solid {C['border']};
                border-radius: 4px;
                padding: 0 14px;
                font-size: {FONT_BASE}px;
            }}
            QPushButton:hover {{ background-color: {C['nav_hover']}; }}
        """)
        self._btn_reset.clicked.connect(self._reset_filter)
        period.addWidget(self._btn_reset)

        self._btn_add = QPushButton(t("svc_btn_add"))
        self._btn_add.setMinimumHeight(44)
        self._btn_add.setStyleSheet(f"""
            QPushButton {{
                background-color: {C['ok']};
                color: white;
                border: 1px solid #1b5e20;
                border-radius: 4px;
                padding: 0 18px;
                font-size: {FONT_BASE}px;
                font-weight: bold;
            }}
            QPushButton:hover {{ background-color: {C['ok_hover']}; }}
            QPushButton:pressed {{ background-color: #1b5e20; }}
        """)
        self._btn_add.clicked.connect(self._open_add_dialog)
        filters.addWidget(self._btn_add)

        outer.addWidget(self._toolbar)

        # ── Table header ──────────────────────────────────────────────────────
        self._hdr = self._build_header()
        outer.addWidget(self._hdr)

        # ── Scrollable event list ─────────────────────────────────────────────
        self._events_scroll = QScrollArea()
        self._events_scroll.setWidgetResizable(True)
        QScroller.grabGesture(self._events_scroll.viewport(), QScroller.TouchGesture)
        self._events_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._events_scroll.setStyleSheet(f"""
            QScrollArea {{ border: none; background: transparent; }}
            QScrollBar:vertical {{
                background: {C['bg_main']};
                width: 6px;
                margin: 0;
            }}
            QScrollBar::handle:vertical {{
                background: {C['border']};
                border-radius: 3px;
                min-height: 20px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
        """)

        self._list_container = QWidget()
        self._list_container.setStyleSheet("background:transparent;")
        self._list_layout = QVBoxLayout(self._list_container)
        self._list_layout.setSizeConstraint(QLayout.SetMinimumSize)
        self._list_layout.setContentsMargins(0, 0, 0, 0)
        self._list_layout.setSpacing(0)

        self._events_scroll.setWidget(self._list_container)
        outer.addWidget(self._events_scroll, stretch=1)

        # ── Empty-state label ─────────────────────────────────────────────────
        self._lbl_empty = QLabel(t("svc_no_events"))
        self._lbl_empty.setAlignment(Qt.AlignCenter)
        self._lbl_empty.setStyleSheet(
            f"color:{C['text_lo']};font-size:15px;background:transparent;"
        )
        self._lbl_empty.hide()
        outer.addWidget(self._lbl_empty)

        self._rebuild_list()

        i18n.language_changed.connect(self.retranslate)

    # ── Header ────────────────────────────────────────────────────────────────

    def _build_header(self) -> QFrame:
        frame = QFrame()
        frame.setMinimumHeight(44)
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {C['bg_nav']};
                border: 1px solid {C['border']};
                border-bottom: 2px solid {C['blue']};
            }}
        """)
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        self._hcells: dict[str, QLabel] = {}

        for key, width, center in [
            ("svc_col_num",      _NUM_W,  True),
            ("svc_col_datetime", _DT_W,   False),
            ("svc_col_type",     _TYPE_W, False),
            ("svc_col_desc",     -1,      False),
        ]:
            lbl = QLabel(t(key))
            if width > 0:
                lbl.setFixedWidth(width)
            else:
                lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
            lbl.setAlignment(Qt.AlignCenter if center else Qt.AlignVCenter | Qt.AlignLeft)
            lbl.setContentsMargins(10, 6, 10, 6)
            if key == "svc_col_datetime":
                lbl.setStyleSheet(
                    f"color:{C['text']};font-size:{FONT_BASE}px;font-weight:bold;"
                    f"background:transparent;{monospace_font_style()}"
                )
            else:
                lbl.setStyleSheet(
                    f"color:{C['text']};font-size:{FONT_BASE}px;font-weight:bold;background:transparent;"
                )
            self._hcells[key] = lbl
            lay.addWidget(lbl)
            if key != "svc_col_desc":
                sep = QWidget()
                sep.setFixedWidth(1)
                sep.setStyleSheet(f"background-color:{C['border']};")
                lay.addWidget(sep)

        return frame

    # ── List rebuild ──────────────────────────────────────────────────────────

    def _rebuild_list(self):
        while self._list_layout.count():
            item = self._list_layout.takeAt(0)
            if item.widget():
                item.widget().hide()
                item.widget().deleteLater()

        visible = [
            ev for ev in self._events
            if (self._filter_type is None or ev["type"] == self._filter_type)
            and (not self._adverse_only or ev["type"] in _ADVERSE_TYPE_KEYS)
            and self._date_from.dateTime().toPython() <= ev["occurred_local"]
            <= self._date_to.dateTime().toPython()
            and self._search_text in f'{ev["desc"]} {ev["type"]}'.casefold()
        ]

        self._lbl_empty.setVisible(self._event_list_visible and not visible)

        for i, ev in enumerate(reversed(visible)):
            row = _EventRow(len(visible) - i, ev, even=(i % 2 == 0))
            row.correction_requested.connect(self._open_correction_dialog)
            self._list_layout.addWidget(row)

        self._list_layout.addStretch()

    def _rebuild_combo(self):
        self._combo_filter.blockSignals(True)
        self._combo_filter.clear()
        self._combo_filter.addItem(t("svc_filter_all"), None)
        for key in _ADVERSE_TYPE_KEYS if self._adverse_only else _EVENT_TYPES:
            self._combo_filter.addItem(t(key), key)
        # restore selection
        if self._filter_type is not None:
            idx = self._combo_filter.findData(self._filter_type)
            if idx >= 0:
                self._combo_filter.setCurrentIndex(idx)
        self._combo_filter.blockSignals(False)

    # ── Slots ─────────────────────────────────────────────────────────────────

    def set_adverse_tab_visible(self, visible: bool):
        if not visible and self._tabs.currentIndex() == self._adverse_tab:
            self._tabs.setCurrentIndex(0)
        self._tabs.setTabVisible(self._adverse_tab, visible)
        self._tabs.setVisible(visible)

    def set_event_list_visible(self, visible: bool):
        self._event_list_visible = visible
        self._hdr.setVisible(visible)
        self._events_scroll.setVisible(visible)
        self._rebuild_list()

    def _on_tab_changed(self, index: int):
        self._adverse_only = index == self._adverse_tab
        self._filter_type = None
        self._rebuild_combo()
        self._rebuild_list()

    def _on_filter_changed(self, index: int):
        self._filter_type = self._combo_filter.itemData(index)
        self._rebuild_list()

    def _on_scope_changed(self, index: int):
        self._all_studies = bool(self._combo_scope.itemData(index))
        self._lbl_session.setText(t(
            "svc_all_studies_label" if self._all_studies else "svc_session_label"
        ))
        self.refresh()

    def _reset_filter(self):
        self._combo_filter.setCurrentIndex(0)
        self._edit_search.clear()

    def _on_search_changed(self, text: str):
        self._search_text = text.strip().casefold()
        self._rebuild_list()

    def _open_add_dialog(self):
        if self._adverse_event_service is not None:
            self._open_adverse_dialog()
            return
        QMessageBox.warning(self, t("study_action_error_title"), t("marker_unavailable"))

    def _open_adverse_dialog(self):
        service = self._adverse_event_service
        if service is None:
            return
        dlg = AddEventDialog(
            self,
            default_author=service.default_author,
            event_types=_ADVERSE_TYPE_KEYS if self._adverse_only else tuple(_SERVICE_TYPES),
            default_occurred_at_utc=service.default_occurred_at_utc,
        )
        if dlg.exec() != QDialog.Accepted:
            return
        values = dlg.result_event()
        try:
            service.create(
                _SERVICE_TYPES[values["type"]], values["desc"], values["author"],
                occurred_at_utc=dlg.occurred_at_utc(),
                classification_code=values["classification_code"],
            )
        except (ValueError, AdverseEventError):
            QMessageBox.warning(self, t("study_action_error_title"), t("marker_unavailable"))
            return
        self.refresh()

    def _open_marker_dialog(self):
        service = self._marker_service
        if service is None:
            return
        if not service.has_current_study:
            QMessageBox.warning(self, t("study_action_error_title"), t("marker_unavailable"))
            return
        try:
            marker = service.create("operator_note", "", service.default_author)
        except EventMarkerError:
            QMessageBox.warning(self, t("study_action_error_title"), t("marker_unavailable"))
            return
        self.refresh()
        dialog = EventMarkerDialog(
            marker.position_seconds,
            service.default_author,
            correction=marker,
            parent=self,
        )
        if dialog.exec() != QDialog.Accepted:
            return
        values = dialog.values()
        if values.event_type == marker.event_type:
            return
        try:
            service.correct(
                marker.id, "", values.author, event_type=values.event_type,
            )
        except EventMarkerError:
            QMessageBox.warning(self, t("study_action_error_title"), t("marker_unavailable"))
            return
        self.refresh()

    def _open_correction_dialog(self, original: Event):
        if original.category is EventCategory.ADVERSE_EVENT:
            self._open_adverse_correction(original)
            return
        service = self._marker_service
        if service is None:
            return
        dialog = EventMarkerDialog(
            original.position_seconds,
            service.default_author or original.author,
            correction=original,
            parent=self,
        )
        if dialog.exec() != QDialog.Accepted:
            return
        values = dialog.values()
        try:
            service.correct(
                original.id,
                "",
                values.author,
                event_type=values.event_type,
            )
        except EventMarkerError:
            QMessageBox.warning(self, t("study_action_error_title"), t("marker_unavailable"))
            return
        self.refresh()

    def _open_adverse_correction(self, original: Event):
        service = self._adverse_event_service
        if service is None:
            return
        dialog = AddEventDialog(
            self, default_author=service.default_author or original.author,
            original=original, event_types=_ADVERSE_TYPE_KEYS if self._adverse_only else tuple(_SERVICE_TYPES),
        )
        if dialog.exec() != QDialog.Accepted:
            return
        values = dialog.result_event()
        try:
            service.correct(
                original.id, values["desc"], values["author"],
                event_type=_SERVICE_TYPES[values["type"]],
                classification_code=values["classification_code"],
            )
        except AdverseEventError:
            QMessageBox.warning(self, t("study_action_error_title"), t("marker_unavailable"))
            return
        self.refresh()

    def refresh(self):
        self._events = self._load_events()
        self._rebuild_list()

    def _load_events(self) -> list[dict]:
        if self._adverse_event_service is None and self._marker_service is None:
            return []
        type_keys = {
            "cough": "marker_type_cough",
            "procedure": "marker_type_procedure",
            "position_change": "marker_type_position",
            "suction": "marker_type_suction",
            "operator_note": "marker_type_note",
        }
        result = []
        if self._adverse_event_service is not None:
            events = (
                self._adverse_event_service.list_all()
                if self._all_studies
                else self._adverse_event_service.list_current()
            )
            current_study_id = self._adverse_event_service.current_study_id
        else:
            events = self._marker_service.list_for_current_study()
            current_study_id = self._marker_service.current_study_id
        adverse_type_keys = {value: key for key, value in _SERVICE_TYPES.items()}
        for event in events:
            correction = (
                f"{t('marker_corrects')} {str(event.corrects_event_id)[:8]} · "
                if event.corrects_event_id else ""
            )
            study_ref = (
                f"{t('svc_study_ref')} {str(event.study_id)[:8]} · "
                if self._all_studies else ""
            )
            classification = ""
            if event.classification_code:
                classification = classification_label(
                    event.classification_code, event.classification_name
                ) + "\n"
            result.append({
                "dt": event.occurred_at_utc.astimezone().strftime("%d.%m.%Y  %H:%M:%S"),
                "type": (adverse_type_keys if event.category is EventCategory.ADVERSE_EVENT else type_keys).get(event.event_type, "marker_type_note"),
                "desc": (
                    f"{classification}{study_ref}{correction}{event.text} "
                    f"[{event.author} · {_format_position(event.position_seconds)}]"
                ),
                "event": event,
                "can_correct": event.study_id == current_study_id,
                "occurred_local": event.occurred_at_utc.astimezone().replace(tzinfo=None),
            })
        return result

    # ── i18n ─────────────────────────────────────────────────────────────────

    def retranslate(self):
        self._lbl_title.setText(t("screen_service"))
        self._tabs.setTabText(0, t("svc_tab_general"))
        self._tabs.setTabText(self._adverse_tab, t(_ADVERSE_TAB_LABEL))
        self._lbl_session.setText(t(
            "svc_all_studies_label" if self._all_studies else "svc_session_label"
        ))
        self._combo_scope.setItemText(0, t("svc_scope_current"))
        self._combo_scope.setItemText(1, t("svc_scope_all"))
        self._lbl_filter.setText(t("svc_filter_type"))
        self._lbl_period.setText(t("svc_filter_period"))
        self._lbl_date_to.setText(t("svc_filter_to"))
        self._btn_reset.setText(t("svc_btn_reset_filter"))
        self._btn_add.setText(t("svc_btn_add"))
        self._lbl_empty.setText(t("svc_no_events"))
        self._edit_search.setPlaceholderText(t("svc_search_placeholder"))

        for key, lbl in self._hcells.items():
            lbl.setText(t(key))

        self._rebuild_combo()
        self.refresh()
