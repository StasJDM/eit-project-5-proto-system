"""Идентификация типов дыхания по готовой модели."""

from .api import BreathClassifier, Result

__all__ = ["BreathClassifier", "Result"]

# Старые файлы joblib содержат полные пути к классам и функциям.
# Псевдонимы сохраняют идентичность классов без копирования прежних модулей.
def _register_legacy_paths():
    import sys
    from types import ModuleType
    from . import models, processing

    core = ModuleType(__name__ + ".core")
    core.__path__ = []
    sys.modules[core.__name__] = core
    for parent, target, children in (
        (core, processing, ("activity", "features", "pca", "custom_features", "feature_vector", "peak_detectors", "breath_dynamics")),
        (models, models, ("presets", "methods", "hierarchical", "bundle", "patient", "predict")),
    ):
        for child in children:
            sys.modules[f"{parent.__name__}.{child}"] = target
            setattr(parent, child, target)
    return core


core = _register_legacy_paths()
