"""Experimental neonatal classification from ventilation and synchronized evidence."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta

import numpy as np

from .aeration import AerationAlgorithmParameters
from .breathing_classification import BreathingClass, BreathingClassificationResult
from .cycle_breathing import MIN_COMPLETE_CYCLES, MAX_PERIOD_DISPERSION, _complete_cycles, _quiet_spans
from .spectral_breathing import _gasping_score, _rms_envelope


NEONATAL_ALGORITHM_VERSION = "eit-neonatal-rules-1.4.0"
MIN_WINDOW_SECONDS = 12.0
MIN_RATE_WINDOW_SECONDS = 30.0
MIN_FLOW_PAUSE_SECONDS = 20.0
MIN_ASSOCIATED_PAUSE_SECONDS = 10.0
MIN_PERIODIC_PAUSE_SECONDS = 3.0
MAX_BETWEEN_PAUSES_SECONDS = 20.0
MIN_BREATHS_BETWEEN_PAUSES = 3
MAX_TWO_PAUSE_DURATION_RATIO = 2.0
MIN_EFFORT_PHASE_SECONDS = 0.5
GASP_OUTLIER_QUANTILE = 0.98
GASP_MIN_CYCLES_FOR_STABLE_RHYTHM = 8
GASP_STABLE_PERIOD_DISPERSION = 0.20
# Relative amplitudes and durations for describing EIT morphology in the synthetic tests.
EIT_EPISODE_WINDOW_SECONDS = 0.5
EIT_FLAT_AMPLITUDE_FRACTION = 0.045
EIT_WEAK_AMPLITUDE_RANGE = (0.06, 0.30)
EIT_CONTEXT_SECONDS = 3.0
EIT_MIN_WEAK_SPAN_SECONDS = 3.0
EIT_MIN_LEADING_FLAT_SECONDS = 2.5
EIT_MIN_BRIEF_PAUSE_SECONDS = 0.6
EIT_BRIEF_PAUSE_SPACING_FACTOR = 1.5
EIT_MAX_WEAK_CYCLE_SECONDS = 3.0
EIT_MAX_PHASE_GAP_SECONDS = 1.5
EIT_MIN_WEAK_CYCLES = 2
# Experimental range around the 2.5 ratio in the synthetic template, table 3.1 of ПЗ.
DYSPNEA_PHASE_RATIO_RANGE = (2.1, 3.0)
MIN_PHASE_SPAN_SAMPLES = 3
# The narrow peak of synthetic template G, table 3.1 of ПЗ.
RETRACTION_RATE_RANGE_BPM = (45.0, 80.0)
RETRACTION_MAX_HALF_HEIGHT_WIDTH = 0.35
# Require room to resolve a narrow peak over at least three sample intervals.
RETRACTION_MIN_CYCLE_SAMPLES = int(np.ceil(3 / RETRACTION_MAX_HALF_HEIGHT_WIDTH))
MIN_SHAPE_MATCH_FRACTION = 0.75


@dataclass(frozen=True, slots=True)
class NeonatalEvidence:
    """States on the EIT sample grid. None marks a missing or invalid observation.

    Flow and effort describe whether effective flow and respiratory efforts are
    present, including the intervals between ordinary breaths within an active
    breathing segment. These inputs are validated detector outputs, not waveforms.
    """

    airflow_present: Sequence[bool | None] | None = None
    effort_present: Sequence[bool | None] | None = None
    associated_bradycardia_or_desaturation: Sequence[bool | None] | None = None
    clinician_attributed_reflex: Sequence[bool | None] | None = None
    observed_retractions: bool = False
    observed_nasal_flaring: bool = False
    observed_expiratory_grunting: bool = False
    observed_gasping: bool = False


@dataclass(frozen=True, slots=True)
class _ReducedSignalEpisode:
    start: int
    stop: int
    weak_cycles: int
    leading_flat_seconds: float


def _runs(mask: np.ndarray) -> Iterator[tuple[int, int]]:
    edges = np.diff(np.r_[False, mask, False].astype(int))
    for start, stop in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)):
        yield int(start), int(stop)


def _states(
    values: Sequence[bool | None] | None, count: int, name: str,
) -> np.ndarray:
    states = np.full(count, -1, dtype=np.int8)
    if values is None:
        return states
    if len(values) != count:
        raise ValueError(f"{name} must have one state per EIT sample")
    for index, value in enumerate(values):
        if value is not None:
            if not isinstance(value, (bool, np.bool_)):
                raise ValueError(f"{name} states must be true, false or null")
            states[index] = value
    return states


def _phase_crossings(rising_values: np.ndarray) -> np.ndarray:
    """Interpolate the 10%, 50% and 90% amplitude crossings of a rising limb."""
    amplitude = rising_values[-1] - rising_values[0]
    if amplitude <= 0:
        return np.empty(0)
    levels = np.array([0.1, 0.5, 0.9])
    envelope = np.maximum.accumulate((rising_values - rising_values[0]) / amplitude)
    upper = np.searchsorted(envelope, levels)
    lower = upper - 1
    return lower + (levels - envelope[lower]) / (envelope[upper] - envelope[lower])


def _cycle_shape_features(
    signal: np.ndarray, starts: np.ndarray, inspirations: np.ndarray, stops: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    ratios = []
    half_height_widths = []
    for start, peak, stop in np.rint(np.column_stack((starts, inspirations, stops))).astype(int):
        rising = _phase_crossings(signal[start:peak + 1])
        falling = _phase_crossings(signal[peak:stop + 1][::-1])
        if not rising.size or not falling.size:
            continue
        rise = rising[2] - rising[0]
        fall = falling[2] - falling[0]
        if min(rise, fall) >= MIN_PHASE_SPAN_SAMPLES:
            ratios.append(fall / rise)
        if stop - start >= RETRACTION_MIN_CYCLE_SAMPLES:
            half_height_widths.append(1.0 - (rising[1] + falling[1]) / (stop - start))
    return np.asarray(ratios), np.asarray(half_height_widths)


def _reduced_signal_episode(
    signal: np.ndarray,
    parameters: AerationAlgorithmParameters,
    strong_peaks: np.ndarray,
    flat_starts: np.ndarray,
    flat_stops: np.ndarray,
) -> _ReducedSignalEpisode | None:
    """Find residual oscillations in a local low-amplitude interval after activity."""
    rate = parameters.sample_rate_hz
    lower, upper = EIT_WEAK_AMPLITUDE_RANGE
    starts, stops = _quiet_spans(
        signal, rate, upper,
        include_window_end=True, window_seconds=EIT_EPISODE_WINDOW_SECONDS,
    )
    for start, stop in zip(starts[::-1], stops[::-1]):
        if (
            (stop - start) / rate < EIT_MIN_WEAK_SPAN_SECONDS
            or not np.any((strong_peaks >= start - EIT_CONTEXT_SECONDS * rate) & (strong_peaks < start))
        ):
            continue
        # Re-estimate transitions locally so larger breaths do not mask the small cycles.
        local_starts, _, local_stops, amplitudes = _complete_cycles(signal[start:stop], parameters)
        periods = (local_stops - local_starts) / rate
        weak = (
            (amplitudes >= lower) & (amplitudes <= upper)
            & (periods >= 0.5 - 0.5 / rate) & (periods <= EIT_MAX_WEAK_CYCLE_SECONDS)
        )
        runs = [(a, b) for a, b in _runs(weak) if b - a >= EIT_MIN_WEAK_CYCLES]
        if not runs:
            continue
        first, last = max(runs, key=lambda span: span[1] - span[0])
        first_cycle = start + local_starts[first]
        leading_flat = (
            (flat_starts >= start)
            & (flat_stops <= first_cycle)
            & (first_cycle - flat_stops <= EIT_MAX_PHASE_GAP_SECONDS * rate)
        )
        flat_seconds = float(np.max((flat_stops - flat_starts)[leading_flat], initial=0)) / rate
        return _ReducedSignalEpisode(int(start), int(stop), last - first, flat_seconds)
    return None


def _brief_pause_durations(
    starts: np.ndarray, stops: np.ndarray, peaks: np.ndarray, rate: float,
) -> np.ndarray:
    """Keep short flat segments that interrupt the nearby breathing rhythm."""
    next_peak = np.searchsorted(peaks, starts)
    bounded = (next_peak > 0) & (next_peak < peaks.size)
    starts, stops = starts[bounded], stops[bounded]
    before = peaks[next_peak[bounded] - 1]
    after = peaks[next_peak[bounded]]
    durations = stops - starts
    expected_gap = np.median(np.diff(peaks))
    interrupted = (
        (durations >= round(EIT_MIN_BRIEF_PAUSE_SECONDS * rate))
        & (durations < MIN_PERIODIC_PAUSE_SECONDS * rate)
        & (starts - before <= EIT_CONTEXT_SECONDS * rate)
        & (after >= stops) & (after - stops <= EIT_CONTEXT_SECONDS * rate)
        & (after - before >= EIT_BRIEF_PAUSE_SPACING_FACTOR * expected_gap)
    )
    return durations[interrupted] / rate


class NeonatalBreathingClassifier:
    algorithm_version = NEONATAL_ALGORITHM_VERSION
    clinically_validated = False
    operational = True
    requires_contiguous_signal = True

    def __init__(
        self, *, bradypnea_limit_bpm: float = 30.0, tachypnea_limit_bpm: float = 60.0,
    ) -> None:
        if not 5 < bradypnea_limit_bpm < tachypnea_limit_bpm < 120:
            raise ValueError("invalid neonatal breathing-rate limits")
        self._bradypnea_limit_bpm = bradypnea_limit_bpm
        self._tachypnea_limit_bpm = tachypnea_limit_bpm

    def classify(
        self,
        values: np.ndarray,
        sample_rate_hz: float,
        interval_start_utc: datetime,
        interval_end_utc: datetime,
        *,
        evidence: NeonatalEvidence | None = None,
    ) -> BreathingClassificationResult:
        signal = np.asarray(values, dtype=float)
        rate = sample_rate_hz
        diagnostics: dict[str, float | int | str] = {"input_samples": signal.size}

        def result(
            reason: str,
            label: BreathingClass = BreathingClass.UNDETERMINED,
            score: float = 0.0,
            span: tuple[int, int] | None = None,
        ) -> BreathingClassificationResult:
            start, end = interval_start_utc, interval_end_utc
            if span is not None:
                start = min(end, start + timedelta(seconds=span[0] / rate))
                end = min(end, interval_start_utc + timedelta(seconds=span[1] / rate))
                diagnostics["event_reaches_window_end"] = int(span[1] == signal.size)
            return BreathingClassificationResult(
                label, score, start, end, self.algorithm_version,
                reason, tuple(diagnostics.items()),
            )

        if (
            signal.ndim != 1 or not np.isfinite(rate) or rate < 8
            or signal.size < round(MIN_WINDOW_SECONDS * rate)
            or not np.all(np.isfinite(signal))
            or abs((interval_end_utc - interval_start_utc).total_seconds()
                   - (signal.size - 1) / rate) > 0.5 / rate
        ):
            return result("neonatal_insufficient_signal")
        diagnostics["sample_rate_hz"] = rate

        if evidence is not None:
            flow = _states(evidence.airflow_present, signal.size, "airflow_present")
            effort = _states(evidence.effort_present, signal.size, "effort_present")
            associated = _states(
                evidence.associated_bradycardia_or_desaturation, signal.size,
                "associated_bradycardia_or_desaturation",
            )
            reflex = _states(
                evidence.clinician_attributed_reflex, signal.size,
                "clinician_attributed_reflex",
            )
            for start, stop in reversed(list(_runs(flow == 0))):
                duration = (min(stop, signal.size - 1) - start) / rate
                if (
                    start == 0 or flow[start - 1] != 1
                    or (stop < signal.size and flow[stop] == -1)
                    or (duration < MIN_FLOW_PAUSE_SECONDS and not (
                        duration >= MIN_ASSOCIATED_PAUSE_SECONDS
                        and np.any(associated[start:stop] == 1)
                    ))
                ):
                    continue
                episode = effort[start:stop]
                mechanism = BreathingClass.APNEA
                if np.all(episode == 0):
                    mechanism = BreathingClass.CENTRAL_APNEA
                elif np.all(episode == 1):
                    mechanism = BreathingClass.OBSTRUCTIVE_APNEA
                elif np.all(episode >= 0):
                    stable = {
                        flag for flag in (0, 1)
                        if any((b - a) / rate >= MIN_EFFORT_PHASE_SECONDS
                               for a, b in _runs(episode == flag))
                    }
                    if len(stable) == 2:
                        mechanism = BreathingClass.MIXED_APNEA
                diagnostics.update(flow_pause_s=duration, apnea_mechanism=mechanism.value)
                if np.any(reflex[start:stop] == 1):
                    return result("neonatal_reflex_documented", BreathingClass.REFLEX_APNEA, 0.8, (start, stop))
                if mechanism is BreathingClass.APNEA:
                    return result("neonatal_apnea_effort_unknown", mechanism, 0.6, (start, stop))
                return result("neonatal_flow_and_effort", mechanism, 0.8, (start, stop))

            for observed, label in (
                (evidence.observed_gasping, BreathingClass.GASPING),
                (evidence.observed_retractions, BreathingClass.RETRACTIVE),
                (
                    evidence.observed_nasal_flaring or evidence.observed_expiratory_grunting,
                    BreathingClass.DYSPNEA,
                ),
            ):
                if observed:
                    return result("neonatal_observed_sign", label, 0.8)

        signal = signal - np.median(signal)
        reference = float(np.quantile(signal, 0.95) - np.quantile(signal, 0.05))
        if reference <= np.finfo(float).eps * max(1.0, float(np.max(np.abs(values)))):
            return result("neonatal_no_confirmed_cycles")
        signal = signal / reference

        parameters = AerationAlgorithmParameters(sample_rate_hz=rate, derivative_window_seconds=0.15)
        starts, inspirations, stops, amplitudes = _complete_cycles(signal, parameters)
        periods = (stops - starts) / rate
        valid_periods = (periods >= 0.5 - 0.5 / rate) & (periods <= 12.0)
        accepted = valid_periods & (amplitudes >= 0.15)
        strong_peaks = inspirations[valid_periods & (amplitudes >= 0.5)]
        starts, stops, periods = starts[accepted], stops[accepted], periods[accepted]
        diagnostics["complete_cycles"] = periods.size
        if periods.size >= MIN_COMPLETE_CYCLES:
            low, median_period, high = np.quantile(periods, (0.25, 0.5, 0.75))
            dispersion = float((high - low) / median_period)
            diagnostics["period_relative_iqr"] = dispersion
        else:
            median_period = dispersion = None

        reduced_signal = None
        if strong_peaks.size >= MIN_COMPLETE_CYCLES:
            flat_starts, flat_stops = _quiet_spans(
                signal, rate, EIT_FLAT_AMPLITUDE_FRACTION,
                window_seconds=EIT_EPISODE_WINDOW_SECONDS,
            )
            brief_pauses = _brief_pause_durations(flat_starts, flat_stops, strong_peaks, rate)
            if brief_pauses.size:
                diagnostics.update(
                    brief_eit_pauses=brief_pauses.size,
                    longest_brief_eit_pause_s=round(float(np.max(brief_pauses)), 3),
                )
            reduced_signal = _reduced_signal_episode(
                signal, parameters, strong_peaks, flat_starts, flat_stops,
            )

        quiet_starts, quiet_stops = _quiet_spans(
            signal, rate, 0.15, include_window_end=True,
        )
        pauses = [
            (start, stop) for start, stop in zip(quiet_starts, quiet_stops)
            if np.any(stops <= start) and (stop - start) / rate >= MIN_PERIODIC_PAUSE_SECONDS
        ]
        diagnostics["eit_pause_count"] = len(pauses)
        if pauses:
            start, stop = max(pauses, key=lambda span: span[1] - span[0])
            duration = float(min(stop, signal.size - 1) - start) / rate
            diagnostics["longest_pause_s"] = duration
            overlaps_weak_cycles = (
                reduced_signal is not None
                and start < reduced_signal.stop and stop > reduced_signal.start
            )
            if duration >= MIN_FLOW_PAUSE_SECONDS and not overlaps_weak_cycles:
                return result("neonatal_eit_pause", BreathingClass.APNEA, 0.6, (start, stop))

        if reduced_signal is not None:
            episode = reduced_signal
            diagnostics.update(
                weak_eit_cycles=episode.weak_cycles,
                leading_flat_eit_s=round(episode.leading_flat_seconds, 3),
                reduced_eit_signal_s=round((min(episode.stop, signal.size - 1) - episode.start) / rate, 3),
            )
            if episode.leading_flat_seconds >= EIT_MIN_LEADING_FLAT_SECONDS:
                return result("neonatal_eit_pause_then_weak_cycles", span=(episode.start, episode.stop))

        if reduced_signal is None:
            repeated = 0
            for (previous_start, previous_stop), (current_start, current_stop) in zip(pauses, pauses[1:]):
                between = (current_start - previous_stop) / rate
                resumed = np.count_nonzero((starts >= previous_stop) & (stops <= current_start))
                if between <= MAX_BETWEEN_PAUSES_SECONDS and resumed:
                    repeated += 1
                    first_duration = previous_stop - previous_start
                    second_duration = current_stop - current_start
                    similar_pauses = max(first_duration, second_duration) <= (
                        MAX_TWO_PAUSE_DURATION_RATIO * min(first_duration, second_duration)
                    )
                    if repeated >= 2 or (similar_pauses and resumed >= MIN_BREATHS_BETWEEN_PAUSES):
                        return result("neonatal_repeated_pauses", BreathingClass.PERIODIC, 0.65)
                else:
                    repeated = 0

        stable_rhythm = (
            periods.size >= GASP_MIN_CYCLES_FOR_STABLE_RHYTHM
            and dispersion is not None and dispersion <= GASP_STABLE_PERIOD_DISPERSION
        )
        diagnostics["gasping_stable_rhythm"] = int(stable_rhythm)
        if not stable_rhythm:
            limit = np.quantile(np.abs(signal), GASP_OUTLIER_QUANTILE)
            burst_signal = np.clip(signal, -limit, limit)
            gasp_score = _gasping_score(burst_signal, _rms_envelope(burst_signal, rate), rate, diagnostics)
            if gasp_score > 0.0:
                return result("neonatal_gasping_candidate", BreathingClass.GASPING, 0.55)
        if reduced_signal is not None:
            return result("neonatal_eit_weak_cycles", span=(reduced_signal.start, reduced_signal.stop))
        if pauses:
            return result("neonatal_eit_pause", BreathingClass.UNDETERMINED, span=(start, stop))
        if signal.size / rate < MIN_RATE_WINDOW_SECONDS:
            return result("neonatal_insufficient_signal")
        if median_period is None or dispersion is None:
            return result("neonatal_no_confirmed_cycles")

        bpm = round(float(60.0 / median_period), 3)
        diagnostics["respiratory_rate_bpm"] = bpm
        if dispersion > MAX_PERIOD_DISPERSION:
            return result("neonatal_no_confirmed_cycles")

        ratios, peak_widths = _cycle_shape_features(signal, starts, inspirations[accepted], stops)
        min_rate, max_rate = RETRACTION_RATE_RANGE_BPM
        if min_rate <= bpm <= max_rate:
            matches = int(np.count_nonzero(peak_widths <= RETRACTION_MAX_HALF_HEIGHT_WIDTH))
            match_fraction = matches / periods.size
            diagnostics.update(
                retraction_resolved_cycles=peak_widths.size,
                retraction_matching_cycles=matches,
                retraction_match_fraction=round(match_fraction, 3),
            )
            if peak_widths.size:
                diagnostics["median_half_height_width_fraction"] = round(float(np.median(peak_widths)), 3)
            if matches >= MIN_COMPLETE_CYCLES and match_fraction >= MIN_SHAPE_MATCH_FRACTION:
                return result("neonatal_retraction_candidate", BreathingClass.RETRACTIVE, 0.55)

        if ratios.size:
            lower, upper = DYSPNEA_PHASE_RATIO_RANGE
            matches = int(np.count_nonzero((ratios >= lower) & (ratios <= upper)))
            match_fraction = matches / periods.size
            diagnostics.update(
                phase_ratio_cycles=ratios.size,
                expiration_inspiration_ratio=round(float(np.median(ratios)), 3),
                dyspnea_matching_cycles=matches,
                dyspnea_match_fraction=round(match_fraction, 3),
            )
            if matches >= MIN_COMPLETE_CYCLES and match_fraction >= MIN_SHAPE_MATCH_FRACTION:
                return result("neonatal_dyspnea_candidate", BreathingClass.DYSPNEA, 0.55)

        if bpm < self._bradypnea_limit_bpm:
            return result("neonatal_rate", BreathingClass.BRADYPNEA, 0.7)
        if bpm > self._tachypnea_limit_bpm:
            return result("neonatal_rate", BreathingClass.TACHYPNEA, 0.7)
        return result("neonatal_rate", BreathingClass.EUPNEA, 0.7)
