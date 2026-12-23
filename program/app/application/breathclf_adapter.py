"""Adapters for the legacy and bundled breathclf classifiers."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from threading import Lock
from typing import TYPE_CHECKING, Any
import os

import numpy as np

from ..domain.models import BREATHING_MODEL_ALGORITHMS
from .breathing_classification import (
    BreathingClass,
    BreathingClassificationResult,
    BreathingModelVisualization,
)

if TYPE_CHECKING:
    from breathclf import BreathClassifier

BREATHCLF_FORMAT_VERSION = 3
DEFAULT_MODEL_FILE = "newborn_mlp_tanh_20261103_112718.joblib"

_CLASS_MAP = {
    "апноэ обструктивное": BreathingClass.OBSTRUCTIVE_APNEA,
    "апноэ рефлекторное": BreathingClass.REFLEX_APNEA,
    "апноэ смешанное": BreathingClass.MIXED_APNEA,
    "апноэ центральное": BreathingClass.CENTRAL_APNEA,
    "брадипноэ": BreathingClass.BRADYPNEA,
    "гаспинг": BreathingClass.GASPING,
    "диспноэ": BreathingClass.DYSPNEA,
    "дыхание с рестрикцией": BreathingClass.RESTRICTIVE,
    "дыхание с ретракцией": BreathingClass.RETRACTIVE,
    "периодическое": BreathingClass.PERIODIC,
    "тахипноэ": BreathingClass.TACHYPNEA,
    "эупноэ": BreathingClass.EUPNEA,
}


@dataclass(slots=True)
class _LoadedBundle:
    model: Any
    projector: Any
    class_names: tuple[str, ...]
    n_timesteps: int
    sample_rate_hz: float
    method_key: str
    trained_at: str
    patient_type: str
    train_scores: np.ndarray
    train_labels: np.ndarray
    templates: np.ndarray


def default_breath_model_path() -> Path:
    configured = os.environ.get("EIT_BREATH_MODEL_PATH", "").strip()
    if configured:
        return Path(configured).expanduser()
    project_root = Path(__file__).resolve().parents[2]
    packaged = project_root / "models" / "breathing" / DEFAULT_MODEL_FILE
    if packaged.is_file():
        return packaged
    return (
        project_root.parent.parent
        / "breathclf_identification_0.0.4"
        / "models"
        / DEFAULT_MODEL_FILE
    )


class BreathClfClassifier:
    """Run a breathclf bundle against the latest synchronized global curve."""

    clinically_validated = False
    operational = True

    def __init__(self, model_path: Path | str | None = None) -> None:
        self.model_path = Path(model_path) if model_path else default_breath_model_path()
        self._bundle: _LoadedBundle | None = None
        self._load_error: str | None = None
        self._load_lock = Lock()

    @property
    def algorithm_version(self) -> str:
        bundle = self._ensure_bundle()
        if bundle is None:
            return "breathclf-0.0.4-unavailable"
        stamp = bundle.trained_at.replace("-", "").replace(":", "").replace(" ", "T")
        return f"breathclf-0.0.4-{bundle.method_key}-{stamp}"

    @property
    def load_error(self) -> str | None:
        self._ensure_bundle()
        return self._load_error

    def classify(
        self,
        values: np.ndarray,
        sample_rate_hz: float,
        interval_start_utc: datetime,
        interval_end_utc: datetime,
    ) -> BreathingClassificationResult:
        bundle = self._ensure_bundle()
        if bundle is None:
            return self._undetermined(
                interval_start_utc,
                interval_end_utc,
                "breathclf_model_unavailable",
                (("model_load_error", self._load_error or "unknown"),),
            )
        duration = (bundle.n_timesteps - 1) / bundle.sample_rate_hz
        diagnostics = (
            ("model_method", bundle.method_key),
            ("model_patient_type", bundle.patient_type),
            ("model_window_samples", bundle.n_timesteps),
            ("model_sample_rate_hz", bundle.sample_rate_hz),
            ("model_window_s", duration),
        )
        curve = self._prepare_curve(values, sample_rate_hz, bundle)
        if curve is None:
            return self._undetermined(
                interval_start_utc,
                interval_end_utc,
                "breathclf_insufficient_signal",
                diagnostics,
            )
        try:
            probabilities = np.asarray(bundle.model.predict_proba(curve[None, :]), dtype=float)[0]
            labels = np.asarray(bundle.model.classes_, dtype=int)
            column = int(np.argmax(probabilities))
            raw_label = int(labels[column])
            class_name = bundle.class_names[raw_label]
            breathing_class = _CLASS_MAP[class_name.casefold().strip()]
            confidence = float(probabilities[column])
        except Exception as error:
            return self._undetermined(
                interval_start_utc,
                interval_end_utc,
                "breathclf_inference_failed",
                diagnostics + (("model_inference_error", str(error)),),
            )
        class_probabilities = tuple(
            (
                f"probability.{_CLASS_MAP[bundle.class_names[label].casefold().strip()].value}",
                float(probability),
            )
            for label, probability in zip(labels, probabilities)
            if 0 <= label < len(bundle.class_names)
        )
        return BreathingClassificationResult(
            breathing_class=breathing_class,
            confidence=max(0.0, min(1.0, confidence)),
            interval_start_utc=max(
                interval_start_utc,
                interval_end_utc - timedelta(seconds=duration),
            ),
            interval_end_utc=interval_end_utc,
            algorithm_version=self.algorithm_version,
            reason="experimental_model_not_clinically_validated",
            diagnostics=diagnostics + class_probabilities,
        )

    def visualization(
        self, values: np.ndarray, sample_rate_hz: float
    ) -> BreathingModelVisualization | None:
        bundle = self._ensure_bundle(wait=False)
        if bundle is None:
            return None
        curve = self._prepare_curve(values, sample_rate_hz, bundle)
        current = None
        if curve is not None:
            try:
                current = np.asarray(bundle.projector.transform(curve[None, :])[0], dtype=float)
            except Exception:
                current = None
        explained = np.asarray(
            getattr(bundle.projector, "explained_variance_ratio_", ()), dtype=float
        )
        return BreathingModelVisualization(
            signature=self.algorithm_version,
            class_names=bundle.class_names,
            train_scores=bundle.train_scores.copy(),
            train_labels=bundle.train_labels.copy(),
            templates=bundle.templates.copy(),
            explained_variance_ratio=explained,
            sample_rate_hz=bundle.sample_rate_hz,
            current_score=current,
        )

    def _ensure_bundle(self, *, wait: bool = True) -> _LoadedBundle | None:
        if not self._load_lock.acquire(blocking=wait):
            return None
        try:
            if self._bundle is None and self._load_error is None:
                self._load_bundle()
            return self._bundle
        finally:
            self._load_lock.release()

    def _load_bundle(self) -> None:
        if not self.model_path.is_file():
            self._load_error = f"model file not found: {self.model_path}"
            return
        try:
            import joblib

            payload = joblib.load(self.model_path)
            if not isinstance(payload, dict) or payload.get("format") != BREATHCLF_FORMAT_VERSION:
                raise ValueError("unsupported breathclf model format")
            metadata = payload.get("meta")
            if not isinstance(metadata, dict):
                raise ValueError("breathclf metadata is missing")
            names = tuple(str(value) for value in metadata["class_names"])
            if not names or any(name.casefold().strip() not in _CLASS_MAP for name in names):
                raise ValueError("breathclf model contains unsupported classes")
            n_timesteps = int(metadata["n_timesteps"])
            sample_rate = float(metadata["fs"])
            if n_timesteps < 2 or not np.isfinite(sample_rate) or sample_rate <= 0:
                raise ValueError("breathclf sampling metadata is invalid")
            projector = metadata["projector"]
            scores = np.asarray(metadata.get("train_scores", ()), dtype=float)
            labels = np.asarray(metadata.get("train_labels", ()), dtype=int)
            templates = np.asarray(metadata.get("templates", ()), dtype=float)
            self._bundle = _LoadedBundle(
                model=payload["model"],
                projector=projector,
                class_names=names,
                n_timesteps=n_timesteps,
                sample_rate_hz=sample_rate,
                method_key=str(metadata["method_key"]),
                trained_at=str(metadata["trained_at"]),
                patient_type=str(metadata["patient_type"]),
                train_scores=scores,
                train_labels=labels,
                templates=templates,
            )
        except Exception as error:
            self._load_error = f"{type(error).__name__}: {error}"

    @staticmethod
    def _prepare_curve(
        values: np.ndarray, sample_rate_hz: float, bundle: _LoadedBundle
    ) -> np.ndarray | None:
        signal = np.asarray(values, dtype=float).reshape(-1)
        if (
            not np.isfinite(sample_rate_hz)
            or sample_rate_hz <= 0
            or not np.all(np.isfinite(signal))
        ):
            return None
        duration = (bundle.n_timesteps - 1) / bundle.sample_rate_hz
        available_duration = (signal.size - 1) / sample_rate_hz if signal.size else 0.0
        if signal.size < 2 or available_duration + 1e-9 < duration:
            return None
        source_time = np.arange(signal.size, dtype=float) / sample_rate_hz
        target_end = source_time[-1]
        target_time = target_end - duration + np.arange(bundle.n_timesteps) / bundle.sample_rate_hz
        return np.interp(target_time, source_time, signal)

    def _undetermined(
        self, start: datetime, end: datetime, reason: str,
        diagnostics: tuple[tuple[str, float | int | str], ...],
    ) -> BreathingClassificationResult:
        return BreathingClassificationResult(
            BreathingClass.UNDETERMINED,
            0.0,
            start,
            end,
            self.algorithm_version,
            reason,
            diagnostics,
        )


class BundledBreathClfClassifier:
    """Run one bundled 0.0.6 model on the latest contiguous global curve."""

    clinically_validated = False
    operational = True
    requires_contiguous_signal = True

    def __init__(self, algorithm: str) -> None:
        if algorithm not in BREATHING_MODEL_ALGORITHMS:
            raise ValueError("unsupported breathing model algorithm")
        project_root = Path(__file__).resolve().parents[2]
        self.model_path = project_root / "models" / "breathing" / f"newborn_features_flat_{algorithm}.joblib"
        self.algorithm_version = f"breathclf-0.0.6-newborn-features-flat-{algorithm}"
        self._classifier: BreathClassifier | None = None
        self._load_error: str | None = None
        self._load_lock = Lock()

    def _load_model(self) -> BreathClassifier | None:
        with self._load_lock:
            if self._classifier is None and self._load_error is None:
                try:
                    from breathclf import BreathClassifier

                    self._classifier = BreathClassifier(self.model_path, patient_type="newborn")
                except Exception as error:
                    self._load_error = f"{type(error).__name__}: {error}"
            return self._classifier

    def classify(
        self,
        values: np.ndarray,
        sample_rate_hz: float,
        interval_start_utc: datetime,
        interval_end_utc: datetime,
    ) -> BreathingClassificationResult:
        def result(breathing_class, confidence, reason, diagnostics=()):
            return BreathingClassificationResult(
                breathing_class, confidence, interval_start_utc, interval_end_utc,
                self.algorithm_version, reason, diagnostics, alarm_eligible=False,
            )

        model = self._load_model()
        if model is None:
            return result(
                BreathingClass.UNDETERMINED, 0.0, "breathclf_model_unavailable",
                (("model_load_error", self._load_error or "unknown"),),
            )
        signal = np.asarray(values, dtype=float).reshape(-1)
        if (
            signal.size < 2 or not np.isfinite(signal).all()
            or not np.isfinite(sample_rate_hz) or sample_rate_hz <= 0
            or (signal.size - 1) * model.fs / sample_rate_hz < model.min_samples - 1
        ):
            return result(BreathingClass.UNDETERMINED, 0.0, "breathclf_insufficient_signal")
        try:
            prediction = model.predict(signal, fs=sample_rate_hz)
            kind = _CLASS_MAP[prediction.label.casefold().strip()] if prediction.label else BreathingClass.UNDETERMINED
            confidence = float(prediction.confidence or 0.0)
        except Exception as error:
            return result(
                BreathingClass.UNDETERMINED, 0.0, "breathclf_inference_failed",
                (("model_inference_error", str(error)),),
            )
        return result(
            kind, confidence, "experimental_model_not_clinically_validated",
            tuple((f"model_note.{index}", note) for index, note in enumerate(prediction.notes)),
        )
