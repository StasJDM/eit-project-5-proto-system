"""Generate article figures and tables for MAD-based EIT breath detection."""

from __future__ import annotations

import argparse
import csv
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import sys

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "program"))

from app.application.aeration import (
    AerationAlgorithmParameters,
    _analyze_derivative_transitions,
    _breath_turning_points,
    _breathing_detection_signal,
    _latest_derivative_breath,
    calculate_aeration_metrics,
)


@dataclass(frozen=True)
class Extremum:
    phase: str
    time_s: float
    zone_start_s: float
    zone_end_s: float
    impedance_au: float
    sample_extremum_au: float
    velocity_au_per_s: float


def csv_signal(args):
    with args.input.open(encoding="utf-8-sig", newline="") as stream:
        header = stream.readline()
        delimiter = next((char for char in (";", "\t") if char in header), ",")
        stream.seek(0)
        reader = csv.DictReader(stream, delimiter=delimiter)
        fields = reader.fieldnames or []
        if args.signal_column not in fields:
            raise ValueError(f"Нет столбца сигнала {args.signal_column!r}")
        has_time = args.time_column in fields
        if not has_time and args.sample_rate is None:
            raise ValueError(f"Укажите столбец {args.time_column!r} или --sample-rate")

        def number(row, field):
            return float((row[field] or "").replace(",", "."))

        time, values = [], []
        for row in reader:
            try:
                values.append(number(row, args.signal_column))
                if has_time:
                    time.append(number(row, args.time_column))
            except ValueError as exc:
                raise ValueError(f"Некорректное число в строке {reader.line_num}") from exc
    if len(values) < 3 or not np.all(np.isfinite(values)):
        raise ValueError("Нужно не менее трёх конечных отсчётов сигнала")
    if not has_time:
        return np.arange(len(values)) / args.sample_rate, np.asarray(values), args.sample_rate

    time = np.asarray(time)
    intervals = np.diff(time)
    if not np.all(np.isfinite(time)) or not np.all(intervals > 0):
        raise ValueError("Время должно быть конечным и строго возрастающим")
    rate = args.sample_rate or float(1 / np.median(intervals))
    if not np.allclose(intervals, 1 / rate, rtol=0.01, atol=1e-9):
        raise ValueError("Ожидается равномерная сетка времени с допуском 1% по шагу")
    return time, np.asarray(values), rate


def demo_signal(rate, seed, noise):
    time = np.arange(round(24 * rate)) / rate
    clean = 1.2 + 0.6 * np.sin(2 * np.pi * time / 4.0)
    return time, clean + np.random.default_rng(seed).normal(0, noise, time.size), clean


def detected_extrema(time, signal, transitions, maxima, minima):
    points = []
    for phase, indices, spans, sample_extremum in (
        ("EILI", set(maxima), transitions.maxima, np.max),
        ("EELI", set(minima), transitions.minima, np.min),
    ):
        for zone in spans:
            index = round(float(np.mean(zone)))
            if index not in indices:
                continue
            points.append(Extremum(
                phase, float(time[index]), float(time[zone[0]]), float(time[zone[-1]]),
                float(np.mean(signal[zone])), float(sample_extremum(signal[zone])),
                float(transitions.slopes[index]),
            ))
    return sorted(points, key=lambda point: point.time_s)


def breath_table(points, parameters):
    previous_peak = end_expiration = None
    breaths = []
    for point in points:
        if point.phase == "EELI":
            end_expiration = point
            continue
        period = point.time_s - previous_peak if previous_peak is not None else None
        rr = 60.0 / period if period else None
        if rr is not None and not parameters.minimum_rr_bpm <= rr <= parameters.maximum_rr_bpm:
            rr = None
        if end_expiration is not None:
            tvi = point.impedance_au - end_expiration.impedance_au
            if tvi > 0:
                breaths.append({
                    "eeli_time_s": end_expiration.time_s,
                    "eili_time_s": point.time_s,
                    "eeli_au": end_expiration.impedance_au,
                    "eili_au": point.impedance_au,
                    "tvi_au": tvi,
                    "rr_bpm": rr,
                    "mvi_au_per_min": tvi * rr if rr is not None else None,
                })
        previous_peak, end_expiration = point.time_s, None
    return breaths


def demo_errors(points, time, inverted):
    scores = {}
    reference_phases = (
        (("EILI", 3.0, -0.6), ("EELI", 1.0, -1.8)) if inverted
        else (("EILI", 1.0, 1.8), ("EELI", 3.0, 0.6))
    )
    for phase, offset, level in reference_phases:
        references = [t for t in np.arange(offset, 24.0, 4.0) if time[0] <= t <= time[-1]]
        estimates = [point for point in points if point.phase == phase]
        errors = []
        for ref in references:
            if estimates:
                nearest = min(estimates, key=lambda point: abs(point.time_s - ref))
                if abs(nearest.time_s - ref) <= 1.0:
                    estimates.remove(nearest)
                    errors.append((
                        abs(nearest.time_s - ref),
                        abs(nearest.impedance_au - level),
                        abs(nearest.sample_extremum_au - level),
                    ))
        scores[phase] = {
            "reference_count": len(references),
            "matched_count": len(errors),
            "unmatched_detection_count": len(estimates),
            "time_mae_s": float(np.mean([error[0] for error in errors])) if errors else None,
            "impedance_mae_au": float(np.mean([error[1] for error in errors])) if errors else None,
            "sample_extremum_mae_au": float(np.mean([error[2] for error in errors])) if errors else None,
        }
    return scores


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def save_figure(output, time, signal, detection, transitions, points):
    figure = Figure(figsize=(10.5, 6), layout="constrained")
    FigureCanvasAgg(figure)
    aeration, velocity = figure.subplots(2, 1, sharex=True)
    aeration.plot(time, signal, color="0.62", lw=1, label="Входная кривая")
    aeration.plot(time, detection, color="#263552", lw=1.5, label="Сглаженная кривая")
    epsilon = transitions.epsilon
    velocity.axhspan(-epsilon, epsilon, color="0.92")
    velocity.axhline(epsilon, color="0.30", ls="--", lw=0.9, label="Пороги MAD ±ε")
    velocity.axhline(-epsilon, color="0.30", ls="--", lw=0.9)
    velocity.plot(time, transitions.slopes, color="#263552", lw=1.5, label="dZ/dt")
    for phase, color, marker in (("EILI", "#ac3917", "^"), ("EELI", "#00548b", "v")):
        selected = [point for point in points if point.phase == phase]
        if not selected:
            continue
        for axis, field in ((aeration, "impedance_au"), (velocity, "velocity_au_per_s")):
            for point in selected:
                axis.axvspan(point.zone_start_s, point.zone_end_s, color=color, alpha=0.15)
            axis.scatter(
                [point.time_s for point in selected],
                [getattr(point, field) for point in selected],
                color=color, marker=marker, s=28, zorder=4, label=f"{phase} и MAD-зона",
            )
    aeration.set_title("(а) Глобальная кривая аэрации", loc="left")
    aeration.set_ylabel("ΔZ, усл. ед.")
    velocity.set_title(
        f"(б) Производная · MAD(Δv) = {transitions.delta_mad:.4g} · ε = {epsilon:.4g}",
        loc="left",
    )
    velocity.set_ylabel("dZ/dt, усл. ед./с")
    velocity.set_xlabel("Время, с")
    velocity.set_xlim(time[0], time[-1])
    for axis in (aeration, velocity):
        axis.grid(axis="x", lw=0.5, alpha=0.25)
        axis.legend(loc="lower center", bbox_to_anchor=(0.5, 1.14), ncols=4,
                    frameon=False, fontsize=9)
    for extension in ("png", "pdf", "svg"):
        figure.savefig(output / f"aeration.{extension}", dpi=300)


def run(args):
    if args.sample_rate is not None and (not np.isfinite(args.sample_rate) or args.sample_rate <= 0):
        raise ValueError("--sample-rate должна быть положительной и конечной")
    if not np.isfinite(args.noise) or args.noise < 0:
        raise ValueError("--noise должен быть неотрицательным и конечным")
    clean = None
    if args.input is None:
        rate = args.sample_rate or 25.0
        time, signal, clean = demo_signal(rate, args.seed, args.noise)
    else:
        time, signal, rate = csv_signal(args)

    bounds = [bound for bound in (args.start, args.end) if bound is not None]
    if not all(np.isfinite(bounds)):
        raise ValueError("Границы окна должны быть конечными")
    if len(bounds) == 2 and bounds[0] > bounds[1]:
        raise ValueError("Начало окна должно предшествовать концу")
    mask = (time >= (args.start if args.start is not None else -np.inf)) & (
        time <= (args.end if args.end is not None else np.inf)
    )
    time, signal = time[mask], signal[mask]
    if time.size < 3:
        raise ValueError("В выбранном окне меньше трёх отсчётов")
    if args.invert:
        signal = -signal
    if clean is not None:
        clean = -clean[mask] if args.invert else clean[mask]

    parameters = AerationAlgorithmParameters(
        sample_rate_hz=rate,
        derivative_dead_zone_multiplier=args.mad_multiplier,
        derivative_window_seconds=args.derivative_window,
        derivative_persistence_seconds=args.persistence,
    )
    detection = _breathing_detection_signal(signal, parameters)
    transitions = _analyze_derivative_transitions(detection, parameters)
    maxima, minima = _breath_turning_points(detection, parameters)
    points = detected_extrema(time, signal, transitions, maxima, minima)
    breaths = breath_table(points, parameters)
    window = calculate_aeration_metrics(signal, None, parameters, time_values=time)
    boundary_source = "unavailable"
    if window.eeli_au is not None:
        boundary_source = (
            "mad_zones" if _latest_derivative_breath(maxima, minima) else "window_extrema_fallback"
        )
    summary = {
        "source": str(args.input) if args.input is not None else "synthetic_sinusoid_15_bpm",
        "signal_inverted": args.invert,
        "mad_velocity_difference_au_per_s": transitions.delta_mad,
        "estimated_velocity_noise_au_per_s": transitions.noise,
        "velocity_threshold_au_per_s": transitions.epsilon,
        "confirmed_pair_count": len(breaths),
        "window_boundary_source": boundary_source,
        "window_metrics": asdict(window),
    }
    if clean is not None:
        summary["synthetic_reference"] = {
            "seed": args.seed, "noise_std_au": args.noise, "rr_bpm": 15,
            "matching_tolerance_s": 1,
            "errors": demo_errors(points, time, args.invert),
        }

    output = args.output_dir
    output.mkdir(parents=True, exist_ok=True)
    (output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
    write_csv(output / "extrema.csv", Extremum.__annotations__, map(asdict, points))
    write_csv(
        output / "breaths.csv",
        ("eeli_time_s", "eili_time_s", "eeli_au", "eili_au", "tvi_au", "rr_bpm", "mvi_au_per_min"),
        breaths,
    )
    columns = {
        "time_s": time, "z_au": signal, "z_smooth_au": detection,
        "velocity_au_per_s": transitions.slopes,
    }
    if clean is not None:
        columns["reference_au"] = clean
    write_csv(output / "signal.csv", columns, (
        dict(zip(columns, values, strict=True))
        for values in zip(*columns.values(), strict=True)
    ))
    save_figure(output, time, signal, detection, transitions, points)
    print(f"Результаты в {output}. Найдено зон: {len(points)}, пар EELI → EILI: {len(breaths)}.")


def main():
    parser = argparse.ArgumentParser(description="Анализ глобальной кривой ЭИТ методом MAD")
    parser.add_argument("--input", type=Path, help="CSV с глобальной кривой; без файла используется эталон")
    parser.add_argument("--time-column", default="time_s", help="Столбец времени в секундах")
    parser.add_argument("--signal-column", default="z_au", help="Столбец глобального импеданса")
    parser.add_argument("--sample-rate", type=float, help="Частота дискретизации в Гц")
    parser.add_argument("--start", type=float, help="Начало окна анализа, с")
    parser.add_argument("--end", type=float, help="Конец окна анализа, с")
    parser.add_argument("--invert", action="store_true", help="Инвертировать кривую, если вдох идёт вниз")
    parser.add_argument("--seed", type=int, default=2026, help="Зерно генератора шума для эталона")
    parser.add_argument("--noise", type=float, default=0.025, help="СКО шума для эталона, усл. ед.")
    defaults = AerationAlgorithmParameters()
    parser.add_argument("--mad-multiplier", type=float, default=defaults.derivative_dead_zone_multiplier,
                        help="Множитель оценки шума при расчёте порога ε")
    parser.add_argument("--derivative-window", type=float, default=defaults.derivative_window_seconds,
                        help="Ширина окна локальной регрессии, с")
    parser.add_argument("--persistence", type=float, default=defaults.derivative_persistence_seconds,
                        help="Минимальная длительность устойчивого знака производной, с")
    parser.add_argument("--output-dir", type=Path, default=Path("exports/mad_aeration"))
    args = parser.parse_args()
    for option in ("mad_multiplier", "derivative_window", "persistence"):
        value = getattr(args, option)
        if not np.isfinite(value) or value <= 0:
            parser.error(f"--{option.replace('_', '-')} должен быть положительным и конечным")
    try:
        run(args)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
