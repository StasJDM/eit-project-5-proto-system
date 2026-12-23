"""Classify breathing from EIT recordings using the application's reconstruction pipeline."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, fields, replace
from datetime import datetime, timedelta
import json
import logging
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import quote

import numpy as np

from app.application.aeration import AerationAlgorithmParameters, AerationProcessor
from app.application.breathclf_adapter import BreathClfClassifier
from app.application.breathing_classification import (
    BreathingClass, BreathingClassificationResult, BreathingClassificationService,
)
from app.application.cycle_breathing import CycleBreathingClassifier
from app.application.engineering_settings import BREATHING_IDENTIFICATION_METHODS
from app.application.monitoring import DISPLAY_WINDOW_SEC
from app.application.neonatal_breathing import NeonatalBreathingClassifier, NeonatalEvidence
from app.application.spectral_breathing import SpectralBreathingClassifier
from app.config import AppConfig
from app.data_sources import JSONMeasurementDataSource
from app.domain import AcquisitionSettings
from app.reconstruction import RawFrameReconstructor, ReconstructionError
from app.ui_text import breathing_result_text, breathing_type_text


logger = logging.getLogger("breathtype")
MEASUREMENT_SERIES = (
    Path(__file__).resolve().parents[1] / "example" / "Патофизиология дыхания"
    / "Патофизиология дыхания (измерения)"
)
SERIES_FRAME_RATE_HZ = 11.0
DEFAULT_FILE_METHOD = "spectral"
METHOD_LABELS = {
    "model": "PCA → MLP",
    "spectral": "Welch/FFT",
    "cycles": "Дыхательные циклы (MAD)",
}
COMPARISON_FOLDER = "Сравнение методов"
RECORDING_ERRORS = (OSError, ValueError, OverflowError, ReconstructionError, np.linalg.LinAlgError)


@dataclass(frozen=True)
class SignalWindow:
    values: np.ndarray
    rate: float
    origin: datetime
    end: datetime
    looped: bool

    @property
    def start(self) -> datetime:
        return self.end - timedelta(seconds=(max(1, self.values.size) - 1) / self.rate)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    default_input = MEASUREMENT_SERIES if MEASUREMENT_SERIES.is_dir() else AppConfig().fromfile_path
    parser.add_argument(
        "input", type=Path, nargs="?", default=default_input,
        help="EIT CSV/JSON or directory of CSV recordings (default: repository series or bundled demo)",
    )
    parser.add_argument(
        "--sample-rate", type=float,
        help="frame rate in Hz for files without metadata (series: 11; other inputs: 25)",
    )
    parser.add_argument(
        "--method", choices=(*BREATHING_IDENTIFICATION_METHODS, "cycles", "all"),
        help=f"directory default: all; single file default: {DEFAULT_FILE_METHOD}",
    )
    parser.add_argument(
        "--model-path", type=Path, help="path to a trusted breathclf model for model or all",
    )
    parser.add_argument(
        "--loop", action=argparse.BooleanOptionalAction,
        help="include a repeat-to-60-s experiment for short recordings (default for directories)",
    )
    parser.add_argument(
        "--neonatal-evidence", type=Path,
        help="aligned respiratory and clinical observations (JSON, single neonatal recording)",
    )
    args = parser.parse_args(argv)
    input_path = args.input.expanduser().resolve()
    is_batch = input_path.is_dir()
    if is_batch:
        paths = sorted(
            path for path in input_path.rglob("*")
            if path.suffix.lower() == ".csv"
            and path.name.lower() not in {"perf.csv", "sigma.csv"}
            and path.is_file()
        )
        if not paths:
            parser.error(f"no measurement CSV files found in {input_path}")
    elif input_path.is_file() and input_path.suffix.lower() in {".csv", ".json"}:
        paths = [input_path]
    else:
        parser.error(f"expected a CSV or JSON file or a directory: {input_path}")

    method = args.method or (
        "all" if is_batch
        else "model" if args.model_path is not None else DEFAULT_FILE_METHOD
    )
    if args.model_path is not None and method not in {"model", "all"}:
        parser.error("--model-path requires --method model or --method all")
    sample_rate = args.sample_rate
    if sample_rate is None:
        sample_rate = (
            SERIES_FRAME_RATE_HZ if input_path.is_relative_to(MEASUREMENT_SERIES)
            else AcquisitionSettings().sample_rate_hz
        )
    if not np.isfinite(sample_rate) or sample_rate <= 0:
        parser.error("--sample-rate must be positive and finite")
    if args.neonatal_evidence is not None and (method != "neonatal" or is_batch):
        parser.error("--neonatal-evidence requires --method neonatal and a single recording")
    if method == "neonatal" and args.loop:
        parser.error("--method neonatal requires an uninterrupted recording")
    loop = is_batch and method != "neonatal" if args.loop is None else args.loop
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    if method == "all":
        root = input_path if is_batch else input_path.parent
        return _compare_recordings(paths, root, sample_rate, args.model_path, loop=loop)

    service = _classifier_service(method, args.model_path)
    files_per_folder = Counter(path.parent for path in paths)
    failures = 0
    for index, path in enumerate(paths, start=1):
        if is_batch:
            logger.info("[%d/%d] %s", index, len(paths), path.relative_to(input_path))
        try:
            label, report = _analyze_recording(
                path, sample_rate, method, service, loop=loop,
                evidence_path=args.neonatal_evidence,
            )
        except RECORDING_ERRORS as error:
            logger.error("Analysis failed for %s: %s", path, error)
            failures += 1
            if not is_batch:
                continue
            label = "Не определено"
            report = f"Тип дыхания: {label}\nМетод: {method}\nОшибка анализа: {error}\n"
            _save_report(path, label, report, multiple=files_per_folder[path.parent] > 1)
            continue
        if is_batch and not _save_report(
            path, label, report, multiple=files_per_folder[path.parent] > 1,
        ):
            failures += 1

    if is_batch:
        logger.info("recordings=%d analyzed=%d failed=%d", len(paths), len(paths) - failures, failures)
    return int(failures > 0)


def _classifier_service(method: str, model_path: Path | None) -> BreathingClassificationService:
    if method == "model":
        classifier = BreathClfClassifier(model_path)
    elif method == "spectral":
        classifier = SpectralBreathingClassifier()
    elif method == "neonatal":
        classifier = NeonatalBreathingClassifier()
    else:
        classifier = CycleBreathingClassifier()
    return BreathingClassificationService(classifier, allow_experimental=True)


def _analyze_recording(
    path: Path, sample_rate: float, method: str, service: BreathingClassificationService,
    *, loop: bool, evidence_path: Path | None = None,
) -> tuple[str, str]:
    source, windows, recording_details, reconstruction_details = _reconstruct(
        path, sample_rate, loop=loop, contiguous=method == "neonatal",
    )
    window = windows[-1]
    logger.info("method=%s", method)
    if evidence_path is not None:
        evidence = _read_neonatal_evidence(
            evidence_path, len(source.recording.frames), window.values.size,
        )
        result = NeonatalBreathingClassifier().classify(
            window.values, window.rate, window.start, window.end, evidence=evidence,
        )
    else:
        result = service.classify(window.values, window.rate, window.start, window.end)
    return _format_result(result, window, source, recording_details, reconstruction_details)


def _read_neonatal_evidence(path: Path, frame_count: int, window_count: int) -> NeonatalEvidence:
    data = json.loads(path.read_text(encoding="utf-8"))
    allowed = {entry.name for entry in fields(NeonatalEvidence)}
    if not isinstance(data, dict) or set(data) - allowed:
        raise ValueError("invalid neonatal evidence fields")
    for key, value in data.items():
        if key.startswith("observed_"):
            if not isinstance(value, bool):
                raise ValueError(f"{key} must be a boolean")
        elif value is not None:
            if not isinstance(value, list) or len(value) != frame_count or any(
                item is not None and not isinstance(item, bool) for item in value
            ):
                raise ValueError(f"{key} must have one true/false/null state per recording frame")
            data[key] = value[frame_count - window_count:]
    return NeonatalEvidence(**data)


def _reconstruct(
    path: Path, sample_rate: float, *, loop: bool, contiguous: bool = False,
) -> tuple[JSONMeasurementDataSource, list[SignalWindow], str, str]:
    source = JSONMeasurementDataSource(path, fallback_frame_rate_hz=sample_rate)
    recording = source.recording
    frames = recording.frames
    rate = recording.frame_rate_hz
    recording_details = (
        f"file={source.path} frames={len(frames)} channels={recording.channel_count} "
        f"sample_rate_hz={rate:g} rate_source={recording.frame_rate_source} "
        f"duration_s={source.duration_seconds:.3f}"
    )
    logger.info("%s", recording_details)
    settings = source.suggested_settings
    reconstructor = RawFrameReconstructor(settings)
    reconstructor.prime_reference(source.reconstruction_reference_frames)
    reconstruction = reconstructor.diagnostics
    reconstruction_details = (
        f"reconstruction={reconstruction.algorithm_version} protocol={reconstruction.protocol_id} "
        f"geometry={reconstruction.geometry_profile_id} "
        f"reference_frames={reconstruction.reference_frame_count} "
        f"active_channels={reconstruction.active_channel_count}"
    )
    logger.info("%s", reconstruction_details)
    window_samples = max(1, int(DISPLAY_WINDOW_SEC * rate))
    aeration = AerationProcessor(
        AerationAlgorithmParameters(sample_rate_hz=rate),
        capacity=window_samples,
    )
    origin = frames[0].timestamp_utc
    for raw_frame in frames:
        frame = reconstructor.process(raw_frame)
        if frame is not None:
            aeration.process(frame, source_quality=raw_frame.quality)
    windows = [SignalWindow(
        aeration.global_waveform(DISPLAY_WINDOW_SEC, contiguous=contiguous),
        rate, origin, frames[-1].timestamp_utc, False,
    )]
    if loop and len(frames) < window_samples:
        interval_end = frames[-1].timestamp_utc
        for index in range(len(frames), window_samples):
            interval_end = frames[-1].timestamp_utc + timedelta(seconds=(index - len(frames) + 1) / rate)
            frame = reconstructor.process(replace(
                frames[index % len(frames)],
                sequence_number=frames[-1].sequence_number + index - len(frames) + 1,
                timestamp_utc=interval_end,
            ))
            if frame is not None:
                aeration.process(frame)
        windows.append(SignalWindow(
            aeration.global_waveform(DISPLAY_WINDOW_SEC), rate, origin, interval_end, True,
        ))
    return source, windows, recording_details, reconstruction_details


def _format_result(
    result: BreathingClassificationResult,
    window: SignalWindow,
    source: JSONMeasurementDataSource,
    recording_details: str,
    reconstruction_details: str,
) -> tuple[str, str]:
    result_details = (
        f"class={result.breathing_class.value} confidence={result.confidence:.6g} "
        f"algorithm={result.algorithm_version} reason={result.reason}"
    )
    start_s = (result.interval_start_utc - window.origin).total_seconds()
    end_s = (result.interval_end_utc - window.origin).total_seconds()
    interval_details = (
        f"interval_start_s={start_s:.3f} interval_end_s={end_s:.3f} "
        f"signal_samples={window.values.size}"
    )
    original_frames = len(source.recording.frames)
    playback_details = (
        f"looped_playback=true original_frames={original_frames} "
        f"playback_frames={window.values.size} repeated_frames={window.values.size - original_frames}"
        if window.looped else "looped_playback=false"
    )
    diagnostics = [f"{key}={value}" for key, value in result.diagnostics]
    for line in (result_details, interval_details, *diagnostics):
        logger.info("%s", line)

    label = breathing_result_text(result, include_profile=True)
    summary = [
        f"Тип дыхания: {label}",
        f"Основание: {_decision_reason(result)}",
        f"Оценка уверенности алгоритма: {result.confidence:.1%}",
        f"Интервал анализа: {start_s:.3f}–{end_s:.3f} с от начала воспроизведения",
    ]
    if window.looped:
        summary.append("Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.")
    if source.recording.frame_rate_source in {"fallback", "configured_fallback"}:
        summary.append(f"Частота кадров задана для анализа: {window.rate:g} Гц. В файле она отсутствует.")
    return label, "\n".join([
        *summary, "", "Диагностика", recording_details, reconstruction_details,
        playback_details, result_details, interval_details, *diagnostics, "",
    ])


def _decision_reason(result: BreathingClassificationResult) -> str:
    data = dict(result.diagnostics)
    reason = result.reason
    rate = data.get("respiratory_rate_bpm", "—")
    pause = data.get("longest_pause_s", 0.0)
    cycles = data.get("complete_cycles", 0)
    if reason == "experimental_model_not_clinically_validated":
        alternatives = sorted(
            ((float(value), key.removeprefix("probability."))
             for key, value in data.items() if key.startswith("probability.")),
            reverse=True,
        )
        ranked = ", ".join(
            f"{breathing_type_text(BreathingClass(key))} {value:.1%}"
            for value, key in alternatives[:3]
        )
        return f"MLP выбрала класс с наибольшей оценкой после PCA. Оценки модели: {ranked}."
    if reason == "experimental_spectral_classifier":
        if result.breathing_class is BreathingClass.GASPING:
            return f"Правило редких импульсов с паузами: {data['gasping_bursts']} импульсов."
        if result.breathing_class is BreathingClass.APNEA:
            return f"Пауза по RMS-огибающей {float(pause):.1f} с достигла порога."
        if result.breathing_class is BreathingClass.PERIODIC:
            return "Медленная модуляция и изменчивость RMS-огибающей достигли порогов."
        if result.breathing_class is BreathingClass.DYSPNEA:
            return "Энергия дыхательного диапазона достаточна, концентрация возле пика ниже порога."
        return (
            f"Спектральный пик соответствует ЧД {rate} в мин. "
            f"Границы обычной ЧД: {data['bradypnea_limit_bpm']:g}–{data['tachypnea_limit_bpm']:g} в мин."
        )
    descriptions = {
        "neonatal_insufficient_signal": "Недостаточно непрерывных данных для неонатального расчёта.",
        "neonatal_no_confirmed_cycles": "Недостаточно устойчивых дыхательных циклов.",
        "neonatal_rate": f"Медианная ЧД {rate} в мин. Подтверждённых циклов: {cycles}.",
        "neonatal_eit_pause": f"Пауза вентиляции по ЭИТ: {float(pause):.1f} с.",
        "neonatal_eit_weak_cycles": (
            f"Ослабление сигнала ЭИТ на {data.get('reduced_eit_signal_s', '—')} с. "
            f"Слабых циклов подряд: {data.get('weak_eit_cycles', 0)}."
        ),
        "neonatal_eit_pause_then_weak_cycles": (
            f"После ровного участка ЭИТ длительностью {data.get('leading_flat_eit_s', '—')} с "
            f"выделены слабые циклы подряд: {data.get('weak_eit_cycles', 0)}."
        ),
        "neonatal_repeated_pauses": "Обнаружена серия пауз с восстановлением дыхательных циклов.",
        "neonatal_gasping_candidate": "Выделены редкие импульсы с паузами. Требуется подтверждение гаспинга.",
        "neonatal_dyspnea_candidate": (
            f"Медиана отношения выдоха ко вдоху: {data.get('expiration_inspiration_ratio', '—')}. "
            f"Шаблону соответствуют {data.get('dyspnea_matching_cycles', 0)} из {cycles} циклов."
        ),
        "neonatal_retraction_candidate": (
            f"Медианная доля цикла выше половины высоты пика: "
            f"{data.get('median_half_height_width_fraction', '—')}. "
            f"Шаблону соответствуют {data.get('retraction_matching_cycles', 0)} из {cycles} циклов."
        ),
        "neonatal_flow_and_effort": "Подтип определён по синхронным состояниям потока и усилия.",
        "neonatal_apnea_effort_unknown": "Отсутствие потока подтверждено, данных об усилии недостаточно.",
        "neonatal_reflex_documented": "Во время апноэ зарегистрирована клиническая оценка рефлекторного механизма.",
        "neonatal_observed_sign": "Использован наблюдаемый клинический признак.",
        "breathclf_insufficient_signal": (
            f"Модели требуется {float(data.get('model_window_s', 0)):.1f} с входного сигнала."
        ),
        "breathclf_model_unavailable": f"Файл модели недоступен: {data.get('model_load_error', '')}",
        "breathclf_inference_failed": f"Ошибка модели: {data.get('model_inference_error', '')}",
        "spectral_insufficient_signal": f"Welch/FFT требуется не менее {data.get('min_window_s', 30):g} с.",
        "spectral_low_energy": "Недостаточно энергии дыхательных колебаний.",
        "spectral_irregular_pattern": "Качество спектра или концентрация энергии возле пика ниже порога.",
        "cycles_insufficient_signal": "Для выделения циклов нужно не менее 2 с пригодного сигнала.",
        "cycles_no_confirmed_cycles": "Полные циклы с подходящими длительностью и амплитудой отсутствуют.",
        "cycles_too_few_complete_cycles": (
            f"Подтверждённых циклов: {cycles}. Для оценки ЧД требуется не менее "
            f"{data.get('minimum_complete_cycles', 3)}."
        ),
        "cycles_irregular_periods": f"Разброс длительностей циклов выше порога. Медианная ЧД {rate} в мин.",
        "cycles_ventilation_pause": f"После подтверждённого дыхания найдена пауза ЭИТ длительностью {float(pause):.1f} с.",
        "cycles_repeating_pauses": (
            f"Подтверждены чередования дыхания и коротких пауз. Интервалов между паузами: "
            f"{data.get('periodic_intervals', 0)}."
        ),
    }
    if reason in {
        "cycles_rate_below_limit", "cycles_rate_above_limit", "cycles_regular_rate_in_range",
    }:
        return (
            f"Подтверждённых циклов: {cycles}. Медианная ЧД {rate} в мин. "
            f"Границы обычной ЧД: {data['bradypnea_limit_bpm']:g}–{data['tachypnea_limit_bpm']:g} в мин."
        )
    return descriptions.get(reason, reason or "Диагностика результата приведена ниже.")


def _compare_recordings(
    paths: list[Path], root: Path, sample_rate: float, model_path: Path | None, *, loop: bool,
) -> int:
    output = root / COMPARISON_FOLDER
    services = {method: _classifier_service(method, model_path) for method in METHOD_LABELS}
    tables: dict[bool, list[str]] = {False: [], True: []}
    failures = 0
    for index, path in enumerate(paths, start=1):
        relative = path.relative_to(root)
        logger.info("[%d/%d] %s", index, len(paths), relative)
        report_path = Path("Записи") / relative.with_name(f"{relative.name}.md")
        source_link = f"[{relative.as_posix()}]({quote(report_path.as_posix())})"
        report = [f"# {relative.as_posix()}", ""]
        failed = False
        try:
            source, windows, recording_details, reconstruction_details = _reconstruct(
                path, sample_rate, loop=loop,
            )
        except RECORDING_ERRORS as error:
            logger.error("Analysis failed for %s: %s", path, error)
            report += [f"Ошибка импорта или реконструкции. {error}", ""]
            tables[False].append(_table_row(source_link, "—", "Ошибка импорта", "Ошибка импорта", "Ошибка импорта"))
            failed = True
        else:
            report += [
                f"Исходных кадров: {len(source.recording.frames)}. "
                f"Частота кадров: {source.frame_rate_hz:g} Гц. "
                f"От первого до последнего кадра: {source.duration_seconds:.3f} с.",
                "",
            ]
            for window in windows:
                report += [f"## {'Повторение до 60 с' if window.looped else 'Исходная запись'}", ""]
                labels = []
                for method, service in services.items():
                    report += [f"### {METHOD_LABELS[method]}", ""]
                    try:
                        result = service.classify(window.values, window.rate, window.start, window.end)
                        label, details = _format_result(
                            result, window, source, recording_details, reconstruction_details,
                        )
                    except RECORDING_ERRORS as error:
                        logger.error("%s failed for %s: %s", method, path, error)
                        label, details = "Ошибка метода", str(error)
                        failed = True
                    else:
                        failed |= result.reason in {"breathclf_model_unavailable", "breathclf_inference_failed"}
                        summary_text, _, diagnostics = details.partition("\n\nДиагностика\n")
                        facts = "\n".join(f"- {line}" for line in summary_text.splitlines())
                        details = f"{facts}\n\n```text\n{diagnostics.rstrip()}\n```"
                    labels.append(label)
                    report += [details, ""]
                tables[window.looped].append(
                    _table_row(source_link, f"{source.duration_seconds:.2f}", *labels)
                )
        _write_comparison_report(output / report_path, "\n".join(report))
        failures += failed

    summary = [
        "# Сравнение методов определения дыхания", "",
        f"CSV-записей: {len(paths)}. Записей с ошибками импорта или расчёта: {failures}.",
        f"Частота для CSV без метаданных: {sample_rate:g} кадров/с.",
        "По ссылке каждой записи приведены объяснения, оценки и диагностика всех методов.", "",
        "Оценки алгоритмов имеют разный смысл. Эталонные метки в этом прогоне не использовались.",
        "Класс «Апноэ» метода по циклам обозначает паузу вентиляции по ЭИТ. "
        "Границы ЧД этого метода 10–30 дыханий/мин взяты из текущего Welch/FFT для сопоставления.", "",
    ]
    for repeated, rows in tables.items():
        if not rows:
            continue
        if repeated:
            summary += [
                "## Эксперимент с повторением до 60 секунд", "",
                "Стыки повторов могут изменить ЧД и создать искусственную периодичность или паузу.",
                "Во второй колонке указана исходная длительность.", "",
            ]
        else:
            summary += ["## Исходные записи", ""]
        summary += [
            _table_row("Исходный CSV", "Длительность, с", *METHOD_LABELS.values()),
            "| --- | ---: | --- | --- | --- |",
            *rows, "",
        ]
    destination = output / "Сводка.md"
    _write_comparison_report(destination, "\n".join(summary))
    logger.info("recordings=%d analyzed=%d failed=%d", len(paths), len(paths) - failures, failures)
    print(destination)
    return int(failures > 0)


def _table_row(*values: str) -> str:
    return "| " + " | ".join(value.replace("|", "\\|") for value in values) + " |"


def _write_comparison_report(destination: Path, contents: str) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=destination.parent, delete=False,
    ) as stream:
        temporary_path = Path(stream.name)
        try:
            stream.write(contents)
            stream.close()
            temporary_path.replace(destination)
        finally:
            temporary_path.unlink(missing_ok=True)


def _save_report(path: Path, label: str, report: str, *, multiple: bool) -> bool:
    suffix = f" — {path.name}" if multiple else ""
    destination = path.with_name(f"{label}{suffix}.txt")
    header = f"Отчёт breathtype.py — {path.name}\n"
    temporary_path = None
    try:
        previous_reports = []
        for candidate in path.parent.glob("*.txt"):
            if candidate.is_symlink() or not candidate.is_file():
                continue
            with candidate.open(encoding="utf-8", errors="replace") as stream:
                if stream.readline(len(header)) == header:
                    previous_reports.append(candidate)
        if destination.exists() or destination.is_symlink():
            if destination not in previous_reports:
                raise FileExistsError(f"refusing to overwrite {destination}")
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False,
        ) as stream:
            temporary_path = Path(stream.name)
            stream.write(header + report)
        temporary_path.replace(destination)
        for previous in previous_reports:
            if previous != destination:
                previous.unlink()
    except OSError as error:
        logger.error("Cannot save report for %s: %s", path, error)
        return False
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
    logger.info("report=%s", destination)
    return True


if __name__ == "__main__":
    raise SystemExit(main())
