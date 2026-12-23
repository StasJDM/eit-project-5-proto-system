from __future__ import annotations

from dataclasses import dataclass
from os import PathLike
import numpy as np
from numpy.typing import ArrayLike
from .processing import ABSENCE, resample_curves
from .models import ModelBundle, library_mismatch, load_bundle, patient_title


@dataclass(frozen=True)
class Result:
    """Решение для одной записи. При отказе label и confidence равны None."""
    label: str | None
    confidence: float | None
    superclass: str | None = None
    notes: tuple[str, ...] = ()


def _check_patient(bundle, patient_type):
    if patient_type is not None and patient_type != bundle.patient_type:
        raise ValueError(f"Модель обучена для набора «{patient_title(bundle.patient_type)}», "
                         f"выбран набор «{patient_title(patient_type)}»")


def _prepare(bundle, curves, fs):
    """Строка соответствует одной записи, столбец – отсчёту."""
    if curves.ndim != 2 or not curves.size:
        raise ValueError("Ожидается непустая матрица записей.")
    if not np.isfinite(fs) or fs <= 0:
        raise ValueError("Частота дискретизации должна быть положительной и конечной.")
    samples = resample_curves(curves, fs, bundle.fs)
    required = bundle.min_timesteps
    if samples.shape[1] < required:
        raise ValueError(f"После пересчёта получено {samples.shape[1]} отсчётов, требуется {required}.")
    truncated = not bundle.uses_features and samples.shape[1] > required
    return (samples[:, :required] if truncated else samples), truncated


def _curve_notes(bundle: ModelBundle, prediction) -> list:
    notes = []
    distributions = bundle.hierarchy.get("class_distributions", [])
    for i, analysis in enumerate(prediction.diagnostics):
        items = []
        if prediction.superclasses[i] == ABSENCE and analysis.absence_reasons:
            items.append("; ".join(analysis.absence_reasons))
        label = prediction.labels[i]
        if 0 <= label < len(distributions) and distributions[label]["warning"]:
            items.append(distributions[label]["warning"])
        if label < 0:
            items.append("Надкласс определён, классификатор второго этапа не обучен")
        notes.append("; ".join(items))
    return notes


class BreathClassifier:
    """Модель загружается один раз. Для повторных расчётов используйте тот же объект."""

    def __init__(self, path: str | PathLike, *, patient_type: str | None = None):
        """Загружать разрешается только доверенные файлы joblib."""
        self._bundle: ModelBundle = load_bundle(str(path))
        _check_patient(self._bundle, patient_type)
        self.patient_type = self._bundle.patient_type
        self.class_names = tuple(self._bundle.class_names)
        self.fs = float(self._bundle.fs)
        self.min_samples = self._bundle.min_timesteps
        self._warning = library_mismatch(self._bundle)

    def predict(self, curve: ArrayLike, *, fs: float) -> Result:
        """Идентификация по одномерному массиву отсчётов, частота в Гц."""
        row = np.asarray(curve, dtype=float)
        if row.ndim != 1:
            raise ValueError("Для одной записи требуется одномерный массив.")
        return self.predict_many(row[None, :], fs=fs)[0]

    def predict_many(self, curves: ArrayLike, *, fs: float) -> list[Result]:
        """Одна строка на запись. Порядок сохраняется, пропуск записей исключён."""
        rows = np.asarray(curves, dtype=float)
        if not np.isfinite(rows).all():
            raise ValueError("Записи содержат пропуски или бесконечные значения.")
        samples, truncated = _prepare(self._bundle, rows, fs)
        pred = self._bundle.predict_detailed(samples)
        notes = [self._warning] if self._warning else []
        if fs != self.fs:
            notes.append(f"Частота дискретизации пересчитана с {fs:g} до {self.fs:g} Гц.")
        if truncated:
            notes.append(f"Использованы первые {self.min_samples} отсчётов после пересчёта.")
        notes.extend(pred.notes)
        details = _curve_notes(self._bundle, pred) if self._bundle.hierarchical else None
        results = []
        for i, label in enumerate(pred.labels):
            branch = None if pred.superclasses is None else str(pred.superclasses[i])
            results.append(Result(
                self.class_names[label] if label >= 0 else None,
                float(pred.confidence[i]) if label >= 0 and np.isfinite(pred.confidence[i]) else None,
                branch, tuple(notes) + ((details[i],) if details and details[i] else ()),
            ))
        return results
