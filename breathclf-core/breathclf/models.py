from __future__ import annotations

from dataclasses import dataclass, field
from .processing import (
    _v6_analyze_activity_matrix,
    ActivityConfig,
    BreathFeatures,
    CUSTOM_FEATURES,
    CustomBreathFeatures,
    DEFAULT_DEPTH_CHANGE_PERCENT,
    DEFAULT_MAO_WINDOWS,
    DYNAMICS_FEATURES,
    FEATURES,
    FEATURE_REPRESENTATIONS,
    MAO_REPRESENTATIONS,
    MIN_SECONDS,
    PCA,
    PCAApproximator,
    PEAK_METHOD_TITLES,
    REFERENCE_FEATURES,
    REFERENCE_VECTOR_REPRESENTATIONS,
    REPRESENTATION_TITLES,
    SERIES_FEATURE_NAMES,
    SHORT_FEATURES,
    SUPERCLASSES,
    SUPERCLASS_TITLES,
    analyze_activity_matrix,
    augment_curves,
    estimate_activity_config,
    mao_windows_title,
    peak_threshold_title,
    representation_feature_names,
    validate_vector,
)
import joblib
import numpy as np
import os
import platform
import sklearn
import warnings
from math import log2
from typing import Callable, Optional
from sklearn.calibration import CalibratedClassifierCV
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.ensemble import (
    GradientBoostingClassifier,
    HistGradientBoostingClassifier,
    RandomForestClassifier,
)
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier, NearestCentroid
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler
from sklearn.svm import NuSVC, SVC
from sklearn.tree import DecisionTreeClassifier


# models/patient
PATIENT_TYPES = {"adult": "Взрослые", "newborn": "Новорождённые", "ventilation": "ИВЛ"}
DEFAULT_PATIENT = "adult"


def patient_title(key: str) -> str:
    return PATIENT_TYPES.get(key, key)


# models/presets
FLAT = "flat"
HIERARCHICAL = "hierarchical"
MODE_TITLES = {FLAT: "Одноэтапная классификация", HIERARCHICAL: "Двухэтапная классификация"}


@dataclass(frozen=True)
class ModePreset:
    key: str
    title: str
    representation: str
    mode: str


PRESETS = (
    ModePreset("features_flat", "Одноэтапная идентификация · Полный вектор признаков", FEATURES, FLAT),
    ModePreset("short_features_flat", "Одноэтапная идентификация · Сокращённый вектор признаков", SHORT_FEATURES, FLAT),
    ModePreset("pca_flat", "Одноэтапная идентификация · Главные компоненты", PCA, FLAT),
    ModePreset("features_hierarchical", "Двухэтапная идентификация · Полный вектор признаков", FEATURES, HIERARCHICAL),
    ModePreset("short_features_hierarchical", "Двухэтапная идентификация · Сокращённый вектор признаков", SHORT_FEATURES, HIERARCHICAL),
    ModePreset("pca_hierarchical", "Двухэтапная идентификация · Главные компоненты", PCA, HIERARCHICAL),
)
PRESET_BY_KEY = {p.key: p for p in PRESETS}
PRESET_BY_AXES = {(p.representation, p.mode): p for p in PRESETS}


def presets_for_patient(patient_type: str) -> tuple:
    return PRESETS if patient_type != "ventilation" else tuple(p for p in PRESETS if p.mode == FLAT)


def preset_for(representation: str, mode: str) -> ModePreset:
    try:
        return PRESET_BY_AXES[(representation, mode)]
    except KeyError:
        return ModePreset(f"{representation}_{mode}",
                          ("Двухэтапная классификация" if mode == HIERARCHICAL else "Одноэтапная классификация")
                          + f" · {representation}", representation, mode)


# models/predict
@dataclass
class Prediction:
    labels: np.ndarray
    confidence: np.ndarray
    proba: np.ndarray
    superclasses: np.ndarray = None
    diagnostics: list = None
    notes: list = field(default_factory=list)


# models/methods
KIND_TITLES = {"classical": "Классические методы", "ml": "Методы машинного обучения"}
DEFAULT_PRESET = "scikit-learn"
CUSTOM_PRESET = "Свои настройки"


@dataclass(frozen=True)
class Param:
    name: str
    title: str
    kind: str
    default: object
    minimum: float = 0
    maximum: float = 0
    decimals: int = 0
    choices: tuple = ()
    short: str = ""
    tip: str = ""
    log: bool = False
    zero_title: str = ""
    visible: Optional[Callable[[dict], bool]] = None
    on_change: dict = field(default_factory=dict)

    @property
    def numeric(self) -> bool:
        return self.kind in ("int", "float")

    def label(self) -> str:
        return self.short or self.title

    def format(self, value) -> str:
        if self.kind == "choice":
            return dict(self.choices).get(value, str(value))
        if self.kind == "bool":
            return "да" if value else "нет"
        if self.zero_title and not value:
            return self.zero_title
        if self.kind == "int":
            return str(int(value))
        return f"{float(value):g}".replace(".", ",")

    def coerce(self, value):
        if self.kind == "int":
            return int(round(float(value)))
        if self.kind == "float":
            return float(value)
        if self.kind == "bool":
            return bool(value)
        return value

    def shown(self, params: dict) -> bool:
        return self.visible is None or bool(self.visible(params))


@dataclass
class MethodSpec:
    key: str
    title: str
    kind: str
    description: str
    params: tuple
    factory: Callable[[dict, int], object]
    presets: dict = field(default_factory=dict)
    whiten: bool = False

    def defaults(self) -> dict:
        return {p.name: p.default for p in self.params}

    def param(self, name: str) -> Param:
        for p in self.params:
            if p.name == name:
                return p
        raise KeyError(name)

    def full(self, params: Optional[dict] = None) -> dict:
        values = self.defaults()
        for name, value in (params or {}).items():
            if name in values:
                values[name] = self.param(name).coerce(value)
        return values

    def preset_names(self) -> list:
        return [DEFAULT_PRESET, *self.presets]

    def preset(self, name: str) -> dict:
        return self.full(self.presets.get(name, {}))

    def preset_of(self, params: dict) -> str:
        values = self.full(params)
        for name in self.preset_names():
            if self.preset(name) == values:
                return name
        return CUSTOM_PRESET


REGISTRY: dict = {}


def register(spec: MethodSpec) -> None:
    REGISTRY[spec.key] = spec


def methods_by_kind(kind: str) -> list:
    return [m for m in REGISTRY.values() if m.kind == kind]


def predict_classes(model, X: np.ndarray):
    if hasattr(model, "predict_detailed"):
        prediction = model.predict_detailed(X)
        return prediction.labels, prediction.proba
    proba = model.predict_proba(X)
    col = np.argmax(proba, axis=1)
    return model.classes_[col].astype(int), proba


def _none_if_zero(value):
    return None if not value else value


def _log2_features(n: int) -> int:
    return int(log2(max(n, 1))) + 1


def _calibrated(svm):
    return CalibratedClassifierCV(svm, method="sigmoid", cv=3, ensemble=False)


def _centroid(p, n):
    return NearestCentroid(metric=p["metric"])


def _lda(p, n):
    if p["shrinkage"]:
        return LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")
    return LinearDiscriminantAnalysis()


def _logreg(p, n):
    return LogisticRegression(C=p["C"], max_iter=3000)


def _nb(p, n):
    return GaussianNB()


def _knn(p, n):
    kwargs = {}
    if p["metric"] != "euclidean":
        kwargs["metric"] = p["metric"]
    if p["weights"] != "uniform":
        kwargs["weights"] = p["weights"]
    return KNeighborsClassifier(p["n_neighbors"], **kwargs)


def _svm(p, n):
    common = {"kernel": p["kernel"], "random_state": 0}
    if p["kernel"] != "linear":
        common["gamma"] = p["gamma_value"] if p["gamma"] == "value" else p["gamma"]
    if p["kernel"] == "poly":
        common["degree"] = p["degree"]
    if p["max_iter"]:
        common["max_iter"] = p["max_iter"]
    if p["svm_type"] == "nu":
        return _calibrated(NuSVC(nu=p["nu"], **common))
    return _calibrated(SVC(C=p["C"], **common))


def _cart(p, n):
    return DecisionTreeClassifier(min_samples_split=p["min_samples_split"],
                                  max_leaf_nodes=_none_if_zero(p["max_leaf_nodes"]),
                                  max_depth=_none_if_zero(p["max_depth"]), random_state=0)


def _rf(p, n):
    kwargs = {}
    if p["max_samples"] < 1:
        kwargs["max_samples"] = p["max_samples"]
    if p["max_features"] == "log2+1":
        kwargs["max_features"] = _log2_features(n)
    elif p["max_features"] == "all":
        kwargs["max_features"] = None
    return RandomForestClassifier(p["n_estimators"], max_depth=_none_if_zero(p["max_depth"]),
                                  max_leaf_nodes=_none_if_zero(p["max_leaf_nodes"]),
                                  min_samples_split=p["min_samples_split"], min_samples_leaf=p["min_samples_leaf"],
                                  random_state=0, **kwargs)


def _gb(p, n):
    if p["implementation"] == "hist":
        return HistGradientBoostingClassifier(learning_rate=p["learning_rate"], max_iter=p["n_estimators"],
                                              max_leaf_nodes=_none_if_zero(p["max_leaf_nodes"]),
                                              max_depth=_none_if_zero(p["max_depth"]),
                                              min_samples_leaf=p["min_samples_leaf"], random_state=0)
    return GradientBoostingClassifier(n_estimators=p["n_estimators"], learning_rate=p["learning_rate"],
                                      subsample=p["subsample"], max_depth=_none_if_zero(p["max_depth"]),
                                      max_leaf_nodes=_none_if_zero(p["max_leaf_nodes"]),
                                      min_samples_split=p["min_samples_split"],
                                      min_samples_leaf=p["min_samples_leaf"], random_state=0)


def _mlp(p, n):
    return MLPClassifier((p["neurons"],) * p["layers"], activation=p["activation"], max_iter=p["max_iter"],
                         random_state=0)


def _is(name, *values):
    return lambda p: p.get(name) in values


register(MethodSpec(
    "centroid", "Метод ближайшего центра класса", "classical",
    "Кривая относится к классу, центр (среднее) которого ближе всего.",
    (Param("metric", "Метрика расстояния", "choice", "euclidean",
           choices=(("euclidean", "евклидова"), ("manhattan", "городских кварталов")), short="метрика"),),
    _centroid))

register(MethodSpec(
    "lda", "Линейный дискриминантный анализ Фишера", "classical",
    "Классы моделируются нормальными распределениями с общей ковариационной матрицей; границы между классами линейны.",
    (Param("shrinkage", "Регуляризация ковариации", "bool", False, short="регуляризация",
           tip="Сжатие ковариационной матрицы по Ледуа — Вольфу; помогает при малом числе кривых"),),
    _lda))

register(MethodSpec(
    "logreg", "Логистическая регрессия", "ml",
    "Линейная модель вероятностей классов (softmax).",
    (Param("C", "Обратная сила регуляризации C", "float", 1.0, 0.001, 1000.0, 3, short="C", log=True,
           tip="Чем меньше C, тем сильнее регуляризация и проще граница между классами"),),
    _logreg, whiten=True))

register(MethodSpec(
    "nb", "Наивный байесовский классификатор", "ml",
    "Входы считаются независимыми и нормально распределёнными внутри класса.",
    (), _nb))

register(MethodSpec(
    "knn", "Метод k ближайших соседей", "ml",
    "Класс определяется голосованием k ближайших обучающих кривых.",
    (Param("n_neighbors", "Число соседей k", "int", 5, 1, 100, short="k"),
     Param("metric", "Метрика расстояния", "choice", "euclidean",
           choices=(("euclidean", "евклидова"), ("manhattan", "городских кварталов"),
                    ("chebyshev", "Чебышёва"), ("sqeuclidean", "квадрат евклидовой")), short="метрика"),
     Param("weights", "Вес голоса соседа", "choice", "uniform",
           choices=(("uniform", "одинаковый"), ("distance", "обратно расстоянию")), short="веса"),
     Param("scale", "Нормировка входов в [0, 1]", "bool", False, short="нормировка [0, 1]")),
    _knn, presets={"Statistica": {"n_neighbors": 1}}))

register(MethodSpec(
    "svm", "Метод опорных векторов", "ml",
    "Разделяющая поверхность с максимальным зазором между классами.",
    (Param("svm_type", "Тип", "choice", "C", choices=(("C", "C-SVM"), ("nu", "ν-SVM")), short="тип"),
     Param("kernel", "Ядро", "choice", "rbf",
           choices=(("rbf", "радиально-базисное"), ("linear", "линейное"), ("poly", "полиномиальное"),
                    ("sigmoid", "сигмоидальное")), short="ядро"),
     Param("C", "Штраф за ошибки C", "float", 1.0, 0.001, 10000.0, 3, short="C", log=True,
           visible=_is("svm_type", "C")),
     Param("nu", "Доля опорных векторов ν", "float", 0.5, 0.01, 1.0, 2, short="ν", visible=_is("svm_type", "nu")),
     Param("gamma", "Параметр ядра γ", "choice", "scale",
           choices=(("scale", "1 / (число входов · дисперсия)"), ("auto", "1 / число входов"), ("value", "задать")),
           short="γ", visible=lambda p: p.get("kernel") != "linear"),
     Param("gamma_value", "Значение γ", "float", 0.1, 0.0001, 100.0, 4, short="γ", log=True,
           visible=lambda p: p.get("kernel") != "linear" and p.get("gamma") == "value"),
     Param("degree", "Степень полинома", "int", 3, 1, 10, short="степень", visible=_is("kernel", "poly")),
     Param("max_iter", "Предел итераций", "int", 0, 0, 10_000_000, short="итераций", zero_title="без предела")),
    _svm, presets={"Statistica": {"C": 10.0, "gamma": "auto"}}))

register(MethodSpec(
    "cart", "Дерево решений CART", "ml",
    "Одно решающее дерево. По умолчанию — настройки Statistica: минимум 5 кривых для разбиения, до 1000 узлов.",
    (Param("min_samples_split", "Минимум кривых для разбиения", "int", 5, 2, 1000, short="разбиение от"),
     Param("max_leaf_nodes", "Наибольшее число листьев", "int", 500, 0, 100_000, short="листьев",
           zero_title="без предела"),
     Param("max_depth", "Наибольшая глубина", "int", 0, 0, 100, short="глубина", zero_title="без предела")),
    _cart))

register(MethodSpec(
    "rf", "Случайный лес", "ml",
    "Ансамбль решающих деревьев, обученных на случайных подвыборках.",
    (Param("n_estimators", "Число деревьев", "int", 200, 1, 5000, short="деревьев"),
     Param("max_depth", "Наибольшая глубина", "int", 0, 0, 100, short="глубина", zero_title="без предела"),
     Param("max_leaf_nodes", "Наибольшее число листьев", "int", 0, 0, 100_000, short="листьев",
           zero_title="без предела"),
     Param("max_samples", "Доля кривых для дерева", "float", 1.0, 0.05, 1.0, 2, short="подвыборка"),
     Param("max_features", "Входов в узле", "choice", "sqrt",
           choices=(("sqrt", "√M"), ("log2+1", "log₂M + 1"), ("all", "все")), short="входов в узле"),
     Param("min_samples_split", "Минимум кривых для разбиения", "int", 2, 2, 1000, short="разбиение от"),
     Param("min_samples_leaf", "Минимум кривых в листе", "int", 1, 1, 1000, short="в листе от")),
    _rf, presets={"Statistica": {"n_estimators": 100, "max_samples": 0.5, "max_depth": 10, "max_leaf_nodes": 50,
                                 "min_samples_split": 5, "min_samples_leaf": 5, "max_features": "log2+1"}}))

_HIST = {"n_estimators": 100, "max_leaf_nodes": 31, "max_depth": 0, "min_samples_leaf": 20}
_CLASSIC = {"n_estimators": 100, "max_leaf_nodes": 0, "max_depth": 3, "min_samples_leaf": 1, "subsample": 1.0,
            "min_samples_split": 2}

register(MethodSpec(
    "gb", "Градиентный бустинг деревьев решений", "ml",
    "Деревья строятся последовательно, каждое исправляет ошибки предыдущих.",
    (Param("implementation", "Реализация", "choice", "hist",
           choices=(("hist", "гистограммная"), ("classic", "классическая стохастическая")), short="реализация",
           on_change={"hist": _HIST, "classic": _CLASSIC}),
     Param("n_estimators", "Число деревьев", "int", 100, 1, 5000, short="деревьев"),
     Param("learning_rate", "Шаг обучения", "float", 0.1, 0.001, 1.0, 3, short="шаг", log=True),
     Param("max_depth", "Наибольшая глубина", "int", 0, 0, 100, short="глубина", zero_title="без предела"),
     Param("max_leaf_nodes", "Наибольшее число листьев", "int", 31, 0, 100_000, short="листьев",
           zero_title="без предела"),
     Param("min_samples_leaf", "Минимум кривых в листе", "int", 20, 1, 1000, short="в листе от"),
     Param("subsample", "Доля кривых для дерева", "float", 1.0, 0.05, 1.0, 2, short="подвыборка",
           visible=_is("implementation", "classic")),
     Param("min_samples_split", "Минимум кривых для разбиения", "int", 2, 2, 1000, short="разбиение от",
           visible=_is("implementation", "classic"))),
    _gb, presets={"Statistica": {"implementation": "classic", "n_estimators": 200, "learning_rate": 0.1,
                                 "subsample": 0.5, "max_depth": 10, "max_leaf_nodes": 2, "min_samples_split": 5,
                                 "min_samples_leaf": 1}}))

register(MethodSpec(
    "mlp", "Многослойный персептрон", "ml",
    "Нейронная сеть прямого распространения.",
    (Param("neurons", "Нейронов в скрытом слое", "int", 64, 1, 2048, short="нейронов"),
     Param("layers", "Скрытых слоёв", "int", 1, 1, 10, short="слоёв"),
     Param("activation", "Функция активации", "choice", "relu",
           choices=(("relu", "ReLU"), ("tanh", "гиперболический тангенс"), ("logistic", "логистическая")),
           short="активация"),
     Param("max_iter", "Предел итераций", "int", 1000, 10, 100_000, short="итераций")),
    _mlp, whiten=True))


class MethodConfig:
    def __init__(self, key: str, params: Optional[dict] = None):
        if key not in REGISTRY:
            raise KeyError(f"Неизвестный метод: {key!r}")
        self.key = key
        self.params = self.spec.full(params)

    @property
    def spec(self) -> MethodSpec:
        return REGISTRY[self.key]

    def changed(self) -> dict:
        base = self.spec.defaults()
        return {k: v for k, v in self.params.items() if v != base[k]}

    def preset(self) -> str:
        return self.spec.preset_of(self.params)

    def _part(self, p: Param) -> str:
        if p.kind == "bool":
            return p.label() if self.params[p.name] else f"без: {p.label()}"
        value = p.format(self.params[p.name])
        return f"{p.label()} {value}" if p.kind == "choice" and len(p.label()) > 2 else f"{p.label()} = {value}"

    @property
    def title(self) -> str:
        preset = self.preset()
        if preset == DEFAULT_PRESET:
            return self.spec.title
        if preset != CUSTOM_PRESET:
            return f"{self.spec.title} (настройки {preset})"
        changed = self.changed()
        parts = [self._part(p) for p in self.spec.params if p.name in changed and p.shown(self.params)]
        return f"{self.spec.title} ({', '.join(parts)})" if parts else self.spec.title

    def describe(self) -> str:
        shown = [p for p in self.spec.params if p.shown(self.params)]
        return "; ".join(f"{p.title.lower()}: {p.format(self.params[p.name])}" for p in shown) or "без настроек"

    def with_params(self, **changes) -> "MethodConfig":
        return MethodConfig(self.key, {**self.params, **changes})

    def to_dict(self) -> dict:
        return {"method": self.key, "params": dict(self.params)}

    @classmethod
    def from_dict(cls, data: dict) -> "MethodConfig":
        return cls(data["method"], data.get("params"))

    def __eq__(self, other) -> bool:
        return isinstance(other, MethodConfig) and (self.key, self.params) == (other.key, other.params)

    def __hash__(self) -> int:
        return hash((self.key, tuple(sorted(self.params.items()))))

    def __repr__(self) -> str:
        return f"MethodConfig({self.key!r}, {self.changed()!r})"

    def build(self, n_components: int, representation: str = PCA, fs: float = 10.0,
              long_pause_seconds: float = 3.0, *, peak_method="noise", mao_windows=DEFAULT_MAO_WINDOWS, peak_threshold=None,
              depth_change_percent=DEFAULT_DEPTH_CHANGE_PERCENT, vector_config=None):
        if representation == CUSTOM_FEATURES:
            config = validate_vector(vector_config)
            first = ("features", CustomBreathFeatures(config, fs))
            n_inputs = len(config["features"])
        else:
            names = representation_feature_names(representation)
            n_inputs = len(names) if representation in FEATURE_REPRESENTATIONS else n_components
            first = (("features", BreathFeatures(fs, names, long_pause_seconds, representation=representation,
                                                   peak_method=peak_method, mao_windows=mao_windows, peak_threshold=peak_threshold,
                                                   depth_change_percent=depth_change_percent))
                     if representation in FEATURE_REPRESENTATIONS
                     else ("pca", PCAApproximator(n_components, whiten=self.spec.whiten)))
        steps = [first]
        if self.params.get("scale"):
            steps.append(("scale", MinMaxScaler()))
        return Pipeline(steps + [("clf", self.spec.factory(self.params, n_inputs))])


LEGACY = {
    "centroid_pca": ("centroid", {}),
    "lda_pca": ("lda", {}),
    "logreg_pca": ("logreg", {}),
    "nb_pca": ("nb", {}),
    "knn_pca": ("knn", {}),
    "knn_stat": ("knn", {"n_neighbors": 1}),
    "knn_manhattan": ("knn", {"metric": "manhattan"}),
    "knn_chebyshev": ("knn", {"metric": "chebyshev"}),
    "knn_weighted": ("knn", {"weights": "distance"}),
    "knn_sqeuclidean": ("knn", {"metric": "sqeuclidean", "weights": "distance"}),
    "knn_minmax": ("knn", {"scale": True}),
    "svm_pca": ("svm", {}),
    "svm_stat": ("svm", {"C": 10.0, "gamma": "auto"}),
    "svm_linear": ("svm", {"kernel": "linear", "C": 10.0}),
    "svm_poly": ("svm", {"kernel": "poly", "C": 10.0, "gamma": "auto", "max_iter": 100_000}),
    "svm_sigmoid": ("svm", {"kernel": "sigmoid", "C": 10.0, "gamma": "auto"}),
    "svm_nu": ("svm", {"svm_type": "nu", "gamma": "auto"}),
    "cart_pca": ("cart", {}),
    "rf_pca": ("rf", {}),
    "rf_stat": ("rf", REGISTRY["rf"].presets["Statistica"]),
    "hgb_pca": ("gb", {}),
    "gb_stat": ("gb", REGISTRY["gb"].presets["Statistica"]),
    "mlp_pca": ("mlp", {}),
    "mlp_tanh": ("mlp", {"activation": "tanh"}),
}


def resolve(method, params: Optional[dict] = None) -> MethodConfig:
    if isinstance(method, MethodConfig):
        return method
    if isinstance(method, dict):
        return MethodConfig.from_dict(method)
    if method in REGISTRY:
        return MethodConfig(method, params)
    if method in LEGACY:
        key, legacy = LEGACY[method]
        return MethodConfig(key, {**legacy, **(params or {})})
    raise KeyError(f"Неизвестный метод: {method!r}")


def find(method) -> Optional[MethodConfig]:
    try:
        return resolve(method)
    except KeyError:
        return None


DEFAULT_SELECTION = ("centroid", "lda", "logreg", "svm")


# models/hierarchical
MAJORITY_WARNING_SHARE = 0.8


def route_superclasses(X: np.ndarray, fs: float, config: ActivityConfig, *, peak_method="noise", peak_threshold=None) -> tuple:
    analyses = analyze_activity_matrix(X, fs, config, peak_method=peak_method, peak_threshold=peak_threshold)
    return np.array([a.superclass for a in analyses], dtype=object), analyses


def assign_class_branches(y: np.ndarray, routes: np.ndarray, class_names: list) -> dict:
    y = np.asarray(y, dtype=int)
    routes = np.asarray(routes, dtype=object)
    class_to_superclass = {}
    distributions = []
    messages = []
    for label, name in enumerate(class_names):
        mask = y == label
        counts = {branch: int(np.sum(routes[mask] == branch)) for branch in SUPERCLASSES}
        size = int(mask.sum())
        branch = max(SUPERCLASSES, key=lambda b: counts[b]) if size else SUPERCLASSES[0]
        class_to_superclass[name] = branch
        top = counts[branch]
        tied = [b for b in SUPERCLASSES if counts[b] == top and counts[b] > 0]
        share = top / size if size else 0.0
        mixed = sum(c > 0 for c in counts.values()) > 1
        borderline = len(tied) > 1 or share < MAJORITY_WARNING_SHARE
        warning = ""
        if mixed or borderline:
            details = []
            if mixed:
                details.append("кривые распределены по нескольким надклассам")
            if len(tied) > 1:
                details.append("нет единственного большинства")
            elif borderline:
                details.append(f"доля большинства {100 * share:.1f} % ниже {100 * MAJORITY_WARNING_SHARE:.0f} %")
            warning = f"Класс «{name}»: " + "; ".join(details)
            messages.append(warning)
        distributions.append({
            "class": name,
            "size": size,
            "superclass": branch,
            "counts": counts,
            "shares": {b: counts[b] / size if size else 0.0 for b in SUPERCLASSES},
            "majority_share": share,
            "mixed": mixed,
            "borderline": borderline,
            "warning": warning,
        })
    branch_classes = {branch: [name for name in class_names if class_to_superclass[name] == branch]
                      for branch in SUPERCLASSES}
    empty = [branch for branch in SUPERCLASSES if not branch_classes[branch]]
    for branch in empty:
        messages.append(f"Ветвь «{SUPERCLASS_TITLES[branch]}» пуста: подтип не обучен")
    return {
        "class_to_superclass": class_to_superclass,
        "class_distributions": distributions,
        "branch_classes": branch_classes,
        "empty_branches": empty,
        "warnings": messages,
    }


class HierarchicalClassifier:
    def __init__(self, method, representation: str, fs: float = 10.0, n_components: int = 10,
                 patient_type: str = "adult", augment: int = 0, activity_config=None, seed: int = 0, *, peak_method="noise",
                 mao_windows=DEFAULT_MAO_WINDOWS, peak_threshold=None,
                 depth_change_percent=DEFAULT_DEPTH_CHANGE_PERCENT):
        self.config = resolve(method)
        self.representation = representation
        self.fs = float(fs)
        self.n_components = int(n_components)
        self.patient_type = patient_type
        self.augment = int(augment)
        self.activity_config = ActivityConfig.from_dict(activity_config) if activity_config is not None else None
        self.seed = seed
        self.peak_method = peak_method
        self.peak_threshold = peak_threshold
        self.depth_change_percent = depth_change_percent
        self.mao_windows = mao_windows

    def fit(self, X: np.ndarray, y: np.ndarray, class_names: list = None):
        y = np.asarray(y, dtype=int)
        self.class_names_ = list(class_names) if class_names is not None else [str(i) for i in range(int(y.max()) + 1)]
        self.classes_ = np.arange(len(self.class_names_), dtype=int)
        self.feature_names_ = representation_feature_names(self.representation)
        self.activity_config_ = (self.activity_config or estimate_activity_config(
            X, self.patient_type, self.fs, peak_method=self.peak_method, peak_threshold=self.peak_threshold))
        routes, _ = route_superclasses(
            X, self.fs, self.activity_config_, peak_method=getattr(self, "peak_method", "noise"),
            peak_threshold=getattr(self, "peak_threshold", None))
        self.hierarchy_ = assign_class_branches(y, routes, self.class_names_)
        self.class_to_superclass_ = {i: self.hierarchy_["class_to_superclass"][name]
                                     for i, name in enumerate(self.class_names_)}
        self.branch_classes_ = {
            branch: [self.class_names_.index(name) for name in names]
            for branch, names in self.hierarchy_["branch_classes"].items()
        }
        self.experts_ = {}
        self.expert_training_counts_ = {}
        for branch, labels in self.branch_classes_.items():
            self.experts_[branch] = None
            if len(labels) < 2:
                continue
            mask = (routes == branch) & np.isin(y, labels)
            X_branch, y_branch = X[mask], y[mask]
            self.expert_training_counts_[branch] = {
                self.class_names_[label]: int(np.sum(y_branch == label)) for label in labels
            }
            X_branch, y_branch = augment_curves(X_branch, y_branch, self.augment, self.seed)
            expert = self.config.build(self.n_components, self.representation, self.fs,
                                       self.activity_config_.long_pause_seconds, peak_method=self.peak_method,
                                       mao_windows=self.mao_windows, peak_threshold=self.peak_threshold,
                                       depth_change_percent=self.depth_change_percent)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                expert.fit(X_branch, y_branch)
            self.experts_[branch] = expert
        return self

    def _predict_branches(self, X: np.ndarray, branches: np.ndarray, analyses: list = None) -> Prediction:
        n = len(X)
        labels = np.full(n, -1, dtype=int)
        confidence = np.full(n, np.nan, dtype=float)
        proba = np.zeros((n, len(self.class_names_)), dtype=float)
        notes = []
        for branch in SUPERCLASSES:
            mask = branches == branch
            if not mask.any():
                continue
            branch_labels = self.branch_classes_.get(branch, [])
            if not branch_labels:
                notes.append(f"{SUPERCLASS_TITLES[branch]}: подтип не обучен ({int(mask.sum())} кривых)")
                continue
            if len(branch_labels) == 1:
                label = branch_labels[0]
                labels[mask] = label
                confidence[mask] = 1.0
                proba[np.flatnonzero(mask), label] = 1.0
                continue
            expert = self.experts_.get(branch)
            if expert is None:
                notes.append(f"{SUPERCLASS_TITLES[branch]}: классификатор второго этапа не обучен ({int(mask.sum())} кривых)")
                continue
            pred, conditional = predict_classes(expert, X[mask])
            labels[mask] = pred
            confidence[mask] = conditional.max(axis=1)
            rows = np.flatnonzero(mask)
            for j, label in enumerate(expert.classes_):
                proba[rows, int(label)] = conditional[:, j]
        return Prediction(labels, confidence, proba, np.asarray(branches, dtype=object), analyses, notes)

    def predict_detailed(self, X: np.ndarray) -> Prediction:
        if getattr(self, "_legacy_v6", False):
            analyses = _v6_analyze_activity_matrix(X, self.fs, self.activity_config_)
            branches = np.array([a.superclass for a in analyses], dtype=object)
            return self._predict_branches(X, branches, analyses)
        branches, analyses = route_superclasses(
            X, self.fs, self.activity_config_, peak_method=getattr(self, "peak_method", "noise"),
            peak_threshold=getattr(self, "peak_threshold", None))
        return self._predict_branches(X, branches, analyses)

    def predict_in_branches(self, X: np.ndarray, branches) -> Prediction:
        return self._predict_branches(X, np.asarray(branches, dtype=object))

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return self.predict_detailed(X).proba

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.predict_detailed(X).labels

    def description(self) -> dict:
        return {
            **self.hierarchy_,
            "activity_config": self.activity_config_.to_dict(),
            "expert_training_counts": self.expert_training_counts_,
            "feature_names": list(self.feature_names_),
        }


# models/bundle
FORMAT_VERSION = 11
COMPATIBLE_FORMATS = (3, 4, 5, 6, 7, 8, 9, 10, 11)


@dataclass
class ModelBundle:
    model: object
    method_key: str
    method_title: str
    kind: str
    patient_type: str
    class_names: list
    n_timesteps: int
    fs: float
    trained_at: str
    source_files: list
    samples_per_class: dict
    n_components: int = 0
    projector: object = None
    train_scores: np.ndarray = None
    train_labels: np.ndarray = None
    templates: np.ndarray = None
    cv: dict = field(default_factory=dict)
    sklearn_version: str = sklearn.__version__
    numpy_version: str = np.__version__
    path: str = ""
    extra: dict = field(default_factory=dict)
    representation: str = "pca"
    peak_method: str = "noise"
    augment: int = 0
    method_params: dict = None
    mode: str = FLAT
    feature_names: list = None
    activity_config: dict = None
    hierarchy: dict = field(default_factory=dict)

    @property
    def config(self) -> Optional[MethodConfig]:
        if self.method_params is None:
            return find(self.method_key)
        try:
            return MethodConfig(self.method_key, self.method_params)
        except KeyError:
            return None

    @property
    def uses_features(self) -> bool:
        return self.representation in FEATURE_REPRESENTATIONS

    @property
    def hierarchical(self) -> bool:
        return self.mode == HIERARCHICAL

    @property
    def preset(self):
        return preset_for(self.representation, self.mode)

    @property
    def min_timesteps(self) -> int:
        return int(MIN_SECONDS * self.fs) if self.uses_features else self.n_timesteps

    @property
    def title(self) -> str:
        cfg = self.config
        return cfg.title if cfg else self.method_title

    def predict_detailed(self, X: np.ndarray) -> Prediction:
        if self.hierarchical:
            return self.model.predict_detailed(X)
        labels, proba = predict_classes(self.model, X)
        return Prediction(labels, proba.max(axis=1), proba)

    def predict(self, X: np.ndarray):
        prediction = self.predict_detailed(X)
        return prediction.labels, prediction.confidence

    def short_name(self) -> str:
        return f"{self.preset.title} · {self.title} · {patient_title(self.patient_type)} · {self.trained_at}"

    def _shape_text(self) -> str:
        if self.uses_features:
            copies = f", искажённых копий при обучении: {self.augment}" if self.augment else ""
            return (f"Признаков: {self.n_components}{copies}\n"
                    f"Длительность записи: от {MIN_SECONDS:g} с, частота дискретизации {self.fs:g} Гц")
        return f"Длина записи: {self.n_timesteps} отсчётов\nЧисло главных компонент: {self.n_components}"

    def _hierarchy_text(self) -> str:
        if not self.hierarchical:
            return ""
        c = ActivityConfig.from_dict(self.activity_config)
        lines = [
            f"Длинная пауза: более {c.long_pause_seconds:g} с",
            f"Минимум эпизодов: {c.min_episodes}; минимум сигнал/шум: {c.min_signal_to_noise:.3g}",
            f"Много эпизодов: более {c.many_episodes_per_minute:.3g}/мин; "
            f"регулярность ниже {c.min_regularity:.3g}; спектральный пик ниже {c.min_spectral_sharpness:.3g}",
        ]
        branches = self.hierarchy.get("branch_classes", {})
        for branch, title in SUPERCLASS_TITLES.items():
            names = branches.get(branch, [])
            lines.append(f"{title}: {', '.join(names) if names else 'подтип не обучен'}")
        for row in self.hierarchy.get("class_distributions", []):
            counts = ", ".join(f"{SUPERCLASS_TITLES[b]}: {n}" for b, n in row["counts"].items())
            lines.append(f"{row['class']}: {counts}; согласие {100 * row['majority_share']:.1f} %")
        return "\n" + "\n".join(lines)

    def describe(self) -> str:
        counts = ", ".join(f"{k}: {v}" for k, v in self.samples_per_class.items())
        cfg = self.config
        settings = f"Настройки: {cfg.describe()}\n" if cfg else ""
        representation = REPRESENTATION_TITLES.get(self.representation, self.representation).lower()
        if getattr(self.projector, "reference_filter", None) == "mao" and self.representation in MAO_REPRESENTATIONS:
            windows = getattr(self.projector, "mao_windows", DEFAULT_MAO_WINDOWS)
            representation += f" (MAO, {mao_windows_title(windows)})"
        detector = self.model if self.hierarchical else self.projector
        custom = getattr(self.projector, "vector_config", None) if self.representation == CUSTOM_FEATURES else None
        peak_threshold = custom["peak_threshold"] if custom else getattr(detector, "peak_threshold", None)
        threshold = peak_threshold_title(self.peak_method, peak_threshold)
        peaks = (f"Поиск пиков: {PEAK_METHOD_TITLES[self.peak_method]} · {threshold}\n"
                 if self.uses_features or self.hierarchical else "")
        if self.feature_names and SERIES_FEATURE_NAMES[1] in self.feature_names:
            percent = getattr(self.projector, "depth_change_percent", DEFAULT_DEPTH_CHANGE_PERCENT)
            peaks += f"Порог изменения глубины вдоха: {percent:g} %\n"
        if custom:
            peaks += (f"Окна MAO: {mao_windows_title(custom['mao_windows'])}\n"
                      f"Порог изменения глубины вдоха: {custom['depth_change_percent']:g} %\n")
        text = (f"Метод: {self.title}\n{settings}Набор типов дыхания: {patient_title(self.patient_type)}\n"
                f"Режим: {MODE_TITLES.get(self.mode, self.mode)}\n"
                f"Обучена: {self.trained_at}\n"
                f"Представление записи: {representation}\n{peaks}"
                f"{self._shape_text()}\n"
                f"Классов: {len(self.class_names)}\nЗаписей по классам: {counts}\n"
                f"Файлы обучения: {', '.join(self.source_files)}")
        text += self._hierarchy_text()
        if self.cv:
            text += (f"\nДоля верных классификаций (Accuracy) (кросс-валидация, {self.cv['folds']} блоков): "
                     f"{100 * self.cv['accuracy']:.1f} ± {100 * self.cv['accuracy_std']:.1f} %")
            if self.hierarchical and "superclass_accuracy" in self.cv:
                text += (f"\nДоля верно определённых надклассов (Superclass Accuracy): {100 * self.cv['superclass_accuracy']:.1f} %"
                         f"\nДоля верных классификаций второго этапа при заданном надклассе (Expert Accuracy): {100 * self.cv['expert_accuracy']:.1f} %"
                         f"\nЗаданный класс отсутствовал в выбранном надклассе: "
                         f"{self.cv.get('routing_missing_count', 0)} кривых")
        warn = library_mismatch(self)
        return text + (f"\n⚠ {warn}" if warn else "")


def library_mismatch(b: ModelBundle) -> Optional[str]:
    if b.sklearn_version != sklearn.__version__:
        return (f"модель обучена в scikit-learn {b.sklearn_version}, установлен {sklearn.__version__}")
    return None


def save_bundle(b: ModelBundle, folder: str) -> str:
    os.makedirs(folder, exist_ok=True)
    stamp = b.trained_at.replace("-", "").replace(":", "").replace(" ", "_")
    base = f"{b.patient_type}_{b.preset.key}_{b.method_key}_{stamp}"
    path = os.path.join(folder, base + ".joblib")
    suffix = 2
    while os.path.exists(path):
        path = os.path.join(folder, f"{base}_{suffix}.joblib")
        suffix += 1
    meta = {k: v for k, v in b.__dict__.items() if k not in ("model", "path")}
    meta["python_version"] = platform.python_version()
    version = getattr(b, "_source_format", FORMAT_VERSION if b.representation == CUSTOM_FEATURES else 10)
    meta.pop("_source_format", None)
    joblib.dump({"format": version, "meta": meta, "model": b.model}, path)
    b.path = path
    return path


def load_bundle(path: str) -> ModelBundle:
    try:
        data = joblib.load(path)
    except ValueError as exc:
        if "is not a known BitGenerator" not in str(exc):
            raise
        import sys
        raise ValueError(
            f"Несовместимая версия NumPy при чтении генератора случайных чисел.\n"
            f"Интерпретатор: {sys.executable}\n"
            f"NumPy {np.__version__}, scikit-learn {sklearn.__version__}.\n"
            "Запустите программу в окружении с версиями библиотек, использованными при обучении."
        ) from exc
    except (ModuleNotFoundError, AttributeError) as exc:
        raise ValueError(f"Не удалось восстановить класс модели. Проверьте версии библиотек. {exc}") from exc
    if not isinstance(data, dict) or not {"format", "meta", "model"} <= data.keys():
        raise ValueError("Неизвестный формат файла модели")
    if data["format"] not in COMPATIBLE_FORMATS:
        raise ValueError(f"Версия формата {data['format']} не поддерживается этой версией программы.")
    meta = {k: v for k, v in data["meta"].items() if k != "python_version"}
    if data["format"] == 7 and (
        meta.get("representation") in FEATURE_REPRESENTATIONS or meta.get("mode") == HIERARCHICAL
    ):
        raise ValueError("Для формата 7 нет совместимого расчёта порогов вдохов и пауз.")
    bundle = ModelBundle(model=data["model"], path=path, **meta)
    bundle._source_format = data["format"]
    if data["format"] <= 6:
        _use_legacy_processing(bundle.model)
        _use_legacy_processing(bundle.projector)
    return bundle


def _use_legacy_processing(estimator):
    """Сохранить прежнее преобразование для всех этапов модели в памяти."""
    if isinstance(estimator, BreathFeatures):
        estimator._legacy_v6 = True
    elif isinstance(estimator, HierarchicalClassifier):
        estimator._legacy_v6 = True
        for expert in estimator.experts_.values():
            _use_legacy_processing(expert)
    elif isinstance(estimator, Pipeline):
        for _, step in estimator.steps:
            _use_legacy_processing(step)
