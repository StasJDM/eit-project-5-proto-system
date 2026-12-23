"""Load the synthetic PEEP series used by the pixel-compliance demonstration."""

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np


_DEMO_DATA_PATH = Path(__file__).resolve().parents[1] / "resources" / "peep_compliance_demo.json"


@dataclass(frozen=True, slots=True)
class PeepDemoData:
    peep_cm_h2o: tuple[int, ...]
    plateau_cm_h2o: tuple[float, ...]
    end_expiratory_impedance_au: np.ndarray
    eeli_reference_au: float
    tidal_impedance_au: np.ndarray
    ml_per_impedance_unit: float
    breath_fraction: np.ndarray
    sample_rate_hz: int
    breaths_per_step: int

    @property
    def step_duration_seconds(self) -> float:
        return len(self.breath_fraction) * self.breaths_per_step / self.sample_rate_hz

    def waveforms(self) -> tuple[np.ndarray, np.ndarray]:
        breathing = np.tile(self.breath_fraction, self.breaths_per_step)
        total_tidal_impedance = self.tidal_impedance_au.sum(axis=(1, 2))
        impedance = self.end_expiratory_impedance_au[:, None] + (
            total_tidal_impedance[:, None] * breathing
        )
        phase = np.arange(len(self.breath_fraction)) / len(self.breath_fraction)
        # Pressure-controlled breaths reach inspiratory pressure before impedance peaks.
        pressure_rise = np.clip(phase / 0.08, 0, 1)
        pressure_release = np.clip((0.42 - phase) / 0.08, 0, 1)
        pressure_fraction = np.tile(
            np.minimum(pressure_rise, pressure_release), self.breaths_per_step,
        )
        peep = np.asarray(self.peep_cm_h2o)
        driving_pressure = np.asarray(self.plateau_cm_h2o) - peep
        pressure = peep[:, None] + driving_pressure[:, None] * pressure_fraction
        return impedance.ravel(), pressure.ravel()


def load_peep_demo() -> PeepDemoData:
    payload = json.loads(_DEMO_DATA_PATH.read_text(encoding="utf-8"))
    steps = payload["steps"]
    phase = np.arange(payload["samples_per_breath"]) / payload["samples_per_breath"]
    inspiration = np.clip(phase / (1 / 3), 0, 1)
    expiration = np.clip((0.94 - phase) / 0.55, 0, 1)
    breath_fraction = (1 - np.cos(np.pi * np.minimum(inspiration, expiration))) / 2
    return PeepDemoData(
        peep_cm_h2o=tuple(step["peep_cm_h2o"] for step in steps),
        plateau_cm_h2o=tuple(step["plateau_cm_h2o"] for step in steps),
        end_expiratory_impedance_au=np.asarray([
            step["end_expiratory_impedance_au"] for step in steps
        ]),
        eeli_reference_au=payload["eeli_reference_au"],
        tidal_impedance_au=np.asarray([step["tidal_impedance_au"] for step in steps]),
        ml_per_impedance_unit=payload["ml_per_impedance_unit"],
        breath_fraction=breath_fraction,
        sample_rate_hz=payload["sample_rate_hz"],
        breaths_per_step=payload["breaths_per_step"],
    )
