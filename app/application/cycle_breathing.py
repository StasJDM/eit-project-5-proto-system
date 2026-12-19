"""Experimental rule-based classification of global EIT breathing cycles."""

from __future__ import annotations

from datetime import datetime

import numpy as np

from .aeration import AerationAlgorithmParameters, _derivative_transition_regions
from .breathing_classification import BreathingClass, BreathingClassificationResult


MIN_COMPLETE_CYCLES = 3
MIN_SEARCH_RATE_BPM = 5.0
MAX_SEARCH_RATE_BPM = 120.0
BRADYPNEA_LIMIT_BPM = 10.0
TACHYPNEA_LIMIT_BPM = 30.0
MAX_PERIOD_DISPERSION = 0.25
PAUSE_LIMIT_SECONDS = 10.0
PERIODIC_MIN_PAUSE_SECONDS = 2.0
PERIODIC_MIN_INTERVALS = 2
PERIODIC_INTERVAL_RANGE_SECONDS = (10.0, 40.0)
PAUSE_AMPLITUDE_FRACTION = 0.15


class CycleBreathingClassifier:
    """Measure same-phase intervals and search for quiet periods on the EIT curve."""

    algorithm_version = "eit-breathing-cycles-mad-1.0.0"
    clinically_validated = False
    operational = True

    def classify(
        self,
        values: np.ndarray,
        sample_rate_hz: float,
        interval_start_utc: datetime,
        interval_end_utc: datetime,
    ) -> BreathingClassificationResult:
        signal = np.asarray(values, dtype=float).reshape(-1)
        diagnostics: dict[str, float | int | str] = {
            "input_samples": signal.size,
            "minimum_complete_cycles": MIN_COMPLETE_CYCLES,
            "search_min_bpm": MIN_SEARCH_RATE_BPM,
            "search_max_bpm": MAX_SEARCH_RATE_BPM,
            "bradypnea_limit_bpm": BRADYPNEA_LIMIT_BPM,
            "tachypnea_limit_bpm": TACHYPNEA_LIMIT_BPM,
        }

        def result(
            reason: str, label: BreathingClass = BreathingClass.UNDETERMINED,
            score: float = 0.0,
        ) -> BreathingClassificationResult:
            return BreathingClassificationResult(
                label, score, interval_start_utc, interval_end_utc,
                self.algorithm_version, reason, tuple(diagnostics.items()),
            )

        if (
            not np.isfinite(sample_rate_hz) or sample_rate_hz <= 0
            or signal.size < max(5, round(2 * sample_rate_hz))
            or not np.all(np.isfinite(signal))
        ):
            return result("cycles_insufficient_signal")

        parameters = AerationAlgorithmParameters(
            sample_rate_hz=sample_rate_hz,
            derivative_window_seconds=0.25,
        )
        starts, _, stops, amplitudes = _complete_cycles(signal, parameters)
        periods = (stops - starts) / sample_rate_hz
        valid = (
            (periods >= 60.0 / MAX_SEARCH_RATE_BPM - 0.5 / sample_rate_hz)
            & (periods <= 60.0 / MIN_SEARCH_RATE_BPM)
        )
        diagnostics["candidate_cycles"] = int(np.count_nonzero(valid))
        if not np.any(valid):
            return result("cycles_no_confirmed_cycles")

        reference = float(np.quantile(amplitudes[valid], 0.75))
        amplitude_threshold = max(
            PAUSE_AMPLITUDE_FRACTION * reference,
            np.finfo(float).eps * max(1.0, float(np.max(np.abs(signal)))),
        )
        accepted = valid & (amplitudes >= amplitude_threshold)
        cycle_count = int(np.count_nonzero(accepted))
        diagnostics.update(
            complete_cycles=cycle_count, reference_amplitude=reference,
            amplitude_threshold=amplitude_threshold,
            pause_limit_s=PAUSE_LIMIT_SECONDS,
        )
        if cycle_count == 0:
            return result("cycles_no_confirmed_cycles")

        pause_starts, pause_stops = _quiet_spans(signal, sample_rate_hz, amplitude_threshold)
        # A pause needs a preceding confirmed respiratory cycle in this window.
        following_activity = pause_starts >= stops[accepted][0]
        pause_starts, pause_stops = pause_starts[following_activity], pause_stops[following_activity]
        longest_pause = float(np.max(pause_stops - pause_starts, initial=0)) / sample_rate_hz
        diagnostics["longest_pause_s"] = longest_pause

        short_pauses = (
            ((pause_stops - pause_starts) / sample_rate_hz >= PERIODIC_MIN_PAUSE_SECONDS)
            & ((pause_stops - pause_starts) / sample_rate_hz < PAUSE_LIMIT_SECONDS)
        )
        short_starts, short_stops = pause_starts[short_pauses], pause_stops[short_pauses]
        periodic_spacings: list[float] = []
        longest_periodic_run = 0
        minimum_interval, maximum_interval = PERIODIC_INTERVAL_RANGE_SECONDS
        for previous_stop, current_start, spacing in zip(
            short_stops[:-1], short_starts[1:], np.diff(short_starts) / sample_rate_hz,
        ):
            resumed = np.any(accepted & (starts >= previous_stop) & (stops <= current_start))
            if resumed and minimum_interval <= spacing <= maximum_interval:
                if periodic_spacings:
                    median_spacing = float(np.median(periodic_spacings))
                    if abs(spacing - median_spacing) > MAX_PERIOD_DISPERSION * median_spacing:
                        periodic_spacings.clear()
                periodic_spacings.append(spacing)
                longest_periodic_run = max(longest_periodic_run, len(periodic_spacings))
            else:
                periodic_spacings.clear()
        diagnostics["periodic_intervals"] = longest_periodic_run
        if longest_pause >= PAUSE_LIMIT_SECONDS:
            return result("cycles_ventilation_pause", BreathingClass.APNEA, 0.7)
        if longest_periodic_run >= PERIODIC_MIN_INTERVALS:
            return result("cycles_repeating_pauses", BreathingClass.PERIODIC, 0.7)
        if cycle_count < MIN_COMPLETE_CYCLES:
            return result("cycles_too_few_complete_cycles")

        periods = periods[accepted]
        median_period = float(np.median(periods))
        rate = 60.0 / median_period
        dispersion = float((np.quantile(periods, 0.75) - np.quantile(periods, 0.25)) / median_period)
        diagnostics.update(respiratory_rate_bpm=round(rate, 3), period_relative_iqr=dispersion)
        if dispersion > MAX_PERIOD_DISPERSION:
            return result("cycles_irregular_periods")
        score = min(0.95, 0.55 + 0.04 * cycle_count)
        if rate < BRADYPNEA_LIMIT_BPM:
            return result("cycles_rate_below_limit", BreathingClass.BRADYPNEA, score)
        if rate > TACHYPNEA_LIMIT_BPM:
            return result("cycles_rate_above_limit", BreathingClass.TACHYPNEA, score)
        return result("cycles_regular_rate_in_range", BreathingClass.EUPNEA, score)


def _complete_cycles(
    signal: np.ndarray, parameters: AerationAlgorithmParameters,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return start, strongest intervening peak, end and amplitude of each cycle."""
    _, maxima, minima = _derivative_transition_regions(signal, parameters)
    if len(minima) < 2 or not maxima:
        empty = np.empty(0)
        return empty, empty, empty, empty
    ends = np.array([np.mean(zone) for zone in minima])
    peaks = np.array([np.mean(zone) for zone in maxima])
    trough_values = np.array([np.mean(signal[zone]) for zone in minima])
    peak_values = np.array([np.mean(signal[zone]) for zone in maxima])
    starts, inspirations, stops, amplitudes = [], [], [], []
    for index, (start, stop) in enumerate(zip(ends[:-1], ends[1:])):
        intervening = np.flatnonzero((start < peaks) & (peaks < stop))
        if intervening.size:
            peak = intervening[np.argmax(peak_values[intervening])]
            starts.append(start)
            inspirations.append(peaks[peak])
            stops.append(stop)
            amplitudes.append(float(peak_values[peak]) - max(trough_values[index:index + 2]))
    return np.asarray(starts), np.asarray(inspirations), np.asarray(stops), np.asarray(amplitudes)


def _quiet_spans(
    signal: np.ndarray, sample_rate_hz: float, amplitude_threshold: float,
    *, include_window_end: bool = False, window_seconds: float = 1.5,
) -> tuple[np.ndarray, np.ndarray]:
    width = max(3, round(window_seconds * sample_rate_hz)) | 1
    if width > signal.size:
        empty = np.empty(0, dtype=int)
        return empty, empty
    windows = np.lib.stride_tricks.sliding_window_view(signal, width)
    quiet = np.ptp(windows, axis=-1) < amplitude_threshold
    transitions = np.diff(np.r_[False, quiet, False].astype(int))
    center = width // 2
    starts = np.flatnonzero(transitions == 1) + center
    stops = np.flatnonzero(transitions == -1) + center
    if include_window_end and quiet[-1]:
        stops[-1] = signal.size
    return starts, stops
