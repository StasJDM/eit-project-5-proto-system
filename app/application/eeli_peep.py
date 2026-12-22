"""Experimental PEEP selection using EELI loss and overdistension."""

from dataclasses import dataclass

import numpy as np

from .pixel_compliance import find_unique_crossing


EELI_REFERENCE_FLOOR_FRACTION = 0.05
EELI_LOSS_FLOOR_FRACTION = 0.05


@dataclass(frozen=True, slots=True)
class EeliPeepResult:
    collapse_percent: np.ndarray
    crossing: tuple[float, float] | None


def analyze_eeli_peep(
    peep_cm_h2o, end_expiratory_impedance, overdistension_percent,
) -> EeliPeepResult:
    """Use one calibrated global channel or a stack of calibrated pixel maps."""
    peep = np.asarray(peep_cm_h2o, dtype=float)
    eeli = np.asarray(end_expiratory_impedance, dtype=float)
    overdistension = np.asarray(overdistension_percent, dtype=float)
    if (
        peep.ndim != 1 or len(peep) < 2 or overdistension.shape != peep.shape
        or eeli.ndim not in (1, 3) or eeli.shape[0] != len(peep)
    ):
        raise ValueError("the EELI and overdistension series must match the PEEP steps")
    if (
        not all(np.isfinite(values).all() for values in (peep, eeli, overdistension))
        or np.any(np.diff(peep) >= 0) or np.any(eeli < 0)
        or np.any((overdistension < 0) | (overdistension > 100))
    ):
        raise ValueError("expected descending PEEP, calibrated EELI and valid percentages")

    eeli = eeli.reshape(len(peep), -1)
    reference = eeli[0]
    if not np.any(reference > 0):
        raise ValueError("EELI needs a positive reference at the highest PEEP")
    active = reference > EELI_REFERENCE_FLOOR_FRACTION * reference.max()
    reference = reference[active]
    loss = reference - eeli[:, active]
    relative_loss = np.where(loss > EELI_LOSS_FLOOR_FRACTION * reference, loss / reference, 0)
    collapse = 100 * relative_loss.mean(axis=1)

    return EeliPeepResult(
        collapse_percent=collapse,
        crossing=find_unique_crossing(peep, collapse, overdistension),
    )
