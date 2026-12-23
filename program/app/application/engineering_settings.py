"""Persistent engineering-mode settings shared by UI and calculations."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import asdict, dataclass, field, replace

from .events import ApplicationEvent, EventBus, EventType
from .ports import SettingsRepository
from ..reconstruction.geometry import GeometryProfile, geometry_profile


ENGINEERING_SETTINGS_KEY = "engineering_settings"
INTERFACE_ELEMENTS_VERSION = 35
WORK_MODES = ("adult", "infant", "ventilation")
MIN_ROI_COUNT = 2
MAX_ROI_COUNT = 20
DEFAULT_ROI_COUNT = 8
PEAK_DETECTION_METHODS = ("mad_mean", "derivative", "legacy")
DEFAULT_PEAK_DETECTION_METHOD = "mad_mean"
BREATHING_IDENTIFICATION_METHODS = ("model", "spectral", "neonatal")
DEFAULT_BREATHING_IDENTIFICATION_METHOD = "neonatal"
DEFAULT_BREATHING_IDENTIFICATION_ENABLED = True
MIN_GRAPH_DISPLAY_PERIOD_SECONDS = 10
MAX_GRAPH_DISPLAY_PERIOD_SECONDS = 120
DEFAULT_GRAPH_DISPLAY_PERIOD_SECONDS = 60
DEFAULT_APPLICATION_BACKGROUND_COLOR = "#0d1117"
TREND_POINT_MODES = ("interval", "breath_cycle")
DEFAULT_TREND_POINT_MODE = "interval"
TREND_DOWNSAMPLING_MODES = ("none", "manual_adult", "manual_infant")
DEFAULT_TREND_DOWNSAMPLING_MODE = "manual_adult"
TREND_CHART_MODES = ("bars", "lines")
DEFAULT_TREND_CHART_MODE = "bars"
MIN_DISPLAY_DECIMAL_PLACES = 0
MAX_DISPLAY_DECIMAL_PLACES = 3
DEFAULT_DISPLAY_DECIMAL_PLACES = 0
BASE_TREND_METRIC_CODES = (
    "eeli_au", "eili_au", "tvi_au", "mli_au", "mvi_au_per_min", "rr_bpm",
    "right_left_ratio", "ventral_dorsal_ratio", "right_percent", "left_percent",
)
SUPPORTED_TREND_METRIC_CODES = BASE_TREND_METRIC_CODES + tuple(
    code
    for index in range(1, MAX_ROI_COUNT + 1)
    for code in (f"roi_{index}_tvi_au", f"roi_{index}_percent")
)
AERATION_METRIC_CODES = ("total_percent",) + SUPPORTED_TREND_METRIC_CODES
MIN_PEEP_SILENT_THRESHOLD_PERCENT = 1
MAX_PEEP_SILENT_THRESHOLD_PERCENT = 30
DEFAULT_PEEP_SILENT_THRESHOLD_PERCENT = 10
MIN_PEEP_ANALYSIS_INTERVAL_SECONDS = 5
MAX_PEEP_ANALYSIS_INTERVAL_SECONDS = 60
DEFAULT_PEEP_ANALYSIS_INTERVAL_SECONDS = 15
INTERFACE_TABS = (
    "main",
    "express_monitoring",
    "patient",
    "trends",
    "analysis",
    "peep",
    "eit_settings",
    "reports",
    "export",
    "service",
    "system",
    "debug",
)
REQUIRED_INTERFACE_TABS = ("main", "system")
PATIENT_CARD_SECTIONS = ("patient.personal", "patient.measurements", "patient.identifiers")
EIT_PRESENTATION_ELEMENTS = (
    "eit_settings.trend_chart_mode", "eit_settings.background_color", "eit_settings.waveform_fill",
)
PEEP_TAB_ELEMENTS = (
    "peep.tabs", "peep.silent_spaces_tab", "peep.compliance_tab",
    "peep.demo_impedance", "peep.demo_pressure", "peep.demo_metrics",
    "peep.demo_titration", "peep.demo_collapse_map", "peep.demo_ventilation_map",
    "peep.demo_dynamic_map", "peep.demo_distribution",
)
PEEP_RVD_ELEMENTS = (
    "peep.rvd_tab", "peep.rvd_map", "peep.rvd_curves", "peep.rvd_metrics", "peep.rvd_regions",
)
PEEP_EELI_ELEMENTS = (
    "peep.eeli_tab", "peep.eeli_summary", "peep.eeli_curves", "peep.eeli_metrics",
)
PEEP_DEMO_RESULT_ELEMENTS = ("peep.demo_summary", "peep.eeli_impedance", "peep.eeli_pressure")
PEEP_COMPARISON_ELEMENTS = (
    "peep.comparison", "peep.compare_selectors", "peep.compare_aeration", "peep.compare_pressure",
    "peep.compare_reference_map", "peep.compare_selected_map", "peep.compare_change_map",
    "peep.compare_dynamic_map", "peep.compare_metrics",
)

INTERFACE_ELEMENTS: dict[str, tuple[str, ...]] = {
    "main": (
        "main.quality", "main.lung_map", "main.total", "main.regional",
        "main.rl", "main.vd", "main.tvi", "main.eeli", "main.eili", "main.mvi",
        "main.global_waveform", "main.regional_waveforms",
        "main.velocity", "main.respiratory_rate", "main.trends", "main.controls",
        "main.breathing_type", "main.alarm", "main.live_mode_icon", "main.alarm_dialog",
    ),
    "express_monitoring": (
        "express_monitoring.lung_map",
        "express_monitoring.plethysmogram",
        "express_monitoring.metrics",
        "express_monitoring.left_right_ratio",
    ),
    "patient": (
        "patient.card", *PATIENT_CARD_SECTIONS, "patient.clinical", "patient.history", "patient.controls",
    ),
    "trends": (
        "trends.tabs", "trends.period", "trends.charts", "trends.controls",
    ),
    "analysis": (
        "analysis.tabs", "analysis.lung_map", "analysis.metrics",
        "analysis.waveforms", "analysis.classification", "analysis.controls",
        "analysis.breathing_tab", "analysis.breathing_waveform",
        "analysis.breathing_rate",
    ),
    "peep": (
        "peep.map", "peep.legend", "peep.cov_hom",
        "peep.metrics", "peep.controls", *PEEP_TAB_ELEMENTS, *PEEP_RVD_ELEMENTS,
        *PEEP_EELI_ELEMENTS, *PEEP_DEMO_RESULT_ELEMENTS, *PEEP_COMPARISON_ELEMENTS,
    ),
    "eit_settings": (
        "eit_settings.acquisition", "eit_settings.visualization",
        "eit_settings.pathology", "eit_settings.breathing_types",
        "eit_settings.breathing_model_algorithm", "eit_settings.diagnosis",
        "eit_settings.duration_limit", "eit_settings.electrode_usage_limit",
        "eit_settings.patient_tilt", *EIT_PRESENTATION_ELEMENTS,
        "eit_settings.controls",
    ),
    "reports": (
        "reports.saved", "reports.form", "reports.preview", "reports.controls",
        "reports.pdf_download",
        "reports.trend_charts", "reports.trend_table", "reports.kind_selector",
    ),
    "export": (
        "export.format", "export.categories", "export.history",
        "export.summary", "export.controls",
    ),
    "service": (
        "service.title", "service.filters", "service.events", "service.controls",
        "service.adverse_tab",
    ),
    "system": (
        "system.title", "system.information", "system.requirements", "system.eit_measurement_pattern",
        "system.display_rounding", "system.breathing_identification",
        "system.section_load_ct",
    ),
    "debug": (
        "debug.duration", "debug.diagram", "debug.chart",
        "debug.status", "debug.controls",
    ),
}
ALL_INTERFACE_ELEMENTS = tuple(
    element
    for tab in INTERFACE_TABS
    for element in INTERFACE_ELEMENTS[tab]
)


@dataclass(frozen=True, slots=True)
class EngineeringSettings:
    work_modes: tuple[str, ...] = ("adult",)
    roi_count: int = DEFAULT_ROI_COUNT
    peak_detection_method: str = DEFAULT_PEAK_DETECTION_METHOD
    visible_tabs: tuple[str, ...] = INTERFACE_TABS
    show_main_trends: bool = True
    show_main_tvi: bool = True
    visible_elements: tuple[str, ...] = ALL_INTERFACE_ELEMENTS
    graph_display_period_seconds: int = DEFAULT_GRAPH_DISPLAY_PERIOD_SECONDS
    trend_point_mode: str = DEFAULT_TREND_POINT_MODE
    trend_downsampling_mode: str = DEFAULT_TREND_DOWNSAMPLING_MODE
    peep_silent_threshold_percent: int = DEFAULT_PEEP_SILENT_THRESHOLD_PERCENT
    peep_analysis_interval_seconds: int = DEFAULT_PEEP_ANALYSIS_INTERVAL_SECONDS
    peep_gravity_angle_degrees: int = 0
    section_profile: GeometryProfile = field(
        default_factory=lambda: geometry_profile("adult_ellipse")
    )
    custom_section_profiles: tuple[GeometryProfile, ...] = ()
    trend_chart_mode: str = DEFAULT_TREND_CHART_MODE
    breathing_identification_method: str = DEFAULT_BREATHING_IDENTIFICATION_METHOD
    application_background_color: str = DEFAULT_APPLICATION_BACKGROUND_COLOR
    waveform_fill_enabled: bool = True
    display_decimal_places: int = DEFAULT_DISPLAY_DECIMAL_PLACES
    hidden_trend_metrics: tuple[str, ...] = ()
    hidden_aeration_metrics: tuple[str, ...] = ()
    breathing_identification_enabled: bool = DEFAULT_BREATHING_IDENTIFICATION_ENABLED

    def __post_init__(self) -> None:
        normalized = tuple(dict.fromkeys(self.work_modes))
        if not normalized:
            raise ValueError("at least one work mode must be enabled")
        if any(mode not in WORK_MODES for mode in normalized):
            raise ValueError("unsupported work mode")
        if normalized != self.work_modes:
            raise ValueError("work modes must be unique")
        if (
            isinstance(self.roi_count, bool)
            or not isinstance(self.roi_count, int)
            or not MIN_ROI_COUNT <= self.roi_count <= MAX_ROI_COUNT
            or self.roi_count % 2
        ):
            raise ValueError("roi_count must be an even integer from 2 to 20")
        if self.peak_detection_method not in PEAK_DETECTION_METHODS:
            raise ValueError("unsupported peak_detection_method")
        if self.breathing_identification_method not in BREATHING_IDENTIFICATION_METHODS:
            raise ValueError("unsupported breathing_identification_method")
        if not isinstance(self.breathing_identification_enabled, bool):
            raise ValueError("breathing_identification_enabled must be a boolean")
        if (
            not isinstance(self.application_background_color, str)
            or re.fullmatch(r"#[0-9a-fA-F]{6}", self.application_background_color) is None
        ):
            raise ValueError("application_background_color must use #RRGGBB format")
        object.__setattr__(
            self, "application_background_color", self.application_background_color.lower()
        )
        if not isinstance(self.waveform_fill_enabled, bool):
            raise ValueError("waveform_fill_enabled must be a boolean")
        if self.trend_point_mode not in TREND_POINT_MODES:
            raise ValueError("unsupported trend_point_mode")
        if self.trend_downsampling_mode not in TREND_DOWNSAMPLING_MODES:
            raise ValueError("unsupported trend_downsampling_mode")
        if self.trend_chart_mode not in TREND_CHART_MODES:
            raise ValueError("unsupported trend_chart_mode")
        if (
            isinstance(self.display_decimal_places, bool)
            or not isinstance(self.display_decimal_places, int)
            or not MIN_DISPLAY_DECIMAL_PLACES
            <= self.display_decimal_places
            <= MAX_DISPLAY_DECIMAL_PLACES
        ):
            raise ValueError("display_decimal_places must be an integer from 0 to 3")
        normalized_hidden_metrics = tuple(dict.fromkeys(self.hidden_trend_metrics))
        if normalized_hidden_metrics != self.hidden_trend_metrics:
            raise ValueError("hidden_trend_metrics must be unique")
        if any(
            not isinstance(code, str) or code not in SUPPORTED_TREND_METRIC_CODES
            for code in normalized_hidden_metrics
        ):
            raise ValueError("unsupported hidden trend metric")
        normalized_hidden_aeration = tuple(
            dict.fromkeys(self.hidden_aeration_metrics)
        )
        if normalized_hidden_aeration != self.hidden_aeration_metrics:
            raise ValueError("hidden_aeration_metrics must be unique")
        if any(
            not isinstance(code, str) or code not in AERATION_METRIC_CODES
            for code in normalized_hidden_aeration
        ):
            raise ValueError("unsupported hidden aeration metric")
        if (
            isinstance(self.peep_silent_threshold_percent, bool)
            or not isinstance(self.peep_silent_threshold_percent, int)
            or not MIN_PEEP_SILENT_THRESHOLD_PERCENT
            <= self.peep_silent_threshold_percent
            <= MAX_PEEP_SILENT_THRESHOLD_PERCENT
        ):
            raise ValueError("PEEP silent-space threshold must be an integer from 1 to 30")
        if (
            isinstance(self.peep_analysis_interval_seconds, bool)
            or not isinstance(self.peep_analysis_interval_seconds, int)
            or not MIN_PEEP_ANALYSIS_INTERVAL_SECONDS
            <= self.peep_analysis_interval_seconds
            <= MAX_PEEP_ANALYSIS_INTERVAL_SECONDS
        ):
            raise ValueError("PEEP analysis interval must be an integer from 5 to 60")
        if (
            isinstance(self.peep_gravity_angle_degrees, bool)
            or not isinstance(self.peep_gravity_angle_degrees, int)
            or not -180 <= self.peep_gravity_angle_degrees <= 180
        ):
            raise ValueError("PEEP gravity angle must be an integer from -180 to 180")
        if not isinstance(self.section_profile, GeometryProfile):
            raise ValueError("section_profile must be a GeometryProfile")
        if any(
            not isinstance(profile, GeometryProfile)
            for profile in self.custom_section_profiles
        ):
            raise ValueError("custom_section_profiles must contain GeometryProfile values")
        profile_ids = tuple(
            profile.profile_id for profile in self.custom_section_profiles
        )
        if len(profile_ids) != len(set(profile_ids)):
            raise ValueError("custom section profile ids must be unique")
        if (
            isinstance(self.graph_display_period_seconds, bool)
            or not isinstance(self.graph_display_period_seconds, int)
            or not MIN_GRAPH_DISPLAY_PERIOD_SECONDS
            <= self.graph_display_period_seconds
            <= MAX_GRAPH_DISPLAY_PERIOD_SECONDS
        ):
            raise ValueError("graph_display_period_seconds must be an integer from 10 to 120")
        normalized_tabs = tuple(dict.fromkeys(self.visible_tabs))
        if normalized_tabs != self.visible_tabs:
            raise ValueError("visible_tabs must be unique")
        if any(tab not in INTERFACE_TABS for tab in normalized_tabs):
            raise ValueError("unsupported interface tab")
        if any(tab not in normalized_tabs for tab in REQUIRED_INTERFACE_TABS):
            raise ValueError("main and system tabs must remain visible")
        if not isinstance(self.show_main_trends, bool):
            raise ValueError("show_main_trends must be a boolean")
        if not isinstance(self.show_main_tvi, bool):
            raise ValueError("show_main_tvi must be a boolean")
        requested_elements = self.visible_elements
        normalized_elements = tuple(dict.fromkeys(requested_elements))
        if normalized_elements != requested_elements:
            raise ValueError("visible_elements must be unique")
        if any(element not in ALL_INTERFACE_ELEMENTS for element in normalized_elements):
            raise ValueError("unsupported interface element")
        # Preserve the two legacy flags while callers migrate to visible_elements.
        if not self.show_main_trends:
            normalized_elements = tuple(
                element for element in normalized_elements if element != "main.trends"
            )
        if not self.show_main_tvi:
            normalized_elements = tuple(
                element for element in normalized_elements if element != "main.tvi"
            )
        object.__setattr__(self, "visible_elements", normalized_elements)

    def to_payload(self) -> dict[str, object]:
        return {
            "work_modes": list(self.work_modes),
            "roi_count": self.roi_count,
            "peak_detection_method": self.peak_detection_method,
            "breathing_identification_method": self.breathing_identification_method,
            "breathing_identification_enabled": self.breathing_identification_enabled,
            "application_background_color": self.application_background_color,
            "waveform_fill_enabled": self.waveform_fill_enabled,
            "visible_tabs": list(self.visible_tabs),
            "show_main_trends": self.show_main_trends,
            "show_main_tvi": self.show_main_tvi,
            "visible_elements": list(self.visible_elements),
            "interface_elements_version": INTERFACE_ELEMENTS_VERSION,
            "graph_display_period_seconds": self.graph_display_period_seconds,
            "trend_point_mode": self.trend_point_mode,
            "trend_downsampling_mode": self.trend_downsampling_mode,
            "trend_chart_mode": self.trend_chart_mode,
            "display_decimal_places": self.display_decimal_places,
            "hidden_trend_metrics": list(self.hidden_trend_metrics),
            "hidden_aeration_metrics": list(self.hidden_aeration_metrics),
            "peep_silent_threshold_percent": self.peep_silent_threshold_percent,
            "peep_analysis_interval_seconds": self.peep_analysis_interval_seconds,
            "peep_gravity_angle_degrees": self.peep_gravity_angle_degrees,
            "section_profile": self.section_profile.to_dict(),
            "custom_section_profiles": [
                profile.to_dict() for profile in self.custom_section_profiles
            ],
        }

    @classmethod
    def from_payload(cls, payload: object) -> "EngineeringSettings":
        if not isinstance(payload, dict):
            raise ValueError("stored engineering settings must be an object")
        modes = payload.get("work_modes", ["adult"])
        if not isinstance(modes, list) or not all(isinstance(item, str) for item in modes):
            raise ValueError("stored work_modes must be a string list")
        visible_tabs = payload.get("visible_tabs", list(INTERFACE_TABS))
        if not isinstance(visible_tabs, list) or not all(
            isinstance(item, str) for item in visible_tabs
        ):
            raise ValueError("stored visible_tabs must be a string list")
        visible_elements = payload.get("visible_elements")
        if visible_elements is None:
            visible_elements = list(ALL_INTERFACE_ELEMENTS)
            if not payload.get("show_main_trends", True):
                visible_elements.remove("main.trends")
            if not payload.get("show_main_tvi", True):
                visible_elements.remove("main.tvi")
        if not isinstance(visible_elements, list) or not all(
            isinstance(item, str) for item in visible_elements
        ):
            raise ValueError("stored visible_elements must be a string list")
        hidden_trend_metrics = payload.get("hidden_trend_metrics", [])
        if not isinstance(hidden_trend_metrics, list) or not all(
            isinstance(item, str) for item in hidden_trend_metrics
        ):
            raise ValueError("stored hidden_trend_metrics must be a string list")
        hidden_aeration_metrics = payload.get("hidden_aeration_metrics", [])
        if not isinstance(hidden_aeration_metrics, list) or not all(
            isinstance(item, str) for item in hidden_aeration_metrics
        ):
            raise ValueError("stored hidden_aeration_metrics must be a string list")
        legacy_peep_visible = "analysis.peep_tab" in visible_elements
        visible_elements = [
            item for item in visible_elements
            if item not in {
                "analysis.breathing_manual", "analysis.peep_tab",
                "main.timeline", "peep.reconstruction",
            }
        ]
        interface_elements_version = payload.get("interface_elements_version", 1)
        if (
            isinstance(interface_elements_version, bool)
            or not isinstance(interface_elements_version, int)
        ):
            raise ValueError("stored interface_elements_version must be an integer")
        if (
            interface_elements_version < 6
            and "main.mvi" not in visible_elements
        ):
            visible_elements.append("main.mvi")
        if interface_elements_version < 3 and "main.velocity" not in visible_elements:
            visible_elements.append("main.velocity")
        if interface_elements_version < 4:
            legacy_peep_visible = True
        if interface_elements_version < 5 and legacy_peep_visible:
            for element in INTERFACE_ELEMENTS["peep"]:
                if element not in visible_elements:
                    visible_elements.append(element)
            if "peep" not in visible_tabs and "analysis" in visible_tabs:
                analysis_index = visible_tabs.index("analysis")
                visible_tabs.insert(analysis_index + 1, "peep")
        elif interface_elements_version < 5 and "peep" in visible_tabs:
            visible_tabs.remove("peep")
        if interface_elements_version < 6:
            for element in INTERFACE_ELEMENTS["express_monitoring"]:
                if element not in visible_elements:
                    visible_elements.append(element)
            if "express_monitoring" not in visible_tabs:
                main_index = visible_tabs.index("main") if "main" in visible_tabs else -1
                visible_tabs.insert(main_index + 1, "express_monitoring")
        if interface_elements_version < 7 and "system.eit_measurement_pattern" not in visible_elements:
            visible_elements.append("system.eit_measurement_pattern")
        if interface_elements_version < 8 and "main.breathing_type" not in visible_elements:
            visible_elements.append("main.breathing_type")
        if interface_elements_version < 10 and "system.display_rounding" not in visible_elements:
            visible_elements.append("system.display_rounding")
        if interface_elements_version < 11:
            for element in ("main.alarm", "eit_settings.duration_limit"):
                if element not in visible_elements:
                    visible_elements.append(element)
        if (
            interface_elements_version < 12
            and "express_monitoring.left_right_ratio" not in visible_elements
        ):
            visible_elements.append("express_monitoring.left_right_ratio")
        if interface_elements_version < 13 and "peep.legend" not in visible_elements:
            visible_elements.append("peep.legend")
        if (
            interface_elements_version < 14
            and "eit_settings.electrode_usage_limit" not in visible_elements
        ):
            visible_elements.append("eit_settings.electrode_usage_limit")
        if interface_elements_version < 15 and "peep.cov_hom" not in visible_elements:
            visible_elements.append("peep.cov_hom")
        if interface_elements_version < 17:
            visible_elements.extend(
                element for element in PEEP_TAB_ELEMENTS if element not in visible_elements
            )
        if interface_elements_version < 18:
            visible_elements.extend(
                element for element in PEEP_RVD_ELEMENTS if element not in visible_elements
            )
        if interface_elements_version < 19:
            visible_elements.extend(
                element for element in PEEP_EELI_ELEMENTS if element not in visible_elements
            )
        if interface_elements_version < 20:
            visible_elements.extend(
                element for element in PEEP_DEMO_RESULT_ELEMENTS if element not in visible_elements
            )
        if interface_elements_version < 21:
            visible_elements.extend(
                element for element in PEEP_COMPARISON_ELEMENTS if element not in visible_elements
            )
        if interface_elements_version < 22 and "system.breathing_identification" not in visible_elements:
            visible_elements.append("system.breathing_identification")
        if interface_elements_version < 23 and "system.section_load_ct" not in visible_elements:
            visible_elements.append("system.section_load_ct")
        if interface_elements_version < 24 and "reports.pdf_download" not in visible_elements:
            visible_elements.append("reports.pdf_download")
        if interface_elements_version < 25:
            visible_elements.extend(
                element for element in ("reports.trend_charts", "reports.trend_table")
                if element not in visible_elements
            )
        if interface_elements_version < 26 and "main.live_mode_icon" not in visible_elements:
            visible_elements.append("main.live_mode_icon")
        if interface_elements_version < 27 and "eit_settings.patient_tilt" not in visible_elements:
            visible_elements.append("eit_settings.patient_tilt")
        if interface_elements_version < 28:
            new_elements = [
                "analysis.breathing_tab", "analysis.breathing_waveform", "analysis.breathing_rate",
            ]
            visible_elements.extend(element for element in new_elements if element not in visible_elements)
        if interface_elements_version < 29:
            visible_elements.extend(
                element for element in ("main.alarm_dialog", "eit_settings.breathing_types")
                if element not in visible_elements
            )
        if interface_elements_version < 30 and "system.requirements" not in visible_elements:
            visible_elements.append("system.requirements")
        if interface_elements_version < 31:
            visible_elements.extend(
                element for element in PATIENT_CARD_SECTIONS if element not in visible_elements
            )
        if interface_elements_version < 32 and "service.adverse_tab" not in visible_elements:
            visible_elements.append("service.adverse_tab")
        if interface_elements_version < 33 and "reports.kind_selector" not in visible_elements:
            visible_elements.append("reports.kind_selector")
        if interface_elements_version < 34:
            visible_elements.extend(
                element for element in EIT_PRESENTATION_ELEMENTS if element not in visible_elements
            )
        if interface_elements_version < 35 and "eit_settings.breathing_model_algorithm" not in visible_elements:
            visible_elements.append("eit_settings.breathing_model_algorithm")
        section_payload = payload.get("section_profile")
        section_profile = (
            geometry_profile("adult_ellipse")
            if section_payload is None
            else GeometryProfile.from_dict(section_payload)
        )
        custom_payloads = payload.get("custom_section_profiles", [])
        if not isinstance(custom_payloads, list):
            raise ValueError("stored custom_section_profiles must be a list")
        custom_profiles = tuple(
            GeometryProfile.from_dict(item) for item in custom_payloads
        )
        return cls(
            tuple(modes),
            payload.get("roi_count", DEFAULT_ROI_COUNT),
            payload.get("peak_detection_method", DEFAULT_PEAK_DETECTION_METHOD),
            tuple(visible_tabs),
            payload.get("show_main_trends", True),
            payload.get("show_main_tvi", True),
            tuple(visible_elements),
            payload.get(
                "graph_display_period_seconds",
                DEFAULT_GRAPH_DISPLAY_PERIOD_SECONDS,
            ),
            payload.get("trend_point_mode", DEFAULT_TREND_POINT_MODE),
            payload.get(
                "trend_downsampling_mode",
                DEFAULT_TREND_DOWNSAMPLING_MODE,
            ),
            payload.get(
                "peep_silent_threshold_percent",
                DEFAULT_PEEP_SILENT_THRESHOLD_PERCENT,
            ),
            payload.get(
                "peep_analysis_interval_seconds",
                DEFAULT_PEEP_ANALYSIS_INTERVAL_SECONDS,
            ),
            payload.get("peep_gravity_angle_degrees", 0),
            section_profile,
            custom_profiles,
            payload.get("trend_chart_mode", DEFAULT_TREND_CHART_MODE),
            payload.get(
                "breathing_identification_method",
                DEFAULT_BREATHING_IDENTIFICATION_METHOD,
            ),
            payload.get(
                "application_background_color",
                DEFAULT_APPLICATION_BACKGROUND_COLOR,
            ),
            payload.get("waveform_fill_enabled", True),
            payload.get(
                "display_decimal_places",
                payload.get("trend_decimal_places", DEFAULT_DISPLAY_DECIMAL_PLACES),
            ),
            tuple(hidden_trend_metrics),
            tuple(hidden_aeration_metrics),
            breathing_identification_enabled=payload.get(
                "breathing_identification_enabled", DEFAULT_BREATHING_IDENTIFICATION_ENABLED,
            ),
        )

    def is_element_visible(self, element: str) -> bool:
        return element in self.visible_elements

    def is_trend_metric_visible(self, code: str) -> bool:
        return code not in self.hidden_trend_metrics

    def is_aeration_metric_visible(self, code: str) -> bool:
        """Return whether a calculated aeration parameter is shown anywhere."""
        return code not in self.hidden_aeration_metrics


@dataclass(frozen=True, slots=True)
class InterfaceVisibility:
    hidden_tabs: tuple[str, ...] = ()
    hidden_elements: tuple[str, ...] = ()
    hidden_trend_metrics: tuple[str, ...] = ()
    hidden_aeration_metrics: tuple[str, ...] = ()

    @classmethod
    def from_settings(cls, settings: EngineeringSettings) -> InterfaceVisibility:
        return cls(
            hidden_tabs=tuple(tab for tab in INTERFACE_TABS if tab not in settings.visible_tabs),
            hidden_elements=tuple(
                element for element in ALL_INTERFACE_ELEMENTS
                if element not in settings.visible_elements
            ),
            hidden_trend_metrics=settings.hidden_trend_metrics,
            hidden_aeration_metrics=settings.hidden_aeration_metrics,
        )

    def apply_to(self, settings: EngineeringSettings) -> EngineeringSettings:
        return replace(
            settings,
            visible_tabs=tuple(
                tab for tab in INTERFACE_TABS
                if tab in REQUIRED_INTERFACE_TABS or tab not in self.hidden_tabs
            ),
            visible_elements=tuple(
                element for element in ALL_INTERFACE_ELEMENTS
                if element not in self.hidden_elements
            ),
            show_main_trends="main.trends" not in self.hidden_elements,
            show_main_tvi="main.tvi" not in self.hidden_elements,
            hidden_trend_metrics=tuple(
                code for code in SUPPORTED_TREND_METRIC_CODES if code in self.hidden_trend_metrics
            ),
            hidden_aeration_metrics=tuple(
                code for code in AERATION_METRIC_CODES if code in self.hidden_aeration_metrics
            ),
        )

    def to_payload(self) -> dict[str, list[str]]:
        return {key: list(values) for key, values in asdict(self).items()}

    @classmethod
    def from_payload(cls, payload: object) -> InterfaceVisibility:
        if not isinstance(payload, dict):
            raise ValueError("stored custom visibility must be an object")
        groups = {}
        for key in (
            "hidden_tabs", "hidden_elements", "hidden_trend_metrics", "hidden_aeration_metrics",
        ):
            values = payload.get(key, [])
            if not isinstance(values, list) or not all(isinstance(item, str) for item in values):
                raise ValueError(f"stored custom visibility {key} must be a string list")
            groups[key] = tuple(values)
        return cls(**groups)


BUILTIN_VISIBILITY_PRESETS = {
    "dissertation": InterfaceVisibility(),
    "grant_device": InterfaceVisibility(),
}


class EngineeringSettingsService:
    def __init__(self, repository: SettingsRepository, event_bus: EventBus) -> None:
        self._repository = repository
        self._event_bus = event_bus
        self._listeners: list[Callable[[EngineeringSettings], None]] = []
        payload = repository.load().get(ENGINEERING_SETTINGS_KEY)
        self._current = (
            EngineeringSettings() if payload is None else EngineeringSettings.from_payload(payload)
        )
        self._visibility_preset = (
            "custom" if payload is None else payload.get("visibility_preset", "custom")
        )
        self._custom_visibility = InterfaceVisibility.from_settings(self._current)
        if self._visibility_preset in BUILTIN_VISIBILITY_PRESETS:
            self._custom_visibility = InterfaceVisibility.from_payload(payload.get("custom_visibility", {}))
            self._current = BUILTIN_VISIBILITY_PRESETS[self._visibility_preset].apply_to(self._current)
        elif self._visibility_preset != "custom":
            raise ValueError("unsupported visibility preset")

    @property
    def current(self) -> EngineeringSettings:
        return self._current

    @property
    def visibility_preset(self) -> str:
        return self._visibility_preset

    @property
    def custom_visibility(self) -> InterfaceVisibility:
        return self._custom_visibility

    def save(
        self,
        settings: EngineeringSettings,
        *,
        visibility_preset: str | None = None,
        custom_visibility: InterfaceVisibility | None = None,
    ) -> EngineeringSettings:
        if not isinstance(settings, EngineeringSettings):
            raise TypeError("settings must be EngineeringSettings")
        visibility = InterfaceVisibility.from_settings(settings)
        if visibility_preset is None:
            visibility_preset = (
                self._visibility_preset
                if visibility == InterfaceVisibility.from_settings(self._current)
                else "custom"
            )
        if visibility_preset == "custom":
            custom_visibility = visibility
        elif visibility_preset in BUILTIN_VISIBILITY_PRESETS:
            settings = BUILTIN_VISIBILITY_PRESETS[visibility_preset].apply_to(settings)
            if custom_visibility is None:
                custom_visibility = self._custom_visibility
        else:
            raise ValueError("unsupported visibility preset")
        payload = settings.to_payload()
        payload["visibility_preset"] = visibility_preset
        if visibility_preset != "custom":
            payload["custom_visibility"] = custom_visibility.to_payload()
        values = {ENGINEERING_SETTINGS_KEY: payload}
        self._repository.save(values)
        self._current = settings
        self._visibility_preset = visibility_preset
        self._custom_visibility = custom_visibility
        self._event_bus.publish(ApplicationEvent(
            EventType.SETTINGS_CHANGED,
            payload=values,
        ))
        for listener in tuple(self._listeners):
            listener(settings)
        return settings

    def subscribe(
        self, listener: Callable[[EngineeringSettings], None]
    ) -> Callable[[], None]:
        self._listeners.append(listener)

        def unsubscribe() -> None:
            if listener in self._listeners:
                self._listeners.remove(listener)

        return unsubscribe
