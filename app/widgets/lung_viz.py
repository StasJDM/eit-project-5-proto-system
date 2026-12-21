"""Native Qt rendering of reconstructed EIT cross-sections.

Reconstruction values are painted as grid cells, with the ΔZ layer clipped to
the active lung contours. The widget uses QPainter to stay lightweight and
visually consistent with the monitor UI.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING

from PySide6.QtCore import QPointF, Qt, QRectF, QTimer, Signal
from PySide6.QtGui import (
    QColor, QFont, QFontMetricsF, QImage, QLinearGradient, QPainter, QPainterPath, QPen,
    QTransform,
)
from PySide6.QtWidgets import QWidget

from ..i18n import i18n, t
from ..color_maps import DEFAULT_COLOR_MAP_ID, resolve_color_map
from ..domain import ReconstructionMap
from ..styles import C
from ..reconstruction.geometry import GeometryProfile, geometry_profile

if TYPE_CHECKING:
    from ..application.peep import PeepResult


PEEP_SILENT_COLOR = "#d82d87"
PEEP_FUNCTIONAL_COLOR = "#69727d"
PEEP_HORIZON_COLOR = "#f3f5f7"
PEEP_CENTER_COLOR = "#ffffff"
PEEP_COV_HOM_COLOR = "#c8cdd3"


_THORAX_CONTOUR_MIN_WIDTH = 3.0
_THORAX_CONTOUR_MAX_WIDTH = 5.0
_ORIENTATION_FONT_COMPACT_PX = 15
_ORIENTATION_FONT_MIN_PX = 20
_ORIENTATION_FONT_MAX_PX = 28
# Check for new frames more often than the 25 Hz source produces them.
_LIVE_MAP_POLL_MS = 10


class LungVizWidget(QWidget):
    """EIT and Silent Spaces maps in direct patient orientation (L left, R right)."""

    activated = Signal()

    def __init__(self, parent=None, *, peep: bool = False):
        super().__init__(parent)
        self.setMinimumSize(180, 150)
        self._peep = peep
        self._peep_result: PeepResult | None = None
        self._cov_hom_visible = True
        self._phase = 0.0
        self._roi_vals: tuple[float, ...] = (0.0,) * 8
        self._delta_reconstruction: tuple[tuple[float, ...], ...] | None = None
        self._absolute_conductivity: tuple[tuple[float, ...], ...] | None = None
        self._display_mode = "delta"
        self._patient_tilt_degrees = 0
        self._color_limit: float | None = None
        self._two_color_visualization = True
        self._color_map_id = DEFAULT_COLOR_MAP_ID
        self._custom_color_low = "#29b6d1"
        self._custom_color_high = "#ffc857"
        self._palette = tuple(QColor(color) for color in resolve_color_map(
            self._color_map_id, self._custom_color_low, self._custom_color_high))
        self._neutral_color = QColor("#17232d")
        self._geometry_key = None
        self._image_key = None
        self._image = QImage()
        self._rendered_element_count = 0
        self._section_profile = geometry_profile("adult_ellipse")
        self._read_maps: Callable[
            [], tuple[GeometryProfile, ReconstructionMap | None, ReconstructionMap | None]
        ] | None = None
        self._map_timer = QTimer(self)
        self._map_timer.setTimerType(Qt.PreciseTimer)
        self._map_timer.setInterval(_LIVE_MAP_POLL_MS)
        self._map_timer.timeout.connect(self._refresh_live_maps)
        self._fullscreen_activation_enabled = False
        self._update_tooltip()
        i18n.language_changed.connect(self._on_language_changed)

    @property
    def reconstruction_shape(self) -> tuple[int, int] | None:
        reconstruction = self._displayed_map()
        if reconstruction is None:
            return None
        return len(reconstruction), len(reconstruction[0])

    @property
    def display_mode(self) -> str:
        return self._effective_display_mode()

    @property
    def delta_color_limit(self) -> float | None:
        return self._color_limit

    @property
    def patient_left_is_screen_left(self) -> bool:
        return True

    @property
    def rendered_element_count(self) -> int:
        """Number of finite elements painted during the most recent render."""
        return self._rendered_element_count

    @property
    def roi_grid_labels(self) -> tuple[tuple[str, str], ...]:
        """ROI labels in screen order: patient left, then patient right."""
        roi_count = len(self._roi_vals)
        if roi_count < 2 or roi_count % 2:
            return ()
        bands = roi_count // 2
        return tuple(
            (f"ROI_{bands + row + 1}", f"ROI_{row + 1}")
            for row in range(bands)
        )

    def _on_language_changed(self, _language: str) -> None:
        self._image_key = None
        self._update_tooltip()
        self.update()

    def set_fullscreen_activation_enabled(self, enabled: bool) -> None:
        self._fullscreen_activation_enabled = bool(enabled)
        self.setCursor(
            Qt.PointingHandCursor if self._fullscreen_activation_enabled else Qt.ArrowCursor
        )
        self._update_tooltip()

    def _update_tooltip(self) -> None:
        if self._peep:
            self.setToolTip(t("peep_silent_spaces"))
            return
        key = (
            "lung_fullscreen_open_tooltip"
            if self._fullscreen_activation_enabled
            else "lung_reconstruction_tooltip"
        )
        self.setToolTip(t(key))

    def set_peep_result(self, result: PeepResult) -> None:
        if result is self._peep_result:
            return
        self._peep_result = result
        self.update()

    def set_cov_hom_visible(self, visible: bool) -> None:
        if visible == self._cov_hom_visible:
            return
        self._cov_hom_visible = visible
        self._image_key = None
        self.update()

    def set_patient_tilt(self, degrees: int) -> None:
        """Rotate the EIT display independently of the PEEP gravity reference."""
        if self._peep or self._patient_tilt_degrees == degrees:
            return
        self._patient_tilt_degrees = degrees
        self._image_key = None
        self.update()

    @property
    def color_map_id(self) -> str:
        return self._color_map_id

    @property
    def two_color_visualization(self) -> bool:
        return self._two_color_visualization

    def set_color_settings(
        self,
        *,
        two_color: bool,
        color_map_id: str,
        custom_low: str = "#29b6d1",
        custom_high: str = "#ffc857",
    ) -> None:
        """Apply persisted colour preferences without changing map data."""
        self._two_color_visualization = bool(two_color)
        self._color_map_id = color_map_id
        self._custom_color_low = custom_low
        self._custom_color_high = custom_high
        self._palette = tuple(QColor(color) for color in resolve_color_map(
            color_map_id, custom_low, custom_high))
        self._image_key = None
        self.update()

    def set_section_profile(self, profile: GeometryProfile) -> None:
        """Use the same contour for masking, landmarks, and electrode placement."""

        if not isinstance(profile, GeometryProfile):
            raise TypeError("profile must be a GeometryProfile")
        if profile is self._section_profile or profile.cache_key() == self._section_profile.cache_key():
            return
        self._section_profile = profile
        self._geometry_key = self._image_key = None
        self.update()

    def follow_live_maps(
        self,
        read_maps: Callable[
            [], tuple[GeometryProfile, ReconstructionMap | None, ReconstructionMap | None]
        ],
    ) -> None:
        self._read_maps = read_maps
        if self.isVisible():
            self._refresh_live_maps()
            self._map_timer.start()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        if self._read_maps is not None:
            self._refresh_live_maps()
            self._map_timer.start()

    def hideEvent(self, event) -> None:
        self._map_timer.stop()
        super().hideEvent(event)

    def _refresh_live_maps(self) -> None:
        if self._read_maps is None:
            return
        profile, delta, absolute = self._read_maps()
        self.set_section_profile(profile)
        if self._update_maps(delta, absolute):
            self.update()

    @staticmethod
    def _thorax_contour_width(map_width: float) -> float:
        """Keep the outer section boundary prominent at every supported size."""
        return max(
            _THORAX_CONTOUR_MIN_WIDTH,
            min(_THORAX_CONTOUR_MAX_WIDTH, float(map_width) * 0.009),
        )

    def update_state(
        self,
        phase: float | None,
        roi_vals: Sequence[float | None],
        reconstruction_map: Sequence[Sequence[float]] | None = None,
        absolute_conductivity_map: Sequence[Sequence[float]] | None = None,
    ) -> None:
        previous_roi_count = len(self._roi_vals)
        self._phase = max(0.0, min(1.0, phase)) if phase is not None else 0.0
        self._roi_vals = tuple(
            float(value) if value is not None else 0.0 for value in roi_vals
        )
        if self._read_maps is None:
            map_changed = self._update_maps(reconstruction_map, absolute_conductivity_map)
        else:
            # A live widget gets its display maps from the frame timer.
            self.observe_delta_scale(reconstruction_map, absolute_conductivity_map is not None)
            map_changed = False
        if map_changed or len(self._roi_vals) != previous_roi_count:
            self.update()

    def _update_maps(
        self,
        reconstruction_map: Sequence[Sequence[float]] | None,
        absolute_conductivity_map: Sequence[Sequence[float]] | None,
    ) -> bool:
        if (reconstruction_map is self._delta_reconstruction
                and absolute_conductivity_map is self._absolute_conductivity):
            if reconstruction_map is None and absolute_conductivity_map is None:
                self._color_limit = None
            return False
        previous_map = self._displayed_map()
        previous_mode = self.display_mode
        previous_limit = self._color_limit
        if reconstruction_map is not self._delta_reconstruction:
            self._delta_reconstruction = self._validated_map(reconstruction_map)
        if absolute_conductivity_map is not self._absolute_conductivity:
            self._absolute_conductivity = self._validated_map(absolute_conductivity_map)
        self.observe_delta_scale(self._delta_reconstruction, self._absolute_conductivity is not None)
        return (
            previous_map is not self._displayed_map()
            or previous_mode != self.display_mode
            or previous_limit != self._color_limit
        )

    def observe_delta_scale(self, delta_map, has_absolute=False) -> None:
        """Latch the first nonzero delta range even while this view is hidden."""
        if delta_map is None and not has_absolute:
            self._color_limit = None
        if delta_map is not None and self._color_limit is None:
            frame_limit = max(
                abs(value) for row in delta_map for value in row
            )
            if frame_limit > 1e-9:
                self._color_limit = frame_limit

    def _effective_display_mode(self) -> str:
        if self._display_mode == "absolute" and self._absolute_conductivity is not None:
            return "absolute"
        return "delta"

    def _displayed_map(self) -> tuple[tuple[float, ...], ...] | None:
        if self._effective_display_mode() == "absolute":
            return self._absolute_conductivity
        return self._delta_reconstruction

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            self.activated.emit()
            if (
                not self._fullscreen_activation_enabled
                and self._delta_reconstruction is not None
                and self._absolute_conductivity is not None
            ):
                self._display_mode = (
                    "delta" if self._display_mode == "absolute" else "absolute"
                )
                self.update()
        super().mouseReleaseEvent(event)

    @staticmethod
    def _validated_map(
        values: Sequence[Sequence[float]] | None,
    ) -> tuple[tuple[float, ...], ...] | None:
        if values is None:
            return None
        if (type(values) is tuple and values and type(values[0]) is tuple and values[0]
                and all(type(row) is tuple and len(row) == len(values[0]) for row in values)
                and all(type(value) is float and math.isfinite(value)
                        for row in values for value in row)):
            return values
        try:
            result = tuple(tuple(float(value) for value in row) for row in values)
        except (TypeError, ValueError):
            return None
        if not result or not result[0]:
            return None
        width = len(result[0])
        if any(len(row) != width for row in result):
            return None
        if any(not math.isfinite(value) for row in result for value in row):
            return None
        return result

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        transform = painter.deviceTransform()
        scale = transform.m11()
        if (scale <= 0 or not scale.is_integer() or transform.m22() != scale or transform.m12() or transform.m21()
                or not transform.dx().is_integer() or not transform.dy().is_integer()):
            self._paint_contents(painter)
            return
        device = painter.device()
        key = (self.width(), self.height(), scale, device.logicalDpiX(), device.logicalDpiY(),
               self.display_mode, len(self._roi_vals), self._color_limit)
        map_source = self._peep_result if self._peep else self._displayed_map()
        if self._image_key != key or self._image_map is not map_source:
            self._image = QImage(math.ceil(self.width() * scale), math.ceil(self.height() * scale),
                                 QImage.Format_ARGB32_Premultiplied)
            self._image.setDevicePixelRatio(scale)
            self._image.setDotsPerMeterX(round(device.logicalDpiX() / 0.0254))
            self._image.setDotsPerMeterY(round(device.logicalDpiY() / 0.0254))
            self._image.fill(QColor(C["bg_panel"]))
            layer = QPainter(self._image)
            try:
                self._paint_contents(layer)
            finally:
                layer.end()
            self._image_key = key
            self._image_map = map_source
        painter.drawImage(0, 0, self._image)

    def _paint_contents(self, painter: QPainter) -> None:
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor(C["bg_panel"]))

        compact = self.width() < 190 or self.height() < 190
        absolute = self._effective_display_mode() == "absolute"
        if self._peep:
            side_reserve = 46  # Space for the L and R landmarks.
            legend_reserve = 0
        else:
            roi_label_gutter = 42 if compact else 54
            roi_line_extension = 7 if compact else 10
            outer_side_margin = 4 if compact else 8
            side_reserve = roi_label_gutter + roi_line_extension + outer_side_margin
            legend_font = QFont("Arial")
            legend_font.setPixelSize(12 if compact else 14)
            legend_metrics = QFontMetricsF(legend_font, painter.device())
            legend_width = math.ceil(max(
                legend_metrics.boundingRect("σ−").width(),
                legend_metrics.boundingRect("σ+").width(),
                9,
            )) + 4
            legend_reserve = legend_width + 6
        estimated_map_width = max(1, self.width() - 2 * side_reserve - legend_reserve)
        landmark_font_size = self._orientation_font_size(
            estimated_map_width,
            compact,
        )
        landmark_box_size = landmark_font_size + (7 if compact else 9)
        top_landmark_h = landmark_box_size + 8
        bottom_h = landmark_box_size + (22 if compact else 24)

        painter.setPen(QColor(C["text_dim"]))
        painter.setFont(QFont("Arial", 10 if compact else 13, QFont.Bold))
        title_key = "lung_absolute_conductivity_map" if absolute else "lung_reconstruction_map"
        title = t("peep_silent_spaces" if self._peep else title_key)
        title_rect = QRectF(4, 0, self.width() - 8, self.height())
        title_flags = Qt.AlignCenter | Qt.TextWordWrap
        title_h = max(
            22 if compact else 30,
            math.ceil(painter.boundingRect(title_rect, title_flags, title).height()) + 4,
        )
        title_rect.setHeight(title_h)
        painter.drawText(title_rect, title_flags, title)

        available_h = max(
            1,
            self.height() - title_h - top_landmark_h - bottom_h,
        )
        map_size = min(estimated_map_width, available_h)
        map_left = (self.width() + legend_reserve - map_size) // 2
        map_top = title_h + top_landmark_h + (available_h - map_size) // 2
        map_rect = QRectF(map_left, map_top, map_size, map_size)
        legend_left = map_left - side_reserve - legend_reserve
        legend_center_y = map_rect.center().y()
        painter.save()
        if self._patient_tilt_degrees:
            viewport_left = legend_left + legend_reserve
            viewport = QRectF(
                viewport_left, title_h + 3,
                self.width() - viewport_left - 3, self.height() - title_h - 6,
            )
            map_rect, transform = self._tilted_map_layout(
                viewport, map_size, side_reserve, compact,
            )
            legend_center_y = viewport.center().y()
            painter.setWorldTransform(transform, combine=True)
        painter.setPen(QPen(QColor(C["border"]), 1))
        painter.setBrush(QColor(C["bg_card"]))
        painter.drawRoundedRect(map_rect.adjusted(-3, -3, 3, 3), 7, 7)

        self._draw_map(painter, map_rect)
        if not self._peep:
            self._draw_roi_grid(
                painter,
                map_rect,
                compact,
                label_gutter=roi_label_gutter,
                line_extension=roi_line_extension,
            )
        self._draw_orientation(painter, map_rect, compact)
        self._draw_patient_table(painter, map_rect, compact)
        painter.restore()
        if self._peep:
            return
        legend_height = min(180.0, max(32.0, map_rect.width() * 0.8))
        legend_area = QRectF(
            legend_left,
            legend_center_y - legend_height / 2,
            legend_width,
            legend_height,
        )
        self._draw_legend(
            painter, legend_area, legend_font, math.ceil(legend_metrics.height()),
            absolute,
        )

    def _tilted_map_layout(
        self, viewport: QRectF, map_size: float, side: float, compact: bool,
    ) -> tuple[QRectF, QTransform]:
        rotation = QTransform().rotate(self._patient_tilt_degrees)

        def display_bounds(rect: QRectF) -> QRectF:
            bounds = rotation.mapRect(rect.adjusted(-side, -4, side, 4))
            bounds = bounds.united(rotation.mapRect(self._patient_table_rect(rect, compact)))
            for _, landmark in self._orientation_rects(rect, compact):
                landmark.moveCenter(rotation.map(landmark.center()))
                bounds = bounds.united(landmark)
            return bounds

        # Reduce the map area only when the rotated annotations reach a widget edge.
        rect = QRectF(0, 0, map_size, map_size)
        bounds = display_bounds(rect)
        if bounds.width() > viewport.width() or bounds.height() > viewport.height():
            low, high = 1.0, map_size
            for _ in range(8):
                size = (low + high) / 2
                candidate = display_bounds(QRectF(0, 0, size, size))
                if candidate.width() <= viewport.width() and candidate.height() <= viewport.height():
                    low = size
                else:
                    high = size
            rect = QRectF(0, 0, low, low)
            bounds = display_bounds(rect)
        transform = QTransform()
        transform.translate(viewport.center().x(), viewport.center().y())
        transform.translate(-bounds.center().x(), -bounds.center().y())
        transform.rotate(self._patient_tilt_degrees)
        return rect, transform

    def _draw_map(self, painter: QPainter, rect: QRectF) -> None:
        self._rendered_element_count = 0
        result = self._peep_result
        if self._peep:
            values = result.lung_mask if result is not None and result.available else None
        else:
            values = self._displayed_map()
        if values is None:
            if self._peep:
                painter.setPen(QColor(C["text"]))
                painter.setFont(self.font())
                message = (
                    "peep_no_lung_roi" if result is not None and result.reason == "no_lung_roi"
                    else "peep_not_available"
                )
                painter.drawText(
                    rect.adjusted(8, 0, -8, 0), Qt.AlignCenter | Qt.TextWordWrap, t(message),
                )
            else:
                painter.setPen(QColor(C["text_lo"]))
                painter.setFont(QFont("Arial", 9))
                symbol = "σ rel.\n—" if self._effective_display_mode() == "absolute" else "ΔZ\n—"
                painter.drawText(rect, Qt.AlignCenter, symbol)
            return

        rows, columns = len(values), len(values[0])
        key = (rect.getRect(), rows, columns)
        if key != self._geometry_key:
            (
                self._cells, self._delta_cells, self._lung_clip, self._lungs,
                self._thorax, self._electrodes,
            ) = self._map_geometry(rect, rows, columns)
            self._geometry_key = key
        painter.setRenderHint(QPainter.Antialiasing, False)
        painter.setPen(QPen(QColor(255, 255, 255, 18), 0.45))
        if self._peep:
            silent = QColor(PEEP_SILENT_COLOR)
            functional = QColor(PEEP_FUNCTIONAL_COLOR)
            for row, column, cell in self._cells:
                if values[row][column]:
                    painter.setBrush(silent if result.silent_mask[row][column] else functional)
                    painter.drawRect(cell)
                    self._rendered_element_count += 1
        else:
            delta = self._effective_display_mode() == "delta"
            cells = self._delta_cells if delta else self._cells
            if cells:
                painter.save()
                if delta:
                    painter.setClipPath(self._lung_clip, Qt.IntersectClip)
                for row, column, cell in cells:
                    painter.setBrush(self._element_color(values[row][column]))
                    painter.drawRect(cell)
                painter.restore()
                self._rendered_element_count = len(cells)
        painter.setRenderHint(QPainter.Antialiasing, True)
        self._draw_section_contours(painter, rect, self._lungs, self._thorax)
        if not self._peep:
            painter.setPen(QPen(QColor(185, 211, 225, 85), 0.8, Qt.DashLine))
            painter.drawLine(
                rect.center().x(), rect.top() + rect.height() * 0.13,
                rect.center().x(), rect.bottom() - rect.height() * 0.13,
            )

        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#40c4ff"))
        for electrode in self._electrodes:
            painter.drawEllipse(electrode)
        if self._peep:
            self._draw_peep_markers(painter, rect, rows, columns, result)

    def _draw_section_contours(self, painter, rect, lungs, thorax) -> None:
        painter.setBrush(Qt.NoBrush if self._peep else QColor(190, 177, 151, 24))
        painter.setPen(QPen(QColor(225, 214, 191, 185), 1.6))
        for lung in lungs:
            painter.drawPath(lung)
        painter.setBrush(Qt.NoBrush)
        thorax_pen = QPen(
            QColor(185, 211, 225, 205),
            self._thorax_contour_width(rect.width()),
        )
        thorax_pen.setCapStyle(Qt.RoundCap)
        thorax_pen.setJoinStyle(Qt.RoundJoin)
        painter.setPen(thorax_pen)
        painter.drawPath(thorax)

    def _draw_peep_markers(
        self, painter: QPainter, rect: QRectF, rows: int, columns: int, result: PeepResult,
    ) -> None:
        def image_point(x: float, y: float) -> QPointF:
            return QPointF(
                rect.right() - (x + 0.5) * rect.width() / columns,
                rect.top() + (y + 0.5) * rect.height() / rows,
            )

        if result.horizon_line is not None:
            start, end = result.horizon_line
            painter.setPen(QPen(QColor(PEEP_HORIZON_COLOR), 2))
            painter.drawLine(image_point(*start), image_point(*end))
        if self._cov_hom_visible and result.cov_hom_center is not None:
            painter.setPen(QPen(QColor(PEEP_COV_HOM_COLOR), 3))
            painter.setBrush(Qt.NoBrush)
            painter.drawEllipse(image_point(*result.cov_hom_center), 10, 10)
        if result.cov_x_percent is not None and result.cov_y_percent is not None:
            center = image_point(
                result.cov_x_percent / 100.0 * (columns - 1),
                result.cov_y_percent / 100.0 * (rows - 1),
            )
            painter.setPen(QPen(QColor(PEEP_CENTER_COLOR), 2))
            painter.setBrush(QColor(PEEP_CENTER_COLOR))
            painter.drawEllipse(center, 5, 5)

    def _map_geometry(self, rect, rows, columns):
        extent = self._section_profile.map_extent()
        cell_w = rect.width() / columns
        cell_h = rect.height() / rows
        cells = []
        for row_index in range(rows):
            y0 = rect.top() + row_index * cell_h
            y1 = rect.top() + (row_index + 1) * cell_h
            for column_index in range(columns):
                physical_x = -extent + (column_index + 0.5) * (2.0 * extent / columns)
                physical_y = extent - (row_index + 0.5) * (2.0 * extent / rows)
                if not self._section_profile.contains_point(physical_x, physical_y):
                    continue
                # Reconstruction coordinates use the radiological convention.
                # Mirror only the presentation so the patient's left side is
                # also on the left side of the operator's screen.
                display_column = columns - 1 - column_index
                x0 = rect.left() + display_column * cell_w
                x1 = rect.left() + (display_column + 1) * cell_w
                cells.append((row_index, column_index, QRectF(x0, y0, x1 - x0, y1 - y0)))
        lungs, thorax, electrodes = self._section_geometry(rect)
        lung_clip = QPainterPath()
        lung_clip.setFillRule(Qt.WindingFill)
        delta_cells = []
        if lungs and not self._peep:
            for lung in lungs:
                lung_clip.addPath(lung)
            delta_cells = [cell for cell in cells if lung_clip.intersects(cell[2])]

        return cells, delta_cells, lung_clip, lungs, thorax, electrodes

    def _section_geometry(self, rect):
        extent = self._section_profile.map_extent()
        lungs = []
        if self._section_profile.lungs_enabled:
            for side in ("left", "right"):
                lung = QPainterPath()
                lung_points = [
                    (
                        rect.center().x() - x / (2 * extent) * rect.width(),
                        rect.center().y() - y / (2 * extent) * rect.height(),
                    ) for x, y in self._section_profile.lung_polygon(side)
                ]
                lung.moveTo(*lung_points[0])
                for point in lung_points[1:]:
                    lung.lineTo(*point)
                lung.closeSubpath()
                lungs.append(lung)

        thorax = QPainterPath()
        contour_points: list[tuple[float, float]] = []
        for index in range(128):
            angle = 2.0 * math.pi * index / 128
            radius = self._section_profile.radius_at(angle)
            # Presentation mirrors the reconstruction x-axis.
            sx = rect.center().x() - radius * math.cos(angle) / (2 * extent) * rect.width()
            sy = rect.center().y() - radius * math.sin(angle) / (2 * extent) * rect.height()
            contour_points.append((sx, sy))
        if contour_points:
            thorax.moveTo(*contour_points[0])
            for point in contour_points[1:]:
                thorax.lineTo(*point)
            thorax.closeSubpath()
        electrodes = []
        dot = max(1.4, rect.width() * 0.012)
        for index in range(16):
            angle = 2 * math.pi * index / 16 - math.pi / 2
            radius = self._section_profile.radius_at(angle)
            x = rect.center().x() - radius * math.cos(angle) / (2 * extent) * rect.width()
            y = rect.center().y() - radius * math.sin(angle) / (2 * extent) * rect.height()
            electrodes.append(QRectF(x - dot, y - dot, dot * 2, dot * 2))
        return lungs, thorax, electrodes

    def _draw_roi_grid(
        self,
        painter: QPainter,
        rect: QRectF,
        compact: bool,
        *,
        label_gutter: float,
        line_extension: float,
    ) -> None:
        """Draw rectangular ROIs across the complete reconstruction area."""
        labels = self.roi_grid_labels
        if not labels:
            return

        rows = len(labels)
        cell_h = rect.height() / rows

        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, False)
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(QColor(238, 247, 252, 205), 1.25))
        painter.drawLine(rect.left(), rect.top(), rect.left(), rect.bottom())
        painter.drawLine(rect.center().x(), rect.top(), rect.center().x(), rect.bottom())
        painter.drawLine(rect.right(), rect.top(), rect.right(), rect.bottom())
        for row in range(rows + 1):
            y = rect.top() + row * cell_h
            painter.drawLine(
                rect.left() - line_extension,
                y,
                rect.right() + line_extension,
                y,
            )

        font_size = max(6, min(9 if compact else 11, int(cell_h * 0.34)))
        painter.setFont(QFont("Arial", font_size, QFont.Bold))
        label_padding = 3.0
        for row, row_labels in enumerate(labels):
            for column, label in enumerate(row_labels):
                if column == 0:
                    cell = QRectF(
                        rect.left() - line_extension - label_gutter - 3.0,
                        rect.top() + row * cell_h,
                        label_gutter,
                        cell_h,
                    )
                    alignment = Qt.AlignRight | Qt.AlignVCenter
                else:
                    cell = QRectF(
                        rect.right() + line_extension + 3.0,
                        rect.top() + row * cell_h,
                        label_gutter,
                        cell_h,
                    )
                    alignment = Qt.AlignLeft | Qt.AlignVCenter
                bounds = painter.boundingRect(cell, alignment, label)
                background = bounds.adjusted(
                    -label_padding, -1.0, label_padding, 1.0
                ).intersected(cell.adjusted(1.0, 1.0, -1.0, -1.0))
                painter.fillRect(background, QColor(8, 18, 26, 165))
                painter.setPen(QColor(248, 252, 255, 235))
                painter.drawText(cell, alignment, label)
        painter.restore()

    def _element_color(self, value: float) -> QColor:
        low_color, high_color = self._palette
        neutral = self._neutral_color
        if self._effective_display_mode() == "absolute":
            if value <= 0.0:
                return QColor("#101820")
            level = max(-1.5, min(1.5, math.log(value))) / 3.0 + 0.5
            if not self._two_color_visualization:
                return self._mix(neutral, high_color, level)
            if level < 0.5:
                return self._mix(low_color, neutral, level * 2.0)
            return self._mix(neutral, high_color, (level - 0.5) * 2.0)
        level = max(-1.0, min(1.0, value / max(self._color_limit or 0.0, 1e-9)))
        if not self._two_color_visualization:
            return self._mix(neutral, high_color, abs(level))
        if level < 0.0:
            return self._mix(neutral, low_color, abs(level))
        return self._mix(neutral, high_color, level)

    @staticmethod
    def _mix(low: QColor, high: QColor, amount: float) -> QColor:
        amount = max(0.0, min(1.0, amount))
        return QColor(
            round(low.red() + (high.red() - low.red()) * amount),
            round(low.green() + (high.green() - low.green()) * amount),
            round(low.blue() + (high.blue() - low.blue()) * amount),
        )

    @staticmethod
    def _orientation_font_size(map_width: float, compact: bool) -> int:
        if compact:
            return _ORIENTATION_FONT_COMPACT_PX
        return max(
            _ORIENTATION_FONT_MIN_PX,
            min(_ORIENTATION_FONT_MAX_PX, round(float(map_width) * 0.055)),
        )

    def _orientation_rects(
        self,
        rect: QRectF,
        compact: bool,
    ) -> tuple[tuple[str, QRectF], ...]:
        font_size = self._orientation_font_size(rect.width(), compact)
        box_size = font_size + (7 if compact else 9)
        top = rect.top() - box_size - 4
        return (
            (
                "L",
                QRectF(rect.left() - box_size - 3, top, box_size, box_size),
            ),
            (
                "V",
                QRectF(
                    rect.center().x() - box_size / 2,
                    top,
                    box_size,
                    box_size,
                ),
            ),
            (
                "R",
                QRectF(rect.right() + 3, top, box_size, box_size),
            ),
            (
                "D",
                QRectF(
                    rect.center().x() - box_size / 2,
                    rect.bottom() + 4,
                    box_size,
                    box_size,
                ),
            ),
        )

    def _draw_orientation(self, painter: QPainter, rect: QRectF, compact: bool) -> None:
        """Draw large, unambiguous patient-orientation landmarks."""
        painter.save()
        font_size = self._orientation_font_size(rect.width(), compact)
        font = QFont("Arial")
        font.setPixelSize(font_size)
        font.setBold(True)
        painter.setFont(font)

        for label, label_rect in self._orientation_rects(rect, compact):
            painter.save()
            center = label_rect.center()
            painter.translate(center)
            painter.rotate(-self._patient_tilt_degrees)
            painter.translate(-center)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(8, 18, 26, 190))
            painter.drawRoundedRect(label_rect, 5, 5)
            painter.setPen(QColor(245, 250, 253, 245))
            painter.drawText(label_rect, Qt.AlignCenter, label)
            painter.restore()
        painter.restore()

    def _patient_table_rect(self, rect: QRectF, compact: bool) -> QRectF:
        font_size = self._orientation_font_size(rect.width(), compact)
        box_size = font_size + (7 if compact else 9)
        thickness = 5.0 if compact else 7.0
        top = rect.bottom() + 4 + box_size + 4
        width = min(360.0, rect.width() * 0.78)
        return QRectF(
            rect.center().x() - width / 2,
            top,
            width,
            thickness,
        )

    def _draw_patient_table(
        self,
        painter: QPainter,
        rect: QRectF,
        compact: bool,
    ) -> None:
        """Show the patient table below the dorsal side of the section."""
        table = self._patient_table_rect(rect, compact)
        if table.isEmpty():
            return
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(185, 211, 225, 225))
        radius = table.height() / 2
        painter.drawRoundedRect(table, radius, radius)
        painter.restore()

    def _draw_legend(
        self,
        painter: QPainter,
        area: QRectF,
        font: QFont,
        label_height: float,
        absolute: bool,
    ) -> None:
        center_x = area.center().x()
        bar = QRectF(center_x - 4.5, area.top(), 9.0, area.height())
        gradient = QLinearGradient(center_x, bar.bottom(), center_x, bar.top())
        limit = self._color_limit or 1e-9
        stops = (math.exp(-1.5), 1.0, math.exp(1.5)) if absolute else (-limit, 0.0, limit)
        for position, value in zip((0.0, 0.5, 1.0), stops):
            gradient.setColorAt(position, self._element_color(value))
        painter.fillRect(bar, gradient)
        painter.setPen(QColor(C["text"]))
        painter.setFont(font)
        low_label, high_label = ("σ−", "σ+") if absolute else ("−", "+")
        painter.drawText(
            QRectF(area.left(), bar.top() - label_height - 3, area.width(), label_height),
            Qt.AlignCenter, high_label,
        )
        painter.drawText(
            QRectF(area.left(), bar.bottom() + 3, area.width(), label_height),
            Qt.AlignCenter, low_label,
        )
