import os
import unittest
from unittest.mock import patch

import numpy as np

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPolygonF
from PySide6.QtWidgets import QApplication, QLabel

from app.application import PeepProcessor, calculate_peep_metrics
from app.application.monitoring import MonitoringSnapshot
from app.reconstruction.geometry import geometry_profile
from app.screens.analysis_screen import PeepTab
from app.widgets.lung_viz import LungVizWidget


class PeepCalculationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    @staticmethod
    def _lung_coordinates(shape=(64, 64), profile=None):
        profile = profile or geometry_profile("adult_ellipse")
        extent = profile.map_extent()
        rows, columns = shape
        y, x = np.indices(shape, dtype=float)
        x = extent * (2 * (x + 0.5) / columns - 1)
        y = extent * (2 * (y + 0.5) / rows - 1)
        polygons = [
            QPolygonF([QPointF(*profile.lung_point(side, i)) for i in range(32)])
            for side in ("left", "right")
        ]
        mask = np.array([
            any(poly.containsPoint(QPointF(px, -py), Qt.OddEvenFill) for poly in polygons)
            and profile.contains_point(px, -py)
            for px, py in zip(x.ravel(), y.ravel())
        ]).reshape(shape)
        return y, x, mask

    def test_homogeneous_ventilation_is_all_functional(self):
        _, _, lung = self._lung_coordinates()
        tidal = np.zeros((64, 64), dtype=float)
        tidal[lung] = 1.0

        result = calculate_peep_metrics(tidal)

        self.assertTrue(result.available)
        self.assertAlmostEqual(result.fls_percent, 100.0)
        self.assertAlmostEqual(result.dss_percent, 0.0)
        self.assertAlmostEqual(result.nss_percent, 0.0)
        self.assertAlmostEqual(result.cov_v_percent, 50.0, delta=1.0)
        self.assertAlmostEqual(result.cov_h_percent, 50.0, delta=1.0)
        self.assertIsNotNone(result.horizon_line)
        x, y = result.cov_hom_center
        self.assertAlmostEqual(x, result.cov_x_percent * 63 / 100)
        self.assertAlmostEqual(y, result.cov_y_percent * 63 / 100)

    def test_cov_hom_uses_all_lung_pixels_with_equal_weights(self):
        lung = np.zeros((8, 12), dtype=bool)
        lung[1, 2:5] = True
        lung[4, 2] = True
        tidal = np.zeros(lung.shape)
        tidal[4, 2] = 100.0
        tidal[0, 0] = 1000.0

        with patch("app.application.peep.lung_mask", return_value=lung):
            result = calculate_peep_metrics(tidal, gravity_angle_degrees=60)

        self.assertEqual(result.cov_hom_center, (2.75, 1.75))
        self.assertAlmostEqual(result.cov_x_percent, 2 / 11 * 100)
        self.assertAlmostEqual(result.cov_y_percent, 4 / 7 * 100)

    def test_map_draws_a_hollow_cov_hom_ring_around_a_coincident_cov(self):
        widget = LungVizWidget(peep=True)
        try:
            widget.resize(436, 464)
            widget.set_peep_result(calculate_peep_metrics(np.ones((8, 12))))
            with patch.object(widget, "_draw_map", wraps=widget._draw_map) as draw_map:
                marked = widget.grab().toImage()
            center = draw_map.call_args.args[1].center()
            widget.set_cov_hom_visible(False)
            unmarked = widget.grab().toImage()

            scale = marked.devicePixelRatio()
            x = round(center.x() * scale)
            y = round(center.y() * scale)
            ring_y = round((center.y() - 10) * scale)
            self.assertEqual(marked.pixelColor(x, y).name(), "#ffffff")
            self.assertEqual(marked.pixelColor(x, y), unmarked.pixelColor(x, y))
            self.assertEqual(marked.pixelColor(x, ring_y).name(), "#c8cdd3")
            self.assertNotEqual(marked.pixelColor(x, ring_y), unmarked.pixelColor(x, ring_y))
        finally:
            widget.close()

    def test_map_mirrors_quiet_areas_and_center_to_patient_orientation(self):
        _, x, lung = self._lung_coordinates((32, 48))
        tidal = lung.astype(float)
        tidal[x < 0] = 0.0
        result = calculate_peep_metrics(tidal)
        widget = LungVizWidget(peep=True)
        try:
            widget.resize(440, 460)
            widget.set_peep_result(result)
            with patch.object(widget, "_draw_map", wraps=widget._draw_map) as draw_map:
                image = widget.grab().toImage()
            rect = draw_map.call_args.args[1]
            scale = image.devicePixelRatio()

            def color_at(x, y):
                return image.pixelColor(round(x * scale), round(y * scale)).name()

            row_y = rect.top() + rect.height() * 0.37
            offset_x = rect.width() * 0.14
            self.assertEqual(color_at(rect.center().x() - offset_x, row_y), "#69727d")
            self.assertEqual(color_at(rect.center().x() + offset_x, row_y), "#d82d87")
            center_x = rect.right() - (result.cov_x_percent / 100 * 47 + 0.5) * rect.width() / 48
            self.assertLess(center_x, rect.center().x())
            self.assertEqual(color_at(center_x, rect.center().y()), "#ffffff")
            self.assertEqual(widget.rendered_element_count, int(np.count_nonzero(lung)))
        finally:
            widget.close()

    def test_upper_silent_space_is_nss_and_percentages_total_100(self):
        y, _, lung = self._lung_coordinates()
        tidal = np.zeros((64, 64), dtype=float)
        tidal[lung] = 1.0
        tidal[lung & (y < 0)] = 0.05

        result = calculate_peep_metrics(tidal, silent_threshold_percent=10)

        self.assertTrue(result.available)
        self.assertGreater(result.nss_percent, 45.0)
        self.assertLess(result.dss_percent, 1.0)
        self.assertGreater(result.cov_v_percent, 60.0)
        self.assertAlmostEqual(
            result.fls_percent + result.dss_percent + result.nss_percent,
            100.0,
            places=9,
        )

    def test_processor_uses_minimum_and_maximum_global_frames(self):
        _, _, lung = self._lung_coordinates()
        low = np.zeros((64, 64), dtype=float)
        high = np.zeros((64, 64), dtype=float)
        high[lung] = 2.0
        processor = PeepProcessor(sample_rate_hz=1.0, analysis_interval_seconds=5)
        processor.process(low, 0.0)
        processor.process(high, 10.0)

        result = processor.result()

        self.assertTrue(result.available)
        self.assertEqual(result.analyzed_sample_count, 2)
        self.assertAlmostEqual(result.fls_percent, 100.0)

    def test_processor_uses_edited_section_outline_for_roi_and_cov_hom(self):
        profile = geometry_profile("adult_ellipse")
        edited = profile.with_lung_contour("left", (0.65,) * 32).with_lung_center("left", (0.4, 0.21))
        shape = (32, 48)
        _, _, expected = self._lung_coordinates(shape, edited)
        processor = PeepProcessor()
        processor.process(np.zeros(shape), 0.0)
        processor.process(np.where(expected, 1.0, 100.0), 10.0)

        result = processor.result(section_profile=edited)
        self.assertTrue(result.available)
        np.testing.assert_array_equal(result.lung_mask, expected)
        self.assertAlmostEqual(result.fls_percent, 100.0)
        rows, columns = np.nonzero(expected)
        self.assertEqual(result.cov_hom_center, (columns.mean(), rows.mean()))
        self.assertNotEqual(result.cov_hom_center, processor.result(section_profile=profile).cov_hom_center)

        disabled = processor.result(section_profile=edited.with_lungs_enabled(False))
        self.assertFalse(disabled.available)
        self.assertEqual(disabled.reason, "no_lung_roi")
        self.assertIsNone(disabled.cov_hom_center)

    def test_tab_displays_numeric_metrics_without_calculation_details(self):
        tab = PeepTab()
        try:
            tab.update_data(MonitoringSnapshot(), {})
            labels = [label.text() for label in tab.findChildren(QLabel)]
            joined = " ".join(labels)
            for code in ("FLS", "DSS", "NSS", "CoV(v)", "CoV(h)"):
                self.assertIn(f"{code}, %", labels)
            self.assertNotIn("(HoV)", joined)
            self.assertNotIn("(CoV)", joined)
            self.assertNotIn("RTS ≤", joined)
        finally:
            tab.close()


if __name__ == "__main__":
    unittest.main()
