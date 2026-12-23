from __future__ import annotations

import hashlib
import json
import math
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.signal import butter, detrend, find_peaks, peak_prominences, peak_widths, sosfiltfilt
from dataclasses import asdict, dataclass, fields
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
from collections import OrderedDict
from scipy.stats import kurtosis, skew
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import StandardScaler
from pathlib import Path
from sklearn.decomposition import PCA as SklearnPCA


# core/peak_detectors
"""Extra peak detectors shared with the standalone comparison utility."""







EXTRA_PEAK_OPTIONS = {
    "local_noise": ("Локальный порог по шуму", 6.0, "× шум", (0, 50, 0.5)),
    "cycle": ("Минимум → вершина → минимум", 4.0, "× шум", (0, 50, 0.5)),
    "ampd": ("Многомасштабный поиск AMPD", 4.0, "с", (0.1, 10, 0.1)),
    "khodadad": ("NeuroKit2 · Khodadad", 0.3, "доли", (0, 1, 0.05)),
}


def _local_noise(source, fs):
    trace = np.diff(source, n=3) / np.sqrt(20)
    if not trace.size:
        return np.zeros(source.size)
    radius = max(1, round(2 * fs))
    padded = np.pad(trace, (radius + 1, radius + 2), mode="edge")
    windows = sliding_window_view(padded, 2 * radius + 1)
    medians = np.median(windows, axis=1, keepdims=True)
    return np.median(np.abs(windows - medians), axis=1) / 0.6744897501960817


def _ampd(signal, max_scale):
    signal = detrend(signal)
    n = signal.size
    scales = range(1, min(max_scale, (n - 1) // 2) + 1)
    best_count = 0
    candidates = np.arange(1, n - 1)
    survives = np.ones(candidates.size, dtype=bool)
    best = np.empty(0, dtype=int)
    for scale in scales:
        center = signal[scale:n - scale]
        maxima = (center > signal[:n - 2 * scale]) & (center > signal[2 * scale:])
        survives[candidates < scale] = False
        survives[candidates >= n - scale] = False
        interior = (candidates >= scale) & (candidates < n - scale)
        survives[interior] &= maxima[candidates[interior] - scale]
        count = np.count_nonzero(maxima)
        if count > best_count:
            best_count = count
            best = candidates[survives]
    return best


def extra_peaks(signal, source, fs, method, threshold, *, min_height=None):
    """Find peak indices on a preprocessed signal. Source is used to estimate noise."""
    resolution = np.finfo(float).eps * max(1.0, float(np.max(np.abs(signal))))
    if signal.size < 4 or np.ptp(signal) <= resolution:
        return np.empty(0, dtype=int)
    distance = max(1, round(0.4 * fs))
    if method == "local_noise":
        limit = np.maximum(threshold * _local_noise(source, fs), resolution)
        peaks, _ = find_peaks(signal, prominence=limit, distance=distance,
                              wlen=max(3, round(8 * fs) | 1), height=min_height)
    elif method == "cycle":
        peaks, _ = find_peaks(signal, distance=distance, height=min_height)
        troughs, _ = find_peaks(-signal)
        right = np.searchsorted(troughs, peaks)
        complete = (right > 0) & (right < troughs.size)
        peaks, right = peaks[complete], right[complete]
        depth = signal[peaks] - np.maximum(signal[troughs[right - 1]], signal[troughs[right]])
        limit = np.maximum(threshold * _local_noise(source, fs)[peaks], resolution)
        peaks = peaks[depth >= limit]
    elif method == "ampd":
        peaks = _ampd(signal, max(1, round(threshold * fs)))
    elif method == "khodadad":
        try:
            from neurokit2 import rsp_peaks
        except ImportError as exc:
            raise RuntimeError("Для детектора Khodadad установите пакет NeuroKit2.") from exc
        centered = signal - np.median(signal)
        try:
            _, info = rsp_peaks(centered, sampling_rate=fs, method="khodadad2018",
                                amplitude_min=threshold)
        except IndexError:
            return np.empty(0, dtype=int)
        peaks = np.asarray(info["RSP_Peaks"], dtype=int)
    else:
        raise ValueError(f"Неизвестный метод поиска пиков: {method}")
    if method in ("ampd", "khodadad") and peaks.size:
        maxima, _ = find_peaks(signal)
        nearest = np.searchsorted(peaks, maxima)
        left = peaks[np.maximum(nearest - 1, 0)]
        right = peaks[np.minimum(nearest, peaks.size - 1)]
        peaks = maxima[np.minimum(np.abs(maxima - left), np.abs(maxima - right)) <= 1]
    return peaks if min_height is None else peaks[signal[peaks] > min_height]


# core/activity
ABSENCE = "absence"
CONTINUOUS = "continuous"
PERIODIC = "periodic"
SUPERCLASSES = (ABSENCE, CONTINUOUS, PERIODIC)
SUPERCLASS_TITLES = {
    ABSENCE: "Отсутствие дыхания",
    CONTINUOUS: "Постоянное дыхание",
    PERIODIC: "Периодическое дыхание",
}
LONG_PAUSE_SECONDS = 3.0


@dataclass
class ActivityConfig:
    patient_type: str = "adult"
    long_pause_seconds: float = LONG_PAUSE_SECONDS
    min_episodes: int = 2
    min_signal_to_noise: float = 1.5
    many_episodes_per_minute: float = 100.0
    min_regularity: float = 0.05
    min_spectral_sharpness: float = 0.08

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, value) -> "ActivityConfig":
        if isinstance(value, cls):
            return value
        raw = dict(value or {})
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in raw.items() if k in known})


def default_activity_config(patient_type: str = "adult") -> ActivityConfig:
    if patient_type == "newborn":
        return ActivityConfig(patient_type=patient_type, many_episodes_per_minute=140.0)
    return ActivityConfig(patient_type=patient_type)


@dataclass
class ActivityAnalysis:
    config: ActivityConfig
    duration: float
    z: np.ndarray
    peaks: np.ndarray
    quiet: np.ndarray
    quiet_runs: np.ndarray
    pause_intervals: list
    period: float
    period_cv: float
    amplitude_cv: float
    width: float
    rise: float
    acf_lag: float
    regularity: float
    main_frequency: float
    spectral_sharpness: float
    slow: float
    fast: float
    envelope_cv: float
    noise: float
    signal_span: float
    signal_to_noise: float

    @property
    def episodes(self) -> int:
        return int(self.peaks.size)

    @property
    def episodes_per_minute(self) -> float:
        return self.episodes / self.duration * 60

    @property
    def quiet_fraction(self) -> float:
        return float(self.quiet.mean())

    @property
    def longest_pause(self) -> float:
        return float(self.quiet_runs.max()) if self.quiet_runs.size else 0.0

    @property
    def long_pause_count(self) -> int:
        return int(np.sum(self.quiet_runs > self.config.long_pause_seconds))

    @property
    def long_pauses_per_minute(self) -> float:
        return self.long_pause_count / self.duration * 60

    @property
    def long_pause_duration(self) -> float:
        return float(self.quiet_runs[self.quiet_runs > self.config.long_pause_seconds].sum())

    @property
    def absence_reasons(self) -> list:
        c = self.config
        reasons = []
        if self.episodes < c.min_episodes:
            reasons.append(f"достоверных дыхательных эпизодов: {self.episodes} < {c.min_episodes}")
        if self.signal_to_noise < c.min_signal_to_noise:
            reasons.append(f"отношение сигнал/шум: {self.signal_to_noise:.3g} < {c.min_signal_to_noise:.3g}")
        if self.episodes_per_minute > c.many_episodes_per_minute:
            quality = []
            if self.regularity < c.min_regularity:
                quality.append(f"регулярность {self.regularity:.3g} < {c.min_regularity:.3g}")
            if self.spectral_sharpness < c.min_spectral_sharpness:
                quality.append(f"острота спектрального пика {self.spectral_sharpness:.3g} < "
                               f"{c.min_spectral_sharpness:.3g}")
            if quality:
                reasons.append("подозрительно много эпизодов и " + ", ".join(quality))
        return reasons

    @property
    def superclass(self) -> str:
        if self.absence_reasons:
            return ABSENCE
        if self.long_pauses_per_minute > 0:
            return PERIODIC
        return CONTINUOUS

    def diagnostics(self) -> dict:
        return {
            "Эпизоды": self.episodes,
            "Доля тихих участков": self.quiet_fraction,
            "Длинных пауз": self.long_pause_count,
            "Длительность длинных пауз, с": self.long_pause_duration,
            "Самая длинная пауза, с": self.longest_pause,
            "Отношение сигнал/шум": self.signal_to_noise,
            "Регулярность": self.regularity,
            "Острота спектрального пика": self.spectral_sharpness,
        }


def _run_bounds(mask: np.ndarray) -> np.ndarray:
    edges = np.diff(np.concatenate([[0], mask.astype(int), [0]]))
    return np.column_stack([np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)])


def robust_noise(values: np.ndarray) -> float:
    if not values.size:
        return 0.0
    deviation = np.median(np.abs(values - np.median(values)))
    return float(deviation / 0.6744897501960817)


PEAK_METHOD_TITLES = {
    "noise": "Порог по шуму",
    "span": "Порог по размаху",
    "local": "Локальный максимум",
    **{key: option[0] for key, option in EXTRA_PEAK_OPTIONS.items()},
}


PEAK_THRESHOLD_DEFAULTS = {"noise": 6.0, "span": 15.0, "local": 0.5,
                           **{key: option[1] for key, option in EXTRA_PEAK_OPTIONS.items()}}
PEAK_THRESHOLD_UNITS = {"noise": "× шум", "span": "%", "local": "с",
                        **{key: option[2] for key, option in EXTRA_PEAK_OPTIONS.items()}}


def peak_threshold_value(method, threshold):
    return PEAK_THRESHOLD_DEFAULTS[method] if threshold is None else threshold


def peak_threshold_title(method, threshold):
    value = peak_threshold_value(method, threshold)
    return f"{value:g}".replace(".", ",") + f" {PEAK_THRESHOLD_UNITS[method]}"


def analyze_activity(y: np.ndarray, fs: float, config: ActivityConfig = None, *,
                     detector_noise: float | None = None, peak_method: str = "noise",
                     min_peak_height: float | None = None, peak_threshold=None, detector_source=None) -> ActivityAnalysis:
    config = ActivityConfig.from_dict(config) if config is not None else default_activity_config()
    y = np.asarray(y, float)
    y = y[np.isfinite(y)]
    n = y.size
    duration = n / fs
    smooth = uniform_filter1d(y, max(1, int(round(0.3 * fs))), mode="nearest")
    lo, hi = np.percentile(smooth, [2, 98])
    signal_span = float(hi - lo)
    span = signal_span if hi > lo else 1.0
    z = (smooth - lo) / span
    noise_absolute = float(np.std(y - uniform_filter1d(y, max(3, int(round(fs))), mode="nearest")))
    noise = noise_absolute / span
    signal_to_noise = signal_span / max(noise_absolute, np.finfo(float).eps)

    if detector_noise is None:
        detector_noise = robust_noise(np.diff(y, n=3) / np.sqrt(20))
    min_distance = max(1, int(round(0.4 * fs)))
    resolution = np.finfo(float).eps * max(1.0, float(np.max(np.abs(smooth))))
    if peak_method not in PEAK_THRESHOLD_DEFAULTS:
        raise ValueError(f"Неизвестный метод поиска пиков: {peak_method}")
    threshold = peak_threshold_value(peak_method, peak_threshold)
    noise_floor = max((threshold if peak_method == "noise" else 6) * detector_noise, resolution)
    candidates, properties = find_peaks(smooth, prominence=noise_floor, distance=min_distance,
                                        height=min_peak_height)
    raw_prominences = properties["prominences"]
    reference = float(np.percentile(raw_prominences, 25)) if candidates.size else 0.0
    accepted = raw_prominences >= max(noise_floor, 0.2 * reference)
    if peak_method == "noise":
        peaks = candidates[accepted]
    elif peak_method == "span":
        peaks, _ = find_peaks(smooth, prominence=max(threshold / 100 * signal_span, noise_floor / 6),
                              distance=min_distance, height=min_peak_height)
    elif peak_method == "local":
        radius = max(1, round(threshold * fs))
        peaks = np.arange(radius, n - radius)
        for offset in range(1, radius + 1):
            peaks = peaks[(smooth[peaks] > smooth[peaks - offset])
                          & (smooth[peaks] > smooth[peaks + offset])]
    else:
        source = y if detector_source is None else detector_source
        peaks = extra_peaks(smooth, source, fs, peak_method, threshold, min_height=min_peak_height)
    if min_peak_height is not None:
        peaks = peaks[smooth[peaks] > min_peak_height]
    prominences = peak_prominences(smooth, peaks)[0] / span

    win = max(3, int(round(1.5 * fs)))
    local = maximum_filter1d(smooth, win, mode="nearest") - minimum_filter1d(smooth, win, mode="nearest")
    quiet = local < max(3.5 * detector_noise, 0.2 * reference, resolution)
    bounds = _run_bounds(quiet)
    quiet_runs = (bounds[:, 1] - bounds[:, 0]) / fs
    pause_intervals = [(int(a), int(b)) for a, b in bounds
                       if (b - a) / fs > config.long_pause_seconds]

    if peaks.size >= 2:
        intervals = np.diff(peaks) / fs
        period = float(np.median(intervals))
        period_cv = float(np.std(intervals) / np.mean(intervals))
    else:
        period, period_cv = duration, 0.0
    if peaks.size >= 1:
        amplitude_cv = float(np.std(prominences) / np.mean(prominences))
        width = float(np.median(peak_widths(z, peaks, rel_height=0.5)[0]) / fs)
    else:
        amplitude_cv, width = 0.0, 0.0

    dz = np.gradient(z) * fs
    threshold = 0.1 / max(period, 1e-6)
    up, down = np.sum(dz > threshold), np.sum(dz < -threshold)
    rise = float(up / (up + down)) if up + down else 0.5

    c = z - z.mean()
    spectrum = np.abs(np.fft.rfft(c)) ** 2
    freqs = np.fft.rfftfreq(n, 1 / fs)
    acf = np.fft.irfft(np.abs(np.fft.rfft(c, 2 * n)) ** 2)[:n]
    acf = acf / acf[0] if acf[0] > 0 else acf
    acf_peaks, _ = find_peaks(acf[: n // 2], height=0.05)
    acf_peaks = acf_peaks[acf_peaks >= max(2, int(0.4 * fs))]
    if acf_peaks.size:
        acf_lag, regularity = acf_peaks[0] / fs, float(acf[acf_peaks[0]])
    else:
        acf_lag, regularity = duration, 0.0

    valid = freqs >= 2.0 / duration
    total = float(spectrum[valid].sum()) or 1.0
    f0 = float(freqs[valid][np.argmax(spectrum[valid])]) if valid.any() else 0.0
    sharpness = float(spectrum[valid & (np.abs(freqs - f0) <= 0.15 * f0 + 1.0 / duration)].sum() / total)
    f_breath = 1.0 / period if peaks.size >= 2 else f0
    slow = float(spectrum[valid & (freqs < 0.5 * f_breath)].sum() / total)
    fast = float(spectrum[valid & (freqs > 2.5 * f_breath)].sum() / total)

    env_win = max(3, int(round(1.5 * min(period, duration / 4) * fs)))
    envelope = maximum_filter1d(z, env_win, mode="nearest") - minimum_filter1d(z, env_win, mode="nearest")
    envelope_cv = float(np.std(envelope) / (np.mean(envelope) or 1.0))
    return ActivityAnalysis(
        config, duration, z, peaks, quiet, quiet_runs, pause_intervals, period, period_cv,
        amplitude_cv, width, rise, acf_lag, regularity, f0, sharpness, slow, fast,
        envelope_cv, noise, signal_span, signal_to_noise,
    )


def analyze_activity_matrix(X: np.ndarray, fs: float, config: ActivityConfig = None, *, peak_method="noise", peak_threshold=None) -> list:
    config = ActivityConfig.from_dict(config) if config is not None else default_activity_config()
    return [analyze_activity(row, fs, config, peak_method=peak_method, peak_threshold=peak_threshold) for row in X]


def estimate_activity_config(X: np.ndarray, patient_type: str, fs: float = 10.0,
                             long_pause_seconds: float = LONG_PAUSE_SECONDS, *,
                             peak_method="noise", peak_threshold=None) -> ActivityConfig:
    base = default_activity_config(patient_type)
    base.long_pause_seconds = float(long_pause_seconds)
    analyses = analyze_activity_matrix(X, fs, base, peak_method=peak_method, peak_threshold=peak_threshold)
    rates = np.array([a.episodes_per_minute for a in analyses])
    snr = np.array([a.signal_to_noise for a in analyses])
    regularity = np.array([a.regularity for a in analyses])
    sharpness = np.array([a.spectral_sharpness for a in analyses])
    base.min_signal_to_noise = float(np.clip(np.percentile(snr, 1) * 0.75, 1.2, 4.0))
    base.many_episodes_per_minute = float(max(np.percentile(rates, 99) * 1.25,
                                              np.median(rates) * 2.0, 20.0))
    base.min_regularity = float(np.clip(np.percentile(regularity, 5) * 0.8, 0.03, 0.3))
    base.min_spectral_sharpness = float(np.clip(np.percentile(sharpness, 5) * 0.8, 0.03, 0.3))
    return base


# core/breath_dynamics
def _derivatives(values, times):
    slopes = np.diff(values) / np.diff(times)
    centers = (times[:-1] + times[1:]) / 2
    curvature = np.diff(slopes) / np.diff(centers)
    return slopes, curvature


def amplitude_scale(values):
    lower = float(values[:, 0].min())
    upper = float(values[:, 0].max())
    return lower, (upper - lower) or upper or 1.0


def normalize_dynamics(values, lower, span):
    result = np.array(values, dtype=float, copy=True)
    result[..., 0] = np.clip((result[..., 0] - lower) / span, 0, 1)
    result[..., 1:3] /= span
    return result


def breath_dynamics(y, fs, long_pause_seconds, *, peak_method, peak_threshold, details=None):
    activity = analyze_activity(y, fs, ActivityConfig(long_pause_seconds=long_pause_seconds),
                                peak_method=peak_method, peak_threshold=peak_threshold)
    peaks = activity.peaks
    depths = peak_prominences(activity.z, peaks)[0] * activity.signal_span
    amplitude = float(np.median(depths)) if depths.size else 0.0
    boundaries = [(0, 0), *activity.pause_intervals, (len(y), len(y))]
    changes = [[], [], [], []]
    ratios = []
    traces = [[(peaks / fs, depths)], [], [], [], [], []] if details is not None else None
    for (_, start), (stop, _) in zip(boundaries, boundaries[1:]):
        first, last = peaks.searchsorted([start, stop])
        series = peaks[first:last]
        times = series / fs
        intervals = np.diff(times)
        frequency = 60 / intervals
        frequency_times = (times[:-1] + times[1:]) / 2
        gradients = (*_derivatives(depths[first:last], times), *_derivatives(frequency, frequency_times))
        for values, output in zip(gradients, changes):
            output.extend(np.abs(values))
        if traces is not None:
            for idx, source_times in ((1, times), (3, frequency_times)):
                centers = (source_times[:-1] + source_times[1:]) / 2
                traces[idx].append((centers, gradients[idx - 1]))
                traces[idx + 1].append(((centers[:-1] + centers[1:]) / 2, gradients[idx]))

        troughs = [left + np.argmin(activity.z[left:right + 1])
                   for left, right in zip(series, series[1:])]
        for left, peak, right in zip(troughs, series[1:-1], troughs[1:]):
            if left < peak < right:
                ratios.append((peak - left) / (right - peak))
                if traces is not None:
                    traces[5].append((peak / fs, ratios[-1]))

    if details is not None:
        details["dynamics_traces"] = traces
    return [amplitude, *(float(np.percentile(values, 90)) if values else 0.0 for values in changes),
            float(np.median(ratios)) if ratios else 0.0]


# core/features
PCA = "pca"
FEATURES = "features"
SHORT_FEATURES = "short_features"
DYNAMICS_FEATURES = "dynamics_features"
MAO_DEPTH_FEATURES = "mao_depth_features"
CUSTOM_FEATURES = "custom_features"
REFERENCE_FEATURES = "reference_features"
REFERENCE_FULL_FEATURES = "reference_full_features"
REFERENCE_SHORT_FEATURES = "reference_short_features"
REFERENCE_VECTOR_REPRESENTATIONS = (REFERENCE_FULL_FEATURES, REFERENCE_SHORT_FEATURES)
MAO_REPRESENTATIONS = (REFERENCE_FEATURES, *REFERENCE_VECTOR_REPRESENTATIONS)
FEATURE_REPRESENTATIONS = (FEATURES, SHORT_FEATURES, *MAO_REPRESENTATIONS, DYNAMICS_FEATURES, CUSTOM_FEATURES)
REPRESENTATION_TITLES = {
    PCA: "Главные компоненты",
    FEATURES: "Полный вектор признаков",
    SHORT_FEATURES: "Сокращённый вектор признаков",
    DYNAMICS_FEATURES: "Амплитуда и динамика дыхания",
    MAO_DEPTH_FEATURES: "Опорная кривая MAO",
    CUSTOM_FEATURES: "Конструктор вектора признаков",
    REFERENCE_FEATURES: "Опорная кривая и шум",
    REFERENCE_FULL_FEATURES: "Полный вектор · опорная кривая и остаток",
    REFERENCE_SHORT_FEATURES: "Сокращённый вектор · опорная кривая и остаток",
}

DEFAULT_DEPTH_CHANGE_PERCENT = 5.0
MIN_SECONDS = 20.0
SERIES_FEATURE_NAMES = (
    "Максимальная пауза после серии вдохов, с",
    "Последовательность нарастания и снижения глубины вдохов",
)
# Названия признаков в сохранённых моделях и конфигурациях остаются неизменными.
_FEATURE_LABELS = {
    "Период (лог), с": "Логарифм периода",
    "Самая длинная пауза (лог), с": "Логарифм длительности паузы с добавлением единицы",
    "Лаг автокорреляции (лог), с": "Логарифм лага автокорреляции",
    "Доля времени вверху": "Доля отсчётов выше 0,75",
    "Доля времени внизу": "Доля отсчётов ниже 0,25",
    "Частота дыхания, 1/мин": "Частота дыхания, мин⁻¹",
    "Длинных пауз в минуту": "Частота длинных пауз, мин⁻¹",
}


def feature_label(name: str) -> str:
    prefix, sep, key = name.rpartition(" · ")
    return prefix + sep + _FEATURE_LABELS.get(key, key).replace("ед. сигнала", "о. е.")


FEATURE_NAMES = [
    "Частота дыхания, 1/мин", "Период (лог), с", "Разброс периодов", "Разброс амплитуд вдохов",
    "Ширина вдоха, с", "Доля вдоха в цикле", "Доля времени нарастания",
    "Доля тихих участков", "Самая длинная пауза (лог), с", "Пауза в периодах (лог)", "Длинных пауз в минуту",
    "Доля времени вверху", "Доля времени внизу", "Асимметрия", "Эксцесс",
    "Лаг автокорреляции (лог), с", "Регулярность (автокорреляция)",
    "Главная частота, Гц", "Острота спектрального пика", "Доля медленных колебаний", "Доля быстрых колебаний",
    "Разброс огибающей", "Уровень шума",
    *SERIES_FEATURE_NAMES,
]
SHORT_FEATURE_NAMES = [
    "Частота дыхания, 1/мин",
    "Разброс периодов",
    "Разброс амплитуд вдохов",
    "Доля вдоха в цикле",
    "Доля времени нарастания",
    "Доля тихих участков",
    "Самая длинная пауза (лог), с",
    "Длинных пауз в минуту",
    "Регулярность (автокорреляция)",
    "Острота спектрального пика",
    "Уровень шума",
    "Разброс огибающей",
    *SERIES_FEATURE_NAMES,
]
N_FEATURES = len(FEATURE_NAMES)
DYNAMICS_FEATURE_NAMES = [
    "Относительная амплитуда (0–1)",
    "Скорость изменения амплитуды, 1/с",
    "Ускорение изменения амплитуды, 1/с²",
    "Скорость изменения частоты, (дыханий/мин)/с",
    "Ускорение изменения частоты, (дыханий/мин)/с²",
    "Отношение длительности вдоха к выдоху",
]
REFERENCE_FEATURE_NAMES = [
    "Количество пиков", "Ширина вдоха, с", "Частота дыхания, 1/мин", "Амплитуда вдоха, ед. сигнала",
    "Количество пауз", "Количество длинных пауз", "Доля времени внизу", "Доля времени вверху",
    "Уровень шума, ед. сигнала",
    *SERIES_FEATURE_NAMES,
]
REFERENCE_CUTOFF_HZ = 1.5
MAO_DEPTH_FEATURE_NAME = "Типичная глубина вдоха, ед. сигнала"
DEFAULT_MAO_WINDOWS = (0.5, 4.1)
MAO_WINDOW_PRESETS = (DEFAULT_MAO_WINDOWS, (0.3, 2.1), (0.7, 8.1))


def mao_windows_title(windows):
    return " и ".join(f"{seconds:g}".replace(".", ",") for seconds in windows) + " с"

_CACHE: OrderedDict = OrderedDict()
_CACHE_SIZE = 256


def representation_feature_names(representation: str) -> list:
    if representation in (FEATURES, REFERENCE_FULL_FEATURES):
        return list(FEATURE_NAMES)
    if representation in (SHORT_FEATURES, REFERENCE_SHORT_FEATURES):
        return list(SHORT_FEATURE_NAMES)
    if representation == REFERENCE_FEATURES:
        return list(REFERENCE_FEATURE_NAMES)
    if representation == DYNAMICS_FEATURES:
        return list(DYNAMICS_FEATURE_NAMES)
    if representation == MAO_DEPTH_FEATURES:
        return [MAO_DEPTH_FEATURE_NAME]
    if representation == PCA:
        return []
    raise ValueError(f"Неизвестное представление кривой: {representation!r}")


def select_feature_columns(F: np.ndarray, names, available=FEATURE_NAMES) -> np.ndarray:
    selected = list(names) if names is not None else list(available)
    if len(set(selected)) != len(selected):
        raise ValueError("В сохранённом списке признаков модели есть повторяющиеся имена")
    positions = {name: i for i, name in enumerate(available)}
    missing = [name for name in selected if name not in positions]
    if missing:
        raise ValueError("В текущей версии программы отсутствуют признаки, необходимые модели: "
                         + ", ".join(f"«{name}»" for name in missing))
    if F.ndim != 2 or F.shape[1] != len(available):
        raise ValueError(f"Несовпадение состава признаков: вычислено {F.shape[1] if F.ndim == 2 else 0}, "
                         f"ожидается {len(available)}")
    return F[:, [positions[name] for name in selected]]


def breath_features(y: np.ndarray, fs: float, long_pause_seconds: float = LONG_PAUSE_SECONDS, *,
                    peak_method="noise", peak_threshold=None,
                    depth_change_percent=DEFAULT_DEPTH_CHANGE_PERCENT) -> np.ndarray:
    a = analyze_activity(y, fs, ActivityConfig(long_pause_seconds=float(long_pause_seconds)),
                         peak_method=peak_method, peak_threshold=peak_threshold)
    return _activity_vector(a, a.noise, depth_change_percent)


def _depth_arc(depths, depth_change_percent):
    if len(depths) < 5:
        return 0.0
    summit = int(np.argmax(depths))
    if summit < 2 or summit > len(depths) - 3:
        return 0.0
    maximum = depths[summit]
    contrast = maximum - max(depths[0], depths[-1])
    if contrast <= 0:
        return 0.0
    tolerance = depth_change_percent / 100 * maximum
    rising = np.mean(np.diff(depths[:summit + 1]) > tolerance)
    falling = np.mean(np.diff(depths[summit:]) < -tolerance)
    return float(min(rising, falling) * contrast / maximum)


def _series_features(activity, depth_change_percent):
    if not 0 <= depth_change_percent <= 100:
        raise ValueError("Порог изменения глубины должен быть от 0 до 100 %.")
    peaks = activity.peaks
    depths = peak_prominences(activity.z, peaks)[0]
    seconds_per_sample = activity.duration / len(activity.z)
    longest_pause = best_arc = 0.0
    first = 0
    for start, stop in activity.pause_intervals:
        last = int(peaks.searchsorted(start))
        if last - first >= 2:
            longest_pause = max(longest_pause, (stop - start) * seconds_per_sample)
        best_arc = max(best_arc, _depth_arc(depths[first:last], depth_change_percent))
        first = int(peaks.searchsorted(stop))
    return longest_pause, max(best_arc, _depth_arc(depths[first:], depth_change_percent))


def _activity_vector(a, noise: float, depth_change_percent) -> np.ndarray:
    return np.nan_to_num([
        a.episodes_per_minute, np.log(a.period), a.period_cv, a.amplitude_cv,
        a.width, a.width / a.period, a.rise,
        a.quiet_fraction, np.log1p(a.longest_pause), np.log1p(a.longest_pause / a.period),
        a.long_pauses_per_minute,
        float(np.mean(a.z > 0.75)), float(np.mean(a.z < 0.25)), float(skew(a.z)), float(kurtosis(a.z)),
        np.log(a.acf_lag), a.regularity,
        a.main_frequency, a.spectral_sharpness, a.slow, a.fast,
        a.envelope_cv, noise, *_series_features(a, depth_change_percent),
    ], nan=0.0, posinf=0.0, neginf=0.0)


def _mao_components(y, fs, windows):
    short_size, long_size = (max(1, round(seconds * fs)) | 1 for seconds in windows)
    if short_size >= long_size:
        raise ValueError("Длинное окно MAO должно быть больше короткого.")
    short = uniform_filter1d(y, short_size, mode="nearest")
    baseline = uniform_filter1d(y, long_size, mode="nearest")
    return short - baseline, y - short


def mao_peak_depth(y, fs, long_pause_seconds, *, peak_method, peak_threshold, mao_windows):
    reference, _ = _mao_components(y, fs, mao_windows)
    activity = analyze_activity(reference, fs, ActivityConfig(long_pause_seconds=long_pause_seconds),
                                peak_method=peak_method, peak_threshold=peak_threshold)
    depths = peak_prominences(activity.z, activity.peaks)[0]
    return [float(np.median(depths) * activity.signal_span) if depths.size else 0.0]


def reference_vector(y, fs, long_pause_seconds, *, peak_method, mao_windows, peak_threshold=None,
                     depth_change_percent=DEFAULT_DEPTH_CHANGE_PERCENT):
    reference, modulation = _mao_components(y, fs, mao_windows)
    detector_noise = robust_noise(np.diff(y, n=3) / np.sqrt(20))
    a = analyze_activity(reference, fs, ActivityConfig(long_pause_seconds=long_pause_seconds),
                         detector_noise=detector_noise, peak_method=peak_method, peak_threshold=peak_threshold,
                         min_peak_height=3 * detector_noise, detector_source=y)
    span = float(np.ptp(np.percentile(y, [2, 98])))
    return _activity_vector(a, robust_noise(modulation) / (span or 1.0), depth_change_percent)


def reference_features(y: np.ndarray, fs: float, long_pause_seconds: float = LONG_PAUSE_SECONDS, *,
                       peak_method="noise", reference_filter="mao", mao_windows=DEFAULT_MAO_WINDOWS, peak_threshold=None,
                       depth_change_percent=DEFAULT_DEPTH_CHANGE_PERCENT) -> np.ndarray:
    y = np.asarray(y, dtype=float)
    if reference_filter == "butterworth":
        sos = butter(2, min(REFERENCE_CUTOFF_HZ, 0.45 * fs), fs=fs, output="sos")
        reference = sosfiltfilt(sos, y, padlen=min(9, len(y) - 1))
        noise = robust_noise(y - reference)
    else:
        reference, _ = _mao_components(y, fs, mao_windows)
        noise = robust_noise(np.diff(y, n=3) / np.sqrt(20))
    activity = analyze_activity(reference, fs, ActivityConfig(long_pause_seconds=long_pause_seconds),
                                detector_noise=noise, peak_method=peak_method, peak_threshold=peak_threshold,
                                min_peak_height=3 * noise if reference_filter == "mao" else None, detector_source=y)
    typical_peak = 0.0
    if activity.peaks.size:
        prominence = peak_prominences(activity.z, activity.peaks)[0]
        typical_peak = float(np.median(prominence))
    if reference_filter == "mao" and typical_peak:
        smooth = uniform_filter1d(reference, max(1, round(0.3 * fs)), mode="nearest")
        levels = 0.5 + smooth / (typical_peak * activity.signal_span)
    else:
        levels = activity.z / (typical_peak or 1.0)
    return np.array([activity.episodes, activity.width, activity.episodes_per_minute,
                     typical_peak * activity.signal_span, activity.quiet_runs.size, activity.long_pause_count,
                     np.mean(levels < 0.25), np.mean(levels > 0.75), noise, *_series_features(activity, depth_change_percent)])


def feature_matrix(X: np.ndarray, fs: float, feature_names=None, long_pause_seconds: float = LONG_PAUSE_SECONDS,
                   *, representation: str = FEATURES, peak_method="noise", reference_filter="mao", mao_windows=DEFAULT_MAO_WINDOWS, peak_threshold=None,
                   depth_change_percent=DEFAULT_DEPTH_CHANGE_PERCENT) -> np.ndarray:
    X = np.ascontiguousarray(X, dtype=float)
    available = REFERENCE_FEATURE_NAMES if representation == REFERENCE_FEATURES else FEATURE_NAMES
    if representation == DYNAMICS_FEATURES:
        available = DYNAMICS_FEATURE_NAMES
        extractor = breath_dynamics
        options = {}
    elif representation == MAO_DEPTH_FEATURES:
        available = [MAO_DEPTH_FEATURE_NAME]
        extractor = mao_peak_depth
        options = {"mao_windows": mao_windows}
    elif representation == REFERENCE_FEATURES:
        extractor = reference_features
        options = {"reference_filter": reference_filter, "mao_windows": mao_windows}
    elif representation in REFERENCE_VECTOR_REPRESENTATIONS:
        extractor = reference_vector
        options = {"mao_windows": mao_windows}
    else:
        extractor = breath_features
        options = {}
    if representation not in (DYNAMICS_FEATURES, MAO_DEPTH_FEATURES):
        options["depth_change_percent"] = depth_change_percent
    selected = list(feature_names) if feature_names is not None else (
        SHORT_FEATURE_NAMES if representation in (SHORT_FEATURES, REFERENCE_SHORT_FEATURES) else available)
    key = (X.shape, float(fs), float(long_pause_seconds), representation, peak_method, peak_threshold, depth_change_percent, reference_filter, tuple(mao_windows), tuple(selected),
           hashlib.blake2b(X.tobytes(), digest_size=16).hexdigest())
    if key in _CACHE:
        _CACHE.move_to_end(key)
        return _CACHE[key]
    F = np.vstack([extractor(row, fs, long_pause_seconds, peak_method=peak_method,
                             peak_threshold=peak_threshold, **options) for row in X])
    F = select_feature_columns(F, selected, available)
    _CACHE[key] = F
    if len(_CACHE) > _CACHE_SIZE:
        _CACHE.popitem(last=False)
    return F


class BreathFeatures(TransformerMixin, BaseEstimator):
    def __init__(self, fs: float = 10.0, feature_names=None,
                 long_pause_seconds: float = LONG_PAUSE_SECONDS, representation: str = FEATURES,
                 peak_method="noise", reference_filter="mao", mao_windows=DEFAULT_MAO_WINDOWS, peak_threshold=None,
                 depth_change_percent=DEFAULT_DEPTH_CHANGE_PERCENT):
        self.fs = fs
        self.feature_names = list(feature_names) if feature_names is not None else None
        self.long_pause_seconds = long_pause_seconds
        self.representation = representation
        self.peak_method = peak_method
        self.peak_threshold = peak_threshold
        self.depth_change_percent = depth_change_percent
        self.reference_filter = reference_filter
        self.mao_windows = mao_windows

    def _names(self):
        return getattr(self, "feature_names", None)

    def _pause_seconds(self):
        return getattr(self, "long_pause_seconds", LONG_PAUSE_SECONDS)

    def _matrix(self, X, names=None):
        return feature_matrix(X, self.fs, names, self._pause_seconds(),
                              representation=getattr(self, "representation", FEATURES),
                              peak_method=getattr(self, "peak_method", "noise"),
                              peak_threshold=getattr(self, "peak_threshold", None),
                              depth_change_percent=getattr(self, "depth_change_percent", DEFAULT_DEPTH_CHANGE_PERCENT),
                              reference_filter=getattr(self, "reference_filter", "butterworth"),
                              mao_windows=getattr(self, "mao_windows", DEFAULT_MAO_WINDOWS))

    def fit(self, X, y=None):
        self.feature_names_ = self._names() or representation_feature_names(getattr(self, "representation", FEATURES))
        if self.representation == DYNAMICS_FEATURES:
            F = self._matrix(X)
            self.amplitude_min_, self.amplitude_range_ = amplitude_scale(F)
            F = self._normalize_dynamics(F, self.feature_names_)
        else:
            F = self._matrix(X, self.feature_names_)
        self.scaler_ = StandardScaler().fit(F)
        self.n_components_ = F.shape[1]
        return self

    def _normalize_dynamics(self, F, names):
        F = normalize_dynamics(F, self.amplitude_min_, self.amplitude_range_)
        return select_feature_columns(F, names, DYNAMICS_FEATURE_NAMES)

    def unscaled_features(self, X):
        if getattr(self, "_legacy_v6", False):
            return _v6_feature_matrix(X, self.fs, self._names(), self._pause_seconds())
        names = getattr(self, "feature_names_", self._names())
        if getattr(self, "representation", FEATURES) == DYNAMICS_FEATURES:
            return self._normalize_dynamics(self._matrix(X), names)
        return self._matrix(X, names)

    def transform(self, X):
        return self.scaler_.transform(self.unscaled_features(X))


def stretch_curve(v: np.ndarray, factor: float) -> np.ndarray:
    m = len(v)
    s = np.interp(np.arange(int((m - 1) * factor) + 1) / factor, np.arange(m), v)
    return np.resize(s, m) if len(s) < m else s[:m]


def augment_curves(X: np.ndarray, y: np.ndarray, copies: int, seed: int = 0):
    if copies <= 0:
        return X, y
    rng = np.random.default_rng([seed, 0xA6])
    blocks = [X]
    for _ in range(copies):
        out = np.empty_like(X, dtype=float)
        for i, v in enumerate(X):
            v = stretch_curve(np.roll(v, rng.integers(0, len(v))), rng.uniform(0.8, 1.25))
            out[i] = v + rng.normal(0.0, rng.uniform(0.0, 0.12) * (np.ptp(v) or 1.0), len(v))
        blocks.append(out)
    return np.vstack(blocks), np.tile(y, copies + 1)


def resample_curves(X: np.ndarray, fs_from: float, fs_to: float) -> np.ndarray:
    if abs(fs_from - fs_to) < 1e-9:
        return X
    m = X.shape[1]
    n = int(np.floor((m - 1) * fs_to / fs_from)) + 1
    t = np.arange(n) * fs_from / fs_to
    return np.vstack([np.interp(t, np.arange(m), row) for row in X])


# core/feature_vector
VECTOR_SOURCES = (FEATURES, REFERENCE_FULL_FEATURES, REFERENCE_FEATURES, DYNAMICS_FEATURES, MAO_DEPTH_FEATURES)
PEAK_LIMITS = {"noise": (0, 50, 0.5), "span": (0, 100, 1), "local": (0.1, 5, 0.1),
               **{key: option[3] for key, option in EXTRA_PEAK_OPTIONS.items()}}
KIND = "breath-feature-vector"


def feature_title(source, name):
    return f"{REPRESENTATION_TITLES[source]} · {name}"


def make_vector(features, *, peak_method="noise", peak_threshold=None, mao_windows=DEFAULT_MAO_WINDOWS,
                depth_change_percent=DEFAULT_DEPTH_CHANGE_PERCENT):
    if not isinstance(peak_method, str) or peak_method not in PEAK_METHOD_TITLES:
        raise ValueError("Неизвестный метод поиска пиков.")
    if peak_threshold is None:
        peak_threshold = PEAK_THRESHOLD_DEFAULTS[peak_method]
    try:
        threshold = float(peak_threshold)
        depth = float(depth_change_percent)
        short, long = map(float, mao_windows)
    except (TypeError, ValueError):
        raise ValueError("Некорректные числовые настройки вектора.") from None
    lower, upper, _ = PEAK_LIMITS[peak_method]
    if not lower <= threshold <= upper or not 0 <= depth <= 100:
        raise ValueError("Порог поиска пиков или изменения глубины вне допустимого диапазона.")
    if not math.isfinite(long) or not 0.1 <= short < long <= 300:
        raise ValueError("Окна MAO должны быть положительными, короткое окно должно быть меньше длинного.")
    if (round(short * 10) | 1) >= (round(long * 10) | 1):
        raise ValueError("Окна MAO должны различаться после округления до отсчётов при 10 Гц.")
    aliases = {SHORT_FEATURES: FEATURES, REFERENCE_SHORT_FEATURES: REFERENCE_FULL_FEATURES}
    ordered = []
    for source, name in features:
        if not isinstance(source, str) or not isinstance(name, str):
            raise ValueError("Некорректное описание признака.")
        source = aliases.get(source, source)
        if source not in VECTOR_SOURCES or name not in representation_feature_names(source):
            raise ValueError(f"Неизвестный признак: {source} · {name}")
        if (source, name) in ordered:
            raise ValueError(f"Повтор признака: {feature_title(source, name)}")
        ordered.append((source, name))
    if not ordered:
        raise ValueError("Выберите хотя бы один признак.")
    return {"kind": KIND, "version": 1,
            "features": [{"source": source, "name": name} for source, name in ordered],
            "peak_method": peak_method, "peak_threshold": threshold, "mao_windows": [short, long],
            "depth_change_percent": depth}


def validate_vector(config):
    if not isinstance(config, dict) or config.get("kind") != KIND or config.get("version") != 1:
        raise ValueError("Неподдерживаемый формат конфигурации вектора признаков.")
    try:
        return make_vector([(item["source"], item["name"]) for item in config["features"]],
                           peak_method=config["peak_method"], peak_threshold=config["peak_threshold"],
                           mao_windows=config["mao_windows"], depth_change_percent=config["depth_change_percent"])
    except (KeyError, TypeError):
        raise ValueError("В конфигурации вектора отсутствуют обязательные поля.") from None


def load_vector(path):
    return validate_vector(json.loads(Path(path).read_text(encoding="utf-8-sig")))


def save_vector(config, path):
    Path(path).write_text(json.dumps(validate_vector(config), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# core/custom_features
class CustomBreathFeatures(TransformerMixin, BaseEstimator):
    def __init__(self, vector_config, fs=10.0):
        self.vector_config = vector_config
        self.fs = fs

    def fit(self, X, y=None):
        config = validate_vector(self.vector_config)
        groups = {}
        self.feature_names_ = []
        for item in config["features"]:
            source, name = item["source"], item["name"]
            groups.setdefault(source, []).append(name)
            self.feature_names_.append(feature_title(source, name))
        self.extractors_ = {
            source: BreathFeatures(self.fs, names, representation=source, peak_method=config["peak_method"],
                                   peak_threshold=config["peak_threshold"], mao_windows=tuple(config["mao_windows"]),
                                   depth_change_percent=config["depth_change_percent"]).fit(X)
            for source, names in groups.items()
        }
        source_order = [feature_title(source, name) for source, names in groups.items() for name in names]
        self.column_order_ = [source_order.index(name) for name in self.feature_names_]
        self.scaler_ = StandardScaler().fit(self.unscaled_features(X))
        return self

    def unscaled_features(self, X):
        return np.column_stack([step.unscaled_features(X) for step in self.extractors_.values()])[:, self.column_order_]

    def transform(self, X):
        return self.scaler_.transform(self.unscaled_features(X))


# core/pca
class PCAApproximator(TransformerMixin, BaseEstimator):
    def __init__(self, n_components: int = 10, whiten: bool = False):
        self.n_components = n_components
        self.whiten = whiten

    def fit(self, X, y=None):
        X = np.asarray(X, float)
        n = max(1, min(self.n_components, X.shape[0] - 1, X.shape[1]))
        self.scaler_ = StandardScaler().fit(X)
        self.pca_ = SklearnPCA(n_components=n, whiten=self.whiten, svd_solver="full").fit(self.scaler_.transform(X))
        self.n_components_ = n
        return self

    def transform(self, X):
        return self.pca_.transform(self.scaler_.transform(np.asarray(X, float)))

    def inverse_transform(self, Z):
        return self.scaler_.inverse_transform(self.pca_.inverse_transform(np.asarray(Z, float)))

    @property
    def explained_variance_ratio_(self) -> np.ndarray:
        return self.pca_.explained_variance_ratio_


# Форматы 3–6. Прежние пороги и порядок признаков необходимы для старых весов.
_v6_LONG_PAUSE_SECONDS = 3.0


@dataclass
class _v6_ActivityConfig:
    patient_type: str = "adult"
    long_pause_seconds: float = _v6_LONG_PAUSE_SECONDS
    min_episodes: int = 2
    min_signal_to_noise: float = 1.5
    many_episodes_per_minute: float = 100.0
    min_regularity: float = 0.05
    min_spectral_sharpness: float = 0.08

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, value) -> "_v6_ActivityConfig":
        if isinstance(value, cls):
            return value
        raw = vars(value) if isinstance(value, ActivityConfig) else dict(value or {})
        known = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in raw.items() if k in known})


def _v6_default_activity_config(patient_type: str = "adult") -> _v6_ActivityConfig:
    if patient_type == "newborn":
        return _v6_ActivityConfig(patient_type=patient_type, many_episodes_per_minute=140.0)
    return _v6_ActivityConfig(patient_type=patient_type)


@dataclass
class _v6_ActivityAnalysis:
    config: _v6_ActivityConfig
    duration: float
    z: np.ndarray
    peaks: np.ndarray
    quiet: np.ndarray
    quiet_runs: np.ndarray
    pause_intervals: list
    period: float
    period_cv: float
    amplitude_cv: float
    width: float
    rise: float
    acf_lag: float
    regularity: float
    main_frequency: float
    spectral_sharpness: float
    slow: float
    fast: float
    envelope_cv: float
    noise: float
    signal_span: float
    signal_to_noise: float

    @property
    def episodes(self) -> int:
        return int(self.peaks.size)

    @property
    def episodes_per_minute(self) -> float:
        return self.episodes / self.duration * 60

    @property
    def quiet_fraction(self) -> float:
        return float(self.quiet.mean())

    @property
    def longest_pause(self) -> float:
        return float(self.quiet_runs.max()) if self.quiet_runs.size else 0.0

    @property
    def long_pause_count(self) -> int:
        return int(np.sum(self.quiet_runs > self.config.long_pause_seconds))

    @property
    def long_pauses_per_minute(self) -> float:
        return self.long_pause_count / self.duration * 60

    @property
    def long_pause_duration(self) -> float:
        return float(self.quiet_runs[self.quiet_runs > self.config.long_pause_seconds].sum())

    @property
    def absence_reasons(self) -> list:
        c = self.config
        reasons = []
        if self.episodes < c.min_episodes:
            reasons.append(f"достоверных дыхательных эпизодов: {self.episodes} < {c.min_episodes}")
        if self.signal_to_noise < c.min_signal_to_noise:
            reasons.append(f"отношение сигнал/шум: {self.signal_to_noise:.3g} < {c.min_signal_to_noise:.3g}")
        if self.episodes_per_minute > c.many_episodes_per_minute:
            quality = []
            if self.regularity < c.min_regularity:
                quality.append(f"регулярность {self.regularity:.3g} < {c.min_regularity:.3g}")
            if self.spectral_sharpness < c.min_spectral_sharpness:
                quality.append(f"острота спектрального пика {self.spectral_sharpness:.3g} < "
                               f"{c.min_spectral_sharpness:.3g}")
            if quality:
                reasons.append("подозрительно много эпизодов и " + ", ".join(quality))
        return reasons

    @property
    def superclass(self) -> str:
        if self.absence_reasons:
            return ABSENCE
        if self.long_pauses_per_minute > 0:
            return PERIODIC
        return CONTINUOUS

    def diagnostics(self) -> dict:
        return {
            "Эпизоды": self.episodes,
            "Доля тихих участков": self.quiet_fraction,
            "Длинных пауз": self.long_pause_count,
            "Длительность длинных пауз, с": self.long_pause_duration,
            "Самая длинная пауза, с": self.longest_pause,
            "Отношение сигнал/шум": self.signal_to_noise,
            "Регулярность": self.regularity,
            "Острота спектрального пика": self.spectral_sharpness,
        }


def _v6_run_bounds(mask: np.ndarray) -> np.ndarray:
    edges = np.diff(np.concatenate([[0], mask.astype(int), [0]]))
    return np.column_stack([np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)])


def _v6_analyze_activity(y: np.ndarray, fs: float, config: _v6_ActivityConfig = None) -> _v6_ActivityAnalysis:
    config = _v6_ActivityConfig.from_dict(config) if config is not None else _v6_default_activity_config()
    y = np.asarray(y, float)
    y = y[np.isfinite(y)]
    n = y.size
    duration = n / fs
    smooth = uniform_filter1d(y, max(1, int(round(0.3 * fs))), mode="nearest")
    lo, hi = np.percentile(smooth, [2, 98])
    signal_span = float(hi - lo)
    span = signal_span if hi > lo else 1.0
    z = (smooth - lo) / span
    noise_absolute = float(np.std(y - uniform_filter1d(y, max(3, int(round(fs))), mode="nearest")))
    noise = noise_absolute / span
    signal_to_noise = signal_span / max(noise_absolute, np.finfo(float).eps)

    win = max(3, int(round(1.5 * fs)))
    local = maximum_filter1d(z, win, mode="nearest") - minimum_filter1d(z, win, mode="nearest")
    quiet = local < 0.2
    bounds = _v6_run_bounds(quiet)
    quiet_runs = (bounds[:, 1] - bounds[:, 0]) / fs
    pause_intervals = [(int(a), int(b)) for a, b in bounds
                       if (b - a) / fs > config.long_pause_seconds]

    peaks, props = find_peaks(z, prominence=0.3, distance=max(1, int(round(0.4 * fs))))
    if peaks.size >= 2:
        intervals = np.diff(peaks) / fs
        period = float(np.median(intervals))
        period_cv = float(np.std(intervals) / np.mean(intervals))
    else:
        period, period_cv = duration, 0.0
    if peaks.size >= 1:
        prominences = props["prominences"]
        amplitude_cv = float(np.std(prominences) / np.mean(prominences))
        width = float(np.median(peak_widths(z, peaks, rel_height=0.5)[0]) / fs)
    else:
        amplitude_cv, width = 0.0, 0.0

    dz = np.gradient(z) * fs
    threshold = 0.1 / max(period, 1e-6)
    up, down = np.sum(dz > threshold), np.sum(dz < -threshold)
    rise = float(up / (up + down)) if up + down else 0.5

    c = z - z.mean()
    spectrum = np.abs(np.fft.rfft(c)) ** 2
    freqs = np.fft.rfftfreq(n, 1 / fs)
    acf = np.fft.irfft(np.abs(np.fft.rfft(c, 2 * n)) ** 2)[:n]
    acf = acf / acf[0] if acf[0] > 0 else acf
    acf_peaks, _ = find_peaks(acf[: n // 2], height=0.05)
    acf_peaks = acf_peaks[acf_peaks >= max(2, int(0.4 * fs))]
    if acf_peaks.size:
        acf_lag, regularity = acf_peaks[0] / fs, float(acf[acf_peaks[0]])
    else:
        acf_lag, regularity = duration, 0.0

    valid = freqs >= 2.0 / duration
    total = float(spectrum[valid].sum()) or 1.0
    f0 = float(freqs[valid][np.argmax(spectrum[valid])]) if valid.any() else 0.0
    sharpness = float(spectrum[valid & (np.abs(freqs - f0) <= 0.15 * f0 + 1.0 / duration)].sum() / total)
    f_breath = 1.0 / period if peaks.size >= 2 else f0
    slow = float(spectrum[valid & (freqs < 0.5 * f_breath)].sum() / total)
    fast = float(spectrum[valid & (freqs > 2.5 * f_breath)].sum() / total)

    env_win = max(3, int(round(1.5 * min(period, duration / 4) * fs)))
    envelope = maximum_filter1d(z, env_win, mode="nearest") - minimum_filter1d(z, env_win, mode="nearest")
    envelope_cv = float(np.std(envelope) / (np.mean(envelope) or 1.0))
    return _v6_ActivityAnalysis(
        config, duration, z, peaks, quiet, quiet_runs, pause_intervals, period, period_cv,
        amplitude_cv, width, rise, acf_lag, regularity, f0, sharpness, slow, fast,
        envelope_cv, noise, signal_span, signal_to_noise,
    )


def _v6_analyze_activity_matrix(X: np.ndarray, fs: float, config: _v6_ActivityConfig = None) -> list:
    config = _v6_ActivityConfig.from_dict(config) if config is not None else _v6_default_activity_config()
    return [_v6_analyze_activity(row, fs, config) for row in X]


_v6_WAVELET_SCALES = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0)
_v6_FEATURE_NAMES = [
    "Частота дыхания, 1/мин", "Период (лог), с", "Разброс периодов", "Разброс амплитуд вдохов",
    "Ширина вдоха, с", "Доля вдоха в цикле", "Доля времени нарастания",
    "Доля тихих участков", "Самая длинная пауза (лог), с", "Пауза в периодах (лог)", "Длинных пауз в минуту",
    "Доля времени вверху", "Доля времени внизу", "Асимметрия", "Эксцесс",
    "Лаг автокорреляции (лог), с", "Регулярность (автокорреляция)",
    "Главная частота, Гц", "Острота спектрального пика", "Доля медленных колебаний", "Доля быстрых колебаний",
    "Разброс огибающей", "Уровень шума",
] + [f"Вейвлет {s:g} с" for s in _v6_WAVELET_SCALES]
_v6_SHORT_FEATURE_NAMES = [
    "Частота дыхания, 1/мин",
    "Разброс периодов",
    "Разброс амплитуд вдохов",
    "Доля вдоха в цикле",
    "Доля времени нарастания",
    "Доля тихих участков",
    "Самая длинная пауза (лог), с",
    "Длинных пауз в минуту",
    "Регулярность (автокорреляция)",
    "Острота спектрального пика",
    "Уровень шума",
    "Разброс огибающей",
]
_v6_N_FEATURES = len(_v6_FEATURE_NAMES)

_v6_CACHE: OrderedDict = OrderedDict()
_v6_CACHE_SIZE = 256


def _v6_representation_feature_names(representation: str) -> list:
    if representation == FEATURES:
        return list(_v6_FEATURE_NAMES)
    if representation == SHORT_FEATURES:
        return list(_v6_SHORT_FEATURE_NAMES)
    if representation == PCA:
        return []
    raise ValueError(f"Неизвестное представление кривой: {representation!r}")


def _v6_select_feature_columns(F: np.ndarray, names) -> np.ndarray:
    selected = list(names) if names is not None else list(_v6_FEATURE_NAMES)
    if len(set(selected)) != len(selected):
        raise ValueError("В сохранённом списке признаков модели есть повторяющиеся имена")
    positions = {name: i for i, name in enumerate(_v6_FEATURE_NAMES)}
    missing = [name for name in selected if name not in positions]
    if missing:
        raise ValueError("В текущей версии программы отсутствуют признаки, необходимые модели: "
                         + ", ".join(f"«{name}»" for name in missing))
    if F.ndim != 2 or F.shape[1] != len(_v6_FEATURE_NAMES):
        raise ValueError(f"Несовпадение состава признаков: вычислено {F.shape[1] if F.ndim == 2 else 0}, "
                         f"ожидается {len(_v6_FEATURE_NAMES)}")
    return F[:, [positions[name] for name in selected]]


def _v6_ricker(sigma: float, fs: float) -> np.ndarray:
    half = int(np.ceil(4 * sigma * fs))
    t = np.arange(-half, half + 1) / fs
    w = (1 - (t / sigma) ** 2) * np.exp(-0.5 * (t / sigma) ** 2)
    return w / np.sqrt(np.sum(w ** 2))


def _v6_breath_features(y: np.ndarray, fs: float, long_pause_seconds: float = _v6_LONG_PAUSE_SECONDS) -> np.ndarray:
    a = _v6_analyze_activity(y, fs)
    a.config.long_pause_seconds = float(long_pause_seconds)
    c = a.z - a.z.mean()
    energies = []
    for scale in _v6_WAVELET_SCALES:
        w = _v6_ricker(scale, fs)
        energies.append(float(np.mean(np.convolve(c, w, mode="valid") ** 2)) if w.size < len(c) else 0.0)
    e_total = sum(energies) or 1.0
    return np.nan_to_num([
        a.episodes_per_minute, np.log(a.period), a.period_cv, a.amplitude_cv,
        a.width, a.width / a.period, a.rise,
        a.quiet_fraction, np.log1p(a.longest_pause), np.log1p(a.longest_pause / a.period),
        a.long_pauses_per_minute,
        float(np.mean(a.z > 0.75)), float(np.mean(a.z < 0.25)), float(skew(a.z)), float(kurtosis(a.z)),
        np.log(a.acf_lag), a.regularity,
        a.main_frequency, a.spectral_sharpness, a.slow, a.fast,
        a.envelope_cv, a.noise,
    ] + [e / e_total for e in energies], nan=0.0, posinf=0.0, neginf=0.0)


def _v6_feature_matrix(X: np.ndarray, fs: float, feature_names=None,
                   long_pause_seconds: float = _v6_LONG_PAUSE_SECONDS) -> np.ndarray:
    X = np.ascontiguousarray(X, dtype=float)
    selected = list(feature_names) if feature_names is not None else list(_v6_FEATURE_NAMES)
    key = (X.shape, float(fs), float(long_pause_seconds), tuple(selected),
           hashlib.blake2b(X.tobytes(), digest_size=16).hexdigest())
    if key in _v6_CACHE:
        _v6_CACHE.move_to_end(key)
        return _v6_CACHE[key]
    F = np.vstack([_v6_breath_features(row, fs, long_pause_seconds) for row in X])
    F = _v6_select_feature_columns(F, selected)
    _v6_CACHE[key] = F
    if len(_v6_CACHE) > _v6_CACHE_SIZE:
        _v6_CACHE.popitem(last=False)
    return F


