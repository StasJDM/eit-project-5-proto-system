"""Pixel compliance and relative losses across a decremental PEEP series."""

from dataclasses import dataclass

import numpy as np


CROSSING_ATOL_PERCENT = 1e-9


@dataclass(frozen=True, slots=True)
class PixelComplianceResult:
    compliance_ml_per_cm_h2o: np.ndarray
    collapse_percent: np.ndarray
    overdistension_percent: np.ndarray
    collapse_map_percent: np.ndarray
    lung_mask: np.ndarray
    pixel_compliance_ml_per_cm_h2o: np.ndarray
    crossing: tuple[float, float] | None = None


def analyze_pixel_compliance(
    peep_cm_h2o,
    plateau_cm_h2o,
    tidal_impedance_au,
    *,
    ml_per_impedance_unit: float,
) -> PixelComplianceResult:
    """Compare each pixel with its maximum compliance across the supplied steps."""
    peep = np.asarray(peep_cm_h2o, dtype=float)
    plateau = np.asarray(plateau_cm_h2o, dtype=float)
    tidal = np.asarray(tidal_impedance_au, dtype=float)
    if (
        peep.ndim != 1
        or len(peep) < 2
        or plateau.shape != peep.shape
        or tidal.ndim != 3
        or tidal.shape[0] != len(peep)
        or not all(tidal.shape[1:])
    ):
        raise ValueError("the series requires one pressure pair and one pixel map per step")
    if not (np.all(np.isfinite(peep)) and np.all(np.isfinite(plateau))):
        raise ValueError("PEEP and plateau pressures must be finite")
    driving_pressure = plateau - peep
    if np.any(np.diff(peep) >= 0) or np.any(driving_pressure <= 0):
        raise ValueError("the series requires descending PEEP and positive driving pressure")
    if not np.all(np.isfinite(tidal)) or np.any(tidal < 0):
        raise ValueError("tidal impedance maps must be finite and nonnegative")
    if not np.isfinite(ml_per_impedance_unit) or ml_per_impedance_unit <= 0:
        raise ValueError("the impedance-to-volume scale must be finite and positive")

    pixel_compliance = tidal * ml_per_impedance_unit / driving_pressure[:, None, None]
    best_step = pixel_compliance.argmax(axis=0)
    best = pixel_compliance.max(axis=0)
    best_total = best.sum()
    if best_total <= 0:
        raise ValueError("the series needs at least one ventilated pixel")

    step = np.arange(len(peep))[:, None, None]
    loss = best - pixel_compliance
    collapse_loss = np.where(step > best_step, loss, 0)
    overdistension_loss = np.where(step < best_step, loss, 0)
    lung_mask = best > 0
    collapse_map_percent = np.divide(
        collapse_loss * 100, best, out=np.zeros_like(collapse_loss), where=lung_mask,
    )
    collapse_percent = collapse_loss.sum(axis=(1, 2)) * 100 / best_total
    overdistension_percent = overdistension_loss.sum(axis=(1, 2)) * 100 / best_total
    return PixelComplianceResult(
        compliance_ml_per_cm_h2o=pixel_compliance.sum(axis=(1, 2)),
        collapse_percent=collapse_percent,
        overdistension_percent=overdistension_percent,
        collapse_map_percent=collapse_map_percent,
        lung_mask=lung_mask,
        pixel_compliance_ml_per_cm_h2o=pixel_compliance,
        crossing=find_unique_crossing(peep, collapse_percent, overdistension_percent),
    )


def find_unique_crossing(
    peep: np.ndarray, collapse: np.ndarray, overdistension: np.ndarray,
) -> tuple[float, float] | None:
    """Return the PEEP and common percentage at a unique intersection."""
    crossings = find_crossings(peep, collapse, overdistension)
    return crossings[0] if len(crossings) == 1 else None


def find_crossings(
    peep: np.ndarray, collapse: np.ndarray, overdistension: np.ndarray,
) -> tuple[tuple[float, float], ...]:
    """Find measured and interpolated crossings, including endpoints of overlaps."""
    difference = collapse - overdistension
    is_equal = np.isclose(difference, 0, atol=CROSSING_ATOL_PERCENT)
    equal = np.flatnonzero(is_equal)
    opposite = np.flatnonzero(
        (difference[:-1] * difference[1:] < 0) & ~is_equal[:-1] & ~is_equal[1:]
    )
    crossings = [(float(peep[step]), float(collapse[step])) for step in equal]
    for step in opposite:
        fraction = difference[step] / (difference[step] - difference[step + 1])
        pressure = peep[step] + fraction * (peep[step + 1] - peep[step])
        percent = collapse[step] + fraction * (collapse[step + 1] - collapse[step])
        crossings.append((float(pressure), float(percent)))
    return tuple(sorted(crossings, reverse=True))
