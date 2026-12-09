# 2024.03.02_time_14_48_38__1_1_400_5.000000/stats.csv

Исходных кадров: 56. Частота кадров: 11 Гц. От первого до последнего кадра: 5.000 с.

## Исходная запись

### PCA → MLP

- Тип дыхания: Не определено
- Основание: Модели требуется 59.9 с входного сигнала.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–5.000 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_48_38__1_1_400_5.000000/stats.csv frames=56 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=5.000
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=204
looped_playback=false
class=undetermined confidence=0 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=breathclf_insufficient_signal
interval_start_s=0.000 interval_end_s=5.000 signal_samples=56
model_method=mlp_tanh
model_patient_type=newborn
model_window_samples=600
model_sample_rate_hz=10.0
model_window_s=59.9
```

### Welch/FFT

- Тип дыхания: Не определено
- Основание: Welch/FFT требуется не менее 30 с.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–5.000 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_48_38__1_1_400_5.000000/stats.csv frames=56 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=5.000
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=204
looped_playback=false
class=undetermined confidence=0 algorithm=spectral-temporal-welch-1.1.0 reason=spectral_insufficient_signal
interval_start_s=0.000 interval_end_s=5.000 signal_samples=56
input_samples=56
min_window_s=30.0
```

### Дыхательные циклы (MAD)

- Тип дыхания: Не определено
- Основание: Подтверждённых циклов: 2. Для оценки ЧД требуется не менее 3.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–5.000 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_48_38__1_1_400_5.000000/stats.csv frames=56 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=5.000
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=204
looped_playback=false
class=undetermined confidence=0 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_too_few_complete_cycles
interval_start_s=0.000 interval_end_s=5.000 signal_samples=56
input_samples=56
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=3
complete_cycles=2
reference_amplitude=575.9892915603864
amplitude_threshold=86.39839373405796
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
```

## Повторение до 60 с

### PCA → MLP

- Тип дыхания: Апноэ смешанное
- Основание: MLP выбрала класс с наибольшей оценкой после PCA. Оценки модели: Апноэ смешанное 89.9%, Апноэ рефлекторное 6.4%, Диспноэ 1.6%.
- Оценка уверенности алгоритма: 89.9%
- Интервал анализа: 0.009–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_48_38__1_1_400_5.000000/stats.csv frames=56 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=5.000
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=204
looped_playback=true original_frames=56 playback_frames=660 repeated_frames=604
class=mixed_apnea confidence=0.899177 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=experimental_model_not_clinically_validated
interval_start_s=0.009 interval_end_s=59.909 signal_samples=660
model_method=mlp_tanh
model_patient_type=newborn
model_window_samples=600
model_sample_rate_hz=10.0
model_window_s=59.9
probability.obstructive_apnea=0.0007495048760770787
probability.reflex_apnea=0.06381854883046482
probability.mixed_apnea=0.8991772941525573
probability.central_apnea=0.00013238855711266963
probability.bradypnea=0.0005877800836259666
probability.gasping=0.00613565006874334
probability.dyspnea=0.0160781060913091
probability.restrictive=0.0006431605150340754
probability.periodic=0.0020756046253601963
probability.tachypnea=0.0016381318947941063
probability.eupnea=0.008963830304921223
```

### Welch/FFT

- Тип дыхания: Эупноэ
- Основание: Спектральный пик соответствует ЧД 12.0 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 81.5%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_48_38__1_1_400_5.000000/stats.csv frames=56 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=5.000
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=204
looped_playback=true original_frames=56 playback_frames=660 repeated_frames=604
class=eupnea confidence=0.815027 algorithm=spectral-temporal-welch-1.1.0 reason=experimental_spectral_classifier
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
min_window_s=30.0
analyzed_samples=660
detrended_range=13278.560371576845
energy_floor=2.4731078247087804e-12
rms_reference=5654.100924601562
respiratory_power=6386115974.417003
wider_band_power=6489870285.273247
gasping_bursts=12
gasping_inactive_fraction=0.10909090909090913
gasping_longest_gap_s=0.9090909090909091
gasping_crest_factor=1.8745286601553686
gasping_median_burst_s=4.636363636363637
peak_frequency_hz=0.2
respiratory_rate_bpm=12.0
spectral_quality=0.9840128837256297
peak_concentration=0.7092129576553929
longest_pause_s=0.0
modulation_score=0.002748917494726635
envelope_cv=0.3664270872521397
gasping_score=0.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
apnea_pause_limit_s=10.0
periodic_modulation_min=0.45
periodic_envelope_cv_min=0.3
dyspnea_quality_min=0.65
dyspnea_concentration_limit=0.45
spectral_quality_min=0.45
peak_concentration_min=0.35
```

### Дыхательные циклы (MAD)

- Тип дыхания: Эупноэ
- Основание: Подтверждённых циклов: 23. Медианная ЧД 23.571 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 95.0%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_48_38__1_1_400_5.000000/stats.csv frames=56 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=5.000
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=204
looped_playback=true original_frames=56 playback_frames=660 repeated_frames=604
class=eupnea confidence=0.95 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_regular_rate_in_range
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=35
complete_cycles=23
reference_amplitude=3261.7401936544384
amplitude_threshold=489.2610290481657
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=23.571
period_relative_iqr=0.23214285714285712
```
