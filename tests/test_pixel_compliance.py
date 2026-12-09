import unittest

import numpy as np

from app.application.pixel_compliance import analyze_pixel_compliance
from app.data_sources.peep_demo import load_peep_demo


class PixelComplianceTest(unittest.TestCase):
    def test_loss_direction_and_weight_use_each_pixels_best_step(self):
        peep = (18, 14, 10)
        plateau = (22, 22, 22)
        tidal = [
            [[8, 2, 0]],
            [[8, 12, 0]],
            [[6, 6, 0]],
        ]
        result = analyze_pixel_compliance(peep, plateau, tidal, ml_per_impedance_unit=2)

        np.testing.assert_allclose(result.compliance_ml_per_cm_h2o, [5, 5, 2])
        np.testing.assert_allclose(result.collapse_percent, np.array([0, 2, 5]) * 100 / 7)
        np.testing.assert_allclose(result.overdistension_percent, np.array([2, 0, 0]) * 100 / 7)
        np.testing.assert_allclose(
            result.collapse_map_percent[:, 0], [[0, 0, 0], [50, 0, 0], [75, 200 / 3, 0]],
        )
        np.testing.assert_array_equal(result.lung_mask, [[True, True, False]])
        np.testing.assert_allclose(
            result.pixel_compliance_ml_per_cm_h2o.sum(axis=(1, 2)),
            result.compliance_ml_per_cm_h2o,
        )
        np.testing.assert_allclose(result.crossing, (16, 100 / 7))

    def test_demo_waveforms_match_the_maps_and_pressure_pairs(self):
        data = load_peep_demo()
        impedance, pressure = data.waveforms()
        steps = len(data.peep_cm_h2o)
        impedance = impedance.reshape(steps, -1)
        pressure = pressure.reshape(steps, -1)
        self.assertEqual(data.peep_cm_h2o, (20, 18, 16, 14, 12, 10, 8, 6))
        self.assertEqual(data.breaths_per_step, 10)
        self.assertEqual(data.step_duration_seconds, 30)
        self.assertEqual(pressure.shape[1] / data.sample_rate_hz, data.step_duration_seconds)
        np.testing.assert_allclose(pressure.min(axis=1), data.peep_cm_h2o)
        np.testing.assert_allclose(pressure.max(axis=1), data.plateau_cm_h2o)
        np.testing.assert_allclose(np.ptp(pressure, axis=1), 12)
        pressure_breaths = pressure.reshape(steps, data.breaths_per_step, -1)
        np.testing.assert_allclose(np.ptp(pressure_breaths, axis=2), 12)
        np.testing.assert_allclose(impedance.min(axis=1), data.end_expiratory_impedance_au)
        np.testing.assert_allclose(np.ptp(impedance, axis=1), data.tidal_impedance_au.sum(axis=(1, 2)))

        result = analyze_pixel_compliance(
            data.peep_cm_h2o, data.plateau_cm_h2o, data.tidal_impedance_au,
            ml_per_impedance_unit=data.ml_per_impedance_unit,
        )
        self.assertGreater(result.overdistension_percent[0], result.collapse_percent[0])
        self.assertLess(result.overdistension_percent[-1], result.collapse_percent[-1])
        self.assertGreater(result.collapse_map_percent[-1].max(), 0)
        np.testing.assert_allclose(result.crossing, (14.86494134, 3.58231729))

    def test_rejects_nonpositive_driving_pressure(self):
        with self.assertRaisesRegex(ValueError, "positive driving pressure"):
            analyze_pixel_compliance(
                (18, 14), (22, 14), [[[1]], [[2]]], ml_per_impedance_unit=1,
            )
