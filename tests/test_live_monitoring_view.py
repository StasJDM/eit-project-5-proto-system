import os
import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QImage
from PySide6.QtCore import QPoint, QPointF, QRectF, Qt
from PySide6.QtTest import QSignalSpy, QTest

from app.application import (
    EngineeringSettings, EngineeringSettingsService, EventBus, MonitoringService,
    MonitoringSnapshot, MonitoringView,
)
from app.application.peep import PeepResult
from app.config import AppConfig
from app.data_sources import SimulationDataSource, create_data_source
from app.domain import DataQuality, EITFrame
from app.reconstruction.geometry import geometry_profile
from app.screens.analysis_screen import AnalysisScreen
from app.screens.express_monitoring_screen import ExpressMonitoringScreen
from app.screens.main_screen import MainScreen
from app.screens.peep_screen import PeepScreen
from app.screens.trends_screen import TrendsScreen
from app.widgets.lung_viz import LungVizWidget
from app.widgets.waveform_panel import (
    RegionalWaveformPanel, WaveformPanel, _relative_markers,
)


class StaticMonitoring:
    def __init__(self, view: MonitoringView):
        self.view = view
        self.requested_windows = []

    @property
    def snapshot(self):
        return self.view.snapshot

    def get_waveforms(self, window_sec=60.0):
        return self.view.waveforms

    def read_view(self, window_sec=60.0):
        self.requested_windows.append(window_sec)
        return self.view


class MemorySettingsRepository:
    def __init__(self):
        self.values = {}

    def load(self):
        return dict(self.values)

    def save(self, values):
        self.values.update(values)


class LiveMonitoringViewTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_live_window_freezes_on_pause_and_clears_on_stop(self):
        service = MonitoringService(
            SimulationDataSource(seed=19, playback_speed=100.0),
            EventBus(),
            buffer_seconds=30,
        )
        try:
            service.start()
            service.prime(400)
            live = service.read_view(window_sec=2.0)
            self.assertEqual(live.snapshot.stream_state, "live")
            self.assertEqual(live.waveforms["global"].size, 50)
            self.assertEqual(live.waveforms["velocity"].size, 50)
            self.assertTrue(np.all(np.isfinite(live.waveforms["velocity"])))
            self.assertEqual(live.waveforms["global"].size, live.waveforms["rois"][0].size)
            self.assertEqual(len(live.snapshot.reconstruction_map), 64)
            self.assertEqual(len(live.snapshot.reconstruction_map[0]), 64)
            self.assertIsNotNone(service.read_rvd()[1])

            service.suspend()
            frozen = service.read_view(window_sec=2.0)
            frozen_again = service.read_view(window_sec=2.0)
            self.assertEqual(frozen.snapshot.stream_state, "frozen")
            self.assertEqual(frozen.snapshot.quality, DataQuality.STALE)
            self.assertEqual(
                frozen.waveforms["global"].tolist(),
                frozen_again.waveforms["global"].tolist(),
            )
            self.assertEqual(
                frozen.snapshot.reconstruction_map,
                frozen_again.snapshot.reconstruction_map,
            )
            _, delta, absolute = service.read_lung_maps()
            self.assertIsNotNone(delta)
            self.assertIs(delta, service.read_lung_maps()[1])
            self.assertIs(absolute, frozen.snapshot.absolute_conductivity_map)

            service.stop()
            cleared = service.read_view(window_sec=2.0)
            self.assertEqual(cleared.snapshot.stream_state, "empty")
            self.assertEqual(cleared.snapshot.quality, DataQuality.UNAVAILABLE)
            self.assertEqual(cleared.waveforms["global"].size, 0)
            self.assertIsNone(cleared.snapshot.reconstruction_map)
            self.assertEqual(service.read_lung_maps()[1:], (None, None))
            self.assertIsNone(service.read_rvd()[1])
        finally:
            service.stop()

    def test_delta_display_averages_recent_frames_and_restarts_after_a_gap(self):
        service = MonitoringService(SimulationDataSource(seed=19), EventBus())
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)

        def accept_sample(number, offset_ms, value):
            frame = EITFrame(
                sequence_number=number,
                timestamp_utc=start + timedelta(milliseconds=offset_ms),
                belt_index=0,
                global_impedance=value,
                roi_impedance=(value,) * 8,
                reconstructed_delta_z=((value, -value),),
                absolute_conductivity=((value, value),),
                quality=DataQuality.VALID,
                simulated=True,
            )
            service._accept_frame(frame)
            return frame

        try:
            for number in range(6):
                frame = accept_sample(number, number * 40, float(number))
            _, delta, absolute = service.read_lung_maps()
            self.assertEqual(delta, ((3.0, -3.0),))
            self.assertIs(delta, service.read_lung_maps()[1])
            self.assertIs(absolute, frame.absolute_conductivity)
            self.assertIs(service.snapshot.reconstruction_map, frame.reconstructed_delta_z)

            frame = accept_sample(6, 600, 20.0)
            self.assertIs(service.read_lung_maps()[1], frame.reconstructed_delta_z)
            self.assertEqual(tuple(service._rvd_frames), (frame,))
            frame = accept_sample(8, 680, 30.0)
            self.assertIs(service.read_lung_maps()[1], frame.reconstructed_delta_z)
            self.assertEqual(tuple(service._rvd_frames), (frame,))
        finally:
            service.stop()

    def test_default_monitoring_buffer_allocates_full_120_second_window(self):
        service = MonitoringService(
            SimulationDataSource(seed=23, playback_speed=100.0),
            EventBus(),
        )
        try:
            self.assertEqual(service._buffer_seconds, 120)
            self.assertEqual(service._aeration._capacity, 3000)
        finally:
            service.stop()

    def test_main_screen_uses_one_configurable_atomic_view_and_ignores_quality(self):
        empty = {"time": [], "global": [], "rois": [[] for _ in range(8)]}
        monitoring = StaticMonitoring(MonitoringView(
            snapshot=MonitoringSnapshot(
                quality=DataQuality.DEGRADED,
                quality_reason="source_quality_degraded",
                stream_state="live",
            ),
            waveforms=empty,
        ))
        screen = MainScreen(monitoring, display_window_sec=12.5)
        try:
            self.assertEqual(monitoring.requested_windows, [12.5])
            bar = screen.waves.monitoring_moment_bar
            self.assertFalse(bar.isHidden())
            self.assertEqual(bar.height(), 18)
            self.assertIn("качество в норме", screen._quality_banner.text())
            self.assertNotIn("источник сообщил низкое качество", screen._quality_banner.toolTip())
            self.assertNotIn("source_quality_degraded", screen._quality_banner.toolTip())
            screen._on_paint()
            self.assertEqual(monitoring.requested_windows, [12.5, 12.5])
        finally:
            screen.close()

    def test_main_screen_applies_saved_graph_display_period_immediately(self):
        empty = {"time": [], "global": [], "rois": [[] for _ in range(8)]}
        monitoring = StaticMonitoring(MonitoringView(
            snapshot=MonitoringSnapshot(),
            waveforms=empty,
        ))
        settings = EngineeringSettingsService(MemorySettingsRepository(), EventBus())
        screen = MainScreen(monitoring, engineering_settings=settings)
        try:
            self.assertEqual(monitoring.requested_windows, [60.0])
            settings.save(EngineeringSettings(graph_display_period_seconds=90))
            screen._on_paint()
            self.assertEqual(monitoring.requested_windows[-1], 90.0)
        finally:
            screen.close()

    def test_one_decimal_setting_applies_across_monitoring_and_trends(self):
        signal = np.array([0.0, 1.0, 0.0])
        snapshot = MonitoringSnapshot(
            rr=15.126, t_pct=100.0, r_pct=57.1259, l_pct=42.8741,
            lr_ratio=57.1259 / 42.8741, vd_ratio=0.6254,
            roi_pct=(12.1789,) * 8, tvi=-0.0001, peep=PeepResult(fls_percent=61.2345),
        )
        monitoring = StaticMonitoring(MonitoringView(
            snapshot=snapshot,
            waveforms={"time": signal, "global": signal, "rois": [signal] * 8},
        ))
        settings = EngineeringSettingsService(MemorySettingsRepository(), EventBus())
        main = MainScreen(monitoring, engineering_settings=settings)
        express = ExpressMonitoringScreen(monitoring, engineering_settings=settings)
        analysis = AnalysisScreen(monitoring, engineering_settings=settings)
        peep = PeepScreen(monitoring, engineering_settings=settings)
        trends = TrendsScreen(monitoring, engineering_settings=settings)
        try:
            settings.save(EngineeringSettings(display_decimal_places=3))
            for screen in (main, express, analysis, peep):
                screen._on_paint()

            self.assertEqual(main.left.box_rr._lbl_val.text(), "15.126")
            self.assertEqual(main.left.box_tvi._lbl_val.text(), "0.000")
            self.assertEqual(main.left.box_lr._lbl_title.text(), "R/L, %")
            self.assertEqual(main.left.box_lr._lbl_val.text(), "133.241")
            self.assertEqual(main.left.box_vd._lbl_title.text(), "V/D, %")
            self.assertEqual(main.left.box_vd._lbl_val.text(), "62.540")
            self.assertEqual(main.waves.rows_r[0].lbl_pct.text(), "12.179")
            self.assertEqual(express.metric_rr.value.text(), "15.126")
            self.assertEqual(express.metric_vd.unit.text(), "%")
            self.assertEqual(express.metric_vd.value.text(), "62.540")
            self.assertEqual(express.metric_lr.value.text(), "0.751")
            self.assertEqual(express.metric_rl.unit.text(), "%")
            self.assertEqual(express.metric_rl.value.text(), "133.241")
            self.assertEqual(analysis._global_tab._left.bx_rr._v.text(), "15.126")
            self.assertEqual(analysis._global_tab._left.bx_lr._v.text(), "133.241")
            self.assertEqual(analysis._global_tab._left.bx_vd._v.text(), "62.540")
            self.assertEqual(peep._tab.bx_fls._v.text(), "61.234")

            analysis._switch_tab(1)
            analysis._on_paint()
            self.assertEqual(analysis._reg_tab.bx_r._v.text(), "57.126")
            self.assertEqual(analysis._reg_tab.bx_lr._v.text(), "133.241")
            self.assertEqual(analysis._reg_tab.bx_vd._v.text(), "62.540")

            trend_data = {
                "time": np.array([0.0]),
                "axis_range": (0.0, 1.0),
                "metrics": {"right_left_ratio": [1.25], "ventral_dorsal_ratio": [0.625]},
            }
            for tab in (trends.tab_global, trends.tab_all):
                tab.refresh(trend_data)
                rows = {code: index for index, (_, code, _) in enumerate(tab.metrics)}
                for code, expected in (("right_left_ratio", "125.000"), ("ventral_dorsal_ratio", "62.500")):
                    row = rows[code]
                    self.assertIn("%", tab.table.verticalHeaderItem(row).text())
                    self.assertEqual(tab.table.item(row, 0).text(), expected)

            table = trends.tab_global.table
            table.set_series([np.array([15.126]) for _ in table.metrics], [0.0], (0.0, 1.0))
            self.assertEqual(table.item(0, 0).text(), "15.126")
            self.assertEqual(table.item(0, 0).data(Qt.UserRole), 15.126)
            self.assertEqual(snapshot.rr, 15.126)

            for left, right, expected in (
                (100.0, 0.0, "—"), (0.0, 100.0, "0.000"),
                (None, 100.0, "—"), (100.0, None, "—"),
            ):
                with self.subTest(left=left, right=right):
                    monitoring.view = replace(
                        monitoring.view, snapshot=replace(snapshot, l_pct=left, r_pct=right),
                    )
                    express._on_paint()
                    self.assertEqual(express.metric_lr.value.text(), expected)
        finally:
            for screen in (main, express, analysis, peep, trends):
                screen.close()

    def test_main_screen_time_strip_is_passive_during_looping_playback(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        recording = Path(directory.name) / "loop.csv"
        recording.write_text(
            "\n".join(";".join([str(value)] * 208) for value in (0.1, 0.2, 0.3, 0.4)),
            encoding="utf-8",
        )
        source = create_data_source(AppConfig.from_env({"EIT_FROMFILE_PATH": str(recording)}))
        monitoring = MonitoringService(source, EventBus())
        screen = MainScreen(monitoring)
        try:
            screen.resize(1280, 800)
            screen.show()
            monitoring.start()
            monitoring.prime(len(source.recording.frames) + 1)
            monitoring.suspend()
            self.app.processEvents()
            screen._on_paint()
            bar = screen.waves.monitoring_moment_bar
            y = bar.height() // 2
            self.assertTrue(bar.isVisible())
            self.assertEqual(bar.height(), 18)
            self.assertIsNotNone(bar.current_seconds)
            position = source.position_seconds
            self.assertGreater(position, source.duration_seconds)

            QTest.mouseClick(bar, Qt.LeftButton, pos=QPoint(3, y))
            QTest.mousePress(bar, Qt.LeftButton, pos=QPoint(bar.width() - 12, y))
            QTest.mouseMove(bar, QPoint(3, y))
            QTest.mouseRelease(bar, Qt.LeftButton, pos=QPoint(3, y))

            self.assertEqual(source.position_seconds, position)
            self.assertFalse(monitoring.is_running)
        finally:
            monitoring.stop()
            screen.close()

    def test_visible_lung_map_refreshes_between_monitoring_view_reads(self):
        monitoring = StaticMonitoring(MonitoringView(
            snapshot=MonitoringSnapshot(),
            waveforms={"time": [], "global": [], "rois": [[] for _ in range(8)]},
        ))
        profile = geometry_profile("adult_ellipse")
        monitoring.read_lung_maps = Mock(return_value=(profile, None, None))
        screen = MainScreen(monitoring)
        screen._paint_timer.stop()
        screen.show()
        widget = screen.left.lung_viz
        try:
            reads = len(monitoring.requested_windows)
            timer = QSignalSpy(widget._map_timer.timeout)
            delta, absolute = ((1.0, -1.0),), ((0.5, 1.5),)
            monitoring.read_lung_maps.return_value = (profile, delta, absolute)
            self.assertTrue(timer.wait(500))
            self.assertIs(widget._displayed_map(), delta)
            self.assertEqual(len(monitoring.requested_windows), reads)
            # The regular snapshot still carries the original, unsmoothed map.
            monitoring.view = MonitoringView(
                snapshot=MonitoringSnapshot(reconstruction_map=((10.0, -10.0),)),
                waveforms=monitoring.view.waveforms,
            )
            screen._on_paint()
            self.assertIs(widget._displayed_map(), delta)

            widget.hide()
            monitoring.read_lung_maps.reset_mock()
            self.assertFalse(widget._map_timer.isActive())
            QTest.qWait(40)
            monitoring.read_lung_maps.assert_not_called()

            # The first visible paint uses the current frame when re-enabled.
            next_delta = ((2.0, -2.0),)
            monitoring.read_lung_maps.return_value = (profile, next_delta, absolute)
            widget.show()
            self.assertIs(widget._displayed_map(), next_delta)
            self.assertEqual(widget.delta_color_limit, 1.0)
        finally:
            screen.close()

    def test_reconstruction_widget_paints_lung_cells_in_delta_mode(self):
        reconstruction = tuple(
            tuple(float(row * 64 + column) for column in range(64))
            for row in range(64)
        )
        widget = LungVizWidget()
        widget.resize(260, 260)
        absolute = tuple(
            tuple(0.5 + value / 4096.0 for value in row)
            for row in reconstruction
        )
        widget.update_state(0.5, (12.5,) * 8, reconstruction, absolute)
        fixed_limit = widget.delta_color_limit
        widget.update_state(
            0.6,
            (13.0,) * 8,
            tuple(tuple(value * 10.0 for value in row) for row in reconstruction),
            absolute,
        )
        image = QImage(widget.size(), QImage.Format_ARGB32)
        image.fill(0)
        widget.render(image)
        try:
            self.assertEqual(widget.reconstruction_shape, (64, 64))
            self.assertEqual(widget.display_mode, "delta")
            self.assertTrue(widget.patient_left_is_screen_left)
            self.assertEqual(widget.delta_color_limit, fixed_limit)
            delta_count = widget.rendered_element_count
            self.assertGreater(delta_count, 0)
            self.assertEqual(
                widget.roi_grid_labels,
                (
                    ("ROI_5", "ROI_1"),
                    ("ROI_6", "ROI_2"),
                    ("ROI_7", "ROI_3"),
                    ("ROI_8", "ROI_4"),
                ),
            )
            self.assertFalse(image.isNull())
            QTest.mouseClick(widget, Qt.LeftButton)
            self.assertEqual(widget.display_mode, "absolute")
            widget.render(image)
            self.assertGreater(widget.rendered_element_count, 64 * 64 // 2)
            self.assertLess(delta_count, widget.rendered_element_count)
            QTest.mouseClick(widget, Qt.LeftButton)
            self.assertEqual(widget.display_mode, "delta")
        finally:
            widget.close()

    def test_reconstruction_delta_fill_follows_active_lung_contours(self):
        widget = LungVizWidget()
        widget.resize(600, 440)
        profile = geometry_profile("adult_ellipse")

        def render_pixels(value):
            # A single cell covers the section, so only contour clipping can
            # keep its color from reaching the gaps outside the lungs.
            widget.update_state(0.5, (12.5,) * 8, ((value,),))
            draw_map = widget._draw_map

            def capture_rect(painter, map_rect):
                nonlocal rect
                rect = map_rect
                draw_map(painter, map_rect)

            rect = QRectF()
            with patch.object(widget, "_draw_map", new=capture_rect):
                image = widget.grab().toImage()
            self.assertFalse(rect.isEmpty())
            scale = image.devicePixelRatio()
            y = round((rect.top() + rect.height() * 0.37) * scale)
            return tuple(
                image.pixel(round((rect.left() + rect.width() * x) * scale), y)
                for x in (0.23, 0.36, 0.49, 0.64, 0.77)
            )

        try:
            self.assertEqual(
                tuple(a != b for a, b in zip(render_pixels(1.0), render_pixels(-1.0))),
                (False, True, False, True, False),
            )
            left_factors = profile.lung_radius_factors("left")
            widget.set_section_profile(profile.with_lung_contour(
                "left", tuple(factor * 0.5 for factor in left_factors),
            ))
            self.assertEqual(
                tuple(a != b for a, b in zip(render_pixels(1.0), render_pixels(-1.0))),
                (False, False, False, True, False),
            )
            widget.set_section_profile(profile.with_lungs_enabled(False))
            self.assertEqual(render_pixels(1.0), render_pixels(-1.0))
            self.assertEqual(widget.rendered_element_count, 0)
        finally:
            widget.close()

    def test_reconstruction_roi_grid_tracks_configured_even_roi_count(self):
        widget = LungVizWidget()
        try:
            widget.update_state(0.5, (10.0,) * 10)
            self.assertEqual(
                widget.roi_grid_labels,
                (
                    ("ROI_6", "ROI_1"),
                    ("ROI_7", "ROI_2"),
                    ("ROI_8", "ROI_3"),
                    ("ROI_9", "ROI_4"),
                    ("ROI_10", "ROI_5"),
                ),
            )
        finally:
            widget.close()

    def test_regional_waveform_columns_show_left_lung_on_screen_left(self):
        regional = RegionalWaveformPanel()
        dense = WaveformPanel()
        try:
            self.assertIs(
                regional.layout().itemAt(0).widget(),
                regional._col_l.widget,
            )
            self.assertIs(
                regional.layout().itemAt(2).widget(),
                regional._col_r.widget,
            )
            dense_regional = dense.layout().itemAt(3).widget()
            columns = dense_regional.layout()
            self.assertIs(
                columns.itemAt(0).widget().layout().itemAt(0).widget(),
                dense._hdr_l,
            )
            self.assertIs(
                columns.itemAt(2).widget().layout().itemAt(0).widget(),
                dense._hdr_r,
            )
        finally:
            regional.close()
            dense.close()

    def test_expanded_global_metrics_are_doubled_and_stacked_vertically(self):
        panel = WaveformPanel(show_regional=False, expand_global=True)
        try:
            panel.resize(1000, 700)
            panel.show()
            self.app.processEvents()
            row = panel.row_global
            boxes = (row.rr_box, row.pct_box, row.trend_box)
            self.assertEqual([box.height() for box in boxes], [136, 136, 136])
            self.assertEqual([box.width() for box in boxes], [192, 192, 192])
            self.assertLess(row.rr_box.y(), row.pct_box.y())
            self.assertLess(row.pct_box.y(), row.trend_box.y())
            self.assertLessEqual(
                abs(
                    (row.metrics_stack.y() + row.metrics_stack.height() / 2)
                    - row.height() / 2
                ),
                2.0,
            )
        finally:
            panel.close()

    def test_waveform_panel_shows_current_monitoring_moment_on_time_bar(self):
        panel = WaveformPanel(show_regional=False, expand_global=True)
        try:
            times = np.asarray([65.0, 66.0, 67.0])
            signal = np.asarray([1.0, 2.0, 1.5])
            panel.update_all(
                {"time": times, "global": signal, "rois": [signal] * 8},
                15.0,
                [12.5] * 8,
            )
            panel.resize(1000, 700)
            panel.show()
            self.app.processEvents()

            bar = panel.monitoring_moment_bar
            self.assertEqual(bar.height(), 38)
            self.assertEqual(bar.start_seconds, 65.0)
            self.assertEqual(bar.current_seconds, 67.0)
            image = bar.grab().toImage()
            self.assertFalse(image.isNull())
        finally:
            panel.close()

    def test_new_event_at_filter_boundary_remains_visible_on_waveform(self):
        marker = SimpleNamespace(
            position_seconds=0.25, event_type="cough", corrects_event_id=None,
        )

        self.assertEqual(
            _relative_markers((marker,), (0.0,)),
            ((1.0, "С1"),),
        )
        self.assertEqual(
            _relative_markers((marker,), (0.28, 0.32)),
            ((0.0, "С1"),),
        )

    def test_lung_visualization_uses_prominent_scaling_outer_contour(self):
        self.assertEqual(LungVizWidget._thorax_contour_width(150), 3.0)
        self.assertEqual(LungVizWidget._thorax_contour_width(600), 5.0)

    def test_lung_visualization_uses_large_landmarks_and_patient_table(self):
        widget = LungVizWidget()
        try:
            widget.resize(500, 420)
            self.assertEqual(widget._orientation_font_size(150, True), 15)
            self.assertEqual(widget._orientation_font_size(360, False), 20)
            self.assertEqual(widget._orientation_font_size(600, False), 28)

            map_rect = QRectF(100, 70, 300, 280)
            landmarks = dict(widget._orientation_rects(map_rect, compact=False))
            self.assertLess(landmarks["L"].right(), map_rect.left())
            self.assertLess(landmarks["V"].bottom(), map_rect.top())
            self.assertGreater(landmarks["R"].left(), map_rect.right())
            self.assertGreater(landmarks["D"].top(), map_rect.bottom())

            table_rect = widget._patient_table_rect(map_rect, compact=False)
            self.assertFalse(table_rect.isEmpty())
            self.assertGreater(table_rect.top(), landmarks["D"].bottom())
            self.assertLess(table_rect.bottom(), widget.height() - 16)
            self.assertGreaterEqual(table_rect.width(), map_rect.width() * 0.75)
            self.assertEqual(table_rect.height(), 7)
        finally:
            widget.close()

    def test_tilt_rotates_table_and_map_inside_viewport(self):
        widget = LungVizWidget()
        try:
            for viewport, map_size, gutter, compact in (
                (QRectF(24, 25, 122, 122), 21, 53, True),
                (QRectF(38, 34, 370, 262), 180, 72, False),
            ):
                for angle in (-90, -45, -10, 10, 45, 90):
                    with self.subTest(angle=angle, compact=compact):
                        widget.set_patient_tilt(angle)
                        rect, transform = widget._tilted_map_layout(viewport, map_size, gutter, compact)
                        self.assertGreater(rect.width(), 10)
                        table = widget._patient_table_rect(rect, compact)
                        self.assertTrue(viewport.contains(transform.mapRect(table)))
                        self.assertTrue(viewport.contains(transform.mapRect(rect)))
                        for _, label in widget._orientation_rects(rect, compact):
                            label.moveCenter(transform.map(label.center()))
                            self.assertTrue(viewport.contains(label))
                        left = transform.map(QPointF(table.left(), table.center().y()))
                        right = transform.map(QPointF(table.right(), table.center().y()))
                        self.assertAlmostEqual(right.y() - left.y(), table.width() * np.sin(np.deg2rad(angle)))
        finally:
            widget.close()

    def test_event_labels_are_sequential_and_corrections_do_not_duplicate_lines(self):
        first = SimpleNamespace(position_seconds=1.0, corrects_event_id=None)
        correction = SimpleNamespace(position_seconds=1.0, corrects_event_id="first")
        second = SimpleNamespace(position_seconds=2.0, corrects_event_id=None)

        self.assertEqual(
            _relative_markers((first, correction, second), (0.0, 3.0)),
            ((1 / 3, "С1"), (2 / 3, "С2")),
        )


if __name__ == "__main__":
    unittest.main()
