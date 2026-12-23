"""PEEP tabs for Silent Spaces, pixel compliance, RVD and the EELI method."""

from PySide6.QtWidgets import QHBoxLayout, QPushButton, QStackedWidget, QVBoxLayout, QWidget

from ..application import (
    DEFAULT_DISPLAY_DECIMAL_PLACES,
    EngineeringSettings,
    EngineeringSettingsService,
)
from ..data_sources.peep_demo import load_peep_demo
from ..i18n import i18n, t
from ..session_timers import SessionTimers
from ..styles import C
from .analysis_screen import PAINT_MS, PeepTab, _TAB_ACTIVE_STYLE, _TAB_IDLE_STYLE
from .base_screen import LiveScreen
from .peep_compliance_tab import PeepComplianceTab
from .peep_eeli_tab import PeepEeliTab
from .peep_rvd_tab import PeepRvdTab, RvdMode


RVD_MODE = RvdMode.DEMO


class PeepScreen(LiveScreen):
    """Refresh the selected PEEP view from its configured source."""

    def __init__(
        self,
        monitoring,
        parent=None,
        *,
        engineering_settings: EngineeringSettingsService | None = None,
    ):
        super().__init__(parent)
        self._monitoring = monitoring
        self._analysis_interval_seconds = 15.0
        self._display_decimal_places = DEFAULT_DISPLAY_DECIMAL_PLACES

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._tab_bar = QWidget()
        self._tab_bar.setStyleSheet(f"background:{C['bg_header']};")
        tabs = QHBoxLayout(self._tab_bar)
        tabs.setContentsMargins(0, 0, 0, 0)
        tabs.setSpacing(2)
        layout.addWidget(self._tab_bar)

        self._stack = QStackedWidget()
        self._tab = PeepTab()
        demo_data = load_peep_demo()
        self._compliance_tab = PeepComplianceTab(data=demo_data)
        self._rvd_mode = RVD_MODE
        self._rvd_tab = PeepRvdTab(mode=self._rvd_mode)
        self._eeli_tab = PeepEeliTab(demo_data)
        self._tabs = (
            (self._tab, "peep_silent_spaces", "peep.silent_spaces_tab"),
            (self._compliance_tab, "peep_pixel_compliance", "peep.compliance_tab"),
            (self._rvd_tab, "peep_rvd_tab", "peep.rvd_tab"),
            (self._eeli_tab, "peep_eeli_tab", "peep.eeli_tab"),
        )
        self._tab_buttons = {}
        for page, _, _ in self._tabs:
            self._stack.addWidget(page)
            button = QPushButton()
            button.setCheckable(True)
            button.setMinimumHeight(52)
            button.clicked.connect(lambda checked=False, target=page: self._switch_tab(target))
            tabs.addWidget(button, 1)
            self._tab_buttons[page] = button
        layout.addWidget(self._stack, 1)
        self._switch_tab(self._tab)

        self.btn_start = self._tab.btn_start
        self.event_buttons = (self._tab.btn_event,)

        self._unsubscribe_engineering = None
        if engineering_settings is not None:
            self._unsubscribe_engineering = engineering_settings.subscribe(
                self._apply_engineering_settings
            )
            self._apply_engineering_settings(engineering_settings.current)

        self.start_refresh(PAINT_MS)

        timers = SessionTimers.instance(self)
        timers.updated.connect(self._tab.set_counters)
        self._tab.set_counters(*timers.values())
        i18n.language_changed.connect(self.retranslate)
        self.retranslate()

    def set_patient_tilt(self, degrees: int) -> None:
        self._tab.map_widget.set_patient_tilt(degrees)
        self._rvd_tab.set_patient_tilt(degrees)

    def retranslate(self) -> None:
        for page, title_key, _ in self._tabs:
            self._tab_buttons[page].setText(t(title_key))
            page.retranslate()

    def _switch_tab(self, page: QWidget) -> None:
        self._stack.setCurrentWidget(page)
        for tab, button in self._tab_buttons.items():
            active = tab is page
            button.setChecked(active)
            button.setStyleSheet(_TAB_ACTIVE_STYLE if active else _TAB_IDLE_STYLE)
        if self.isVisible():
            self._on_paint()

    def _apply_engineering_settings(self, settings: EngineeringSettings) -> None:
        self._display_decimal_places = settings.display_decimal_places
        self._analysis_interval_seconds = float(
            settings.peep_analysis_interval_seconds
        )
        self._tab.set_section_profile(
            getattr(self._monitoring, "section_profile", settings.section_profile)
        )
        visible = settings.is_element_visible
        self._tab.set_map_visibility(
            silent=visible("peep.map"),
            legend=visible("peep.legend"),
        )
        self._tab.set_cov_hom_visible(visible("peep.cov_hom"))
        for box in (self._tab.bx_fls, self._tab.bx_dss, self._tab.bx_nss,
                    self._tab.bx_cov_v, self._tab.bx_cov_h):
            box.setVisible(visible("peep.metrics"))
        self._tab._bar.setVisible(visible("peep.controls"))
        for page in (self._compliance_tab, self._rvd_tab, self._eeli_tab):
            page.set_decimal_places(settings.display_decimal_places)
            page.apply_visibility(visible)

        pages = [page for page, _, key in self._tabs if visible(key)]
        show_tabs = len(pages) > 1 and visible("peep.tabs")
        for page, button in self._tab_buttons.items():
            button.setVisible(page in pages)
        self._tab_bar.setVisible(show_tabs)
        self._stack.setVisible(bool(pages))
        if pages and (not show_tabs or self._stack.currentWidget() not in pages):
            self._switch_tab(pages[0])

    def _on_paint(self) -> None:
        if self._stack.isHidden():
            return
        page = self._stack.currentWidget()
        if page is self._rvd_tab and self._rvd_mode is RvdMode.REAL:
            profile, result = self._monitoring.read_rvd()
            self._rvd_tab.update_result(profile, result)
            return
        if page is not self._tab:
            return
        active_profile = getattr(self._monitoring, "section_profile", None)
        if active_profile is not None:
            self._tab.set_section_profile(active_profile)
        if hasattr(self._monitoring, "read_view"):
            view = self._monitoring.read_view(self._analysis_interval_seconds)
            snapshot, waveforms = view.snapshot, view.waveforms
        else:
            snapshot = self._monitoring.snapshot
            waveforms = self._monitoring.get_waveforms(
                self._analysis_interval_seconds
            )
        self._tab.update_data(snapshot, waveforms, decimal_places=self._display_decimal_places)

    def sync_start(self, running: bool) -> None:
        self._tab.sync_start(running)

    def closeEvent(self, event) -> None:
        if self._unsubscribe_engineering is not None:
            self._unsubscribe_engineering()
            self._unsubscribe_engineering = None
        super().closeEvent(event)
