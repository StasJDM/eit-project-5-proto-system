"""Regional ventilation timing from a contiguous series of EIT frames."""

from dataclasses import dataclass

import numpy as np

from ..domain import EITFrame
from ..reconstruction.geometry import GeometryProfile
from .aeration import AerationAlgorithmParameters, latest_inspiration_bounds
from .peep import lung_mask


RVD_THRESHOLD_PERCENT = 40
# Exclude pixels whose positive excursion is negligible relative to the breath.
_MIN_PIXEL_AMPLITUDE_FRACTION = 0.01


@dataclass(frozen=True, slots=True)
class RvdResult:
    time_fraction: tuple[float, ...]
    regional_curves: tuple[tuple[float, ...], ...]
    regional_delays: tuple[float | None, ...]
    mean_percent: float
    sd_percentage_points: float
    pixel_delays: np.ndarray | None = None  # NaN outside participating pixels


def _crossing_times(signals: np.ndarray, times: np.ndarray) -> np.ndarray:
    """Interpolate the first crossing of each normalized column's threshold."""
    threshold = RVD_THRESHOLD_PERCENT / 100
    columns = np.arange(signals.shape[1])
    upper = np.argmax(signals >= threshold, axis=0)
    lower = upper - 1
    before = signals[lower, columns]
    after = signals[upper, columns]
    ratio = (threshold - before) / (after - before)
    return 100 * (times[lower] + ratio * (times[upper] - times[lower]))


def calculate_rvd(
    frames: tuple[EITFrame, ...],
    parameters: AerationAlgorithmParameters,
    profile: GeometryProfile,
) -> RvdResult | None:
    """Calculate RVD for the latest detected complete inspiration."""
    if len(frames) < 4 or not profile.lungs_enabled:
        return None
    global_values = np.fromiter((frame.global_impedance for frame in frames), float)
    bounds = latest_inspiration_bounds(global_values, parameters)
    if bounds is None:
        return None
    start, end = bounds
    if (frames[-1].timestamp_utc - frames[end].timestamp_utc).total_seconds() > (
        60 / parameters.minimum_rr_bpm
    ):
        return None
    breath = frames[start:end + 1]
    times = np.fromiter(
        ((frame.timestamp_utc - breath[0].timestamp_utc).total_seconds() for frame in breath),
        float,
    )
    if np.any(np.diff(times) <= 0):
        return None
    times /= times[-1]

    images = np.asarray([frame.reconstructed_delta_z for frame in breath])
    change = images - images[0]
    amplitude = change.max(axis=0)
    lung = lung_mask(amplitude.shape, profile)
    floor = max(1e-12, amplitude[lung].max(initial=0) * _MIN_PIXEL_AMPLITUDE_FRACTION)
    valid = lung & (amplitude > floor)
    if not valid.any():
        return None
    pixel_times = _crossing_times(change[:, valid] / amplitude[valid], times)
    # Reconstruction columns increase toward the patient's left.
    pixel_delays = np.full(amplitude.shape, np.nan)
    pixel_delays[valid] = pixel_times
    pixel_delays.setflags(write=False)

    rows, columns = amplitude.shape
    ventral = 2 * np.arange(rows)[:, None] + 1 <= rows
    left = 2 * np.arange(columns)[None, :] + 1 >= columns
    regions = (ventral & left, ventral & ~left, ~ventral & left, ~ventral & ~left)
    curves = []
    delays = []
    for region in regions:
        region = region & valid
        if not region.any():
            curves.append(())
            delays.append(None)
            continue
        curve = change[:, region].sum(axis=1)
        normalization = curve.max()
        if normalization <= floor:
            curves.append(())
            delays.append(None)
            continue
        curve /= normalization
        curves.append(tuple(curve.tolist()))
        delays.append(float(_crossing_times(curve[:, None], times)[0]))

    return RvdResult(
        tuple(times.tolist()), tuple(curves), tuple(delays),
        float(pixel_times.mean()), float(pixel_times.std()), pixel_delays,
    )
