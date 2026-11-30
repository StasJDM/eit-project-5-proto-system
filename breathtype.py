"""Classify breathing from EIT recordings using the application's reconstruction pipeline."""

from __future__ import annotations

import argparse
from collections import Counter
from datetime import timedelta
import logging
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

from app.application.aeration import AerationAlgorithmParameters, AerationProcessor
from app.application.breathclf_adapter import BreathClfClassifier
from app.application.breathing_classification import BreathingClassificationService
from app.application.engineering_settings import (
    BREATHING_IDENTIFICATION_METHODS,
    DEFAULT_BREATHING_IDENTIFICATION_METHOD,
)
from app.application.monitoring import DISPLAY_WINDOW_SEC
from app.application.spectral_breathing import SpectralBreathingClassifier
from app.data_sources import JSONMeasurementDataSource
from app.domain import AcquisitionSettings
from app.reconstruction import RawFrameReconstructor, ReconstructionError
from app.ui_text import breathing_type_text


logger = logging.getLogger("breathtype")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "input", type=Path,
        help="EIT CSV or JSON recording, or a directory of CSV recordings",
    )
    parser.add_argument(
        "--sample-rate", type=float, default=AcquisitionSettings().sample_rate_hz,
        help="frame rate in Hz for recordings without rate metadata (default: %(default)s)",
    )
    parser.add_argument(
        "--method", choices=BREATHING_IDENTIFICATION_METHODS,
        help=f"classification method (default: {DEFAULT_BREATHING_IDENTIFICATION_METHOD})",
    )
    parser.add_argument(
        "--model-path", type=Path, help="path to a trusted breathclf model (implies --method model)",
    )
    parser.add_argument(
        "--loop", action=argparse.BooleanOptionalAction,
        help="repeat each short recording to fill the analysis window (default for directories)",
    )
    args = parser.parse_args(argv)
    if args.method is None:
        args.method = (
            "model" if args.model_path is not None else DEFAULT_BREATHING_IDENTIFICATION_METHOD
        )
    if args.model_path is not None and args.method != "model":
        parser.error("--model-path requires --method model")

    input_path = args.input.expanduser()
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

    loop = is_batch if args.loop is None else args.loop
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    classifier = (
        BreathClfClassifier(args.model_path) if args.method == "model"
        else SpectralBreathingClassifier()
    )
    service = BreathingClassificationService(classifier, allow_experimental=True)
    files_per_folder = Counter(path.parent for path in paths)
    failures = 0
    for index, path in enumerate(paths, start=1):
        if is_batch:
            logger.info("[%d/%d] %s", index, len(paths), path.relative_to(input_path))
        try:
            label, report = _analyze_recording(
                path, args.sample_rate, args.method, service, loop=loop,
            )
        except (
            OSError, ValueError, OverflowError, ReconstructionError, np.linalg.LinAlgError
        ) as error:
            logger.error("Analysis failed for %s: %s", path, error)
            failures += 1
            if not is_batch:
                continue
            label = "Не определено"
            report = f"Тип дыхания: {label}\nМетод: {args.method}\nОшибка анализа: {error}\n"
            _save_report(path, label, report, multiple=files_per_folder[path.parent] > 1)
            continue
        if is_batch and not _save_report(
            path, label, report, multiple=files_per_folder[path.parent] > 1,
        ):
            failures += 1

    if is_batch:
        logger.info("recordings=%d analyzed=%d failed=%d", len(paths), len(paths) - failures, failures)
    return int(failures > 0)


def _analyze_recording(
    path: Path, sample_rate: float, method: str, service: BreathingClassificationService,
    *, loop: bool,
) -> tuple[str, str]:
    source = JSONMeasurementDataSource(
        path, fallback_frame_rate_hz=sample_rate, loop_playback=loop,
    )
    recording = source.recording
    frames = recording.frames
    rate = recording.frame_rate_hz
    recording_details = (
        f"file={source.path} frames={len(frames)} channels={recording.channel_count} "
        f"sample_rate_hz={rate:g} rate_source={recording.frame_rate_source} "
        f"duration_s={source.duration_seconds:.3f} method={method}"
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
    recording_start = frames[0].timestamp_utc
    playback = iter(frames)
    looped = loop and len(frames) < window_samples
    playback_details = "looped_playback=false"
    if looped:
        source.connect()
        source.configure(settings)
        source.start()
        playback = (source.read_frame() for _ in range(window_samples))
        playback_details = (
            f"looped_playback=true original_frames={len(frames)} "
            f"playback_frames={window_samples} repeated_frames={window_samples - len(frames)}"
        )
        logger.info("%s", playback_details)
    for index, raw_frame in enumerate(playback):
        if index == 0:
            recording_start = raw_frame.timestamp_utc
        frame = reconstructor.process(raw_frame)
        if frame is not None:
            aeration.process(frame)
    values = aeration.global_waveform(DISPLAY_WINDOW_SEC)
    interval_end = raw_frame.timestamp_utc
    interval_start = interval_end - timedelta(seconds=(max(1, values.size) - 1) / rate)
    result = service.classify(values, rate, interval_start, interval_end)

    result_details = (
        f"class={result.breathing_class.value} confidence={result.confidence:.6g} "
        f"algorithm={result.algorithm_version} reason={result.reason}"
    )
    start_s = (result.interval_start_utc - recording_start).total_seconds()
    end_s = (result.interval_end_utc - recording_start).total_seconds()
    interval_details = (
        f"interval_start_s={start_s:.3f} interval_end_s={end_s:.3f} "
        f"signal_samples={values.size} smoothing_samples={aeration.parameters.smoothing_samples}"
    )
    diagnostics = [f"{key}={value}" for key, value in result.diagnostics]
    for line in (result_details, interval_details, *diagnostics):
        logger.info("%s", line)

    label = breathing_type_text(result.breathing_class)
    summary = [
        f"Тип дыхания: {label}",
        f"Оценка уверенности алгоритма: {result.confidence:.1%}",
        f"Интервал анализа: {start_s:.3f}–{end_s:.3f} с от начала воспроизведения",
    ]
    peak_rate = dict(result.diagnostics).get("respiratory_rate_bpm")
    if peak_rate is not None:
        summary.append(f"Частота спектрального пика: {peak_rate:g} в минуту")
    if looped:
        summary.append("Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.")
    if recording.frame_rate_source in {"fallback", "configured_fallback"}:
        summary.append(f"Частота кадров задана для анализа: {rate:g} Гц. В файле она отсутствует.")
    return label, "\n".join([
        *summary, "", "Диагностика", recording_details, reconstruction_details,
        playback_details, result_details, interval_details, *diagnostics, "",
    ])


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
