"""Reproducible medical-report snapshots built only from persisted data."""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from functools import partial
import hashlib
import json
import os
from pathlib import Path
from statistics import mean
import tempfile
from typing import Any
from uuid import UUID

from PySide6.QtCore import QLocale

from ..domain import EventCategory, Report, ReportStatus, deserialize_model, serialize_model
from ..i18n import LANGUAGES, STRINGS, t
from ..storage import RepositoryBundle
from ..ui_text import format_display_number
from .adverse_events import ADVERSE_CLASSIFICATION_CODES, classification_label
from .engineering_settings import DEFAULT_DISPLAY_DECIMAL_PLACES, EngineeringSettingsService
from .report_trends import (
    SUMMARY_METRICS, TREND_METRICS, report_intervals, trend_chart_png, trend_table_groups, valid_values,
)
from .studies import DEFAULT_OPERATOR_NAME


REPORT_TEMPLATE_VERSION = "eit-medical-report-1.1.0"
PDF_TEMPLATE_VERSION = "8"
STUDY_REPORT = "study"
ADVERSE_EVENTS_REPORT = "adverse_events"


class ReportError(RuntimeError):
    pass


class MedicalReportService:
    def __init__(
        self, repositories: RepositoryBundle, output_dir: Path | str = "exports/reports",
        *, engineering_settings: EngineeringSettingsService | None = None,
    ) -> None:
        self._repositories = repositories
        self.output_dir = Path(output_dir)
        self._engineering_settings = engineering_settings

    @property
    def display_decimal_places(self) -> int:
        if self._engineering_settings is None:
            return DEFAULT_DISPLAY_DECIMAL_PLACES
        return self._engineering_settings.current.display_decimal_places

    def list_reports(self):
        return tuple(self._repositories.reports.list_all())

    def studies(self):
        return tuple(self._repositories.studies.list_all())

    def create(
        self,
        study_id: UUID,
        period_start_utc: datetime,
        period_end_utc: datetime,
        *,
        title: str,
        language: str = "ru",
        created_at_utc: datetime | None = None,
        kind: str = STUDY_REPORT,
        include_trend_charts: bool = True,
        include_trend_table: bool = True,
    ) -> Report:
        if kind not in (STUDY_REPORT, ADVERSE_EVENTS_REPORT):
            raise ReportError("unsupported report kind")
        start = _utc(period_start_utc, "period_start_utc")
        end = _utc(period_end_utc, "period_end_utc")
        if end < start:
            raise ReportError("report period end precedes start")
        if not title.strip():
            raise ReportError("report title must not be blank")
        study = self._repositories.studies.get(study_id)
        if study is None:
            raise ReportError("study not found")
        patient = self._repositories.patients.get(study.patient_id)
        if patient is None:
            raise ReportError("study patient not found")
        session = self._repositories.sessions.get_for_study(study_id)
        if session is not None and session.started_at_utc is not None:
            session_end = session.ended_at_utc or study.updated_at_utc
            if end < session.started_at_utc or start > session_end:
                raise ReportError("report period does not overlap the study session")
        adverse_report = kind == ADVERSE_EVENTS_REPORT
        events = [
            event for event in self._repositories.events.search(study_id, start_utc=start, end_utc=end)
            if (
                event.category is EventCategory.ADVERSE_EVENT
                and event.event_type in ADVERSE_CLASSIFICATION_CODES
            ) == adverse_report
        ]
        now = _utc(created_at_utc or datetime.now(timezone.utc), "created_at_utc")
        snapshot = {
            "template_version": REPORT_TEMPLATE_VERSION,
            "kind": kind,
            "created_at_utc": now.isoformat(),
            "language": language,
            "title": title.strip(),
            "patient": serialize_model(patient),
            "study": serialize_model(study),
            "session": serialize_model(session) if session else None,
            "period_start_utc": start.isoformat(),
            "period_end_utc": end.isoformat(),
            "events": [serialize_model(item) for item in events],
        }
        algorithms = ("no-persisted-algorithm",)
        if not adverse_report:
            trends = tuple(
                item for item in self._repositories.trends.list_range(study_id, start, end, aggregation_kind="interval")
                if start <= item.interval_start_utc and item.interval_end_utc <= end
            )
            cycles = self._repositories.trends.list_range(study_id, start, end, aggregation_kind="breath_cycle")
            algorithms = tuple(sorted({item.algorithm_version for item in (*trends, *cycles)})) or algorithms
            snapshot.update(
                include_trend_charts=include_trend_charts,
                include_trend_table=include_trend_table,
                summary=_summary(trends),
                breathing={"type": "undetermined", "reason": "validated_classifier_not_configured"},
                trends=[serialize_model(item) for item in trends],
                breath_cycles=[serialize_model(item) for item in cycles],
            )
        report = Report(
            study_id=study_id,
            period_start_utc=start,
            period_end_utc=end,
            status=ReportStatus.GENERATED,
            template_version=REPORT_TEMPLATE_VERSION,
            algorithm_versions=algorithms,
            created_at_utc=now,
            title=title.strip(),
            snapshot_json=json.dumps(snapshot, ensure_ascii=False, sort_keys=True, separators=(",", ":")),
            simulated=study.simulated,
        )
        self._repositories.reports.save(report)
        return report

    def snapshot(self, report: Report | UUID) -> dict[str, Any]:
        value = self._repositories.reports.get(report) if isinstance(report, UUID) else report
        if value is None or value.snapshot_json is None:
            raise ReportError("report snapshot is unavailable")
        return json.loads(value.snapshot_json)

    def render_text(
        self,
        report: Report | UUID,
        *,
        format_number: Callable[[float | None], str] | None = None,
    ) -> str:
        snapshot = self.snapshot(report)
        language = _report_language(snapshot)
        tr = partial(t, language=language)
        lines = [
            snapshot["title"],
            *(f"{label}: {value}" for label, value in _report_details(snapshot, language)),
            "",
        ]
        if snapshot.get("kind") == ADVERSE_EVENTS_REPORT:
            return "\n".join(lines + _event_lines(snapshot, language))

        if format_number is None:
            format_number = partial(format_display_number, decimal_places=self.display_decimal_places)
        intervals = report_intervals(snapshot)
        lines += [
            f"{tr('rep_metrics')}:",
            tr("rep_stats_basis"),
        ]
        metrics = _report_metrics(intervals, language, format_number)
        regions = _report_regions(intervals, language, format_number)
        for label, unit, average, low, high, count in (*metrics, *regions):
            line = f"{label}: {average} {unit}".rstrip()
            if count:
                line += f" ({tr('rep_min')}: {low}, {tr('rep_max')}: {high})"
            lines.append(line)
        lines += [
            f"{tr('rep_breathing_type')}: {_breathing_label(snapshot, language)}",
            "",
            f"{tr('rep_trends')}: {tr('rep_intervals')}: {len(intervals)}",
            f"{tr('rep_quality')}: {_report_quality(intervals, language)}",
            "",
        ]
        return "\n".join(lines + _event_lines(snapshot, language))

    def render_html(self, report: Report | UUID, *, decimal_places: int | None = None) -> str:
        snapshot = self.snapshot(report)
        language = _report_language(snapshot)
        tr = partial(t, language=language)
        details = "".join(
            f"<tr><th>{_html(label)}</th><td>{_html(value)}</td></tr>"
            for label, value in _report_details(snapshot, language)
        )
        event_rows = "".join(
            f"<tr><td>{_html(date)}</td><td>{_html(event_type)}</td><td>{_html(description)}</td></tr>"
            for date, event_type, description in _report_events(snapshot, language)
        ) or f'<tr><td colspan="3">{tr("rep_no_events")}</td></tr>'
        study_summary = study_trends = ""
        if snapshot.get("kind") != ADVERSE_EVENTS_REPORT:
            precision = self.display_decimal_places if decimal_places is None else decimal_places
            format_number = partial(format_display_number, decimal_places=precision)
            intervals = report_intervals(snapshot)
            metrics = _report_metrics(intervals, language, format_number)
            study_summary = f"""<h2>{tr('rep_metrics')}</h2><p>{tr('rep_stats_basis')}</p>
{_stats_table(metrics, language)}
<p>{tr('rep_breathing_type')}: {_html(_breathing_label(snapshot, language))}<br>
{tr('rep_quality')}: {_html(_report_quality(intervals, language))}</p>
{_report_chart_section(snapshot, intervals, language, precision)}"""
            study_trends = _report_trend_table(snapshot, intervals, language, format_number)
            regions = list(_report_regions(intervals, language, format_number))
            if regions:
                study_trends += f"<h2>{tr('rep_regions')}</h2>{_stats_table(regions, language)}"
        return f"""<!doctype html><html lang="{language}"><head><meta charset="utf-8"><style>
body {{ font-family: Arial, sans-serif; font-size: 10pt; color:#162235; }}
h1 {{ color:#123f70; font-size:18pt; margin:0 0 12px 0; }}
h2 {{ color:#123f70; font-size:12pt; margin:13px 0 5px 0; }}
table {{ border-collapse:collapse; width:100%; margin:4px 0 10px 0; }}
th,td {{ border:1px solid #b8c2cc; padding:3px; vertical-align:top; }}
th {{ background:#eaf1f8; text-align:left; }}
</style></head><body>
<h1>{_html(snapshot['title'])}</h1>
<table width="100%">{details}</table>
{study_summary}
<table width="100%"><thead><tr><th colspan="3" style="border:0;background-color:white">
<h2>{tr(_event_heading(snapshot))}</h2></th></tr>
{_table_row((tr('rep_event_time'), tr('rep_event_type'), tr('rep_event_description')), header=True)}
</thead>{event_rows}</table>
{study_trends}
</body></html>"""

    def generate_pdf(
        self,
        report: Report | UUID,
        destination: Path | str | None = None,
        *,
        software_version: str | None = None,
    ) -> Report:
        value = self._repositories.reports.get(report) if isinstance(report, UUID) else report
        if value is None:
            raise ReportError("report not found")
        snapshot = self.snapshot(value)
        language = _report_language(snapshot)
        decimal_places = self.display_decimal_places
        target = Path(destination) if destination is not None else self.output_dir / f"report_{value.id}.pdf"
        target.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary_name = tempfile.mkstemp(prefix=f".{target.name}-", suffix=".pdf", dir=target.parent)
        os.close(descriptor)
        temporary = Path(temporary_name)
        try:
            _write_pdf(
                temporary, self.render_html(value, decimal_places=decimal_places),
                title=snapshot["title"], study_id=str(value.study_id),
                created_at=value.created_at_utc, language=language,
                software_version=software_version or t("rep_software_prototype", language=language),
            )
            if temporary.stat().st_size == 0:
                raise ReportError("generated PDF is empty")
            os.replace(temporary, target)
        except Exception:
            temporary.unlink(missing_ok=True)
            raise
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        generated = replace(
            value, pdf_template_version=PDF_TEMPLATE_VERSION, pdf_decimal_places=decimal_places,
        )
        return self.attach_file(generated, str(target), digest)

    def attach_file(self, report: Report, file_name: str, checksum_sha256: str) -> Report:
        updated = replace(report, file_name=file_name, checksum_sha256=checksum_sha256)
        self._repositories.reports.save(updated)
        return updated

    def pdf_path(self, report: Report) -> Path:
        latest = self._repositories.reports.get(report.id) or report
        precision = self.display_decimal_places
        if latest.file_name and latest.snapshot_json and (
            latest.pdf_template_version != PDF_TEMPLATE_VERSION or latest.pdf_decimal_places != precision
        ):
            target = self.output_dir / f"report_{latest.id}_v{PDF_TEMPLATE_VERSION}_p{precision}.pdf"
            self.generate_pdf(latest, target)
            return target
        if latest.file_name:
            path = Path(latest.file_name)
            try:
                data = path.read_bytes()
            except FileNotFoundError:
                pass
            else:
                if data.startswith(b"%PDF-") and (
                    not latest.checksum_sha256
                    or hashlib.sha256(data).hexdigest() == latest.checksum_sha256
                ):
                    return path
        generated = self.generate_pdf(latest)
        return Path(generated.file_name)

    def save_pdf_copy(self, report: Report, destination: Path) -> None:
        from PySide6.QtCore import QIODevice, QSaveFile

        source = self.pdf_path(report)
        if source.resolve() == destination.resolve():
            return
        data = source.read_bytes()
        output = QSaveFile(str(destination))
        if not output.open(QIODevice.OpenModeFlag.WriteOnly):
            raise OSError(output.errorString())
        if output.write(data) != len(data):
            output.cancelWriting()
            raise OSError(output.errorString())
        if not output.commit():
            raise OSError(output.errorString())


def _summary(trends) -> dict[str, Any]:
    valid = tuple(item for item in trends if item.quality.value == "valid")

    def average(name):
        values = [getattr(item, name) for item in valid if getattr(item, name) is not None]
        return mean(values) if values else None
    right = average("right_value")
    left = average("left_value")
    roi = []
    ratios = [value for item in valid if (value := item.metric_value("right_left_ratio")) is not None]
    roi_count = max((len(item.roi_values) for item in valid), default=0)
    for index in range(roi_count):
        values = [
            item.roi_values[index] for item in valid
            if index < len(item.roi_values) and item.roi_values[index] is not None
        ]
        roi.append(mean(values) if values else None)
    return {
        "interval_count": len(trends),
        "global_value_mean": average("global_value"),
        "right_value_mean": right,
        "left_value_mean": left,
        "right_left_ratio": mean(ratios) if ratios else None,
        "respiratory_rate_bpm_mean": average("respiratory_rate_bpm"),
        "roi_means": roi,
        "quality_counts": {
            quality: sum(item.quality.value == quality for item in trends)
            for quality in ("valid", "degraded", "stale", "unavailable")
        },
    }


def _utc(value: datetime, name: str) -> datetime:
    if value.tzinfo is None:
        raise ReportError(f"{name} must be timezone-aware")
    return value.astimezone(timezone.utc)


def _html(value: Any) -> str:
    import html
    return html.escape(str(value))


_DATE_FORMATS = {
    "ru": "%d.%m.%Y", "en": "%Y-%m-%d", "zh": "%Y年%m月%d日", "vi": "%d/%m/%Y",
}
_MARKER_LABELS = {
    "cough": "marker_type_cough",
    "procedure": "marker_type_procedure",
    "position_change": "marker_type_position",
    "suction": "marker_type_suction",
    "operator_note": "marker_type_note",
}
_ADVERSE_LABELS = {
    "technical_error": "svc_type_tech_error",
    "adverse_event": "svc_type_adverse_event",
    "adverse_phenomenon": "svc_type_adverse_phenom",
    "operator_note": "svc_type_operator_note",
}
_BREATHING_LABEL_SUFFIXES = {
    "retractive": "retraction",
    "central_apnea": "apnea_central",
    "obstructive_apnea": "apnea_obstructive",
    "mixed_apnea": "apnea_mixed",
    "reflex_apnea": "apnea_reflex",
}


def _report_language(snapshot: dict[str, Any]) -> str:
    language = snapshot.get("language")
    return language if language in LANGUAGES else "ru"


def _report_datetime(value: str | datetime, language: str) -> str:
    timestamp = datetime.fromisoformat(value) if isinstance(value, str) else value
    timestamp = timestamp.astimezone(timezone.utc)
    date_time = timestamp.strftime(_DATE_FORMATS[language] + " %H:%M:%S")
    if timestamp.microsecond:
        date_time += f"{QLocale(language).decimalPoint()}{timestamp.microsecond:06d}"
    return f"{date_time} UTC"


def _patient_name(snapshot: dict[str, Any]) -> str:
    patient = snapshot["patient"]
    return " ".join(filter(None, (
        patient.get("family_name"), patient.get("given_name"), patient.get("middle_name")
    ))) or patient.get("external_id") or "—"


def _report_details(snapshot, language):
    tr = partial(t, language=language)
    study = snapshot["study"]
    patient = snapshot["patient"]
    start = datetime.fromisoformat(snapshot["period_start_utc"])
    end = datetime.fromisoformat(snapshot["period_end_utc"])
    yield tr("rep_patient"), _patient_name(snapshot)
    if patient.get("medical_record_number"):
        yield tr("rep_medical_record"), patient["medical_record_number"]
    yield tr("rep_study_id"), study["id"]
    if snapshot.get("kind") == ADVERSE_EVENTS_REPORT:
        if study.get("simulated"):
            yield tr("rep_source"), tr("rep_test_data")
        yield tr("rep_period"), f"{_report_datetime(start, language)} — {_report_datetime(end, language)}"
        return
    status_key = f"study_status_{study['status']}"
    yield tr("rep_study_status"), tr(status_key if status_key in STRINGS else "study_status_unknown")
    if study.get("simulated"):
        yield tr("rep_source"), tr("rep_test_data")
    session = deserialize_model(snapshot["session"]) if snapshot.get("session") else None
    if session and session.started_at_utc:
        end_of_session = session.ended_at_utc or datetime.fromisoformat(snapshot["created_at_utc"])
        elapsed = max(0, (end_of_session - session.started_at_utc).total_seconds())
        yield tr("rep_session_duration"), _report_duration(elapsed, language)
        yield tr("rep_active_duration"), _report_duration(session.duration_seconds(end_of_session), language)
    else:
        yield tr("rep_session_duration"), "—"
        yield tr("rep_active_duration"), "—"
    yield tr("rep_period"), f"{_report_datetime(start, language)} — {_report_datetime(end, language)}"
    yield tr("rep_period_duration"), _report_duration((end - start).total_seconds(), language)


def _report_duration(seconds, language):
    hours, remainder = divmod(int(seconds), 3600)
    minutes, whole_seconds = divmod(remainder, 60)
    clock = f"{hours:02}:{minutes:02}:{whole_seconds:02}"
    if 0 < seconds < 1:
        fraction = f"{seconds:.6f}".split(".")[1].rstrip("0")
        clock += QLocale(language).decimalPoint() + fraction
    return clock


def _report_number(value, language, format_number):
    return format_number(value).replace(".", QLocale(language).decimalPoint())


def _breathing_label(snapshot, language):
    breathing = snapshot["breathing"]["type"]
    key = "analysis_bt_" + _BREATHING_LABEL_SUFFIXES.get(breathing, breathing)
    return t(key if key in STRINGS else "analysis_bt_undetermined", language=language)


def _report_statistics(values, language, format_number):
    statistics = (mean(values), min(values), max(values)) if values else (None, None, None)
    return (*(_report_number(value, language, format_number) for value in statistics), len(values))


def _report_metrics(intervals, language, format_number):
    for metric in SUMMARY_METRICS:
        values = valid_values(intervals, metric.key)
        if values or metric in TREND_METRICS[:2]:
            display_values = [value * metric.scale for value in values]
            yield metric.label(language), metric.unit(language), *_report_statistics(
                display_values, language, format_number,
            )


def _report_regions(intervals, language, format_number):
    roi_numbers = sorted({
        int(key.removeprefix("roi_")) for row in intervals for key in row.values
        if key.startswith("roi_") and key.removeprefix("roi_").isdigit()
    })
    for number in roi_numbers:
        values = valid_values(intervals, f"roi_{number}")
        if values:
            label = t("rep_roi", language=language).format(number=number)
            yield label, t("express_unit_au", language=language), *_report_statistics(values, language, format_number)


def _report_quality(intervals, language):
    counts = Counter(row.quality for row in intervals)
    return ", ".join(
        f"{t(f'rep_quality_{quality}', language=language)}: {counts[quality]}"
        for quality in ("valid", "degraded", "stale", "unavailable")
    )


def _table_row(cells, *, header=False, widths=()):
    tag = "th" if header else "td"
    row = []
    for index, cell in enumerate(cells):
        width = f' width="{widths[index]}%"' if widths else ""
        row.append(f"<{tag}{width}>{_html(cell)}</{tag}>")
    return "<tr>" + "".join(row) + "</tr>"


def _stats_table(metrics, language):
    headings = ("rep_metric", "rep_unit", "rep_average", "rep_min", "rep_max", "rep_intervals")
    header = _table_row((t(key, language=language) for key in headings), header=True)
    rows = "".join(_table_row(row) for row in metrics)
    return f'<table width="100%"><thead>{header}</thead>{rows}</table>'


def _report_chart_section(snapshot, intervals, language, decimal_places):
    if not snapshot.get("include_trend_charts", True):
        return ""
    tr = partial(t, language=language)
    chart = trend_chart_png(intervals, language, decimal_places=decimal_places)
    heading = f"<h2>{tr('rep_trend_charts')}</h2>"
    if not chart:
        return heading + f"<p>{tr('rep_no_chart_data')}</p>"
    report_start = datetime.fromisoformat(snapshot["period_start_utc"])
    chart_period = tr("rep_chart_period").format(
        start=_report_datetime(report_start + timedelta(seconds=chart.start), language),
        end=_report_datetime(report_start + timedelta(seconds=chart.end), language),
    )
    return (
        '<table width="100%" cellspacing="0" cellpadding="0"><tr><td style="border:0;padding:0">'
        f"{heading}<p>{_html(chart_period)}<br>{tr('rep_chart_basis')}</p>"
        f'<p><img width="650" src="data:image/png;base64,{chart.image_base64}"></p></td></tr></table>'
    )


def _report_trend_table(snapshot, intervals, language, format_number):
    if not snapshot.get("include_trend_table", True):
        return ""
    tr = partial(t, language=language)
    heading = f"<h2>{tr('rep_trend_table')}</h2>"
    if not intervals:
        return heading + f"<p>{tr('rep_no_intervals')}</p>"
    headers = [
        tr("rep_elapsed"),
        *(f"{metric.label(language)} ({metric.unit(language)})" for metric in TREND_METRICS),
        tr("rep_valid_total"),
    ]
    widths = (24, 18, 18, 14, 14, 12)
    rows = []
    for start, end, values, valid, total in trend_table_groups(intervals):
        period = f"{_report_duration(start, language)} – {_report_duration(end, language)}"
        cells = (period, *(_report_number(value, language, format_number) for value in values), f"{valid}/{total}")
        rows.append(_table_row(cells))
    explanation = tr("rep_trend_table_grouped") if len(rows) < len(intervals) else tr("rep_trend_table_single")
    return (
        heading + f'<p>{explanation}</p><table width="100%"><thead>{_table_row(headers, header=True, widths=widths)}</thead>'
        f"{''.join(rows)}</table>"
    )


def _event_heading(snapshot):
    return "sys_element_service_adverse_tab" if snapshot.get("kind") == ADVERSE_EVENTS_REPORT else "rep_events"


def _event_lines(snapshot, language):
    entries = [
        f"{date} [{event_type}] {description}"
        for date, event_type, description in _report_events(snapshot, language)
    ]
    return [t(_event_heading(snapshot), language=language) + ":",
            *(entries or [t("rep_no_events", language=language)])]


def _report_events(snapshot, language):
    for event in snapshot["events"]:
        category = event.get("category")
        event_type = event.get("event_type")
        if category == "adverse_event":
            key = _ADVERSE_LABELS.get(event_type, "svc_type_adverse_event")
        elif category == "alarm":
            key = "rep_event_alarm"
        elif category == "system":
            key = "rep_event_system"
        else:
            key = _MARKER_LABELS.get(event_type, "marker_type_other")
        author = event.get("author")
        if author in (DEFAULT_OPERATOR_NAME, "local-operator"):
            author = t("rep_event_operator", language=language)
        description = event["text"]
        if code := event.get("classification_code"):
            label = classification_label(code, event["classification_name"], language=language)
            description = f"{label}. {description}"
        if author and author != "unknown":
            description = f"{description} ({author})"
        yield _report_datetime(event["occurred_at_utc"], language), t(key, language=language), description


def _write_pdf(
    path: Path, html_text: str, *, title: str, study_id: str, created_at: datetime,
    software_version: str, language: str,
) -> None:
    from PySide6.QtCore import QMarginsF, QRectF, QSizeF, Qt
    from PySide6.QtGui import (
        QFont, QFontDatabase, QFontMetricsF, QPageLayout, QPageSize, QPainter, QPdfWriter, QTextDocument,
    )

    writer = QPdfWriter(str(path))
    writer.setResolution(144)
    writer.setPageSize(QPageSize(QPageSize.A4))
    writer.setPageMargins(QMarginsF(15, 15, 15, 18), QPageLayout.Millimeter)
    writer.setTitle(title)
    writer.setCreator(software_version)
    page_layout = writer.pageLayout()
    paint_rect = page_layout.paintRectPixels(writer.resolution())
    page_layout.setMode(QPageLayout.Mode.FullPageMode)
    writer.setPageLayout(page_layout)
    scale = writer.resolution() / 96.0
    families = set(QFontDatabase.families())
    family = "Arial" if "Arial" in families else "Sans Serif"
    footer_font = QFont(family, 8)
    footer_metrics = QFontMetricsF(footer_font, writer)
    footer_flags = Qt.AlignmentFlag.AlignLeft.value | Qt.TextFlag.TextWordWrap.value
    footer_gap = 6.0
    name_height = footer_metrics.boundingRect(
        QRectF(0.0, 0.0, float(paint_rect.width()), 0.0), footer_flags, software_version,
    ).height()
    footer_height = footer_gap * 2 + name_height + footer_metrics.height()
    content_height = float(paint_rect.height()) - footer_height
    document = QTextDocument()
    document.setDefaultFont(QFont(family, 10))
    document.setHtml(html_text)
    document.setPageSize(QSizeF(paint_rect.width() / scale, content_height / scale))
    page_count = max(1, document.pageCount())
    painter = QPainter(writer)
    if not painter.isActive():
        raise ReportError("cannot initialize PDF painter")
    try:
        for page in range(page_count):
            if page:
                writer.newPage()
            painter.save()
            painter.translate(float(paint_rect.left()), float(paint_rect.top()) - page * content_height)
            painter.scale(scale, scale)
            document.drawContents(
                painter,
                QRectF(0.0, page * content_height / scale, paint_rect.width() / scale, content_height / scale),
            )
            painter.restore()
            footer_top = float(paint_rect.top()) + content_height + footer_gap
            painter.setFont(footer_font)
            painter.drawText(
                QRectF(float(paint_rect.left()), footer_top, float(paint_rect.width()), name_height),
                footer_flags, software_version,
            )
            footer_details = (
                f"{_report_datetime(created_at.replace(microsecond=0), language)}  |  "
                f"{study_id}  |  {t('rep_page', language=language)} {page + 1}/{page_count}"
            )
            painter.drawText(
                QRectF(float(paint_rect.left()), footer_top + name_height + footer_gap,
                       float(paint_rect.width()), footer_metrics.height()),
                Qt.AlignmentFlag.AlignLeft.value, footer_details,
            )
    finally:
        painter.end()
