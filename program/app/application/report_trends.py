"""Trend statistics and charts derived from the medical report's saved intervals."""

from __future__ import annotations

from base64 import b64encode
from dataclasses import dataclass
from datetime import datetime
from math import ceil, floor, isfinite, log10
from statistics import mean

from PySide6.QtCore import QBuffer, QIODevice, QLocale, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter

from ..i18n import t
from ..ui_text import format_display_number
from .engineering_settings import DEFAULT_DISPLAY_DECIMAL_PLACES


@dataclass(frozen=True)
class ReportMetric:
    key: str
    label_key: str
    unit_key: str = ""
    scale: float = 1.0

    def label(self, language: str) -> str:
        return t(self.label_key, language=language)

    def unit(self, language: str) -> str:
        if self.unit_key == "%":
            return "%"
        return t(self.unit_key, language=language) if self.unit_key else ""


TREND_METRICS = (
    ReportMetric("respiratory_rate_bpm", "express_metric_rr", "wave_rr_unit"),
    ReportMetric("global_value", "rep_global_signal", "express_unit_au"),
    ReportMetric("eeli_au", "rep_metric_eeli", "express_unit_au"),
    ReportMetric("tvi_au", "rep_metric_tvi", "express_unit_au"),
)
SUMMARY_METRICS = (
    *TREND_METRICS,
    ReportMetric("mvi_au_per_min", "express_metric_mvi", "express_unit_au_min"),
    ReportMetric("right_percent", "rep_right_distribution", "%"),
    ReportMetric("left_percent", "rep_left_distribution", "%"),
    ReportMetric("right_left_ratio", "express_metric_rl", "%", scale=100.0),
    ReportMetric("ventral_dorsal_ratio", "express_metric_vd", "%", scale=100.0),
)
MAX_TABLE_ROWS = 24


@dataclass(frozen=True)
class ReportInterval:
    start: float
    end: float
    quality: str
    values: dict[str, float]


@dataclass(frozen=True)
class TrendChart:
    image_base64: str
    start: float
    end: float


def report_intervals(snapshot: dict) -> list[ReportInterval]:
    start = datetime.fromisoformat(snapshot["period_start_utc"])
    end = datetime.fromisoformat(snapshot["period_end_utc"])
    intervals = []
    for row in snapshot.get("trends", ()):
        left = datetime.fromisoformat(row["interval_start_utc"])
        right = datetime.fromisoformat(row["interval_end_utc"])
        if left < start or right > end:
            continue
        values = dict(row.get("metric_values", ()))
        values["global_value"] = row.get("global_value")
        if "rr_bpm" not in values:
            values["rr_bpm"] = row.get("respiratory_rate_bpm")
        values["respiratory_rate_bpm"] = values["rr_bpm"]
        values.update({f"roi_{index}": value for index, value in enumerate(row.get("roi_values", ()), 1)})
        intervals.append(ReportInterval(
            (left - start).total_seconds(), (right - start).total_seconds(), row["quality"],
            {key: value for key, value in values.items() if value is not None and isfinite(value)},
        ))
    return sorted(intervals, key=lambda row: (row.start, row.end))


def valid_values(intervals: list[ReportInterval], key: str) -> list[float]:
    return [row.values[key] for row in intervals if row.quality == "valid" and key in row.values]


def trend_table_groups(intervals: list[ReportInterval]):
    size = max(1, ceil(len(intervals) / MAX_TABLE_ROWS))
    for index in range(0, len(intervals), size):
        group = intervals[index:index + size]
        averages = []
        for metric in TREND_METRICS:
            values = valid_values(group, metric.key)
            averages.append(mean(values) if values else None)
        yield group[0].start, max(row.end for row in group), averages, sum(
            row.quality == "valid" for row in group
        ), len(group)


def _bar_axis_ticks(values: list[float], decimal_places: int) -> list[float]:
    low, high = min(0.0, min(values)), max(0.0, max(values))
    minimum_step = max((high - low) / 2, 10 ** -decimal_places)
    decade = 10 ** floor(log10(minimum_step))
    step = next(factor * decade for factor in (1, 2, 5, 10) if factor * decade >= minimum_step)
    first = floor(low / step)
    last = max(ceil(high / step), 1 if low == high else 0)
    return [index * step for index in range(first, last + 1)]


def trend_chart_png(
    intervals: list[ReportInterval], language: str,
    *, decimal_places: int = DEFAULT_DISPLAY_DECIMAL_PLACES,
) -> TrendChart | None:
    if not isinstance(QGuiApplication.instance(), QGuiApplication):
        return None
    chart_rows = [
        row for row in intervals
        if row.quality == "valid" and any(metric.key in row.values for metric in TREND_METRICS)
    ]
    if not chart_rows:
        return None
    start = min(row.start for row in chart_rows)
    end = max(row.end for row in chart_rows)
    duration = end - start
    decimal = QLocale(language).decimalPoint()
    panels = []
    for metric in TREND_METRICS:
        bars = [
            (row.start - start, row.end - start, row.values[metric.key])
            for row in chart_rows if metric.key in row.values
        ]
        if bars:
            ticks = _bar_axis_ticks([value for _, _, value in bars], decimal_places)
            labels = [format_display_number(value, decimal_places).replace(".", decimal) for value in ticks]
            panels.append((metric, bars, ticks, labels))

    width, panel_height = 650, 125
    height = panel_height * ceil(len(panels) / 2)
    image = QImage(width * 2, height * 2, QImage.Format.Format_RGB32)
    image.fill(Qt.GlobalColor.white)
    painter = QPainter(image)
    painter.scale(2, 2)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    divisor, unit_key = next(
        (divisor, label)
        for minimum, divisor, label in (
            (172800, 86400, "rep_days"),
            (7200, 3600, "rep_hours"),
            (120, 60, "rep_minutes"),
            (0, 1, "rep_seconds"),
        )
        if duration >= minimum
    )
    axis_unit = t(unit_key, language=language)
    tick_digits = max(0, min(7, ceil(-log10(duration / divisor)) + 2)) if duration else 0
    try:
        axis_font = QFont("Arial", 8)
        painter.setFont(axis_font)
        font_metrics = painter.fontMetrics()
        gutter = max(56, max(
            font_metrics.horizontalAdvance(label) for _, _, _, labels in panels for label in labels
        ) + 2)
        for index, (metric, bars, ticks, labels) in enumerate(panels):
            x = (index % 2) * (width // 2)
            y = (index // 2) * panel_height
            bounds = QRectF(x + gutter + 6, y + 28, 291 - gutter, 66)
            low, high = ticks[0], ticks[-1]
            scale = bounds.height() / (high - low)
            baseline_y = bounds.bottom() + low * scale
            color = QColor("#175f9c") if index % 2 == 0 else QColor("#006758")
            painter.setFont(QFont("Arial", 10, QFont.Weight.DemiBold))
            painter.setPen(QColor("#182638"))
            painter.drawText(
                QRectF(x + 12, y + 3, 300, 24), Qt.AlignmentFlag.AlignVCenter,
                f"{metric.label(language)} · {metric.unit(language)}",
            )
            painter.setFont(axis_font)
            for value, label in zip(ticks, labels):
                grid_y = bounds.bottom() - (value - low) * scale
                painter.setPen(QColor("#aebccc" if value == 0 else "#dce4ef"))
                painter.drawLine(QPointF(bounds.left(), grid_y), QPointF(bounds.right(), grid_y))
                painter.setPen(QColor("#3a495a"))
                painter.drawText(
                    QRectF(x, grid_y - 8, gutter, 16), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                    label,
                )
            for fraction in (0, 0.5, 1) if duration else (0.5,):
                grid_x = bounds.left() + fraction * bounds.width()
                painter.setPen(QColor("#dce4ef"))
                painter.drawLine(QPointF(grid_x, bounds.top()), QPointF(grid_x, bounds.bottom()))
                painter.setPen(QColor("#3a495a"))
                tick = f"{fraction * duration / divisor:.{tick_digits}f}"
                if tick_digits:
                    tick = tick.rstrip("0").rstrip(".")
                tick = tick.replace(".", decimal)
                if fraction == 1 or duration == 0:
                    tick += f" {axis_unit}"
                painter.drawText(
                    QRectF(grid_x - 35, bounds.bottom() + 5, 70, 18), Qt.AlignmentFlag.AlignHCenter, tick,
                )

            time_scale = bounds.width() / duration if duration else 0
            painter.save()
            painter.setClipRect(bounds)
            for left, right, value in bars:
                bar_x = bounds.left() + left * time_scale if duration else bounds.center().x()
                bar_width = (right - left) * time_scale
                gap = min(1.0, bar_width * 0.15)
                if not bar_width:
                    bar_x = min(bounds.right() - 0.5, max(bounds.left(), bar_x - 0.25))
                value_y = baseline_y - value * scale
                painter.fillRect(QRectF(
                    bar_x + gap / 2, min(value_y, baseline_y) - (0.25 if value == 0 else 0),
                    max(0.5, bar_width - gap), max(0.5, abs(value * scale)),
                ), color)
            painter.restore()
    finally:
        painter.end()
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    if not image.save(buffer, "PNG"):
        raise OSError("could not encode report chart")
    return TrendChart(b64encode(bytes(buffer.data())).decode("ascii"), start, end)
