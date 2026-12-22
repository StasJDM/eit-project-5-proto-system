"""Анализ дыхания, регионарной и глобальной аэрации."""

from .base_screen import LiveScreen
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton,
    QFrame, QSizePolicy, QGridLayout, QStackedWidget, QComboBox,
)
from PySide6.QtCore import QSize, Qt, Signal
from ..application import (
    DEFAULT_DISPLAY_DECIMAL_PLACES,
    BreathingClass, BreathingClassificationResult, BreathingClassificationService,
    EventMarkerService, MonitoringData,
)
from ..domain import DataQuality
from ..application.engineering_settings import DEFAULT_BREATHING_IDENTIFICATION_METHOD
from ..application.monitoring import DISPLAY_WINDOW_SEC
from ..session_timers import SessionTimers
from ..widgets.duration_counters import DurationCounter, _VALUE_FONT
from ..widgets.lung_viz import (
    LungVizWidget, PEEP_CENTER_COLOR, PEEP_COV_HOM_COLOR, PEEP_FUNCTIONAL_COLOR,
    PEEP_HORIZON_COLOR, PEEP_SILENT_COLOR,
)
from ..widgets.metric_value_label import MetricValueLabel
from ..widgets.waveform_panel import WaveformPanel, RegionalWaveformPanel
from ..styles import C, configure_event_marker_btn, EVENT_MARKER_BTN_HEIGHT, TAB_BAR_FONT, FONT_SMALL, FONT_LABEL, FONT_VALUE, FONT_MEDICAL_VALUE, FONT_BTN_START, stop_button_style
from ..i18n import t, i18n
from ..ui_text import (
    breathing_result_text, breathing_type_text, format_display_number,
    is_experimental_breathing_result, quality_text, ratio_to_percent, respiratory_rate_status_text,
)

PAINT_MS  = 100


class _PBox(QFrame):
    """Именованный числовой индикатор: параметр слева, значение справа — одна рамка."""

    _W = 152
    _H = 64

    def __init__(self, label: str, w: int | None = None, parent=None):
        super().__init__(parent)
        self.setObjectName("param_box")
        self.setFixedSize(w if w is not None else self._W, self._H)
        self.setStyleSheet(f"""
            QFrame#param_box {{
                background-color: {C['bg_card']};
                border: 1px solid {C['border']};
                border-radius: 4px;
            }}
            QFrame#param_box QLabel {{
                background: transparent;
                border: none;
            }}
        """)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 6, 12, 6)
        lay.setSpacing(10)

        self.title = QLabel(label)
        self.title.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        self.title.setStyleSheet(f"color:{C['text_dim']};font-size:{FONT_LABEL}px;")
        lay.addWidget(self.title)

        self._v = MetricValueLabel()
        self._v.setAlignment(Qt.AlignVCenter | Qt.AlignRight)
        self._v.setStyleSheet(
            f"color:{C['text']};font-size:{FONT_MEDICAL_VALUE}px;font-weight:bold;"
        )
        lay.addWidget(self._v, stretch=1)

    def set_value(self, value: float | None, decimal_places: int):
        self._v.setText(format_display_number(value, decimal_places))


def _hsep() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.HLine)
    f.setStyleSheet(f"color:{C['border']};margin:2px 0;max-height:1px;")
    return f


class _EventMarkerButton(QPushButton):
    def __init__(self):
        super().__init__()
        configure_event_marker_btn(self)
        i18n.language_changed.connect(self.retranslate)
        self.retranslate()

    def retranslate(self, *_args):
        self.setText(t("wave_event_marker"))


def _make_event_btn() -> QPushButton:
    return _EventMarkerButton()


def _start_btn_text(running: bool) -> str:
    return t("btn_stop") if running else t("btn_start")


_START_STYLE_RUN = stop_button_style()


def _configure_start_btn(btn: QPushButton):
    btn.setObjectName("btn_start")
    btn.setFixedHeight(52)
    btn.setMinimumWidth(100)


class _BottomBar(QWidget):
    """Нижняя панель: кнопка Старт, счётчики, маркер событий."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(max(EVENT_MARKER_BTN_HEIGHT, _VALUE_FONT * 2) + 28)
        self.setStyleSheet(f"background:{C['bg_panel']};border-top:1px solid {C['border']};")

        lay = QHBoxLayout(self)
        lay.setContentsMargins(8, 4, 8, 4)
        lay.setSpacing(10)

        self.btn_start = QPushButton(_start_btn_text(False))
        _configure_start_btn(self.btn_start)
        lay.addWidget(self.btn_start)

        self.cnt_eit = DurationCounter("param_eit_duration", stacked=True)
        self.cnt_es  = DurationCounter("param_es_time", stacked=True)
        counters = QWidget()
        counters.setStyleSheet("background:transparent;")
        cl = QGridLayout(counters)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setHorizontalSpacing(16)
        cl.setVerticalSpacing(4)
        cl.addWidget(self.cnt_eit, 0, 0)
        cl.addWidget(self.cnt_es,  0, 1)
        cl.setColumnStretch(0, 2)
        cl.setColumnStretch(1, 3)
        lay.addWidget(counters, stretch=1)

        self.btn_event = _make_event_btn()
        lay.addWidget(self.btn_event)

        i18n.language_changed.connect(self.retranslate)
        self.retranslate()

    def sync_start(self, running: bool):
        self.btn_start.setText(_start_btn_text(running))
        self.btn_start.setStyleSheet(_START_STYLE_RUN if running else "")

    def set_counters(
        self, eit: str, es: str, eit_limit_reached: bool = False, es_limit_reached: bool = False,
    ):
        self.cnt_eit.set_value(eit, eit_limit_reached)
        self.cnt_es.set_value(es, es_limit_reached)

    def retranslate(self):
        self.cnt_eit.retranslate()
        self.cnt_es.retranslate()


# ═══════════════════════════════════════════════════════════════════════════════
# Вкладка 2: Аэрация ГЛОБАЛЬНАЯ
# ═══════════════════════════════════════════════════════════════════════════════

class _GlobalLeftPanel(QWidget):
    """Левая панель вкладки «Глобальная аэрация»: визуализация + параметры + кнопки."""

    analysis_selection_changed = Signal(float, object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(380)
        self.setStyleSheet(
            f"background:{C['bg_panel']};border-right:2px solid {C['border']};"
        )
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 8)
        lay.setSpacing(6)

        selection = QWidget()
        selection.setStyleSheet("background:transparent;")
        sl = QGridLayout(selection)
        sl.setContentsMargins(2, 0, 2, 0)
        sl.setHorizontalSpacing(6)
        sl.setVerticalSpacing(3)
        self._window_label = QLabel()
        self._cycle_label = QLabel()
        self._window_combo = QComboBox()
        self._cycle_combo = QComboBox()
        for seconds in (5.0, 15.0, 30.0, 60.0):
            self._window_combo.addItem("", seconds)
        for count in (None, 1, 3, 5):
            self._cycle_combo.addItem("", count)
        self._window_combo.setCurrentIndex(2)
        for widget in (
            self._window_label, self._cycle_label,
            self._window_combo, self._cycle_combo,
        ):
            widget.setStyleSheet(
                f"color:{C['text']};background:{C['bg_card']};"
                f"font-size:{FONT_SMALL}px;"
            )
        sl.addWidget(self._window_label, 0, 0)
        sl.addWidget(self._window_combo, 0, 1)
        sl.addWidget(self._cycle_label, 1, 0)
        sl.addWidget(self._cycle_combo, 1, 1)
        lay.addWidget(selection)
        self._window_combo.currentIndexChanged.connect(self._emit_selection)
        self._cycle_combo.currentIndexChanged.connect(self._emit_selection)

        self.lung_viz = LungVizWidget()
        self.lung_viz.setMinimumHeight(220)
        lay.addWidget(self.lung_viz)

        lay.addWidget(_hsep())

        grid = QWidget()
        gl = QGridLayout(grid)
        gl.setContentsMargins(2, 2, 2, 2)
        gl.setSpacing(8)
        self.bx_t   = _PBox("T, %")
        self.bx_r   = _PBox("R, %")
        self.bx_l   = _PBox("L, %")
        self.bx_lr  = _PBox("R/L, %")
        self.bx_vd  = _PBox("V/D, %")
        self.bx_rr  = _PBox(t("wave_rr_short"))
        gl.addWidget(self.bx_t,  0, 0)
        gl.addWidget(self.bx_r,  1, 0)
        gl.addWidget(self.bx_l,  2, 0)
        gl.addWidget(self.bx_lr, 0, 1)
        gl.addWidget(self.bx_vd, 1, 1)
        gl.addWidget(self.bx_rr, 2, 1)
        lay.addWidget(grid)

        self._analysis_status = QLabel()
        self._analysis_status.setWordWrap(True)
        self._analysis_status.setStyleSheet(
            f"color:{C['text_dim']};font-size:{FONT_SMALL}px;background:transparent;"
        )
        lay.addWidget(self._analysis_status)

        lay.addWidget(_hsep())
        lay.addStretch()

        self.btn_start = QPushButton(_start_btn_text(False))
        _configure_start_btn(self.btn_start)
        lay.addWidget(self.btn_start)

        counters = QWidget()
        counters.setStyleSheet("background:transparent;")
        cl = QGridLayout(counters)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setHorizontalSpacing(12)
        cl.setVerticalSpacing(6)
        self.cnt_eit = DurationCounter("param_eit_duration", stacked=True)
        self.cnt_es  = DurationCounter("param_es_time", stacked=True)
        cl.addWidget(self.cnt_eit, 0, 0)
        cl.addWidget(self.cnt_es,  0, 1)
        cl.setColumnStretch(0, 2)
        cl.setColumnStretch(1, 3)
        lay.addWidget(counters)

        i18n.language_changed.connect(self.retranslate)
        self.retranslate()

    def sync_start(self, running: bool):
        self.btn_start.setText(_start_btn_text(running))
        self.btn_start.setStyleSheet(_START_STYLE_RUN if running else "")

    def set_counters(
        self, eit: str, es: str, eit_limit_reached: bool = False, es_limit_reached: bool = False,
    ):
        self.cnt_eit.set_value(eit, eit_limit_reached)
        self.cnt_es.set_value(es, es_limit_reached)

    def update_params(self, snap, *, decimal_places: int = DEFAULT_DISPLAY_DECIMAL_PLACES):
        for box, value in (
            (self.bx_t, snap.t_pct), (self.bx_r, snap.r_pct), (self.bx_l, snap.l_pct),
            (self.bx_lr, ratio_to_percent(snap.lr_ratio)),
            (self.bx_vd, ratio_to_percent(snap.vd_ratio)), (self.bx_rr, snap.rr),
        ):
            box.set_value(value, decimal_places)
        self.lung_viz.update_state(
            snap.phase,
            snap.roi_pct,
            getattr(snap, "reconstruction_map", None),
            getattr(snap, "absolute_conductivity_map", None),
        )
        quality = quality_text(DataQuality.VALID)
        cycles = getattr(snap, "complete_cycle_count", 0)
        selected = getattr(snap, "selected_cycle_count", None)
        cycle_text = f"{cycles}" if selected is None else f"{cycles}/{selected}"
        rate_status = (
            "" if self.bx_rr.isHidden() else respiratory_rate_status_text(snap)
        )
        self._analysis_status.setText(
            f"{t('analysis_quality')}: {quality} · "
            f"{t('analysis_cycles_found')}: {cycle_text}\n"
            f"{getattr(snap, 'algorithm_version', '—')} · "
            f"{getattr(snap, 'analyzed_sample_count', 0)} "
            f"{t('analysis_samples')}"
            + (f"\n{rate_status}" if rate_status else "")
        )
        params = getattr(snap, "algorithm_parameters", None)
        if params is not None:
            detector_key = {
                "mad_mean": "sys_peak_detector_mad_mean",
                "derivative": "sys_peak_detector_derivative",
                "legacy": "sys_peak_detector_legacy",
            }.get(params.peak_detection_method, "sys_peak_detector_mad_mean")
            self._analysis_status.setToolTip(
                f"{t('analysis_param_sample_rate')}: "
                f"{params.sample_rate_hz:g} {t('analysis_unit_hz')}; "
                f"{t('analysis_param_smoothing')}: {params.smoothing_samples}; "
                f"{t('analysis_param_min_cycles')}: {params.minimum_complete_cycles}; "
                f"{t('analysis_param_rr_range')}: "
                f"{params.minimum_rr_bpm:g}–{params.maximum_rr_bpm:g} {t('wave_rr_unit')}; "
                f"{t('sys_engineering_peak_detector')} {t(detector_key)}"
            )

    @property
    def analysis_selection(self) -> tuple[float, int | None]:
        return (
            float(self._window_combo.currentData()),
            self._cycle_combo.currentData(),
        )

    def _emit_selection(self):
        window, cycles = self.analysis_selection
        self.analysis_selection_changed.emit(window, cycles)

    def retranslate(self):
        self._window_label.setText(t("analysis_interval"))
        self._cycle_label.setText(t("analysis_cycles"))
        self.bx_rr.title.setText(t("wave_rr_short"))
        for index, seconds in enumerate((5, 15, 30, 60)):
            self._window_combo.setItemText(index, f"{seconds} {t('analysis_seconds_short')}")
        self._cycle_combo.setItemText(0, t("analysis_all_cycles"))
        for index, count in enumerate((1, 3, 5), start=1):
            self._cycle_combo.setItemText(index, str(count))
        self.cnt_eit.retranslate()
        self.cnt_es.retranslate()


class GlobalTab(QWidget):
    """Вкладка «Аэрация ГЛОБАЛЬНАЯ»: левая панель + панель осциллограмм."""

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        self._left  = _GlobalLeftPanel()
        self._waves = WaveformPanel(show_regional=False, expand_global=True)

        lay.addWidget(self._left)
        lay.addWidget(self._waves, stretch=1)

        self.btn_start = self._left.btn_start
        self.btn_event = self._waves.btn_event

    @property
    def analysis_selection(self) -> tuple[float, int | None]:
        return self._left.analysis_selection

    def sync_start(self, running: bool):
        self._left.sync_start(running)

    def set_counters(
        self, eit: str, es: str, eit_limit_reached: bool = False, es_limit_reached: bool = False,
    ):
        self._left.set_counters(eit, es, eit_limit_reached, es_limit_reached)

    def update_data(self, snap, waves: dict, *, decimal_places: int = DEFAULT_DISPLAY_DECIMAL_PLACES):
        self._left.update_params(snap, decimal_places=decimal_places)
        self._waves.update_all(
            waves, snap.rr, snap.roi_pct,
            trends={
                "global": snap.trend_global,
                "r": snap.trend_r,
                "l": snap.trend_l,
                "rois": snap.roi_trends,
            },
            decimal_places=decimal_places,
        )


# ═══════════════════════════════════════════════════════════════════════════════
# Вкладка 3: Аэрация РЕГИОНАРНАЯ
# ═══════════════════════════════════════════════════════════════════════════════

class RegionalTab(QWidget):
    """Вкладка «Аэрация РЕГИОНАРНАЯ»."""

    def __init__(self, parent=None, *, roi_count: int = 8):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Верхняя часть: визуализация + параметры ───────────────────────────
        upper = QWidget()
        upper.setMaximumHeight(168)
        upper.setStyleSheet(f"background:{C['bg_panel']};")
        upper_lay = QHBoxLayout(upper)
        upper_lay.setContentsMargins(8, 6, 8, 6)
        upper_lay.setSpacing(10)

        self.lung_viz = LungVizWidget()
        self.lung_viz.setFixedSize(150, 150)
        upper_lay.addWidget(self.lung_viz)

        pg = QWidget()
        pg.setStyleSheet("background:transparent;")
        pgl = QGridLayout(pg)
        pgl.setContentsMargins(0, 0, 0, 0)
        pgl.setHorizontalSpacing(8)
        pgl.setVerticalSpacing(6)
        self.bx_t  = _PBox("T, %", w=160)
        self.bx_r  = _PBox("R, %", w=160)
        self.bx_l  = _PBox("L, %", w=160)
        self.bx_lr = _PBox("R/L, %", w=160)
        self.bx_vd = _PBox("V/D, %", w=160)
        pgl.addWidget(self.bx_t,  0, 0)
        pgl.addWidget(self.bx_r,  0, 1)
        pgl.addWidget(self.bx_l,  0, 2)
        pgl.addWidget(self.bx_lr, 1, 0)
        pgl.addWidget(self.bx_vd, 1, 1)
        upper_lay.addWidget(pg)
        upper_lay.addStretch()
        root.addWidget(upper)
        root.addWidget(_hsep())

        self._waves = RegionalWaveformPanel(roi_count=roi_count)
        root.addWidget(self._waves, stretch=1)

        # ── Нижняя панель ─────────────────────────────────────────────────────
        self._bar = _BottomBar()
        root.addWidget(self._bar)

        self.btn_start = self._bar.btn_start
        self.btn_event = self._bar.btn_event

    def set_roi_count(self, roi_count: int) -> None:
        self._waves.set_roi_count(roi_count)

    def sync_start(self, running: bool):
        self._bar.sync_start(running)

    def set_counters(
        self, eit: str, es: str, eit_limit_reached: bool = False, es_limit_reached: bool = False,
    ):
        self._bar.set_counters(eit, es, eit_limit_reached, es_limit_reached)

    def update_data(self, snap, waves: dict, *, decimal_places: int = DEFAULT_DISPLAY_DECIMAL_PLACES):
        for box, value in (
            (self.bx_t, snap.t_pct), (self.bx_r, snap.r_pct), (self.bx_l, snap.l_pct),
            (self.bx_lr, ratio_to_percent(snap.lr_ratio)), (self.bx_vd, ratio_to_percent(snap.vd_ratio)),
        ):
            box.set_value(value, decimal_places)
        self.lung_viz.update_state(
            snap.phase,
            snap.roi_pct,
            getattr(snap, "reconstruction_map", None),
            getattr(snap, "absolute_conductivity_map", None),
        )
        self._waves.update_all(
            waves, snap.roi_pct, snap.r_pct, snap.l_pct,
            trends={
                "global": snap.trend_global,
                "r": snap.trend_r,
                "l": snap.trend_l,
                "rois": snap.roi_trends,
            },
            decimal_places=decimal_places,
        )


# ═══════════════════════════════════════════════════════════════════════════════
# Вкладка 1: Тип дыхания
# ═══════════════════════════════════════════════════════════════════════════════

class PathologyTab(QWidget):
    """Глобальная плетизмограмма и определение типа дыхания."""

    _MANUAL_CLASSES = (
        BreathingClass.EUPNEA, BreathingClass.PERIODIC,
        BreathingClass.TACHYPNEA, BreathingClass.RETRACTIVE,
        BreathingClass.GASPING, BreathingClass.BRADYPNEA,
        BreathingClass.DYSPNEA, BreathingClass.CENTRAL_APNEA,
        BreathingClass.OBSTRUCTIVE_APNEA, BreathingClass.MIXED_APNEA,
        BreathingClass.REFLEX_APNEA,
    )

    def __init__(self, classification_service=None, parent=None):
        super().__init__(parent)
        self._classification_service = classification_service
        self._breathing_identification_enabled = True
        self._method = DEFAULT_BREATHING_IDENTIFICATION_METHOD
        self._last_result: BreathingClassificationResult | None = None
        self._identifying = False
        self._monitoring_rate: float | None = None
        self._display_decimal_places = DEFAULT_DISPLAY_DECIMAL_PLACES

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        body = QVBoxLayout()
        body.setContentsMargins(12, 12, 12, 12)
        body.setSpacing(12)
        root.addLayout(body, stretch=1)

        metrics = QHBoxLayout()
        metrics.setSpacing(12)
        self._type_card, self._type_title, self._type_lbl = self._metric_card(FONT_VALUE)
        self._detail_lbl = QLabel()
        self._detail_lbl.setWordWrap(True)
        self._detail_lbl.setStyleSheet(
            f"background:transparent;color:{C['text_dim']};font-size:{FONT_SMALL}px;"
        )
        self._type_card.layout().addWidget(self._detail_lbl)
        self._rate_card, self._rate_title, self._rate_lbl = self._metric_card(FONT_MEDICAL_VALUE)
        metrics.addWidget(self._type_card, stretch=3)
        metrics.addWidget(self._rate_card, stretch=2)
        body.addLayout(metrics)

        self._waves = WaveformPanel(
            show_regional=False, show_event_button=False, expand_global=True,
            stack_global_metrics=False, global_title_key="analysis_global_plethysmogram",
            show_global_label=False,
        )
        self._waves.set_aeration_metric_visibility(
            ("total_percent",), respiratory_rate_visible=False,
        )
        self._waves.setMinimumHeight(160)
        body.addWidget(self._waves, stretch=1)

        self._manual_row = QWidget()
        manual = QHBoxLayout(self._manual_row)
        manual.setContentsMargins(0, 0, 0, 0)
        manual.setSpacing(12)
        self._manual_lbl = QLabel()
        self._manual_lbl.setWordWrap(True)
        self._manual_combo = QComboBox()
        self._manual_lbl.setBuddy(self._manual_combo)
        self._manual_combo.setMinimumHeight(48)
        self._manual_combo.setStyleSheet(f"""
            QComboBox {{
                background:{C['bg_card']};color:{C['text']};
                border:1px solid {C['border_light']};border-radius:6px;
                padding:6px 12px;font-size:{FONT_LABEL}px;
            }}
        """)
        self._manual_combo.addItem("—")
        self._manual_combo.model().item(0).setEnabled(False)
        for breathing_class in self._MANUAL_CLASSES:
            self._manual_combo.addItem("", breathing_class.value)
            self._manual_combo.setItemData(
                self._manual_combo.count() - 1, QSize(0, 44), Qt.SizeHintRole,
            )
        self._manual_combo.activated.connect(self._set_manual_assessment)
        self._manual_combo.setEnabled(classification_service is not None)
        manual.addWidget(self._manual_lbl, stretch=2)
        manual.addWidget(self._manual_combo, stretch=3)
        body.addWidget(self._manual_row)

        self._bar = _BottomBar()
        root.addWidget(self._bar)
        self.btn_start = self._bar.btn_start
        self.btn_event = self._bar.btn_event
        i18n.language_changed.connect(self.retranslate)
        self.retranslate()

    @staticmethod
    def _metric_card(value_font: int) -> tuple[QFrame, QLabel, QLabel]:
        card = QFrame()
        card.setProperty("breathingMetric", True)
        card.setStyleSheet(
            f"QFrame[breathingMetric] {{ background:{C['bg_card']};"
            f"border:1px solid {C['border']};border-radius:8px; }}"
        )
        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(4)
        title, value = QLabel(), QLabel()
        title.setStyleSheet(f"background:transparent;color:{C['text_dim']};font-size:{FONT_LABEL}px;")
        value.setStyleSheet(
            f"background:transparent;color:{C['text']};font-size:{value_font}px;font-weight:bold;"
        )
        for label in (title, value):
            label.setWordWrap(True)
            layout.addWidget(label)
        return card, title, value

    def sync_start(self, running: bool):
        self._bar.sync_start(running)

    def set_counters(
        self, eit: str, es: str, eit_limit_reached: bool = False, es_limit_reached: bool = False,
    ):
        self._bar.set_counters(eit, es, eit_limit_reached, es_limit_reached)

    def apply_engineering_settings(self, settings) -> None:
        self._breathing_identification_enabled = settings.breathing_identification_enabled
        if self._method != settings.breathing_identification_method:
            self._method = settings.breathing_identification_method
            self._last_result = None
        self._display_decimal_places = settings.display_decimal_places
        self._waves.set_fill_enabled(settings.waveform_fill_enabled)
        visible = settings.is_element_visible
        self._waves.setVisible(visible("analysis.breathing_waveform"))
        self._type_card.setVisible(visible("analysis.classification"))
        self._rate_card.setVisible(visible("analysis.breathing_rate"))
        self._manual_row.setVisible(visible("analysis.breathing_manual"))
        self._render_breathing_result()

    def update_data(self, snap, waves: dict):
        if not self._waves.isHidden():
            self._waves.update_all(waves, None, ())
        if snap.rr != self._monitoring_rate:
            self._monitoring_rate = snap.rr
            self._render_rate()

    def set_breathing_result(
        self, result: BreathingClassificationResult | None, *, identifying: bool = False,
    ) -> None:
        self._last_result = result
        self._identifying = identifying
        self._render_breathing_result()

    def _render_breathing_result(self) -> None:
        self._render_rate()
        detail = ""
        reason = ""
        if not self._breathing_identification_enabled:
            detected = t("analysis_breathing_identification_disabled")
        else:
            result = self._last_result
            detected = (
                t("hdr_breath_identifying") if self._identifying
                else breathing_result_text(result)
            )
            detail = t(f"sys_breathing_identification_{self._method}")
            if result is not None:
                if result.reason:
                    reason = t(f"analysis_reason_{result.reason}")
                if not self._identifying:
                    detail += f" · {result.algorithm_version}"
                    if result.breathing_class is not BreathingClass.UNDETERMINED:
                        confidence = format_display_number(
                            result.confidence * 100, self._display_decimal_places,
                        )
                        detail += f" · {confidence}%"
                    if self._method != "neonatal" and is_experimental_breathing_result(result):
                        detail += f" · {t('analysis_classifier_experimental')}"
                    brief_pauses = dict(result.diagnostics).get("brief_eit_pauses", 0)
                    if result.reason == "neonatal_rate" and brief_pauses:
                        detail += f" · {t('analysis_neonatal_brief_eit_pauses').format(count=brief_pauses)}"
        self._type_lbl.setText(detected)
        self._type_lbl.setToolTip(reason)
        self._detail_lbl.setText(detail)
        self._detail_lbl.setVisible(bool(detail))

    def _render_rate(self) -> None:
        rate = self._monitoring_rate
        if self._breathing_identification_enabled:
            result = self._last_result
            if self._method == "neonatal":
                rate = None
            if result is not None and not self._identifying:
                if result.reason != "neonatal_no_confirmed_cycles":
                    rate = dict(result.diagnostics).get("respiratory_rate_bpm", rate)
        number = format_display_number(rate, self._display_decimal_places)
        self._rate_lbl.setText(f"{number} {t('wave_rr_unit')}" if number != "—" else number)

    def _set_manual_assessment(self, index: int):
        if index > 0 and self._classification_service is not None:
            breathing_class = BreathingClass(self._manual_combo.itemData(index))
            self._classification_service.set_manual_assessment(breathing_class, "local-operator")

    def retranslate(self):
        self._type_title.setText(t("analysis_current_type"))
        self._rate_title.setText(t("analysis_respiratory_rate"))
        self._manual_lbl.setText(t("analysis_manual_type"))
        self._manual_combo.setAccessibleName(self._manual_lbl.text())
        for index, breathing_class in enumerate(self._MANUAL_CLASSES, start=1):
            self._manual_combo.setItemText(index, breathing_type_text(breathing_class))
        assessment = (
            self._classification_service.manual_assessment
            if self._classification_service is not None else None
        )
        self._manual_combo.setCurrentIndex(
            self._manual_combo.findData(assessment.breathing_class.value) if assessment else 0
        )
        self._waves.retranslate()
        self._render_breathing_result()


# ═══════════════════════════════════════════════════════════════════════════════
# Главный экран АНАЛИЗ
# ═══════════════════════════════════════════════════════════════════════════════

_TAB_ACTIVE_STYLE = f"""
    QPushButton {{
        background:{C['warn']}; color:#000;
        border:none; border-bottom:2px solid #e65c00;
        font-size:{TAB_BAR_FONT}px; font-weight:bold; padding:6px 10px;
    }}
"""
_TAB_IDLE_STYLE = f"""
    QPushButton {{
        background:#3d2e00; color:{C['warn']};
        border:none; border-bottom:1px solid {C['border']};
        font-size:{TAB_BAR_FONT}px; padding:6px 10px;
    }}
    QPushButton:hover {{ background:#4d3b00; }}
"""


_PEEP_COV_HOM_LEGEND_KEY = "peep_legend_cov_hom"


class PeepTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        content = QWidget()
        layout = QHBoxLayout(content)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(18)
        self.map_panel = QWidget()
        map_layout = QVBoxLayout(self.map_panel)
        map_layout.setContentsMargins(0, 0, 0, 0)
        map_layout.setSpacing(8)
        self.map_widget = LungVizWidget(peep=True)
        self.map_widget.setMinimumSize(360, 300)
        map_layout.addWidget(self.map_widget, stretch=1)
        self.legend = QWidget()
        self.legend.setObjectName("peep_legend")
        self.legend.setStyleSheet(
            f"QWidget#peep_legend {{ background:{C['bg_panel']}; }}"
        )
        legend_layout = QGridLayout(self.legend)
        legend_layout.setContentsMargins(12, 6, 12, 6)
        legend_layout.setHorizontalSpacing(10)
        legend_layout.setVerticalSpacing(6)
        legend_layout.setColumnStretch(1, 1)
        legend_layout.setColumnStretch(3, 1)
        self._legend_items = {}
        for index, (key, color, width, height, radius) in enumerate((
            ("peep_legend_silent", PEEP_SILENT_COLOR, 18, 14, 2),
            ("peep_legend_functional", PEEP_FUNCTIONAL_COLOR, 18, 14, 2),
            ("peep_legend_horizon", PEEP_HORIZON_COLOR, 20, 2, 1),
            ("peep_legend_center", PEEP_CENTER_COLOR, 10, 10, 5),
            (_PEEP_COV_HOM_LEGEND_KEY, PEEP_COV_HOM_COLOR, 22, 22, 11),
        )):
            row, column = divmod(index, 2)
            swatch = QFrame()
            swatch.setFixedSize(width, height)
            hollow = key == _PEEP_COV_HOM_LEGEND_KEY
            fill = f"background:transparent;border:3px solid {color};" if hollow else (
                f"background:{color};border:none;"
            )
            swatch.setStyleSheet(f"{fill}border-radius:{radius}px;")
            label = QLabel()
            label.setWordWrap(True)
            label.setStyleSheet(f"color:{C['text']};background:transparent;")
            legend_layout.addWidget(swatch, row, column * 2, Qt.AlignCenter)
            legend_layout.addWidget(label, row, column * 2 + 1, 1, 3 if hollow else 1)
            self._legend_items[key] = (swatch, label)
        map_layout.addWidget(self.legend)
        layout.addWidget(self.map_panel, stretch=3)
        metrics = QWidget()
        ml = QVBoxLayout(metrics)
        ml.setSpacing(10)
        self.bx_fls = _PBox("FLS, %", 230)
        self.bx_dss = _PBox("DSS, %", 230)
        self.bx_nss = _PBox("NSS, %", 230)
        self.bx_cov_v = _PBox("CoV(v), %", 230)
        self.bx_cov_h = _PBox("CoV(h), %", 230)
        for box in (self.bx_fls, self.bx_dss, self.bx_nss, self.bx_cov_v, self.bx_cov_h):
            ml.addWidget(box)
        ml.addStretch()
        layout.addWidget(metrics, stretch=1)
        root.addWidget(content, stretch=1)
        self._bar = _BottomBar()
        self.btn_start = self._bar.btn_start
        self.btn_event = self._bar.btn_event
        self.cnt_eit = self._bar.cnt_eit
        self.cnt_es = self._bar.cnt_es
        root.addWidget(self._bar)
        self.retranslate()

    def set_map_visibility(self, *, silent: bool, legend: bool) -> None:
        self.map_panel.setVisible(silent)
        self.legend.setVisible(silent and legend)

    def set_section_profile(self, profile) -> None:
        self.map_widget.set_section_profile(profile)

    def set_cov_hom_visible(self, visible: bool) -> None:
        self.map_widget.set_cov_hom_visible(visible)
        for item in self._legend_items[_PEEP_COV_HOM_LEGEND_KEY]:
            item.setVisible(visible)

    def update_data(
        self, snapshot, _waves, *, decimal_places: int = DEFAULT_DISPLAY_DECIMAL_PLACES,
    ) -> None:
        result = snapshot.peep
        self.map_widget.set_peep_result(result)
        for box, value in (
            (self.bx_fls, result.fls_percent), (self.bx_dss, result.dss_percent),
            (self.bx_nss, result.nss_percent), (self.bx_cov_v, result.cov_v_percent),
            (self.bx_cov_h, result.cov_h_percent),
        ):
            box.set_value(value, decimal_places)

    def sync_start(self, running: bool) -> None:
        self._bar.sync_start(running)

    def set_counters(
        self, eit: str, es: str, eit_limit_reached: bool = False, es_limit_reached: bool = False,
    ) -> None:
        self._bar.set_counters(eit, es, eit_limit_reached, es_limit_reached)

    def retranslate(self) -> None:
        for key, (_, label) in self._legend_items.items():
            label.setText(t(key))


class AnalysisScreen(LiveScreen):
    """Экран АНАЛИЗ с вкладками аэрации и типа дыхания."""

    def __init__(
        self,
        monitoring: MonitoringData,
        parent=None,
        *,
        marker_service: EventMarkerService | None = None,
        classification_service: BreathingClassificationService | None = None,
        engineering_settings=None,
        eit_settings=None,
    ):
        super().__init__(parent)

        self._monitoring = monitoring
        self._display_decimal_places = DEFAULT_DISPLAY_DECIMAL_PLACES
        self._marker_service = marker_service
        self._display_window_sec = float(
            engineering_settings.current.graph_display_period_seconds
            if engineering_settings is not None else DISPLAY_WINDOW_SEC
        )
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Панель вкладок ────────────────────────────────────────────────────
        self._tab_bar = QWidget()
        self._tab_bar.setFixedHeight(72)
        self._tab_bar.setStyleSheet(
            f"background:{C['bg_header']};border-bottom:1px solid {C['border']};"
        )
        tbl = QHBoxLayout(self._tab_bar)
        tbl.setContentsMargins(0, 0, 0, 0)
        tbl.setSpacing(0)

        self._btn_path = QPushButton(t("analysis_tab_pathology"))
        self._btn_glob = QPushButton(t("analysis_tab_global"))
        self._btn_reg  = QPushButton(t("analysis_tab_regional"))

        for btn in (self._btn_path, self._btn_reg, self._btn_glob):
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
            tbl.addWidget(btn)

        self._btn_path.clicked.connect(lambda: self._switch_tab(0))
        self._btn_reg.clicked.connect(lambda: self._switch_tab(1))
        self._btn_glob.clicked.connect(lambda: self._switch_tab(2))

        root.addWidget(self._tab_bar)

        # ── Стек вкладок ──────────────────────────────────────────────────────
        self._stack = QStackedWidget()
        root.addWidget(self._stack, stretch=1)

        self._path_tab   = PathologyTab(classification_service)
        self._global_tab = GlobalTab()
        self._reg_tab = RegionalTab(
            roi_count=(engineering_settings.current.roi_count if engineering_settings else 8)
        )
        if engineering_settings is not None:
            self._unsubscribe_engineering = engineering_settings.subscribe(
                self._apply_engineering_settings
            )
        if eit_settings is not None:
            self._unsubscribe_eit_settings = eit_settings.subscribe(
                self._apply_eit_settings
            )

        self._stack.addWidget(self._path_tab)
        self._stack.addWidget(self._reg_tab)
        self._stack.addWidget(self._global_tab)
        if eit_settings is not None:
            self._apply_eit_settings(eit_settings.current)
        if engineering_settings is not None:
            self._apply_engineering_settings(engineering_settings.current)
        self._global_tab._left.analysis_selection_changed.connect(
            self._configure_global_analysis
        )

        self._switch_tab(2)  # «Глобальная» по умолчанию

        # ── Таймеры ───────────────────────────────────────────────────────────
        self.start_refresh(
            PAINT_MS, lung_maps=(self._global_tab._left.lung_viz, self._reg_tab.lung_viz)
        )

        timers = SessionTimers.instance(self)
        timers.updated.connect(self._on_timers_updated)
        self._on_timers_updated(*timers.values())

        i18n.language_changed.connect(self.retranslate)

    # ── Вспомогательные ───────────────────────────────────────────────────────

    def _all_tabs(self):
        return [self._path_tab, self._global_tab, self._reg_tab]

    def _switch_tab(self, idx: int):
        self._stack.setCurrentIndex(idx)
        styles = [_TAB_IDLE_STYLE] * 3
        styles[idx] = _TAB_ACTIVE_STYLE
        for btn, style in zip(
            (self._btn_path, self._btn_reg, self._btn_glob), styles
        ):
            btn.setStyleSheet(style)

    def sync_start(self, running: bool):
        for tab in self._all_tabs():
            tab.sync_start(running)

    def _apply_engineering_settings(self, settings) -> None:
        self._display_decimal_places = settings.display_decimal_places
        self._path_tab.apply_engineering_settings(settings)
        breathing_tab_visible = settings.is_element_visible("analysis.breathing_tab")
        self._btn_path.setVisible(breathing_tab_visible)
        if not breathing_tab_visible and self._stack.currentWidget() is self._path_tab:
            self._switch_tab(2)
        self._reg_tab.set_roi_count(settings.roi_count)
        self._reg_tab._waves.set_fill_enabled(settings.waveform_fill_enabled)
        self._global_tab._waves.set_fill_enabled(settings.waveform_fill_enabled)
        self._display_window_sec = float(settings.graph_display_period_seconds)
        metric_visible = settings.is_aeration_metric_visible
        for panel in (self._global_tab._left, self._reg_tab):
            panel.bx_t.setVisible(metric_visible("total_percent"))
            panel.bx_r.setVisible(metric_visible("right_percent"))
            panel.bx_l.setVisible(metric_visible("left_percent"))
            panel.bx_lr.setVisible(metric_visible("right_left_ratio"))
            panel.bx_vd.setVisible(metric_visible("ventral_dorsal_ratio"))
        self._global_tab._left.bx_rr.setVisible(metric_visible("rr_bpm"))
        self._global_tab._waves.set_aeration_metric_visibility(
            settings.hidden_aeration_metrics,
            respiratory_rate_visible=True,
        )
        self._reg_tab._waves.set_aeration_metric_visibility(
            settings.hidden_aeration_metrics
        )
        active_profile = getattr(
            self._monitoring, "section_profile", settings.section_profile
        )
        for widget in self.findChildren(LungVizWidget):
            widget.set_section_profile(active_profile)

    def _apply_eit_settings(self, settings) -> None:
        for widget in self.findChildren(LungVizWidget):
            widget.set_patient_tilt(settings.patient_tilt_degrees)
            widget.set_color_settings(
                two_color=settings.two_color_visualization,
                color_map_id=settings.color_map_id,
                custom_low=settings.custom_color_low,
                custom_high=settings.custom_color_high,
            )

    def _scale_widget(self):
        return self._stack.currentWidget().findChild(LungVizWidget)

    def _on_paint(self):
        active_profile = getattr(self._monitoring, "section_profile", None)
        if active_profile is not None:
            for widget in self.findChildren(LungVizWidget):
                widget.set_section_profile(active_profile)
        current = self._stack.currentWidget()
        window = (
            current.analysis_selection[0]
            if current is self._global_tab else self._display_window_sec
        )
        if hasattr(self._monitoring, "read_view"):
            view = self._monitoring.read_view(window)
            snap, waves = view.snapshot, view.waveforms
        else:
            snap = self._monitoring.snapshot
            waves = self._monitoring.get_waveforms(window)
        if current is self._path_tab:
            current.update_data(snap, waves)
        else:
            current.update_data(snap, waves, decimal_places=self._display_decimal_places)
        events = (
            self._marker_service.list_for_current_study()
            if self._marker_service is not None else ()
        )
        current._waves.set_event_markers(events, waves["time"])

    def _configure_global_analysis(
        self, window_seconds: float, cycle_count: int | None
    ) -> None:
        configure = getattr(self._monitoring, "configure_aeration_analysis", None)
        if configure is not None:
            configure(window_seconds=window_seconds, cycle_count=cycle_count)

    def set_breathing_result(
        self, result: BreathingClassificationResult | None, *, identifying: bool = False,
    ) -> None:
        self._path_tab.set_breathing_result(result, identifying=identifying)

    @property
    def event_buttons(self):
        return tuple(
            tab.btn_event for tab in self._all_tabs()
            if getattr(tab, "btn_event", None) is not None
        )

    def _on_timers_updated(self, eit: str, es: str, eit_limit_reached: bool, es_limit_reached: bool):
        for tab in self._all_tabs():
            tab.set_counters(eit, es, eit_limit_reached, es_limit_reached)

    def retranslate(self):
        self._btn_path.setText(t("analysis_tab_pathology"))
        self._btn_glob.setText(t("analysis_tab_global"))
        self._btn_reg.setText(t("analysis_tab_regional"))
        if hasattr(self._path_tab, "retranslate"):
            self._path_tab.retranslate()
