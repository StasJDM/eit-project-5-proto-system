"""Safety boundary for breathing-pattern classification.

No clinically validated classifier is bundled. The service therefore returns
``undetermined`` until an explicitly validated implementation is injected.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import Protocol, Sequence

import numpy as np

from ..domain import utc_now
from ..domain.models import APNEA_SUBTYPES, BreathingClass


@dataclass(frozen=True, slots=True)
class BreathingClassificationResult:
    breathing_class: BreathingClass
    confidence: float
    interval_start_utc: datetime
    interval_end_utc: datetime
    algorithm_version: str
    reason: str | None = None
    diagnostics: tuple[tuple[str, float | int | str], ...] = field(default=(), compare=False)
    alarm_eligible: bool = True


@dataclass(frozen=True, slots=True)
class ManualBreathingAssessment:
    breathing_class: BreathingClass
    author: str
    created_at_utc: datetime
    note: str | None = None


@dataclass(frozen=True, slots=True)
class LabeledBreathingSample:
    values: tuple[float, ...]
    sample_rate_hz: float
    expected: BreathingClass
    interval_start_utc: datetime
    interval_end_utc: datetime


@dataclass(frozen=True, slots=True)
class ClassificationMetrics:
    sample_count: int
    accuracy: float
    correct: int


@dataclass(frozen=True, slots=True)
class BreathingModelVisualization:
    """Model-owned PCA points and class templates for the analysis screen."""

    signature: str
    class_names: tuple[str, ...]
    train_scores: np.ndarray
    train_labels: np.ndarray
    templates: np.ndarray
    explained_variance_ratio: np.ndarray
    sample_rate_hz: float
    current_score: np.ndarray | None = None


class ValidatedBreathingClassifier(Protocol):
    algorithm_version: str
    clinically_validated: bool
    operational: bool

    def classify(
        self, values: np.ndarray, sample_rate_hz: float,
        interval_start_utc: datetime, interval_end_utc: datetime,
    ) -> BreathingClassificationResult: ...


class BreathingClassificationService:
    def __init__(
        self,
        classifier: ValidatedBreathingClassifier | None = None,
        *,
        allow_experimental: bool = False,
        breathing_types: tuple[BreathingClass, ...] | None = None,
    ) -> None:
        self._selection = (classifier, allow_experimental, breathing_types, 0)
        self._manual: ManualBreathingAssessment | None = None

    def set_classifier(
        self,
        classifier: ValidatedBreathingClassifier | None,
        *,
        allow_experimental: bool | None = None,
    ) -> None:
        """Switch the active classifier without changing manual assessments."""
        previous, previous_experimental, breathing_types, revision = self._selection
        experimental = (
            previous_experimental if allow_experimental is None else bool(allow_experimental)
        )
        if classifier is not previous or experimental != previous_experimental:
            self._selection = (classifier, experimental, breathing_types, revision + 1)

    def set_breathing_types(self, breathing_types: tuple[BreathingClass, ...]) -> None:
        classifier, experimental, previous, revision = self._selection
        if previous != breathing_types:
            self._selection = (classifier, experimental, breathing_types, revision + 1)

    @property
    def classifier_revision(self) -> int:
        return self._selection[3]

    @property
    def requires_contiguous_signal(self) -> bool:
        return bool(getattr(self._selection[0], "requires_contiguous_signal", False))

    @property
    def manual_assessment(self) -> ManualBreathingAssessment | None:
        return self._manual

    def classify(
        self,
        values: Sequence[float],
        sample_rate_hz: float,
        interval_start_utc: datetime,
        interval_end_utc: datetime,
    ) -> BreathingClassificationResult:
        if interval_start_utc.tzinfo is None or interval_end_utc.tzinfo is None:
            raise ValueError("classification interval must be timezone-aware")
        if interval_end_utc < interval_start_utc:
            raise ValueError("classification interval is reversed")
        classifier, allow_experimental, breathing_types, _ = self._selection
        if classifier is None or (
            not classifier.clinically_validated
            and not (
                allow_experimental
                and bool(getattr(classifier, "operational", False))
            )
        ):
            return BreathingClassificationResult(
                BreathingClass.UNDETERMINED,
                0.0,
                interval_start_utc,
                interval_end_utc,
                "unvalidated-no-model-1.0.0",
                "validated_classifier_not_configured",
            )
        result = classifier.classify(
            np.asarray(values, dtype=float), float(sample_rate_hz),
            interval_start_utc, interval_end_utc,
        )
        if not 0.0 <= result.confidence <= 1.0:
            raise ValueError("classifier confidence must be between 0 and 1")
        # General apnea is a finding without a subtype. Keep it when all
        # apnea subtypes are enabled, without assigning a mechanism.
        if (
            breathing_types is not None
            and result.breathing_class is not BreathingClass.UNDETERMINED
            and result.breathing_class not in breathing_types
            and not (
                result.breathing_class is BreathingClass.APNEA
                and all(kind in breathing_types for kind in APNEA_SUBTYPES)
            )
        ):
            return replace(
                result, breathing_class=BreathingClass.UNDETERMINED,
                confidence=0.0, reason="breathing_type_disabled", diagnostics=(),
            )
        return result

    def visualization(
        self, values: Sequence[float], sample_rate_hz: float
    ) -> BreathingModelVisualization | None:
        classifier, _, _, _ = self._selection
        provider = getattr(classifier, "visualization", None)
        if provider is None:
            return None
        return provider(np.asarray(values, dtype=float), float(sample_rate_hz))

    def set_manual_assessment(
        self, breathing_class: BreathingClass, author: str, note: str | None = None,
        *, created_at_utc: datetime | None = None,
    ) -> ManualBreathingAssessment:
        if breathing_class is BreathingClass.UNDETERMINED:
            raise ValueError("manual assessment must select a breathing class")
        if not author.strip():
            raise ValueError("manual assessment author must not be blank")
        assessment = ManualBreathingAssessment(
            breathing_class, author.strip(), created_at_utc or utc_now(),
            note.strip() if note and note.strip() else None,
        )
        self._manual = assessment
        return assessment

    def validate(self, samples: Sequence[LabeledBreathingSample]) -> ClassificationMetrics:
        if not samples:
            raise ValueError("independent labeled test samples are required")
        correct = 0
        for sample in samples:
            result = self.classify(
                sample.values, sample.sample_rate_hz,
                sample.interval_start_utc, sample.interval_end_utc,
            )
            correct += int(result.breathing_class is sample.expected)
        return ClassificationMetrics(len(samples), correct / len(samples), correct)
