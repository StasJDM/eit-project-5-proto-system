"""MainWindow — top-level application window.

Structure:
  ┌── left (header + screen_stack, stretch) ──┬── nav_panel (full height) ──┐
  │  ┌── header_bar (full width) ───────────┐ │  NavPanel                   │
  │  │                                      │ │  (10 nav buttons)           │
  │  ├── screen_stack (stretch) ────────────┤ │                             │
  │  │  MainScreen / PatientScreen / …      │ │                             │
  │  └──────────────────────────────────────┘ │                             │
  └───────────────────────────────────────────┴─────────────────────────────┘
"""

import logging
from concurrent.futures import ThreadPoolExecutor

from PySide6.QtWidgets import (
    QDialog, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget,
    QMessageBox, QPushButton, QLabel, QComboBox, QSlider,
)
from PySide6.QtCore import Qt, QTimer

from .container import ApplicationContainer
from .application import (
    ElectrodeQualityBlockedError, EngineeringSettings, EventMarkerError, EventType,
    StudyLifecycleError,
)
from .application.breathing_classification import BreathingClassificationResult
from .domain import AcquisitionSettings, StudyStatus
from .i18n import i18n, t
from .styles import (
    C, DEFAULT_APPLICATION_BACKGROUND_COLOR, start_button_style,
    stop_button_style,
)
from .styles import stylesheet
from .technical_logging import get_logger, technical_event
from .session_timers import SessionTimers, fmt_duration
from .ui_text import breathing_result_text
from .widgets.header_bar import HeaderBar
from .widgets.nav_panel import NavPanel

from .screens.alarm_dialog import AlarmDialog
from .screens.main_screen       import MainScreen
from .screens.express_monitoring_screen import ExpressMonitoringScreen
from .screens.patient_screen    import PatientScreen
from .screens.analysis_screen   import AnalysisScreen
from .screens.peep_screen       import PeepScreen
from .screens.trends_screen     import TrendsScreen
from .screens.eit_settings_screen import EITSettingsScreen
from .screens.service_info_screen import ServiceInfoScreen
from .screens.system_info_screen  import SystemInfoScreen
from .screens.export_data_screen  import ExportDataScreen
from .screens.reports_screen      import ReportsScreen
from .screens.debug_screen        import DebugScreen
from .screens.event_marker_dialog import EventMarkerDialog


_logger = get_logger("breathing")
_BREATHING_CHANGE_CONFIRMATIONS = 3
_BREATHING_INSUFFICIENT_REASONS = {
    "spectral_insufficient_signal", "breathclf_insufficient_signal", "neonatal_insufficient_signal",
}


class _PlaybackBar(QWidget):
    """Compact controls shown only for an immutable historical recording."""

    def __init__(self, service, parent=None):
        super().__init__(parent)
        self._service = service
        self.setMinimumHeight(52)
        self.setStyleSheet(
            f"background:#2a1800;border-bottom:1px solid {C['warn']};color:white;"
        )
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 4, 10, 4)
        self._title = QLabel(t("playback_read_only"))
        layout.addWidget(self._title)
        self._position = QLabel("00:00 / 00:00")
        layout.addWidget(self._position)
        self._slider = QSlider(Qt.Horizontal)
        self._slider.setRange(0, 1)
        self._slider.sliderReleased.connect(self._seek)
        layout.addWidget(self._slider, stretch=1)
        self._speed = QComboBox()
        for value in (0.5, 1.0, 2.0, 4.0):
            self._speed.addItem(f"{value:g}×", value)
        self._speed.setCurrentIndex(1)
        self._speed.currentIndexChanged.connect(self._change_speed)
        layout.addWidget(self._speed)
        self._pause = QPushButton(t("playback_pause"))
        self._pause.setMinimumHeight(44)
        self._pause.clicked.connect(self._toggle_pause)
        layout.addWidget(self._pause)
        self._close = QPushButton(t("playback_close"))
        self._close.setMinimumHeight(44)
        if self._service is not None:
            self._close.clicked.connect(self._service.close)
        layout.addWidget(self._close)
        i18n.language_changed.connect(self.retranslate)
        self.hide()

    def retranslate(self) -> None:
        self._title.setText(t("playback_read_only"))
        self._close.setText(t("playback_close"))
        self.sync()

    def sync(self) -> None:
        if self._service is None:
            self.hide()
            return
        state = self._service.snapshot
        self.setVisible(state.active)
        if not state.active:
            return
        maximum = max(1, round(state.duration_seconds * 1000))
        self._slider.setMaximum(maximum)
        if not self._slider.isSliderDown():
            self._slider.setValue(min(maximum, round(state.position_seconds * 1000)))
        self._position.setText(
            f"{fmt_duration(round(state.position_seconds))} / "
            f"{fmt_duration(round(state.duration_seconds))}"
        )
        self._pause.setText(t("playback_resume") if state.paused else t("playback_pause"))

    def _seek(self) -> None:
        if self._service is not None:
            self._service.seek(self._slider.value() / 1000.0)

    def _change_speed(self, index: int) -> None:
        if self._service is not None and self._service.snapshot.active:
            self._service.set_speed(float(self._speed.itemData(index)))

    def _toggle_pause(self) -> None:
        if self._service is None:
            return
        if self._service.snapshot.paused:
            self._service.resume()
        else:
            self._service.pause()


class MainWindow(QMainWindow):

    def __init__(self, container: ApplicationContainer | None = None):
        super().__init__()
        self._owns_container = container is None
        self._container = container or ApplicationContainer.build()
        self.setWindowTitle(t("app_title"))
        self.setMinimumSize(1280, 768)
        self.setStyleSheet(stylesheet())
        self._application_background_color = DEFAULT_APPLICATION_BACKGROUND_COLOR

        self._session_timers = SessionTimers.instance(self)
        eit_settings = self._container.eit_settings
        settings = eit_settings.current if eit_settings else AcquisitionSettings()
        self._session_timers.bind(
            self._container.session_clock,
            eit_limit_minutes=settings.eit_duration_limit_minutes,
            electrode_usage_limit_minutes=settings.electrode_usage_limit_minutes,
        )
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Left column: header + screen stack ────────────────────────────────
        left = QWidget()
        left_lay = QVBoxLayout(left)
        left_lay.setContentsMargins(0, 0, 0, 0)
        left_lay.setSpacing(0)
        root.addWidget(left, stretch=1)

        self.header = HeaderBar()
        left_lay.addWidget(self.header)
        self._counter_alarm_keys: tuple[str, ...] = ()
        self._active_alarm_ids = frozenset()
        self._alarm_dialog = None
        self._alarm_dialog_enabled = False
        i18n.language_changed.connect(self._retranslate_alarm_dialog)
        self._session_timers.alarms_changed.connect(self._show_counter_alarms)
        self._show_counter_alarms(*self._session_timers.active_alarms)

        self._playback_bar = _PlaybackBar(self._container.playback_service, self)
        left_lay.addWidget(self._playback_bar)

        # ── Shared surround: workspace + active navigation item ──────────────
        self._screen_surround = QWidget()
        self._screen_surround.setObjectName("screen_surround")
        self._screen_surround.setStyleSheet(f"""
            QWidget#screen_surround {{
                background-color: {C['nav_active_surround']};
                border: 2px solid {C['nav_active_surround_edge']};
                border-right: none;
                border-top-left-radius: 10px;
                border-bottom-left-radius: 10px;
                border-top-right-radius: 0;
                border-bottom-right-radius: 0;
            }}
        """)
        surround_lay = QHBoxLayout(self._screen_surround)
        surround_lay.setContentsMargins(6, 6, 6, 6)
        surround_lay.setSpacing(0)
        left_lay.addWidget(self._screen_surround, stretch=1)

        # ── Screen stack ──────────────────────────────────────────────────────
        self._stack = QStackedWidget()
        surround_lay.addWidget(self._stack)

        # ── Navigation panel (full height, right side) ────────────────────────
        self._nav = NavPanel()
        self._nav.screen_requested.connect(self._switch_screen)
        root.addWidget(self._nav)

        # ── Register screens ──────────────────────────────────────────────────
        self._screens: dict[str, QWidget] = {}
        self._register(
            "main",
            MainScreen(
                self._container.monitoring,
                marker_service=self._container.marker_service,
                engineering_settings=self._container.engineering_settings,
                eit_settings=self._container.eit_settings,
            ),
        )
        self._register(
            "express_monitoring",
            ExpressMonitoringScreen(
                self._container.monitoring,
                engineering_settings=self._container.engineering_settings,
                eit_settings=self._container.eit_settings,
            ),
        )
        self._register(
            "patient",
            PatientScreen(
                self._container.patient_service,
                self._container.repositories.studies if self._container.repositories else None,
                self._container.diagnosis_catalog,
                self._container.study_lifecycle,
                self._container.playback_service,
            ),
        )
        self._register(
            "analysis",
            AnalysisScreen(
                self._container.monitoring,
                marker_service=self._container.marker_service,
                engineering_settings=self._container.engineering_settings,
                eit_settings=self._container.eit_settings,
            ),
        )
        self._register(
            "peep",
            PeepScreen(
                self._container.monitoring,
                engineering_settings=self._container.engineering_settings,
            ),
        )
        self._register(
            "trends",
            TrendsScreen(
                self._container.monitoring,
                marker_service=self._container.marker_service,
                trend_service=self._container.trend_service,
                study_repository=(self._container.repositories.studies if self._container.repositories else None),
                event_repository=(self._container.repositories.events if self._container.repositories else None),
                lifecycle=self._container.study_lifecycle,
                engineering_settings=self._container.engineering_settings,
            ),
        )
        self._register(
            "eit_settings",
            EITSettingsScreen(
                self._container.diagnosis_catalog,
                self._container.eit_settings,
                engineering_settings=self._container.engineering_settings,
            ),
        )
        self._register(
            "service", ServiceInfoScreen(
                self._container.marker_service,
                self._container.adverse_event_service,
            )
        )
        self._register(
            "system",
            SystemInfoScreen(
                self._container.config,
                self._container.engineering_settings,
                eit_settings=self._container.eit_settings,
            ),
        )
        self._register(
            "export",
            ExportDataScreen(self._container.export_service, self._container.config.export_dir),
        )
        self._register("reports", ReportsScreen(self._container.report_service))
        monitoring = self._container.monitoring
        self._register("debug", DebugScreen(
            self._container.electrode_quality,
            section_profile_provider=lambda: monitoring.section_profile,
        ))

        self._visible_tabs = set(self._screens)
        self._breathing_identification_enabled = False
        self._breathing_executor = ThreadPoolExecutor(
            max_workers=1, thread_name_prefix="eit-breathing",
        )
        self._breathing_job = None
        self._breathing_request = None
        self._breathing_result: BreathingClassificationResult | None = None
        self._breathing_candidate = None
        self._breathing_done_timer = QTimer(self)
        self._breathing_done_timer.setInterval(50)
        self._breathing_done_timer.timeout.connect(self._poll_breathing_result)
        self._breathing_timer = QTimer(self)
        self._breathing_timer.setInterval(1000)
        self._breathing_timer.timeout.connect(self._update_breathing_result)
        self._unsubscribe_eit_settings = (
            eit_settings.subscribe(self._apply_alarm_and_breathing_settings)
            if eit_settings is not None else None
        )
        self._apply_patient_tilt(settings.patient_tilt_degrees)
        if self._container.engineering_settings is not None:
            self._unsubscribe_interface_settings = (
                self._container.engineering_settings.subscribe(
                    self._apply_interface_settings
                )
            )
            self._apply_interface_settings(
                self._container.engineering_settings.current
            )
        else:
            self._apply_element_visibility(EngineeringSettings())

        self._wire_study_controls()
        self._wire_event_marker_controls()
        self._unsubscribe_study = self._container.event_bus.subscribe(
            EventType.STUDY_CHANGED, self._on_study_changed
        )
        self._unsubscribe_playback = self._container.event_bus.subscribe(
            EventType.PLAYBACK_CHANGED, self._on_playback_changed
        )
        self._screens["patient"].playback_started.connect(
            lambda: self._switch_screen("main")
        )
        self._sync_study_controls()
        self._restore_selected_patient()
        self._sync_patient_banner()

        self._playback_ui_timer = QTimer(self)
        self._playback_ui_timer.timeout.connect(self._playback_bar.sync)
        self._playback_ui_timer.start(200)

        self._switch_screen("main")
        i18n.language_changed.connect(
            lambda _language: self.setWindowTitle(t("app_title"))
        )

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _register(self, key: str, widget: QWidget):
        self._screens[key] = widget
        self._stack.addWidget(widget)

    def _switch_screen(self, key: str):
        if key not in self._visible_tabs:
            return
        current = self._stack.currentWidget()
        patient_screen = self._screens.get("patient")
        if (
            current is patient_screen
            and key != "patient"
            and isinstance(patient_screen, PatientScreen)
            and not patient_screen.confirm_discard_changes()
        ):
            self._nav.set_active("patient")
            return
        if key in self._screens:
            if key == "patient" and isinstance(patient_screen, PatientScreen):
                patient_screen.refresh_diagnosis_catalog()
            service_screen = self._screens.get("service")
            if key == "service" and isinstance(service_screen, ServiceInfoScreen):
                service_screen.refresh()
            export_screen = self._screens.get("export")
            if key == "export" and isinstance(export_screen, ExportDataScreen):
                export_screen.refresh()
            reports_screen = self._screens.get("reports")
            if key == "reports" and isinstance(reports_screen, ReportsScreen):
                reports_screen.refresh()
            self._stack.setCurrentWidget(self._screens[key])
            self._nav.set_active(key)

    def _apply_interface_settings(self, settings: EngineeringSettings) -> None:
        self._apply_background_color(settings.application_background_color)
        self._screens["debug"].set_decimal_places(settings.display_decimal_places)
        self._screens["debug"].refresh_quality()
        self._screens["export"].set_decimal_places(settings.display_decimal_places)
        self._screens["reports"].set_decimal_places(settings.display_decimal_places)
        self._visible_tabs = set(settings.visible_tabs)
        for key in self._screens:
            self._nav.set_item_visible(key, key in self._visible_tabs)

        self._apply_element_visibility(settings)
        self._set_breathing_identification_enabled(settings.breathing_identification_enabled)

        current = self._stack.currentWidget()
        current_key = next(
            (key for key, screen in self._screens.items() if screen is current),
            None,
        )
        if current_key is not None and current_key not in self._visible_tabs:
            self._switch_screen("main")

    def _apply_background_color(self, color: str) -> None:
        """Apply the persisted workspace background without rebuilding screens."""
        previous = self._application_background_color
        if color == previous:
            return
        self.setStyleSheet(stylesheet(color))
        for screen in self._screens.values():
            screen.setStyleSheet(f"background-color:{color};")
        self._application_background_color = color

    @staticmethod
    def _set_widgets_visible(visible: bool, *widgets) -> None:
        for widget in widgets:
            if widget is not None:
                widget.setVisible(visible)

    def _apply_element_visibility(self, settings: EngineeringSettings) -> None:
        """Apply persisted per-screen element visibility without rebuilding screens."""
        visible = settings.is_element_visible
        set_visible = self._set_widgets_visible
        self.header.set_breath_type_visible(
            settings.breathing_identification_enabled and visible("main.breathing_type")
        )
        self.header.set_alarm_visible(visible("main.alarm"))
        alarm_dialog_enabled = visible("main.alarm_dialog")
        if alarm_dialog_enabled != self._alarm_dialog_enabled:
            self._alarm_dialog_enabled = alarm_dialog_enabled
            self._active_alarm_ids = frozenset()
            self._sync_alarm_dialog()
        self.header.set_live_mode_icon_visible(visible("main.live_mode_icon"))

        patient = self._screens["patient"]
        set_visible(visible("patient.card"), patient._box_card)
        set_visible(visible("patient.personal"), patient._box_personal)
        set_visible(visible("patient.measurements"), patient._box_measurements)
        set_visible(visible("patient.identifiers"), patient._box_identifiers)
        set_visible(visible("patient.clinical"), patient._box_clinical)
        patient.set_history_visible(visible("patient.history"))
        set_visible(
            visible("patient.controls"),
            patient._sep, patient._btn_start, patient._btn_save, patient._btn_link,
        )

        trends = self._screens["trends"]
        set_visible(visible("trends.tabs"), trends.tab_bar, trends._tab_rule)
        set_visible(visible("trends.period"), trends._selector)
        set_visible(visible("trends.charts"), trends.stack)
        set_visible(visible("trends.controls"), trends.bottom)

        analysis = self._screens["analysis"]
        set_visible(
            visible("analysis.tabs"),
            analysis._tab_bar,
        )
        set_visible(
            visible("analysis.lung_map"),
            analysis._global_tab._left.lung_viz,
        )
        set_visible(
            visible("analysis.metrics")
            and settings.is_aeration_metric_visible("total_percent"),
            analysis._global_tab._left.bx_t, analysis._reg_tab.bx_t,
        )
        set_visible(
            visible("analysis.metrics")
            and settings.is_aeration_metric_visible("right_percent"),
            analysis._global_tab._left.bx_r, analysis._reg_tab.bx_r,
        )
        set_visible(
            visible("analysis.metrics")
            and settings.is_aeration_metric_visible("left_percent"),
            analysis._global_tab._left.bx_l, analysis._reg_tab.bx_l,
        )
        set_visible(
            visible("analysis.metrics")
            and settings.is_aeration_metric_visible("right_left_ratio"),
            analysis._global_tab._left.bx_lr, analysis._reg_tab.bx_lr,
        )
        set_visible(
            visible("analysis.metrics")
            and settings.is_aeration_metric_visible("ventral_dorsal_ratio"),
            analysis._global_tab._left.bx_vd, analysis._reg_tab.bx_vd,
        )
        set_visible(
            visible("analysis.metrics")
            and settings.is_aeration_metric_visible("rr_bpm"),
            analysis._global_tab._left.bx_rr,
        )
        set_visible(
            visible("analysis.waveforms"),
            analysis._global_tab._waves, analysis._reg_tab._waves,
        )
        set_visible(
            visible("analysis.controls"),
            analysis._global_tab._left.btn_start,
            analysis._global_tab._left.cnt_eit,
            analysis._global_tab._left.cnt_es,
            analysis._global_tab._waves.btn_event,
            analysis._reg_tab._bar,
            analysis._path_tab._bar,
        )

        self._screens["eit_settings"].apply_engineering_settings(settings)

        reports = self._screens["reports"]
        set_visible(visible("reports.saved"), reports._box_list)
        set_visible(visible("reports.form"), reports._box_form)
        reports.set_report_kind_selector_visible(visible("reports.kind_selector"))
        reports.set_pdf_actions_visible(
            preview=visible("reports.preview"), download=visible("reports.pdf_download"),
        )
        reports.set_report_trend_sections(
            charts=visible("reports.trend_charts"), table=visible("reports.trend_table"),
        )
        set_visible(
            visible("reports.controls"),
            reports._btn_new, reports._btn_generate, reports._btn_start,
            reports._btn_reset, reports._btn_print_bottom,
        )

        export = self._screens["export"]
        set_visible(visible("export.format"), export._box_format)
        set_visible(visible("export.categories"), export._box_categories)
        set_visible(visible("export.history"), export._box_history)
        set_visible(visible("export.summary"), export._privacy, export._estimate)
        set_visible(
            visible("export.controls"),
            export._btn_start, export._btn_reset, export._btn_generate,
        )

        service = self._screens["service"]
        set_visible(visible("service.title"), service._lbl_title)
        set_visible(
            visible("service.filters"),
            service._lbl_session, service._lbl_filter, service._combo_filter,
            service._combo_scope, service._edit_search,
            service._lbl_period, service._lbl_date_to,
            service._date_from, service._date_to,
            service._btn_reset,
        )
        service.set_adverse_tab_visible(visible("service.adverse_tab"))
        service.set_event_list_visible(visible("service.events"))
        set_visible(visible("service.controls"), service._btn_add)

        system = self._screens["system"]
        set_visible(visible("system.title"), system._lbl_title)
        set_visible(visible("system.eit_measurement_pattern"), system._eit_measurement_group)
        set_visible(visible("system.display_rounding"), system._display_rounding_group)
        system.set_section_load_ct_visible(visible("system.section_load_ct"))
        system.set_breathing_identification_controls_visible(
            visible("system.breathing_identification")
        )
        system._tabs.setTabVisible(0, visible("system.information"))
        system.set_requirements_visible(visible("system.requirements"))

        debug = self._screens["debug"]
        set_visible(visible("debug.duration"), debug._dur_bar)
        set_visible(visible("debug.diagram"), debug._diagram)
        set_visible(visible("debug.chart"), debug._chart)
        set_visible(visible("debug.status"), debug._quality_status)
        set_visible(visible("debug.controls"), debug._btn_start)

    def _wire_study_controls(self):
        main = self._screens["main"]
        patient = self._screens["patient"]
        analysis = self._screens["analysis"]
        peep = self._screens["peep"]
        trends = self._screens["trends"]
        candidates = [
            main.left.btn_start,
            patient._btn_start,
            *(tab.btn_start for tab in analysis._all_tabs()),
            peep.btn_start,
            trends.bottom.btn_start,
            self._screens["eit_settings"]._btn_start,
            self._screens["export"]._btn_start,
            self._screens["reports"]._btn_start,
            self._screens["debug"]._btn_start,
        ]
        self._study_buttons: list[QPushButton] = candidates
        for button in self._study_buttons:
            button.clicked.connect(self._toggle_study)

    def _wire_event_marker_controls(self):
        main = self._screens["main"]
        analysis = self._screens["analysis"]
        peep = self._screens["peep"]
        trends = self._screens["trends"]
        candidates = [
            main.waves.btn_event,
            *analysis.event_buttons,
            *peep.event_buttons,
            trends.bottom.btn_marker,
        ]
        self._marker_buttons = [button for button in candidates if button is not None]
        for button in self._marker_buttons:
            button.clicked.connect(self._open_event_marker_dialog)

    def _open_event_marker_dialog(self):
        service = self._container.marker_service
        lifecycle = self._container.study_lifecycle
        if (
            service is None
            or lifecycle is None
            or lifecycle.status not in {StudyStatus.RUNNING, StudyStatus.PAUSED}
        ):
            QMessageBox.warning(self, t("study_action_error_title"), t("marker_unavailable"))
            return
        # Persist the exact button-press moment before the operator chooses a type.
        # "Other" is the safe initial classification and remains valid if the
        # chooser is closed without a selection.
        try:
            marker = service.create("operator_note", "", service.default_author)
        except EventMarkerError:
            QMessageBox.warning(self, t("study_action_error_title"), t("marker_unavailable"))
            return
        service_screen = self._screens.get("service")
        if isinstance(service_screen, ServiceInfoScreen):
            service_screen.refresh()
        dialog = EventMarkerDialog(
            marker.position_seconds,
            service.default_author,
            correction=marker,
            parent=self,
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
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
        if isinstance(service_screen, ServiceInfoScreen):
            service_screen.refresh()

    def _toggle_study(self):
        lifecycle = self._container.study_lifecycle
        controller = self._container.monitoring_controller
        if lifecycle is None:
            return
        try:
            if lifecycle.status in {
                None, StudyStatus.DRAFT, StudyStatus.COMPLETED, StudyStatus.FAILED,
            }:
                self._prepare_study_for_immediate_start()
            if lifecycle.status is StudyStatus.READY:
                controller.start() if controller is not None else lifecycle.start()
            elif lifecycle.status is StudyStatus.PAUSED:
                controller.resume() if controller is not None else lifecycle.resume()
            elif lifecycle.status is StudyStatus.RUNNING:
                dialog = QMessageBox(
                    QMessageBox.Question,
                    t("study_stop_title"),
                    t("study_stop_confirm"),
                    QMessageBox.Yes | QMessageBox.No,
                    self,
                )
                dialog.setDefaultButton(QMessageBox.No)
                dialog.button(QMessageBox.Yes).setText(t("common_yes"))
                dialog.button(QMessageBox.No).setText(t("common_no"))
                answer = dialog.exec()
                if answer == QMessageBox.Yes:
                    controller.stop() if controller is not None else lifecycle.stop()
            else:
                QMessageBox.warning(
                    self, t("study_action_error_title"), t("study_prepare_first")
                )
        except ElectrodeQualityBlockedError:
            QMessageBox.warning(
                self, t("study_action_error_title"), t("study_contact_quality_blocked")
            )
        except StudyLifecycleError:
            QMessageBox.warning(
                self, t("study_action_error_title"), t("study_invalid_transition")
            )
        self._sync_study_controls()
        self._update_breathing_result()

    def _prepare_study_for_immediate_start(self) -> None:
        lifecycle = self._container.study_lifecycle
        if lifecycle is None:
            raise StudyLifecycleError("study lifecycle is unavailable")
        if lifecycle.selected_patient_id is None:
            patient_service = self._container.patient_service
            if patient_service is None:
                raise StudyLifecycleError("patient service is unavailable")
            patient = patient_service.ensure_automatic_patient()
            lifecycle.select_patient(patient.id)
        if lifecycle.status in {None, StudyStatus.COMPLETED, StudyStatus.FAILED}:
            lifecycle.create_study()
        if lifecycle.status is StudyStatus.DRAFT:
            lifecycle.prepare()

    def _sync_study_controls(self):
        lifecycle = self._container.study_lifecycle
        status = lifecycle.status if lifecycle is not None else None
        running = status is StudyStatus.RUNNING
        enabled = lifecycle is not None
        playback_active = (
            self._container.playback_service is not None
            and self._container.playback_service.snapshot.active
        )
        if playback_active:
            enabled = False
        for button in getattr(self, "_study_buttons", ()):
            button.setEnabled(enabled)
            button.setText(t("btn_stop") if running else t("btn_start"))
            if running:
                button.setStyleSheet(stop_button_style())
            else:
                button.setStyleSheet(start_button_style())
        main = self._screens.get("main")
        if isinstance(main, MainScreen):
            main.left.sync_start(running)
        for button in getattr(self, "_marker_buttons", ()):
            button.setEnabled(
                status in {StudyStatus.RUNNING, StudyStatus.PAUSED}
                and not playback_active
            )
        analysis = self._screens.get("analysis")
        if isinstance(analysis, AnalysisScreen):
            analysis.sync_start(running)

    def _on_study_changed(self, _event):
        self._session_timers.refresh()
        self._sync_study_controls()
        self._sync_patient_banner()
        patient = self._screens.get("patient")
        if isinstance(patient, PatientScreen):
            patient.refresh_history()

    def _show_counter_alarms(self, eit_active: bool, es_active: bool) -> None:
        self._counter_alarm_keys = tuple(key for active, key in (
            (eit_active, "hdr_eit_duration_alarm"),
            (es_active, "hdr_electrode_usage_alarm"),
        ) if active)
        self.header.set_alarm(bool(self._counter_alarm_keys), text_keys=self._counter_alarm_keys)
        self._sync_alarm_dialog()

    def _sync_alarm_dialog(self) -> None:
        active = set(self._counter_alarm_keys)
        if self.header.pathological_breathing:
            active.add(self._breathing_result.breathing_class)
        new_alarms = active - self._active_alarm_ids
        self._active_alarm_ids = frozenset(active)
        if not active or not self._alarm_dialog_enabled:
            if self._alarm_dialog is not None:
                self._alarm_dialog.close()
            return
        if self._alarm_dialog is None and new_alarms:
            self._alarm_dialog = AlarmDialog(self)
        if self._alarm_dialog is not None and (new_alarms or self._alarm_dialog.isVisible()):
            self._retranslate_alarm_dialog()
            if new_alarms:
                self._alarm_dialog.show()

    def _retranslate_alarm_dialog(self, _language=None) -> None:
        dialog = self._alarm_dialog
        if dialog is None:
            return
        messages = [t(key) for key in self._counter_alarm_keys]
        if self.header.pathological_breathing:
            messages.append(breathing_result_text(self._breathing_result))
        dialog.set_message("\n".join(messages))

    def _apply_alarm_and_breathing_settings(self, settings: AcquisitionSettings) -> None:
        self._session_timers.set_limits(
            settings.eit_duration_limit_minutes, settings.electrode_usage_limit_minutes,
        )
        self._apply_patient_tilt(settings.patient_tilt_degrees)
        self._update_breathing_result()

    def _apply_patient_tilt(self, degrees: int) -> None:
        self._screens["peep"].set_patient_tilt(degrees)
        self._screens["debug"].set_patient_tilt(degrees)

    def _set_breathing_identification_enabled(self, enabled: bool) -> None:
        if enabled == self._breathing_identification_enabled:
            return
        self._breathing_identification_enabled = enabled
        if enabled:
            self._breathing_timer.start()
            self._update_breathing_result()
        else:
            self._breathing_timer.stop()
            self._breathing_request = None
            self._show_breathing_result(None)

    def _update_breathing_result(self) -> None:
        service = self._container.breathing_classification
        if service is None or not self._breathing_identification_enabled:
            return
        monitoring = self._container.monitoring
        signal = (
            monitoring.read_breathing_signal(contiguous=True)
            if service.requires_contiguous_signal else monitoring.read_breathing_signal()
        )
        live = monitoring.is_running and not monitoring.read_only
        if signal is None:
            self._breathing_request = None
            self._show_breathing_result(
                None, identifying=live and monitoring.awaiting_breathing_signal,
            )
            return
        context = (monitoring.breathing_signal_revision, service.classifier_revision)
        previous = self._breathing_request
        if previous is None or previous[:2] != context:
            self._breathing_request = None
            self._show_breathing_result(None, identifying=live)
        request = (*context, signal[-1])
        if self._breathing_job is None and request != self._breathing_request:
            self._breathing_request = request
            future = self._breathing_executor.submit(service.classify, *signal)
            self._breathing_job = (request, future)
            self._breathing_done_timer.start()

    def _poll_breathing_result(self) -> None:
        request, future = self._breathing_job
        if not future.done():
            return
        self._breathing_job = None
        self._breathing_done_timer.stop()
        monitoring = self._container.monitoring
        service = self._container.breathing_classification
        context = (monitoring.breathing_signal_revision, service.classifier_revision)
        if request != self._breathing_request or request[:2] != context:
            self._update_breathing_result()
            return
        signal = (
            monitoring.read_breathing_signal(contiguous=True)
            if service.requires_contiguous_signal else monitoring.read_breathing_signal()
        )
        if signal is None:
            self._update_breathing_result()
            return
        try:
            result = future.result()
        except Exception as exc:
            technical_event(
                _logger, logging.ERROR, "breathing.classification_failed",
                error_type=type(exc).__name__,
            )
            self._show_breathing_result(None)
            return
        live = monitoring.is_running and not monitoring.read_only
        identifying = live and result.reason in _BREATHING_INSUFFICIENT_REASONS
        published = self._breathing_result
        if (
            live and published is not None
            and published.reason not in _BREATHING_INSUFFICIENT_REASONS
            and result.breathing_class != published.breathing_class
        ):
            candidate_class, count = self._breathing_candidate or (None, 0)
            count = count + 1 if candidate_class == result.breathing_class else 1
            self._breathing_candidate = (result.breathing_class, count)
            if count < _BREATHING_CHANGE_CONFIRMATIONS:
                return
        self._show_breathing_result(result, identifying=identifying)

    def _show_breathing_result(
        self, result: BreathingClassificationResult | None, *, identifying: bool = False,
    ) -> None:
        self._breathing_result = result
        self._breathing_candidate = None
        self.header.set_breathing_result(result, identifying=identifying)
        self._screens["analysis"].set_breathing_result(result, identifying=identifying)
        self._sync_alarm_dialog()

    def _on_playback_changed(self, _event):
        active = (
            self._container.playback_service is not None
            and self._container.playback_service.snapshot.active
        )
        self.header.set_playback_mode(active)
        self._playback_bar.sync()
        self._sync_study_controls()
        self._sync_patient_banner()

    def _sync_patient_banner(self) -> None:
        container = self._container
        repositories = container.repositories
        lifecycle = container.study_lifecycle
        patient_id = lifecycle.selected_patient_id if lifecycle is not None else None
        playback = container.playback_service.snapshot if container.playback_service is not None else None
        if playback is not None and playback.active:
            study_id = playback.study_id
            study = repositories.studies.get(study_id) if repositories is not None and study_id else None
            patient_id = study.patient_id if study is not None else None
        patient = repositories.patients.get(patient_id) if repositories is not None and patient_id else None
        self._screens["main"].set_patient(patient)

    def _restore_selected_patient(self):
        lifecycle = self._container.study_lifecycle
        repositories = self._container.repositories
        if lifecycle is None or repositories is None or lifecycle.selected_patient_id is None:
            return
        patient = repositories.patients.get(lifecycle.selected_patient_id)
        screen = self._screens.get("patient")
        if patient is not None and isinstance(screen, PatientScreen):
            screen.load_patient(patient)

    def closeEvent(self, event):
        patient_screen = self._screens.get("patient")
        if (
            isinstance(patient_screen, PatientScreen)
            and not patient_screen.confirm_discard_changes()
        ):
            event.ignore()
            return
        self._breathing_timer.stop()
        self._breathing_done_timer.stop()
        self._breathing_executor.shutdown(wait=False, cancel_futures=True)
        if self._owns_container:
            self._container.shutdown()
        if hasattr(self, "_unsubscribe_study"):
            self._unsubscribe_study()
        if hasattr(self, "_unsubscribe_playback"):
            self._unsubscribe_playback()
        if hasattr(self, "_unsubscribe_interface_settings"):
            self._unsubscribe_interface_settings()
        if self._unsubscribe_eit_settings is not None:
            self._unsubscribe_eit_settings()
        if self._alarm_dialog is not None:
            self._alarm_dialog.close()
        self._session_timers.alarms_changed.disconnect(self._show_counter_alarms)
        super().closeEvent(event)
