"""Large-format live view for rapid respiratory assessment."""

from __future__ import annotations

from .base_screen import LiveScreen
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ..application import (
    DEFAULT_DISPLAY_DECIMAL_PLACES, EITSettingsService,
    EngineeringSettings, EngineeringSettingsService,
)
from ..ui_text import format_display_number, ratio_to_percent
from ..widgets.metric_value_label import MetricValueLabel
from ..widgets.touch_scroll import touch_scroll
from ..i18n import i18n, t
from ..styles import AERATION_COLOR_T, C
from ..widgets.lung_viz import LungVizWidget
from ..widgets.waveform_panel import WaveformPanel


class _MetricCard(QFrame):
    """A readable medical value card that keeps the unit visually explicit."""

    def __init__(self, title_key: str, unit_key: str | None = None, parent=None):
        super().__init__(parent)
        self._title_key = title_key
        self._unit_key = unit_key
        self.setObjectName("express_metric_card")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setStyleSheet(f"""
            QFrame#express_metric_card {{
                background-color:{C['bg_card']};
                border:2px solid {C['border']};
                border-radius:10px;
            }}
            QFrame#express_metric_card QLabel {{
                background:transparent;
                border:none;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 5, 12, 5)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignVCenter)
        self.title = QLabel()
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setWordWrap(True)
        self.title.setStyleSheet(
            f"color:{C['text_dim']};font-size:18px;font-weight:600;"
        )
        layout.addWidget(self.title)

        value_row = QHBoxLayout()
        value_row.setSpacing(8)
        value_row.addStretch()
        self.value = MetricValueLabel()
        self.value.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Preferred)
        self.value.setAlignment(Qt.AlignCenter)
        self.value.setStyleSheet(
            f"color:{C['text']};font-size:46px;font-weight:800;"
        )
        value_row.addWidget(self.value)
        self.unit = QLabel()
        self.unit.setAlignment(Qt.AlignBottom | Qt.AlignLeft)
        self.unit.setStyleSheet(
            f"color:{C['text_dim']};font-size:18px;font-weight:600;padding-bottom:6px;"
        )
        value_row.addWidget(self.unit)
        value_row.addStretch()
        layout.addLayout(value_row)
        self.retranslate()

    def retranslate(self) -> None:
        self.title.setText(t(self._title_key))
        unit = self._unit_key or ""
        self.unit.setText(t(unit) if unit and unit != "%" else unit)
        self.unit.setVisible(bool(self._unit_key))

    def set_value(self, value: float | None, decimal_places: int) -> None:
        self.value.setText(format_display_number(value, decimal_places))


class ExpressMonitoringScreen(LiveScreen):
    """Synchronised lung map, global plethysmogram and core respiratory metrics."""

    def __init__(
        self,
        monitoring,
        parent=None,
        *,
        engineering_settings: EngineeringSettingsService | None = None,
        eit_settings: EITSettingsService | None = None,
    ):
        super().__init__(parent)
        self._monitoring = monitoring
        self._display_decimal_places = DEFAULT_DISPLAY_DECIMAL_PLACES
        self._engineering_settings = engineering_settings
        self._display_window_sec = float(
            engineering_settings.current.graph_display_period_seconds
            if engineering_settings is not None
            else 60.0
        )

        root = QHBoxLayout(self)
        root.setContentsMargins(12, 10, 12, 12)
        root.setSpacing(12)

        visuals = QVBoxLayout()
        visuals.setSpacing(10)
        root.addLayout(visuals, stretch=3)

        self._lung_panel = QFrame()
        self._lung_panel.setObjectName("express_lung_panel")
        self._lung_panel.setStyleSheet(f"""
            QFrame#express_lung_panel {{
                background-color:{C['bg_panel']};
                border:2px solid {C['border']};
                border-radius:10px;
            }}
        """)
        lung_layout = QVBoxLayout(self._lung_panel)
        lung_layout.setContentsMargins(8, 8, 8, 8)
        self.lung_viz = LungVizWidget()
        self.lung_viz.setMinimumSize(360, 300)
        lung_layout.addWidget(self.lung_viz)
        visuals.addWidget(self._lung_panel, stretch=5)

        self._plethysmogram_panel = QFrame()
        self._plethysmogram_panel.setObjectName("express_plethysmogram_panel")
        self._plethysmogram_panel.setStyleSheet(f"""
            QFrame#express_plethysmogram_panel {{
                background-color:{C['bg_wave']};
                border:2px solid {AERATION_COLOR_T};
                border-radius:10px;
            }}
        """)
        pleth_layout = QVBoxLayout(self._plethysmogram_panel)
        pleth_layout.setContentsMargins(4, 4, 4, 4)
        self.plethysmogram = WaveformPanel(
            show_global=True,
            show_regional=False,
            show_event_button=False,
            expand_global=True,
            stack_global_metrics=False,
        )
        self.plethysmogram.set_aeration_metric_visibility(
            (), respiratory_rate_visible=False,
        )
        pleth_layout.addWidget(self.plethysmogram)
        visuals.addWidget(self._plethysmogram_panel, stretch=4)

        self._metrics_panel = QWidget()
        metrics_column = QWidget()
        metrics = QVBoxLayout(metrics_column)
        metrics.setContentsMargins(0, 0, 0, 0)
        metrics.setSpacing(8)
        self.metric_rr = _MetricCard("express_metric_rr", "wave_rr_unit")
        self.metric_tvi = _MetricCard("express_metric_tvi", "express_unit_au")
        self.metric_mvi = _MetricCard("express_metric_mvi", "express_unit_au_min")
        self.metric_vd = _MetricCard("express_metric_vd", "%")
        self.metric_lr = _MetricCard("express_metric_lr")
        self.metric_rl = _MetricCard("express_metric_rl", "%")
        self._metric_cards = (
            self.metric_rr, self.metric_tvi, self.metric_mvi,
            self.metric_vd, self.metric_lr, self.metric_rl,
        )
        for card in self._metric_cards:
            metrics.addWidget(card, stretch=1)
        metrics_panel_layout = QVBoxLayout(self._metrics_panel)
        metrics_panel_layout.setContentsMargins(0, 0, 0, 0)
        metrics_panel_layout.addWidget(touch_scroll(metrics_column))
        self._metrics_panel.setMinimumWidth(280)
        root.addWidget(self._metrics_panel, stretch=1)

        if engineering_settings is not None:
            self._unsubscribe_engineering = engineering_settings.subscribe(
                self._apply_engineering_settings
            )
            self._apply_engineering_settings(engineering_settings.current)
        if eit_settings is not None:
            self._unsubscribe_eit = eit_settings.subscribe(self._apply_eit_settings)
            self._apply_eit_settings(eit_settings.current)

        self.start_refresh(100, lung_maps=(self.lung_viz,))
        i18n.language_changed.connect(self.retranslate)
        self._on_paint()

    def _apply_engineering_settings(self, settings: EngineeringSettings) -> None:
        self._display_window_sec = float(settings.graph_display_period_seconds)
        self._display_decimal_places = settings.display_decimal_places
        self.plethysmogram.set_fill_enabled(settings.waveform_fill_enabled)
        self.lung_viz.set_section_profile(
            getattr(self._monitoring, "section_profile", settings.section_profile)
        )
        visible = settings.is_element_visible
        metric_visible = settings.is_aeration_metric_visible
        self._lung_panel.setVisible(visible("express_monitoring.lung_map"))
        self._plethysmogram_panel.setVisible(
            visible("express_monitoring.plethysmogram")
        )
        metric_cards = (
            (self.metric_rr, metric_visible("rr_bpm")),
            (self.metric_tvi, metric_visible("tvi_au")),
            (self.metric_mvi, metric_visible("mvi_au_per_min")),
            (self.metric_vd, metric_visible("ventral_dorsal_ratio")),
            (self.metric_lr, visible("express_monitoring.left_right_ratio")),
            (self.metric_rl, metric_visible("right_left_ratio")),
        )
        metrics_enabled = visible("express_monitoring.metrics")
        any_metric_visible = any(enabled for _, enabled in metric_cards)
        for card, enabled in metric_cards:
            card.setVisible(metrics_enabled and enabled)
        self._metrics_panel.setVisible(metrics_enabled and any_metric_visible)
        self.plethysmogram.set_aeration_metric_visibility(
            settings.hidden_aeration_metrics,
            respiratory_rate_visible=False,
        )

    def _apply_eit_settings(self, settings) -> None:
        self.lung_viz.set_patient_tilt(settings.patient_tilt_degrees)
        self.lung_viz.set_color_settings(
            two_color=settings.two_color_visualization,
            color_map_id=settings.color_map_id,
            custom_low=settings.custom_color_low,
            custom_high=settings.custom_color_high,
        )

    def _scale_widget(self):
        return self.lung_viz

    def _on_paint(self, *_args) -> None:
        active_profile = getattr(self._monitoring, "section_profile", None)
        if active_profile is not None:
            self.lung_viz.set_section_profile(active_profile)
        view = self._monitoring.read_view(self._display_window_sec)
        snap = view.snapshot
        self.lung_viz.update_state(
            snap.phase,
            snap.roi_pct,
            getattr(snap, "reconstruction_map", None),
            getattr(snap, "absolute_conductivity_map", None),
        )
        left_right_ratio = (
            snap.l_pct / snap.r_pct
            if snap.l_pct is not None and snap.r_pct is not None and snap.r_pct > 1e-12
            else None
        )
        for card, value in (
            (self.metric_rr, snap.rr), (self.metric_tvi, snap.tvi), (self.metric_mvi, snap.mvi),
            (self.metric_vd, ratio_to_percent(snap.vd_ratio)), (self.metric_lr, left_right_ratio),
            (self.metric_rl, ratio_to_percent(snap.lr_ratio)),
        ):
            card.set_value(value, self._display_decimal_places)
        self.plethysmogram.update_all(
            view.waveforms,
            snap.rr,
            snap.roi_pct,
            r_pct=snap.r_pct,
            l_pct=snap.l_pct,
            trends={"global": snap.trend_global},
            decimal_places=self._display_decimal_places,
        )

    def retranslate(self, *_args) -> None:
        for card in self._metric_cards:
            card.retranslate()
        self.plethysmogram.retranslate()

