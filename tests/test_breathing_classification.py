from __future__ import annotations

from datetime import datetime, timedelta, timezone
from dataclasses import replace
import unittest

import numpy as np

from app.application import (
    BreathClfClassifier, BreathingClass, BreathingClassificationResult,
    BreathingClassificationService,
    LabeledBreathingSample,
    SpectralBreathingClassifier,
)
from app.application.breathclf_adapter import _LoadedBundle
from app.application.cycle_breathing import CycleBreathingClassifier
from app.application.neonatal_breathing import NeonatalBreathingClassifier, NeonatalEvidence


NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


class _ValidatedClassifier:
    algorithm_version = "independent-test-classifier-1"
    clinically_validated = True

    def classify(self, values, sample_rate_hz, interval_start_utc, interval_end_utc):
        label = BreathingClass.EUPNEA if values.mean() >= 0 else BreathingClass.APNEA
        return BreathingClassificationResult(
            label, 0.9, interval_start_utc, interval_end_utc,
            self.algorithm_version,
        )


class _FakeBreathModel:
    classes_ = np.arange(11)

    def predict_proba(self, values):
        result = np.zeros((len(values), 11), dtype=float)
        result[:, 10] = 0.92
        result[:, 9] = 0.08
        return result


class _FakeProjector:
    n_components_ = 3
    explained_variance_ratio_ = np.asarray([0.6, 0.25, 0.1])

    def transform(self, values):
        values = np.asarray(values, dtype=float)
        return np.column_stack((values.mean(1), values.std(1), values[:, -1]))


class BreathingClassificationTest(unittest.TestCase):
    def test_neonatal_classifier_supports_all_eleven_labels(self):
        classifier = NeonatalBreathingClassifier()
        rate = 25
        times = np.arange(60 * rate) / rate
        end = NOW + timedelta(seconds=float(times[-1]))
        normal = (1 - np.cos(2 * np.pi * 0.8 * times)) / 2
        gasps = sum(np.exp(-((times - peak) / 0.25) ** 2) for peak in (4, 12, 22, 35, 48))
        flow = np.where((times >= 10) & (times < 32), False, True)
        central_effort = flow
        obstructive_effort = np.ones_like(flow)
        mixed_effort = np.where((times >= 20) & (times < 32), True, flow)
        cases = (
            (BreathingClass.EUPNEA, normal, None),
            (BreathingClass.PERIODIC, np.where(times % 10 < 5, normal, 0), None),
            (BreathingClass.TACHYPNEA, np.cos(2 * np.pi * 1.25 * times), None),
            (BreathingClass.BRADYPNEA, np.cos(2 * np.pi * 0.30 * times), None),
            (BreathingClass.GASPING, gasps, None),
            (BreathingClass.RETRACTIVE, normal, NeonatalEvidence(observed_retractions=True)),
            (BreathingClass.DYSPNEA, normal, NeonatalEvidence(observed_expiratory_grunting=True)),
            (BreathingClass.CENTRAL_APNEA, normal, NeonatalEvidence(flow, central_effort)),
            (BreathingClass.OBSTRUCTIVE_APNEA, normal, NeonatalEvidence(flow, obstructive_effort)),
            (BreathingClass.MIXED_APNEA, normal, NeonatalEvidence(flow, mixed_effort)),
            (BreathingClass.REFLEX_APNEA, normal, NeonatalEvidence(
                flow, mixed_effort, clinician_attributed_reflex=(times >= 11) & (times < 12),
            )),
        )
        for expected, signal, evidence in cases:
            with self.subTest(label=expected):
                result = classifier.classify(signal, rate, NOW, end, evidence=evidence)
                self.assertIs(result.breathing_class, expected)
                if expected.value.endswith("_apnea"):
                    self.assertEqual(result.interval_start_utc, NOW + timedelta(seconds=10))
                    self.assertEqual(result.interval_end_utc, NOW + timedelta(seconds=32))
        self.assertEqual(dict(result.diagnostics)["apnea_mechanism"], "mixed_apnea")

    def test_neonatal_distinguishes_synthetic_dyspnea_from_bradypnea_at_the_same_rate(self):
        classifier = NeonatalBreathingClassifier()
        for rate in (11, 25):
            times = np.arange(60 * rate) / rate
            phase = times % 4
            end = NOW + timedelta(seconds=float(times[-1]))
            curves = []
            for inspiration, expiration, expected, reason in (
                (0.94, 2.35, BreathingClass.DYSPNEA, "neonatal_dyspnea_candidate"),
                (1.26, 2.11, BreathingClass.BRADYPNEA, "neonatal_rate"),
            ):
                with self.subTest(rate=rate, pattern=expected.value):
                    curve = np.select(
                        (phase < inspiration, phase < inspiration + expiration),
                        (np.sin(np.pi / 2 * phase / inspiration),
                         np.cos(np.pi / 2 * (phase - inspiration) / expiration)),
                    )
                    curves.append(curve)
                    result = classifier.classify(curve, rate, NOW, end)
                    diagnostics = dict(result.diagnostics)
                    self.assertIs(result.breathing_class, expected)
                    self.assertEqual(result.reason, reason)
                    self.assertAlmostEqual(diagnostics["respiratory_rate_bpm"], 15.0, places=1)
                    self.assertAlmostEqual(
                        diagnostics["expiration_inspiration_ratio"], expiration / inspiration, delta=0.15,
                    )
                    smoothed = np.convolve(curve, np.ones(5) / 5, mode="valid")
                    smoothed_end = NOW + timedelta(seconds=(smoothed.size - 1) / rate)
                    result = classifier.classify(smoothed, rate, NOW, smoothed_end)
                    self.assertIs(result.breathing_class, expected)
            signal = np.where(times < 16, curves[0], curves[1])
            result = classifier.classify(signal, rate, NOW, end)
            self.assertIs(result.breathing_class, BreathingClass.BRADYPNEA)
            self.assertGreaterEqual(dict(result.diagnostics)["dyspnea_matching_cycles"], 3)

    def test_neonatal_distinguishes_retractive_and_smooth_templates_at_60_bpm(self):
        classifier = NeonatalBreathingClassifier()
        for rate in (10, 11, 25):
            times = np.arange(60 * rate) / rate
            for offset in (0, 0.5 / rate):
                phase = (times + offset) % 1
                inspiration = np.minimum(phase / 0.26, 1)
                expiration = np.clip((phase - 0.26) / 0.48, 0, 1)
                curve_g = np.where(
                    phase < 0.26, inspiration ** 2,
                    (np.exp(-5 * expiration) - np.exp(-5)) / (1 - np.exp(-5)),
                )
                curve_h = np.where(
                    phase < 0.32, np.sin(np.pi / 2 * phase / 0.32),
                    np.cos(np.pi / 2 * np.clip((phase - 0.32) / 0.60, 0, 1)),
                )
                for smooth in (False, True):
                    for template, curve in (("G", curve_g), ("H", curve_h)):
                        with self.subTest(rate=rate, offset=offset, smooth=smooth, template=template):
                            signal = np.convolve(curve, np.ones(5) / 5, mode="valid") if smooth else curve
                            end = NOW + timedelta(seconds=(signal.size - 1) / rate)
                            result = classifier.classify(signal, rate, NOW, end)
                            data = dict(result.diagnostics)
                            self.assertAlmostEqual(data["respiratory_rate_bpm"], 60.0, places=1)
                            narrow_peak_resolved = template == "G" and (not smooth or rate == 25)
                            expected = "neonatal_retraction_candidate" if narrow_peak_resolved else "neonatal_rate"
                            self.assertEqual(result.reason, expected)
                            if expected == "neonatal_retraction_candidate":
                                self.assertIs(result.breathing_class, BreathingClass.RETRACTIVE)
                                self.assertLess(data["median_half_height_width_fraction"], 0.35)
                            else:
                                self.assertGreater(data["retraction_resolved_cycles"], 0)
                                self.assertGreater(data["median_half_height_width_fraction"], 0.35)

    def test_neonatal_timing_and_normalization_preserve_the_same_rhythm(self):
        classifier = NeonatalBreathingClassifier()
        for rate in (10, 25):
            time = np.arange(60 * rate) / rate
            breath = np.cos(2 * np.pi * 1.25 * time)
            end = NOW + timedelta(seconds=float(time[-1]))
            for signal in (breath, 30 + 0.002 * breath, -20 + 100 * breath):
                result = classifier.classify(signal, rate, NOW, end)
                self.assertIs(result.breathing_class, BreathingClass.TACHYPNEA)
                self.assertAlmostEqual(dict(result.diagnostics)["respiratory_rate_bpm"], 75, delta=1)
            inconsistent_end = NOW + (end - NOW) / 2
            result = classifier.classify(breath, rate, NOW, inconsistent_end)
            self.assertEqual(result.reason, "neonatal_insufficient_signal")

    def test_neonatal_recognizes_two_pauses_with_sustained_breathing_between_them(self):
        classifier = NeonatalBreathingClassifier()
        rate = 10
        time = np.arange(60 * rate) / rate
        breath = 1 - np.cos(2 * np.pi * 0.8 * time)
        first_pause = (time >= 10) & (time < 15)
        second_pause = (time >= 25) & (time < 30)
        end = NOW + timedelta(seconds=float(time[-1]))
        single = classifier.classify(np.where(first_pause, 0, breath), rate, NOW, end)
        repeat = classifier.classify(np.where(first_pause | second_pause, 0, breath), rate, NOW, end)
        self.assertNotEqual(single.breathing_class, BreathingClass.PERIODIC)
        self.assertEqual(repeat.breathing_class, BreathingClass.PERIODIC)
        self.assertEqual(dict(repeat.diagnostics)["eit_pause_count"], 2)

    def test_neonatal_preserves_regular_bradypnea_with_isolated_large_peaks(self):
        classifier = NeonatalBreathingClassifier()
        rate = 10
        time = np.arange(60 * rate) / rate
        breath = (1 - np.cos(2 * np.pi * time / 2.5)) / 2
        outliers = sum(5 * np.exp(-((time - peak) / 0.16) ** 2) for peak in (7.5, 22.5, 37.5, 52.5))
        end = NOW + timedelta(seconds=float(time[-1]))
        result = classifier.classify(breath + outliers, rate, NOW, end)
        self.assertIs(result.breathing_class, BreathingClass.BRADYPNEA)
        diagnostics = dict(result.diagnostics)
        self.assertEqual(diagnostics["gasping_stable_rhythm"], 1)
        self.assertAlmostEqual(diagnostics["respiratory_rate_bpm"], 24)

    def test_neonatal_recognizes_apnea_waveform_features_without_assigning_subtypes(self):
        classifier = NeonatalBreathingClassifier()
        for rate in (11, 25):
            phase = np.arange(60 * rate) / rate % 12
            breath = phase % 1.2
            normal = np.select(
                (breath < 0.53, breath < 1.06),
                (np.sin(np.pi / 2 * breath / 0.53),
                 np.cos(np.pi / 2 * (breath - 0.53) / 0.53)),
            )

            def weak_cycles(offset, period):
                position = (phase - offset) % period / period
                return 0.15 * (1 - np.where(position < 0.5, np.sin(2 * np.pi * position), 0))

            cases = (
                ("central", np.where((phase >= 1.2) & (phase < 8.4), 0, normal),
                 BreathingClass.PERIODIC, "neonatal_repeated_pauses"),
                ("obstructive", weak_cycles(0, 2.4), BreathingClass.BRADYPNEA, "neonatal_rate"),
                ("mixed", np.select(((phase < 1.2) | (phase >= 8.4), phase >= 4.8),
                                    (normal, weak_cycles(4.8, 0.96))),
                 BreathingClass.UNDETERMINED, "neonatal_eit_pause_then_weak_cycles"),
                ("reflex", np.where((phase >= 1.2) & (phase < 2.4), 0, normal),
                 BreathingClass.EUPNEA, "neonatal_rate"),
                ("weak_cycles_with_baseline", np.where(
                    (phase >= 1.2) & (phase < 8.4), weak_cycles(1.2, 0.96), normal,
                 ), BreathingClass.UNDETERMINED, "neonatal_eit_weak_cycles"),
            )
            for name, waveform, expected_class, expected_reason in cases:
                for smooth in (False, True):
                    with self.subTest(rate=rate, template=name, smooth=smooth):
                        signal = np.convolve(waveform, np.ones(5) / 5, mode="valid") if smooth else waveform
                        end = NOW + timedelta(seconds=(signal.size - 1) / rate)
                        result = classifier.classify(signal, rate, NOW, end)
                        self.assertIs(result.breathing_class, expected_class)
                        self.assertEqual(result.reason, expected_reason)
                        data = dict(result.diagnostics)
                        if name == "reflex":
                            self.assertGreaterEqual(data["brief_eit_pauses"], 1)
                        if expected_class is BreathingClass.UNDETERMINED:
                            self.assertGreaterEqual(data["weak_eit_cycles"], 2)
                            self.assertGreater(result.interval_start_utc, NOW)
                            self.assertLess(result.interval_end_utc, end)
                        if name == "obstructive":
                            self.assertNotIn("weak_eit_cycles", data)
                            self.assertNotIn("brief_eit_pauses", data)

    def test_neonatal_classifier_requires_independent_evidence_for_apnea_subtypes(self):
        classifier = NeonatalBreathingClassifier()
        rate = 25
        times = np.arange(45 * rate) / rate
        end = NOW + timedelta(seconds=float(times[-1]))
        active = (times < 10) | (times >= 34)
        curve = np.where(active, (1 - np.cos(2 * np.pi * times)) / 2, 0)
        without_evidence = classifier.classify(curve, rate, NOW, end)
        self.assertIs(without_evidence.breathing_class, BreathingClass.APNEA)
        self.assertEqual(without_evidence.reason, "neonatal_eit_pause")
        ongoing_curve = np.where(times < 10, curve, 0)
        ongoing = classifier.classify(ongoing_curve, rate, NOW, end)
        self.assertEqual(ongoing.interval_end_utc, end)
        self.assertEqual(dict(ongoing.diagnostics)["event_reaches_window_end"], 1)

        evidence = NeonatalEvidence(
            active, [True if state else None for state in active],
            clinician_attributed_reflex=times < 5,
        )
        unknown_effort = classifier.classify(curve, rate, NOW, end, evidence=evidence)
        self.assertIs(unknown_effort.breathing_class, BreathingClass.APNEA)
        self.assertEqual(unknown_effort.reason, "neonatal_apnea_effort_unknown")

        with self.assertRaisesRegex(ValueError, "one state per EIT sample"):
            classifier.classify(
                curve, rate, NOW, end, evidence=replace(evidence, effort_present=[False]),
            )
        missing = curve.copy()
        missing[rate * 12] = np.nan
        self.assertIs(
            classifier.classify(missing, rate, NOW, end, evidence=evidence).breathing_class,
            BreathingClass.UNDETERMINED,
        )
        self.assertIs(
            classifier.classify(np.zeros_like(curve), rate, NOW, end).breathing_class,
            BreathingClass.UNDETERMINED,
        )

    def test_cycle_classifier_measures_short_recordings_at_11_hz(self):
        classifier = CycleBreathingClassifier()
        rate = 11
        for expected, bpm, duration in (
            (BreathingClass.BRADYPNEA, 8, 29),
            (BreathingClass.EUPNEA, 15, 17),
            (BreathingClass.TACHYPNEA, 80, 5),
        ):
            with self.subTest(bpm=bpm):
                time = np.arange(duration * rate) / rate
                result = classifier.classify(
                    np.sin(2 * np.pi * time * bpm / 60),
                    rate, NOW, NOW + timedelta(seconds=float(time[-1])),
                )
                self.assertIs(result.breathing_class, expected)
                self.assertAlmostEqual(dict(result.diagnostics)["respiratory_rate_bpm"], bpm, delta=3)

    def test_cycle_classifier_distinguishes_pauses_periodicity_and_flat_input(self):
        classifier = CycleBreathingClassifier()
        rate = 11
        time = np.arange(60 * rate) / rate
        breathing = np.sin(2 * np.pi * time / 3)
        signals = (
            (np.zeros_like(time), "cycles_no_confirmed_cycles"),
            (np.where((time > 19) & (time < 36), 0, breathing), "cycles_ventilation_pause"),
            (np.where(time % 15 > 10, 0, breathing), "cycles_repeating_pauses"),
        )
        for signal, expected_reason in signals:
            with self.subTest(reason=expected_reason):
                result = classifier.classify(
                    signal, rate, NOW, NOW + timedelta(seconds=float(time[-1])),
                )
                self.assertEqual(result.reason, expected_reason)

    def test_unconfigured_model_is_undetermined_not_rr_heuristic(self):
        result = BreathingClassificationService().classify(
            [1.0] * 100, 25.0, NOW, NOW + timedelta(seconds=4)
        )
        self.assertIs(result.breathing_class, BreathingClass.UNDETERMINED)
        self.assertEqual(result.confidence, 0.0)
        self.assertEqual(result.reason, "validated_classifier_not_configured")

    def test_manual_assessment_is_separate_from_automatic_result(self):
        service = BreathingClassificationService()
        manual = service.set_manual_assessment(BreathingClass.PERIODIC, "doctor")
        automatic = service.classify([1.0], 25.0, NOW, NOW)
        self.assertIs(manual.breathing_class, BreathingClass.PERIODIC)
        self.assertIs(automatic.breathing_class, BreathingClass.UNDETERMINED)

    def test_validation_metrics_use_labeled_samples(self):
        service = BreathingClassificationService(_ValidatedClassifier())
        samples = (
            LabeledBreathingSample((1.0, 2.0), 25.0, BreathingClass.EUPNEA, NOW, NOW),
            LabeledBreathingSample((-1.0, -2.0), 25.0, BreathingClass.APNEA, NOW, NOW),
        )
        metrics = service.validate(samples)
        self.assertEqual(metrics.sample_count, 2)
        self.assertEqual(metrics.accuracy, 1.0)

    def test_breathclf_adapter_resamples_live_curve_and_marks_result_experimental(self):
        class_names = (
            "Апноэ обструктивное", "Апноэ рефлекторное", "Апноэ смешанное",
            "Апноэ центральное", "Брадипноэ", "Гаспинг", "Диспноэ",
            "Дыхание с рестрикцией", "Периодическое", "Тахипноэ", "Эупноэ",
        )
        classifier = BreathClfClassifier("/unused/fake.joblib")
        classifier._bundle = _LoadedBundle(
            model=_FakeBreathModel(),
            projector=_FakeProjector(),
            class_names=class_names,
            n_timesteps=600,
            sample_rate_hz=10.0,
            method_key="fake",
            trained_at="2026-11-03 11:27:18",
            patient_type="newborn",
            train_scores=np.zeros((11, 3)),
            train_labels=np.arange(11),
            templates=np.zeros((11, 600)),
        )
        service = BreathingClassificationService(
            classifier, allow_experimental=True
        )
        values = np.sin(np.linspace(0.0, 12.0 * np.pi, 1500))

        result = service.classify(
            values, 25.0, NOW, NOW + timedelta(seconds=60)
        )
        visualization = service.visualization(values, 25.0)

        self.assertIs(result.breathing_class, BreathingClass.EUPNEA)
        self.assertAlmostEqual(result.confidence, 0.92)
        self.assertEqual(result.reason, "experimental_model_not_clinically_validated")
        diagnostics = dict(result.diagnostics)
        self.assertEqual(diagnostics["probability.eupnea"], result.confidence)
        self.assertEqual(diagnostics["model_window_s"], 59.9)
        self.assertIsNotNone(visualization)
        self.assertEqual(visualization.current_score.shape, (3,))

    def test_breathclf_adapter_requires_full_model_window(self):
        classifier = BreathClfClassifier("/missing/model.joblib")
        result = BreathingClassificationService(
            classifier, allow_experimental=True
        ).classify([1.0] * 100, 25.0, NOW, NOW + timedelta(seconds=4))

        self.assertIs(result.breathing_class, BreathingClass.UNDETERMINED)
        self.assertEqual(result.reason, "breathclf_model_unavailable")

    def test_spectral_classifier_recognizes_stable_rate_classes(self):
        classifier = SpectralBreathingClassifier()
        for rate, expected in (
            (8.0, BreathingClass.BRADYPNEA),
            (15.0, BreathingClass.EUPNEA),
            (40.0, BreathingClass.TACHYPNEA),
        ):
            with self.subTest(rate=rate):
                fs = 25.0
                time = np.arange(0.0, 60.0, 1.0 / fs)
                values = np.sin(2.0 * np.pi * rate / 60.0 * time)
                result = classifier.classify(values, fs, NOW, NOW + timedelta(seconds=60))
                self.assertIs(result.breathing_class, expected)
                self.assertGreater(result.confidence, 0.5)
                self.assertAlmostEqual(dict(result.diagnostics)["respiratory_rate_bpm"], rate)

    def test_spectral_classifier_detects_periodic_modulation_and_apnea(self):
        classifier = SpectralBreathingClassifier()
        fs = 25.0
        time = np.arange(0.0, 60.0, 1.0 / fs)
        carrier = np.sin(2.0 * np.pi * 15.0 / 60.0 * time)

        periodic = carrier * (0.55 + 0.45 * np.sin(2.0 * np.pi * time / 30.0))
        periodic_result = classifier.classify(
            periodic, fs, NOW, NOW + timedelta(seconds=60)
        )
        self.assertIs(periodic_result.breathing_class, BreathingClass.PERIODIC)

        apnea = carrier.copy()
        apnea[time >= 47.0] = 0.0
        apnea_result = classifier.classify(apnea, fs, NOW, NOW + timedelta(seconds=60))
        self.assertIs(apnea_result.breathing_class, BreathingClass.APNEA)
        diagnostics = dict(apnea_result.diagnostics)
        self.assertGreaterEqual(diagnostics["longest_pause_s"], diagnostics["apnea_pause_limit_s"])

    def test_spectral_classifier_rejects_short_or_flat_signal(self):
        classifier = SpectralBreathingClassifier()
        short = classifier.classify(
            np.ones(100), 25.0, NOW, NOW + timedelta(seconds=4)
        )
        flat = classifier.classify(
            np.ones(1500), 25.0, NOW, NOW + timedelta(seconds=60)
        )
        self.assertIs(short.breathing_class, BreathingClass.UNDETERMINED)
        self.assertEqual(short.reason, "spectral_insufficient_signal")
        self.assertIs(flat.breathing_class, BreathingClass.UNDETERMINED)
        self.assertEqual(flat.reason, "spectral_low_energy")

    def test_spectral_classifier_detects_gasping_and_irregular_breathing(self):
        classifier = SpectralBreathingClassifier()
        fs = 25.0
        time = np.arange(0.0, 60.0, 1.0 / fs)

        gasping = np.zeros_like(time)
        for center in (5.0, 15.0, 25.0, 35.0, 45.0, 55.0):
            gasping += np.exp(-0.5 * ((time - center) / 0.35) ** 2)
        gasping_result = classifier.classify(
            gasping, fs, NOW, NOW + timedelta(seconds=60)
        )
        self.assertIs(gasping_result.breathing_class, BreathingClass.GASPING)

        segments = []
        segment_time = np.arange(0.0, 10.0, 1.0 / fs)
        for rate in (12.0, 24.0, 16.0, 28.0, 14.0, 22.0):
            segments.append(np.sin(2.0 * np.pi * rate / 60.0 * segment_time))
        irregular = np.concatenate(segments)
        dyspnea_result = classifier.classify(
            irregular, fs, NOW, NOW + timedelta(seconds=60)
        )
        self.assertIs(dyspnea_result.breathing_class, BreathingClass.DYSPNEA)


if __name__ == "__main__":
    unittest.main()
