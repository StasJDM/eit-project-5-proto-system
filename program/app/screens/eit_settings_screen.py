"""Параметры исследования и отображения на экране «Настройки ЭИТ»."""

from dataclasses import replace

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QDoubleSpinBox, QSpinBox, QComboBox, QFrame, QSizePolicy, QMessageBox,
    QColorDialog, QScrollArea, QScroller, QCheckBox, QMenu, QWidgetAction,
)
from PySide6.QtCore import QPoint, Qt, Signal
from PySide6.QtGui import QColor
from ..styles import C, configure_action_btn, FONT_BASE, FONT_LABEL, FONT_BTN
from ..i18n import t, i18n
from ..application import (
    DEFAULT_APPLICATION_BACKGROUND_COLOR, DiagnosisCatalogService, EITSettingsService,
    EngineeringSettings, EngineeringSettingsService,
)
from ..domain import AcquisitionSettings
from ..domain.models import (
    BREATHING_MODEL_ALGORITHMS, BREATHING_TYPES, MAX_COUNTER_LIMIT_MINUTES,
    MAX_PATIENT_TILT_DEGREES, BreathingClass,
)
from ..ui_text import breathing_type_text
from ..color_maps import COLOR_MAPS, CUSTOM_COLOR_MAP_ID
from ..widgets.wrapped_combo import WrappedComboBox


# ── Style helpers ─────────────────────────────────────────────────────────────

def _field_style() -> str:
    return f"""
        QDoubleSpinBox, QSpinBox, QComboBox {{
            background-color: {C['bg_card']};
            color: {C['text']};
            border: 1px solid {C['border']};
            border-radius: 3px;
            padding: 4px 8px;
            font-size: {FONT_BASE}px;
            min-height: 36px;
        }}
        QDoubleSpinBox:focus, QSpinBox:focus, QComboBox:focus {{ border-color: {C['blue_light']}; }}
    """

def _toggle_active_style() -> str:
    return f"""
        QPushButton {{
            background-color: {C['blue']};
            color: white;
            border: 1px solid {C['blue_light']};
            border-radius: 4px;
            font-size: {FONT_BTN}px;
            font-weight: bold;
            padding: 8px 16px;
            min-height: 36px;
        }}
        QPushButton:hover {{ background-color: {C['blue_hover']}; }}
    """

def _toggle_inactive_style() -> str:
    return f"""
        QPushButton {{
            background-color: {C['bg_card']};
            color: {C['text_dim']};
            border: 1px solid {C['border']};
            border-radius: 4px;
            font-size: {FONT_BTN}px;
            padding: 8px 16px;
            min-height: 36px;
        }}
        QPushButton:hover {{ background-color: {C['nav_hover']}; }}
    """

def _label_style() -> str:
    return f"color:{C['text_dim']}; font-size:{FONT_LABEL}px; background:transparent;"

def _sublabel_style() -> str:
    return (
        f"color:{C['text']}; font-size:{FONT_LABEL}px; font-weight:500; "
        "background:transparent; text-align:center;"
    )


# ── Параметр с полем ввода и единицей измерения ───────────────────────────────

class _ParamRow(QWidget):
    """Numeric field with touch controls and a localized unit."""

    def __init__(
        self,
        label_key: str,
        unit_key: str,
        spin: QSpinBox | QDoubleSpinBox,
        *,
        special_value_key: str | None = None,
        parent=None,
    ):
        super().__init__(parent)
        self._label_key = label_key
        self._unit_key = unit_key
        self._special_value_key = special_value_key
        self.spin = spin

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self._label = QLabel()
        self._label.setWordWrap(True)
        self._label.setStyleSheet(_label_style())
        self._label.setBuddy(self.spin)
        layout.addWidget(self._label)

        self.spin.setButtonSymbols(QSpinBox.NoButtons)
        signed_or_decimal = spin.minimum() < 0 or (
            isinstance(spin, QDoubleSpinBox) and spin.decimals() > 0
        )
        self.spin.setInputMethodHints(
            Qt.ImhFormattedNumbersOnly if signed_or_decimal else Qt.ImhDigitsOnly
        )
        self.spin.setAlignment(Qt.AlignCenter)
        self.spin.setStyleSheet(_field_style())

        stepper = QHBoxLayout()
        stepper.setSpacing(8)
        self._decrease = QPushButton("−")
        self._increase = QPushButton("+")
        button_style = _toggle_inactive_style() + f"""
            QPushButton:pressed {{ background-color: {C['nav_hover']}; border-color: {C['blue_light']}; }}
            QPushButton:disabled {{ color: {C['text_lo']}; background-color: {C['bg_card']}; }}
        """
        for button, step in (
            (self._decrease, self.spin.stepDown),
            (self._increase, self.spin.stepUp),
        ):
            button.setStyleSheet(button_style)
            button.setMinimumSize(56, 48)
            button.setAutoRepeat(True)
            button.clicked.connect(step)

        stepper.addWidget(self._decrease)
        stepper.addWidget(self.spin, stretch=1)
        stepper.addWidget(self._increase)
        layout.addLayout(stepper)

        self.spin.valueChanged.connect(self._sync_buttons)
        self._sync_buttons(self.spin.value())
        self.retranslate()

    def _sync_buttons(self, value: int | float) -> None:
        self._decrease.setEnabled(value > self.spin.minimum())
        self._increase.setEnabled(value < self.spin.maximum())

    def retranslate(self) -> None:
        label = t(self._label_key)
        self._label.setText(label)
        self.spin.setAccessibleName(label)
        self.spin.setSuffix(" " + t(self._unit_key))
        if self._special_value_key is not None:
            self.spin.setSpecialValueText(t(self._special_value_key))
        self._decrease.setAccessibleName(t("eit_parameter_decrease").format(parameter=label))
        self._increase.setAccessibleName(t("eit_parameter_increase").format(parameter=label))


class _ComboRow(QWidget):
    """Label / combo box whose stable values are independent of UI language."""

    def __init__(self, label_key: str, options: tuple[tuple[str, str], ...], parent=None):
        super().__init__(parent)
        self._label_key = label_key
        self._options = options
        self.setStyleSheet("background:transparent;")

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        self._lbl = QLabel(t(label_key))
        self._lbl.setWordWrap(True)
        self._lbl.setStyleSheet(_label_style())
        lay.addWidget(self._lbl)
        self._combo = WrappedComboBox()
        self._combo.setStyleSheet(_field_style())
        lay.addWidget(self._combo)
        self.retranslate()

    def value(self) -> str:
        return str(self._combo.currentData())

    def set_value(self, value: str) -> None:
        index = self._combo.findData(value)
        self._combo.setCurrentIndex(index if index >= 0 else 0)

    def retranslate(self):
        current = self.value() if self._combo.count() else None
        self._lbl.setText(t(self._label_key))
        self._combo.setAccessibleName(self._lbl.text())
        self._combo.clear()
        for value, label_key in self._options:
            self._combo.addItem(t(label_key), value)
        if current is not None:
            self.set_value(current)


# ── Группа переключателей (два варианта) ──────────────────────────────────────

class _ToggleGroup(QWidget):
    """Label + two mutually-exclusive toggle buttons."""

    state_changed = Signal(str)

    def __init__(self, label_key: str, opt_a_key: str, opt_b_key: str,
                 default: str = "a", parent=None):
        super().__init__(parent)
        self._label_key = label_key
        self._opt_a_key = opt_a_key
        self._opt_b_key = opt_b_key
        self._state = default
        self.setStyleSheet("background:transparent;")

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)

        self._lbl = QLabel(t(label_key))
        self._lbl.setAlignment(Qt.AlignCenter)
        self._lbl.setWordWrap(True)
        self._lbl.setStyleSheet(_sublabel_style())
        lay.addWidget(self._lbl)

        btns = QHBoxLayout()
        btns.setSpacing(12)

        self._btn_a = QPushButton(t(opt_a_key))
        self._btn_a.setMinimumWidth(120)
        self._btn_a.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._btn_a.clicked.connect(lambda: self._select("a"))

        self._btn_b = QPushButton(t(opt_b_key))
        self._btn_b.setMinimumWidth(120)
        self._btn_b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._btn_b.clicked.connect(lambda: self._select("b"))

        btns.addWidget(self._btn_a)
        btns.addWidget(self._btn_b)
        lay.addLayout(btns)

        self._select(default)

    def _select(self, state: str):
        self._state = state
        self._btn_a.setStyleSheet(
            _toggle_active_style() if state == "a" else _toggle_inactive_style()
        )
        self._btn_b.setStyleSheet(
            _toggle_active_style() if state == "b" else _toggle_inactive_style()
        )
        self.state_changed.emit(state)

    def retranslate(self):
        self._lbl.setText(t(self._label_key))
        self._btn_a.setText(t(self._opt_a_key))
        self._btn_b.setText(t(self._opt_b_key))
        self._select(self._state)


class _ColorMapRow(QWidget):
    """Palette selector with two editable swatches for the custom entry."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._custom_low = "#29b6d1"
        self._custom_high = "#ffc857"
        self._two_color = True
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)
        self._label = QLabel()
        self._label.setAlignment(Qt.AlignCenter)
        self._label.setStyleSheet(_sublabel_style())
        lay.addWidget(self._label)
        self._combo = QComboBox()
        self._combo.setObjectName("color_map_selector")
        self._combo.setStyleSheet(_field_style())
        self._combo.currentIndexChanged.connect(self._sync_custom_visibility)
        lay.addWidget(self._combo)
        self._custom_row = QWidget()
        custom_lay = QHBoxLayout(self._custom_row)
        custom_lay.setContentsMargins(0, 0, 0, 0)
        custom_lay.setSpacing(12)
        self._low_button = QPushButton()
        self._high_button = QPushButton()
        self._low_button.clicked.connect(lambda: self._choose_color("low"))
        self._high_button.clicked.connect(lambda: self._choose_color("high"))
        custom_lay.addWidget(self._low_button, 1)
        custom_lay.addWidget(self._high_button, 1)
        lay.addWidget(self._custom_row)
        self.retranslate()

    def value(self) -> str:
        return str(self._combo.currentData())

    def set_value(self, value: str) -> None:
        index = self._combo.findData(value)
        self._combo.setCurrentIndex(index if index >= 0 else 0)
        self._sync_custom_visibility()

    def set_custom_colors(self, low: str, high: str) -> None:
        self._custom_low = low
        self._custom_high = high
        self._update_swatch_buttons()

    def set_two_color_mode(self, two_color: bool) -> None:
        self._two_color = bool(two_color)
        self._low_button.setVisible(self._two_color)
        self._update_swatch_buttons()

    @property
    def custom_colors(self) -> tuple[str, str]:
        return self._custom_low, self._custom_high

    def _sync_custom_visibility(self, *_args) -> None:
        self._custom_row.setVisible(self.value() == CUSTOM_COLOR_MAP_ID)

    def _choose_color(self, target: str) -> None:
        current = self._custom_low if target == "low" else self._custom_high
        selected = QColorDialog.getColor(QColor(current), self)
        if not selected.isValid():
            return
        if target == "low":
            self._custom_low = selected.name()
        else:
            self._custom_high = selected.name()
        self._update_swatch_buttons()

    def _update_swatch_buttons(self) -> None:
        self._low_button.setText(t("eit_custom_color_low"))
        self._high_button.setText(
            t("eit_custom_color_high" if self._two_color else "eit_custom_color")
        )
        for button, color in (
            (self._low_button, self._custom_low),
            (self._high_button, self._custom_high),
        ):
            button.setStyleSheet(
                f"background:{color};color:#101820;border:2px solid {C['border_light']};"
                f"border-radius:4px;font-size:{FONT_LABEL}px;font-weight:bold;min-height:36px;"
            )

    def retranslate(self) -> None:
        current = self.value() if self._combo.count() else None
        self._label.setText(t("eit_color_map_label"))
        self._combo.clear()
        for color_map in COLOR_MAPS:
            self._combo.addItem(t(color_map.label_key), color_map.id)
        self._combo.addItem(t("color_map_custom"), CUSTOM_COLOR_MAP_ID)
        if current is not None:
            self.set_value(current)
        self._update_swatch_buttons()
        self._sync_custom_visibility()


# ── EIT settings screen ───────────────────────────────────────────────────────

class _BreathingTypeCheckBox(QCheckBox):
    def hitButton(self, pos) -> bool:
        return self.rect().contains(pos)


class _BreathingTypesComboBox(QComboBox):
    """Use a combo box summary with a popup that allows multiple choices."""

    def __init__(self):
        super().__init__()
        self.addItem("")
        self.menu = QMenu(self)
        self.menu.aboutToHide.connect(self.hidePopup)

    def showPopup(self) -> None:
        self.menu.popup(self.mapToGlobal(QPoint(0, self.height())))


class _BreathingTypesDropdown(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        self._label = QLabel()
        self._label.setWordWrap(True)
        self._label.setAlignment(Qt.AlignCenter)
        self._label.setStyleSheet(_sublabel_style())
        layout.addWidget(self._label)

        self._combo = _BreathingTypesComboBox()
        self._combo.setStyleSheet(_field_style())
        self._label.setBuddy(self._combo)
        layout.addWidget(self._combo)

        items = QWidget()
        choices = QVBoxLayout(items)
        choices.setContentsMargins(8, 4, 8, 4)
        choices.setSpacing(2)
        self._checks = {}
        for kind in BREATHING_TYPES:
            check = _BreathingTypeCheckBox()
            check.setMinimumHeight(44)
            check.setStyleSheet(f"QCheckBox {{ font-size:{FONT_BASE}px; }}")
            check.toggled.connect(self._update_summary)
            self._checks[kind] = check
            choices.addWidget(check)

        self._scroll = QScrollArea()
        self._scroll.setFrameShape(QFrame.NoFrame)
        self._scroll.setWidget(items)
        self._scroll.setWidgetResizable(True)
        QScroller.grabGesture(self._scroll.viewport(), QScroller.TouchGesture)
        menu = self._combo.menu
        menu.aboutToShow.connect(self._size_popup)
        action = QWidgetAction(menu)
        action.setDefaultWidget(self._scroll)
        menu.addAction(action)
        self.retranslate()

    def _size_popup(self) -> None:
        items = self._scroll.widget().sizeHint()
        content_width = items.width() + self._scroll.verticalScrollBar().sizeHint().width() + 4
        self._scroll.setFixedSize(
            max(self._combo.width(), content_width),
            min(items.height(), self.screen().availableGeometry().height() // 2),
        )

    def value(self) -> tuple[BreathingClass, ...]:
        return tuple(kind for kind, check in self._checks.items() if check.isChecked())

    def set_value(self, value: tuple[BreathingClass, ...]) -> None:
        for kind, check in self._checks.items():
            check.setChecked(kind in value)

    def _update_summary(self) -> None:
        self._combo.setItemText(0, t("eit_breathing_types_count").format(count=len(self.value())))

    def retranslate(self) -> None:
        self._label.setText(t("eit_breathing_types"))
        self._combo.setAccessibleName(self._label.text())
        for kind, check in self._checks.items():
            check.setText(breathing_type_text(kind))
        self._update_summary()


class _SettingsGroup(QFrame):
    def __init__(self, title_key: str, *controls: QWidget):
        super().__init__()
        self._title_key = title_key
        self._controls = controls
        self.setObjectName("eit_settings_group")
        self.setStyleSheet(
            f"QFrame#eit_settings_group {{ background:{C['bg_panel']};"
            f"border:1px solid {C['border']};border-radius:6px; }}"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(12)
        self._title = QLabel()
        self._title.setWordWrap(True)
        self._title.setStyleSheet(
            f"color:{C['text']};font-size:{FONT_BASE}px;font-weight:bold;background:transparent;"
        )
        layout.addWidget(self._title)
        for control in controls:
            layout.addWidget(control)
        self.retranslate()

    def sync_visibility(self) -> None:
        self.setVisible(any(not control.isHidden() for control in self._controls))

    def retranslate(self) -> None:
        self._title.setText(t(self._title_key))


class _BackgroundColorRow(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        self._label = QLabel()
        self._label.setWordWrap(True)
        self._label.setStyleSheet(_label_style())
        layout.addWidget(self._label)

        buttons = QHBoxLayout()
        buttons.setSpacing(12)
        self.button = QPushButton()
        self.button.setMinimumHeight(48)
        self.button.clicked.connect(self._choose_color)
        buttons.addWidget(self.button, stretch=1)
        self.reset = QPushButton()
        self.reset.setMinimumHeight(48)
        self.reset.clicked.connect(lambda: self.set_value(DEFAULT_APPLICATION_BACKGROUND_COLOR))
        buttons.addWidget(self.reset, stretch=1)
        layout.addLayout(buttons)
        self.set_value(DEFAULT_APPLICATION_BACKGROUND_COLOR)
        self.retranslate()

    def _choose_color(self) -> None:
        selected = QColorDialog.getColor(
            QColor(self.value), self, t("eit_background_picker_title"),
        )
        if selected.isValid():
            self.set_value(selected.name())

    def set_value(self, color: str) -> None:
        self.value = color
        swatch = QColor(color)
        text_color = "#101820" if swatch.lightness() >= 140 else "#ffffff"
        self.button.setText(color.upper())
        self.button.setStyleSheet(
            f"background-color:{color};color:{text_color};"
            f"border:2px solid {C['border_light']};border-radius:6px;"
            f"font-size:{FONT_BTN}px;font-weight:bold;"
        )
        self.reset.setEnabled(color != DEFAULT_APPLICATION_BACKGROUND_COLOR)

    def retranslate(self) -> None:
        self._label.setText(t("eit_background_color"))
        self.button.setAccessibleName(self._label.text())
        self.reset.setText(t("eit_background_reset"))


class EITSettingsScreen(QWidget):

    def __init__(
        self,
        diagnosis_catalog: DiagnosisCatalogService | None = None,
        settings_service: EITSettingsService | None = None,
        parent=None,
        *,
        engineering_settings: EngineeringSettingsService | None = None,
    ):
        super().__init__(parent)
        self._diagnosis_catalog = diagnosis_catalog
        self._settings_service = settings_service
        self._engineering_settings = engineering_settings
        self._loaded_presentation = None
        settings = settings_service.current if settings_service else AcquisitionSettings()
        self.setStyleSheet(f"background-color:{C['bg_main']};")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 16, 16, 16)
        outer.setSpacing(14)

        # ── Main content row ──────────────────────────────────────────────────
        scroll = QScrollArea()
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidgetResizable(True)
        QScroller.grabGesture(scroll.viewport(), QScroller.TouchGesture)
        content = QWidget()
        scroll.setWidget(content)
        outer.addWidget(scroll, stretch=1)

        cols = QHBoxLayout(content)
        cols.setContentsMargins(0, 0, 0, 0)
        cols.setSpacing(16)

        # ── LEFT COLUMN — hardware parameters ─────────────────────────────────
        left = QVBoxLayout()
        left.setSpacing(14)
        cols.addLayout(left, stretch=1)

        current = QDoubleSpinBox()
        current.setRange(0.5, 5.0)
        current.setSingleStep(0.1)
        current.setDecimals(1)
        frequency = QDoubleSpinBox()
        frequency.setRange(10.0, 500.0)
        frequency.setSingleStep(10.0)
        frequency.setDecimals(0)
        electrodes = QSpinBox()
        electrodes.setRange(16, 16)
        belts = QSpinBox()
        belts.setRange(1, 1)
        duration_limit = QSpinBox()
        duration_limit.setRange(0, MAX_COUNTER_LIMIT_MINUTES)
        electrode_usage_limit = QSpinBox()
        electrode_usage_limit.setRange(0, MAX_COUNTER_LIMIT_MINUTES)
        patient_tilt = QSpinBox()
        patient_tilt.setRange(-MAX_PATIENT_TILT_DEGREES, MAX_PATIENT_TILT_DEGREES)

        self._row_current = _ParamRow("eit_current_label", "eit_unit_ma", current)
        self._row_freq = _ParamRow("eit_freq_label", "eit_unit_khz", frequency)
        self._row_electrodes = _ParamRow("eit_electrodes_label", "eit_unit_pcs", electrodes)
        self._row_belts = _ParamRow("eit_belts_label", "eit_unit_pcs", belts)
        self._duration_limit = _ParamRow(
            "eit_duration_limit_label",
            "eit_duration_limit_minutes",
            duration_limit,
            special_value_key="eit_duration_limit_off",
        )
        self._electrode_usage_limit = _ParamRow(
            "eit_electrode_usage_limit_label",
            "eit_duration_limit_minutes",
            electrode_usage_limit,
            special_value_key="eit_duration_limit_off",
        )

        self._patient_tilt = _ParamRow("eit_patient_tilt_label", "eit_unit_degrees", patient_tilt)

        self._parameter_rows = (
            self._row_current, self._row_freq, self._row_electrodes,
            self._row_belts, self._patient_tilt, self._duration_limit, self._electrode_usage_limit,
        )
        # ── RIGHT COLUMN — display settings ───────────────────────────────────
        right = QVBoxLayout()
        right.setSpacing(14)
        cols.addLayout(right, stretch=1)

        self._grp_color = _ToggleGroup(
            "eit_viz_color_label", "eit_viz_2colors", "eit_viz_1color",
            default="a",
        )

        self._color_map = _ColorMapRow()
        self._grp_color.state_changed.connect(
            lambda state: self._color_map.set_two_color_mode(state == "a")
        )
        self._color_map.set_two_color_mode(self._grp_color._state == "a")

        self._grp_pathology = _ToggleGroup(
            "eit_pathology_label", "pat_yes", "pat_no",
            default="a",
        )
        self._breathing_types = _BreathingTypesDropdown()
        self._breathing_model = _ComboRow(
            "eit_breathing_model_algorithm",
            tuple(
                (algorithm, f"eit_breathing_model_{algorithm}")
                for algorithm in ("system", *BREATHING_MODEL_ALGORITHMS)
            ),
        )

        self._grp_diagnosis_catalog = _ToggleGroup(
            "eit_diagnosis_catalog_label", "eit_icd10", "eit_icd11",
            default=(
                "b" if diagnosis_catalog and diagnosis_catalog.classification == "ICD-11"
                else "a"
            ),
        )
        self._trend_presentation = _ComboRow(
            "eit_trend_presentation",
            (("bars", "sys_trend_chart_bars"), ("lines", "sys_trend_chart_lines")),
        )
        self._background_color = _BackgroundColorRow()
        self._waveform_fill = _ToggleGroup("eit_waveform_fill", "common_yes", "common_no")

        self._presentation_group = _SettingsGroup(
            "eit_group_presentation", self._trend_presentation,
            self._background_color, self._waveform_fill,
        )
        left_groups = (
            _SettingsGroup(
                "eit_group_acquisition", self._row_current, self._row_freq,
                self._row_electrodes, self._row_belts,
            ),
            _SettingsGroup("eit_group_timers", self._duration_limit, self._electrode_usage_limit),
            _SettingsGroup("eit_group_diagnosis", self._grp_diagnosis_catalog),
        )
        right_groups = (
            _SettingsGroup("eit_group_map", self._grp_color, self._color_map, self._patient_tilt),
            self._presentation_group,
            _SettingsGroup(
                "eit_group_breathing",
                self._grp_pathology, self._breathing_model, self._breathing_types,
            ),
        )
        self._groups = left_groups + right_groups
        for group in left_groups:
            left.addWidget(group)
        for group in right_groups:
            right.addWidget(group)
        left.addStretch()
        right.addStretch()

        protocol_controls = QHBoxLayout()
        protocol_controls.setSpacing(40)
        self._row_electrode_order = _ComboRow(
            "eit_electrode_order_label",
            (
                ("right_ccw", "eit_electrode_order_right_ccw"),
                ("right_cw", "eit_electrode_order_right_cw"),
                ("sternum_cw", "eit_electrode_order_sternum_cw"),
                ("sternum_ccw", "eit_electrode_order_sternum_ccw"),
            ),
        )
        self._row_measurement_sequence = _ComboRow(
            "eit_measurement_sequence_label",
            (
                ("adjacent_fixed", "eit_sequence_adjacent_fixed"),
                ("adjacent_rotating", "eit_sequence_adjacent_rotating"),
                ("adjacent_reciprocal", "eit_sequence_adjacent_reciprocal"),
                ("adjacent_reversed", "eit_sequence_adjacent_reversed"),
            ),
        )
        protocol_controls.addWidget(self._row_electrode_order, stretch=1)
        protocol_controls.addWidget(self._row_measurement_sequence, stretch=1)
        outer.addLayout(protocol_controls)
        # Гипотезы протокола остаются частью сохранённых настроек и расчётного
        # конвейера, но больше не показываются в операторском интерфейсе.
        self._row_electrode_order.hide()
        self._row_measurement_sequence.hide()

        self._load_settings(settings)

        # ── Bottom action bar ─────────────────────────────────────────────────
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"color:{C['border']};")
        outer.addWidget(sep)

        bottom = QHBoxLayout()
        bottom.setSpacing(12)

        self._btn_start = QPushButton(t("btn_start"))
        self._btn_start.setObjectName("btn_start")
        self._btn_start.setFixedHeight(52)
        self._btn_start.setMinimumWidth(100)
        bottom.addWidget(self._btn_start)

        bottom.addStretch()

        self._btn_reset = QPushButton(t("eit_btn_reset"))
        configure_action_btn(self._btn_reset, 180)
        self._btn_reset.clicked.connect(self._reset)
        bottom.addWidget(self._btn_reset)

        self._btn_save = QPushButton(t("eit_btn_save"))
        configure_action_btn(self._btn_save, 280)
        self._btn_save.clicked.connect(self._save)
        bottom.addWidget(self._btn_save)

        outer.addLayout(bottom)
        self.apply_engineering_settings(
            engineering_settings.current if engineering_settings is not None else EngineeringSettings()
        )

        i18n.language_changed.connect(self.retranslate)

    # ── Internals ─────────────────────────────────────────────────────────────

    def _reset(self):
        dialog = QMessageBox(
            QMessageBox.Question,
            t("eit_reset_confirm_title"),
            t("eit_reset_confirm_message"),
            QMessageBox.Yes | QMessageBox.No,
            self,
        )
        dialog.setDefaultButton(QMessageBox.No)
        dialog.button(QMessageBox.Yes).setText(t("common_yes"))
        dialog.button(QMessageBox.No).setText(t("common_no"))
        answer = dialog.exec()
        if answer != QMessageBox.Yes:
            return
        defaults = (
            self._settings_service.reset()
            if self._settings_service is not None
            else AcquisitionSettings()
        )
        self._load_settings(defaults)
        self._load_presentation(EngineeringSettings())
        self._save_presentation()
        self._grp_diagnosis_catalog._select("a")
        if self._diagnosis_catalog is not None:
            self._diagnosis_catalog.set_classification("ICD-10")

    def _save(self):
        settings = self._settings_from_controls()
        if self._settings_service is not None and settings != self._settings_service.current:
            self._settings_service.save(settings)
        self._save_presentation()
        if self._diagnosis_catalog is not None:
            classification = (
                "ICD-10" if self._grp_diagnosis_catalog._state == "a" else "ICD-11"
            )
            self._diagnosis_catalog.set_classification(classification)

    def _save_presentation(self) -> None:
        if self._engineering_settings is None:
            return
        current = self._engineering_settings.current
        updated = replace(
            current,
            trend_chart_mode=self._trend_presentation.value(),
            application_background_color=self._background_color.value,
            waveform_fill_enabled=self._waveform_fill._state == "a",
        )
        if current != updated:
            self._engineering_settings.save(updated)

    def _load_presentation(self, settings: EngineeringSettings) -> None:
        self._trend_presentation.set_value(settings.trend_chart_mode)
        self._background_color.set_value(settings.application_background_color)
        self._waveform_fill._select("a" if settings.waveform_fill_enabled else "b")

    def apply_engineering_settings(self, settings: EngineeringSettings) -> None:
        presentation = (
            settings.trend_chart_mode, settings.application_background_color,
            settings.waveform_fill_enabled,
        )
        if presentation != self._loaded_presentation:
            self._load_presentation(settings)
            self._loaded_presentation = presentation

        for key, controls in (
            ("acquisition", (self._row_current, self._row_freq, self._row_electrodes, self._row_belts)),
            ("visualization", (self._grp_color, self._color_map)),
            ("pathology", (self._grp_pathology,)),
            ("breathing_types", (self._breathing_types,)),
            ("breathing_model_algorithm", (self._breathing_model,)),
            ("diagnosis", (self._grp_diagnosis_catalog,)),
            ("duration_limit", (self._duration_limit,)),
            ("electrode_usage_limit", (self._electrode_usage_limit,)),
            ("patient_tilt", (self._patient_tilt,)),
            ("trend_chart_mode", (self._trend_presentation,)),
            ("background_color", (self._background_color,)),
            ("waveform_fill", (self._waveform_fill,)),
            ("controls", (self._btn_start, self._btn_reset, self._btn_save)),
        ):
            visible = settings.is_element_visible(f"eit_settings.{key}")
            for control in controls:
                control.setVisible(visible)
        for group in self._groups:
            group.sync_visibility()

    def _settings_from_controls(self) -> AcquisitionSettings:
        current = self._settings_service.current if self._settings_service else AcquisitionSettings()
        return AcquisitionSettings(
            injection_current_ma=self._row_current.spin.value(),
            injection_frequency_khz=self._row_freq.spin.value(),
            electrode_count=self._row_electrodes.spin.value(),
            belt_count=self._row_belts.spin.value(),
            sample_rate_hz=25.0,
            electrode_order=self._row_electrode_order.value(),
            measurement_sequence=self._row_measurement_sequence.value(),
            measurement_pattern=current.measurement_pattern,
            two_color_visualization=self._grp_color._state == "a",
            color_map_id=self._color_map.value(),
            custom_color_low=self._color_map.custom_colors[0],
            custom_color_high=self._color_map.custom_colors[1],
            pathology_detection=self._grp_pathology._state == "a",
            breathing_types=self._breathing_types.value(),
            breathing_model_algorithm=self._breathing_model.value(),
            eit_duration_limit_minutes=self._duration_limit.spin.value(),
            electrode_usage_limit_minutes=self._electrode_usage_limit.spin.value(),
            patient_tilt_degrees=self._patient_tilt.spin.value(),
        )

    def _load_settings(self, settings: AcquisitionSettings) -> None:
        self._row_current.spin.setValue(settings.injection_current_ma)
        self._row_freq.spin.setValue(settings.injection_frequency_khz)
        self._row_electrodes.spin.setValue(settings.electrode_count)
        self._row_belts.spin.setValue(settings.belt_count)
        self._row_electrode_order.set_value(settings.electrode_order)
        self._row_measurement_sequence.set_value(settings.measurement_sequence)
        self._grp_color._select("a" if settings.two_color_visualization else "b")
        self._color_map.set_custom_colors(
            settings.custom_color_low, settings.custom_color_high
        )
        self._color_map.set_value(settings.color_map_id)
        self._grp_pathology._select("a" if settings.pathology_detection else "b")
        self._breathing_types.set_value(settings.breathing_types)
        self._breathing_model.set_value(settings.breathing_model_algorithm)
        self._duration_limit.spin.setValue(settings.eit_duration_limit_minutes)
        self._electrode_usage_limit.spin.setValue(settings.electrode_usage_limit_minutes)
        self._patient_tilt.spin.setValue(settings.patient_tilt_degrees)

    # ── Retranslate ────────────────────────────────────────────────────────────

    def retranslate(self):
        for group in self._groups:
            group.retranslate()
        for row in self._parameter_rows:
            row.retranslate()
        self._row_electrode_order.retranslate()
        self._row_measurement_sequence.retranslate()
        self._grp_color.retranslate()
        self._color_map.retranslate()
        self._grp_pathology.retranslate()
        self._breathing_types.retranslate()
        self._breathing_model.retranslate()
        self._grp_diagnosis_catalog.retranslate()
        self._trend_presentation.retranslate()
        self._background_color.retranslate()
        self._waveform_fill.retranslate()
        self._btn_start.setText(t("btn_start"))
        self._btn_reset.setText(t("eit_btn_reset"))
        self._btn_save.setText(t("eit_btn_save"))
