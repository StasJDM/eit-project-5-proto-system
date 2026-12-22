"""Localized presentation of domain values that must not leak as raw codes."""

from __future__ import annotations

from math import isfinite

from .application.breathing_classification import BreathingClass, BreathingClassificationResult
from .application.engineering_settings import DEFAULT_DISPLAY_DECIMAL_PLACES
from .application.neonatal_breathing import NEONATAL_ALGORITHM_VERSION
from .i18n import t


def ratio_to_percent(value: float | None) -> float | None:
    return value * 100.0 if value is not None else None


def format_display_number(
    value: float | None, decimal_places: int = DEFAULT_DISPLAY_DECIMAL_PLACES,
) -> str:
    if value is None or not isfinite(value):
        return "—"
    rounded = round(float(value), decimal_places)
    return f"{rounded or 0.0:.{decimal_places}f}"


_BREATHING_TYPE_KEYS = {
    BreathingClass.UNDETERMINED: "analysis_bt_undetermined",
    BreathingClass.EUPNEA: "analysis_bt_eupnea",
    BreathingClass.TACHYPNEA: "analysis_bt_tachypnea",
    BreathingClass.BRADYPNEA: "analysis_bt_bradypnea",
    BreathingClass.APNEA: "analysis_bt_apnea",
    BreathingClass.PERIODIC: "analysis_bt_periodic",
    BreathingClass.RESTRICTIVE: "analysis_bt_restrictive",
    BreathingClass.RETRACTIVE: "analysis_bt_retraction",
    BreathingClass.GASPING: "analysis_bt_gasping",
    BreathingClass.DYSPNEA: "analysis_bt_dyspnea",
    BreathingClass.CENTRAL_APNEA: "analysis_bt_apnea_central",
    BreathingClass.OBSTRUCTIVE_APNEA: "analysis_bt_apnea_obstructive",
    BreathingClass.MIXED_APNEA: "analysis_bt_apnea_mixed",
    BreathingClass.REFLEX_APNEA: "analysis_bt_apnea_reflex",
}


def breathing_type_text(breathing_class: BreathingClass) -> str:
    return t(_BREATHING_TYPE_KEYS[breathing_class])


def breathing_result_text(
    result: BreathingClassificationResult | None, *, include_profile: bool = False,
) -> str:
    if result is None:
        return breathing_type_text(BreathingClass.UNDETERMINED)
    if result.reason == "neonatal_eit_pause":
        return t("analysis_neonatal_eit_pause")
    if result.reason == "neonatal_eit_weak_cycles":
        return t("analysis_neonatal_eit_weak_cycles")
    if result.reason == "neonatal_eit_pause_then_weak_cycles":
        return t("analysis_neonatal_eit_pause_then_weak_cycles")
    if result.reason == "neonatal_gasping_candidate":
        return t("analysis_neonatal_gasping_candidate")
    if result.reason == "neonatal_dyspnea_candidate":
        return t("analysis_neonatal_dyspnea_candidate")
    if result.reason == "neonatal_retraction_candidate":
        return t("analysis_neonatal_retraction_candidate")
    label = breathing_type_text(result.breathing_class)
    if (
        include_profile and result.algorithm_version == NEONATAL_ALGORITHM_VERSION
        and result.breathing_class not in {BreathingClass.UNDETERMINED, BreathingClass.APNEA}
    ):
        if result.breathing_class is BreathingClass.PERIODIC:
            label = t("analysis_neonatal_periodic")
        return f"{label} ({t('analysis_neonatal_profile')})"
    return label


def is_experimental_breathing_result(result: BreathingClassificationResult) -> bool:
    return result.algorithm_version == NEONATAL_ALGORITHM_VERSION or result.reason in {
        "experimental_model_not_clinically_validated",
        "experimental_spectral_classifier",
    }


_QUALITY_KEYS = {
    "valid": "monitor_quality_valid",
    "degraded": "monitor_quality_degraded",
    "stale": "monitor_quality_stale",
    "unavailable": "monitor_quality_unavailable",
}

_QUALITY_REASON_KEYS = {
    "insufficient_data": "monitor_reason_insufficient",
    "insufficient_complete_cycles": "monitor_reason_cycles",
    "time_window_fallback": "monitor_reason_cycles",
    "no_detectable_breathing": "monitor_reason_no_breath",
    "regional_signal_unavailable": "monitor_reason_regional",
    "source_data_unavailable": "monitor_reason_source",
    "source_quality_degraded": "monitor_reason_source_quality",
    "reconstruction_assumptions_unconfirmed": "monitor_reason_reconstruction_hypothesis",
    "motion_or_signal_artifact": "monitor_reason_artifact",
    "monitoring_paused": "monitor_reason_paused",
    "data_stream_lost": "monitor_reason_lost",
}

_CONCLUSION_KEYS = {
    "operator_conclusion_not_provided": "study_conclusion_missing",
    "emergency_termination": "study_conclusion_emergency",
    "interrupted_by_application_restart": "study_conclusion_restart",
    "application_closed": "study_conclusion_application_closed",
    "monitoring_start_failed": "study_conclusion_start_failed",
}


def quality_text(value) -> str:
    code = getattr(value, "value", value)
    return t(_QUALITY_KEYS.get(str(code), "monitor_quality_unavailable"))


def quality_reason_text(reason: str | None) -> str:
    if not reason:
        return t("monitor_reason_unknown")
    return t(_QUALITY_REASON_KEYS.get(reason, "monitor_reason_unknown"))


def respiratory_rate_status_text(snapshot) -> str:
    if snapshot.rr is not None:
        return ""
    reason = snapshot.status_for("rr").reason
    return f"{t('wave_rr_short')} — {quality_reason_text(reason)}"


def study_status_text(value) -> str:
    code = getattr(value, "value", value)
    key = f"study_status_{code}"
    translated = t(key)
    return translated if translated != f"[{key}]" else t("study_status_unknown")


def study_conclusion_text(value: str | None) -> str:
    if not value:
        return t("study_conclusion_missing")
    key = _CONCLUSION_KEYS.get(value)
    if key is not None:
        return t(key)
    # A clinician-authored conclusion is user data and should be preserved.
    return value

