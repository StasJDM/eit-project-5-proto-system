"""Analyze a decremental PEEP series and export research figures and tables."""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import sys

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "program"))

from app.application.eeli_peep import (
    EELI_LOSS_FLOOR_FRACTION, EELI_REFERENCE_FLOOR_FRACTION, analyze_eeli_peep,
)
from app.application.pixel_compliance import (
    CROSSING_ATOL_PERCENT, analyze_pixel_compliance, find_crossings,
)
from app.data_sources.peep_demo import load_peep_demo


@dataclass(frozen=True)
class Series:
    peep_cm_h2o: np.ndarray
    plateau_cm_h2o: np.ndarray
    tidal_impedance_au: np.ndarray
    end_expiratory_impedance_au: np.ndarray
    ml_per_impedance_unit: float | None = None
    eeli_reference_au: float | None = None

    @property
    def calibrated_eeli(self) -> np.ndarray:
        values = self.end_expiratory_impedance_au
        if self.eeli_reference_au is None:
            return values
        if values.ndim != 1 or not values.size:
            raise ValueError("eeli_reference_au применяется только к глобальным смещениям EELI")
        if not np.isfinite(self.eeli_reference_au) or self.eeli_reference_au <= 0:
            raise ValueError("eeli_reference_au должна быть положительной и конечной")
        return self.eeli_reference_au + (values - values[0])

    def input_payload(self) -> dict:
        return {
            "ml_per_impedance_unit": self.ml_per_impedance_unit,
            "eeli_reference_au": self.eeli_reference_au,
            "steps": [
                dict(zip(STEP_FIELDS, (np.asarray(value).tolist() for value in values), strict=True))
                for values in zip(*(getattr(self, name) for name in STEP_FIELDS), strict=True)
            ],
        }


STEP_FIELDS = (
    "peep_cm_h2o", "plateau_cm_h2o", "tidal_impedance_au", "end_expiratory_impedance_au",
)


def load_series(path: Path | None) -> Series:
    if path is None:
        demo = load_peep_demo()
        return Series(
            *(np.asarray(getattr(demo, name), dtype=float) for name in STEP_FIELDS),
            ml_per_impedance_unit=demo.ml_per_impedance_unit,
            eeli_reference_au=demo.eeli_reference_au,
        )

    payload = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(payload, dict) or not isinstance(payload.get("steps"), list):
        raise ValueError("Ожидается объект JSON с массивом steps")

    def optional_number(name: str) -> float | None:
        value = payload.get(name)
        return float(value) if value is not None else None

    steps = payload["steps"]
    columns = {}
    for name in STEP_FIELDS:
        try:
            columns[name] = np.asarray([step[name] for step in steps], dtype=float)
        except (TypeError, ValueError, KeyError) as exc:
            raise ValueError(f"На каждой ступени нужно указать {name} в едином формате") from exc
    return Series(
        **columns,
        ml_per_impedance_unit=optional_number("ml_per_impedance_unit"),
        eeli_reference_au=optional_number("eeli_reference_au"),
    )


def crossing_summary(peep, loss, overdistension, unique_crossing) -> dict:
    crossings = find_crossings(peep, loss, overdistension)
    equal = np.isclose(loss - overdistension, 0, atol=CROSSING_ATOL_PERCENT)
    overlaps = [
        [float(peep[index + 1]), float(peep[index])]
        for index in np.flatnonzero(equal[:-1] & equal[1:])
    ]
    status = "none"
    if unique_crossing is not None:
        status = "unique"
    elif crossings:
        status = "non_unique"
    return {
        "status": status,
        "peep_cm_h2o": unique_crossing[0] if unique_crossing is not None else None,
        "common_percent": unique_crossing[1] if unique_crossing is not None else None,
        "points": [
            {"peep_cm_h2o": pressure, "common_percent": percent} for pressure, percent in crossings
        ],
        "overlap_intervals_cm_h2o": overlaps,
    }


def save_figure(output, peep, overdistension, eeli_loss, compliance_loss, primary, comparison):
    figure = Figure(figsize=(10.5, 4.7), layout="constrained")
    FigureCanvasAgg(figure)
    axes = figure.subplots(1, 2, sharey=True)
    for axis, title, loss, label, crossing in zip(
        axes,
        ("(а) Метод по падению EELI", "(б) Комплаенсный метод"),
        (eeli_loss, compliance_loss),
        ("Падение EELI", "Коллапс по комплаенсу"),
        (primary, comparison),
        strict=True,
    ):
        axis.plot(peep, overdistension, "--s", ms=4, color="#a53821", label="Перерастяжение")
        axis.plot(peep, loss, "-o", ms=4, color="#145988", label=label)
        axis.set_title(title, loc="left")
        axis.set_xlabel("PEEP, см вод. ст.")
        if peep.size <= 9:
            axis.set_xticks(peep)
        axis.grid(axis="y", alpha=0.25)
        if crossing["status"] == "unique":
            pressure = crossing["peep_cm_h2o"]
            percent = crossing["common_percent"]
            axis.axvline(pressure, color="0.5", ls=":", lw=1)
            axis.scatter(pressure, percent, marker="D", s=38, color="#242424",
                         label=f"Пересечение при {pressure:.2f} см вод. ст.", zorder=5)
        elif crossing["status"] == "non_unique":
            for low, high in crossing["overlap_intervals_cm_h2o"]:
                axis.axvspan(low, high, color="0.7", alpha=0.3)
            axis.scatter(
                [point["peep_cm_h2o"] for point in crossing["points"]],
                [point["common_percent"] for point in crossing["points"]],
                marker="D", s=28, color="#242424", label="Неоднозначное пересечение", zorder=5,
            )
        else:
            axis.text(0.5, 0.02, "Пересечения нет", ha="center", transform=axis.transAxes)
        axis.legend(loc="lower center", bbox_to_anchor=(0.5, 1.10), frameon=False, fontsize=9)
    axes[0].set_ylim(bottom=0)
    axes[0].set_ylabel("Относительная потеря, %")
    for extension in ("png", "pdf", "svg"):
        figure.savefig(output / f"peep_eeli.{extension}", dpi=300)


def write_json(path, payload):
    path.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def run(input_path: Path | None, output: Path) -> dict:
    series = load_series(input_path)
    peep = series.peep_cm_h2o
    eeli = series.calibrated_eeli
    if eeli.ndim == 3 and eeli.shape != series.tidal_impedance_au.shape:
        raise ValueError("Размеры карт EELI и дыхательного изменения импеданса должны совпадать")
    scale = series.ml_per_impedance_unit
    compliance = analyze_pixel_compliance(
        peep, series.plateau_cm_h2o, series.tidal_impedance_au,
        ml_per_impedance_unit=scale if scale is not None else 1.0,
    )
    overdistension = compliance.overdistension_percent
    result = analyze_eeli_peep(peep, eeli, overdistension)
    primary = crossing_summary(peep, result.collapse_percent, overdistension, result.crossing)
    comparison = crossing_summary(
        peep, compliance.collapse_percent, overdistension, compliance.crossing,
    )
    difference = None
    if result.crossing is not None and compliance.crossing is not None:
        difference = result.crossing[0] - compliance.crossing[0]
    summary = {
        "source": str(input_path) if input_path is not None else "bundled_synthetic_peep_series",
        "step_count": int(peep.size),
        "eeli_mode": "global" if eeli.ndim == 1 else "pixel_maps",
        "highest_peep_cm_h2o": float(peep[0]),
        "eeli_reference_global_au": float(eeli[0]) if eeli.ndim == 1 else None,
        "ml_per_impedance_unit": scale,
        "eeli_reference_floor_fraction": EELI_REFERENCE_FLOOR_FRACTION,
        "eeli_loss_floor_fraction": EELI_LOSS_FLOOR_FRACTION,
        "crossing_atol_percent": CROSSING_ATOL_PERCENT,
        "eeli_method": primary,
        "compliance_method": comparison,
        "eeli_minus_compliance_peep_cm_h2o": difference,
    }
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "summary.json", summary)
    write_json(output / "input.json", series.input_payload())
    compliance_column = (
        "compliance_ml_per_cm_h2o" if scale is not None else "compliance_au_per_cm_h2o"
    )
    with (output / "steps.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow((
            "peep_cm_h2o", "plateau_cm_h2o", "driving_pressure_cm_h2o", "eeli_global_au",
            compliance_column, "overdistension_percent", "eeli_loss_percent",
            "compliance_collapse_percent",
        ))
        writer.writerows(zip(
            peep, series.plateau_cm_h2o, series.plateau_cm_h2o - peep,
            eeli if eeli.ndim == 1 else [None] * peep.size,
            compliance.compliance_ml_per_cm_h2o, overdistension,
            result.collapse_percent, compliance.collapse_percent, strict=True,
        ))
    save_figure(
        output, peep, overdistension, result.collapse_percent, compliance.collapse_percent,
        primary, comparison,
    )
    return summary


def main():
    parser = argparse.ArgumentParser(description="Анализ пересечения перерастяжения и падения EELI")
    parser.add_argument("--input", type=Path, help="JSON со ступенями PEEP; по умолчанию синтетика")
    parser.add_argument("--output-dir", type=Path, default=Path("exports/peep_eeli"))
    args = parser.parse_args()
    try:
        summary = run(args.input, args.output_dir)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))
    result = summary["eeli_method"]
    if result["status"] == "unique":
        print(f"Пересечение при {result['peep_cm_h2o']:.2f} см вод. ст. "
              f"({result['common_percent']:.2f}%).")
    elif result["status"] == "none":
        print("Пересечения кривых нет.")
    else:
        print("Пересечение кривых неоднозначно.")
    print(f"Результаты в {args.output_dir}.")


if __name__ == "__main__":
    main()
