# 2024.03.02_time_14_51_33__1_1_400_5.000000/stats.csv

Исходных кадров: 301. Частота кадров: 11 Гц. От первого до последнего кадра: 27.273 с.

## Исходная запись

### PCA → MLP

- Тип дыхания: Не определено
- Основание: Модели требуется 59.9 с входного сигнала.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–27.273 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_51_33__1_1_400_5.000000/stats.csv frames=301 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=27.273
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=false
class=undetermined confidence=0 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=breathclf_insufficient_signal
interval_start_s=0.000 interval_end_s=27.273 signal_samples=301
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
- Интервал анализа: 0.000–27.273 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_51_33__1_1_400_5.000000/stats.csv frames=301 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=27.273
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=false
class=undetermined confidence=0 algorithm=spectral-temporal-welch-1.1.0 reason=spectral_insufficient_signal
interval_start_s=0.000 interval_end_s=27.273 signal_samples=301
input_samples=301
min_window_s=30.0
```

### Дыхательные циклы (MAD)

- Тип дыхания: Тахипноэ
- Основание: Подтверждённых циклов: 20. Медианная ЧД 48.0 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 95.0%
- Интервал анализа: 0.000–27.273 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_51_33__1_1_400_5.000000/stats.csv frames=301 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=27.273
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=false
class=tachypnea confidence=0.95 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_rate_above_limit
interval_start_s=0.000 interval_end_s=27.273 signal_samples=301
input_samples=301
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=20
complete_cycles=20
reference_amplitude=6732.531976267081
amplitude_threshold=1009.879796440062
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=48.0
period_relative_iqr=0.15454545454545449
```

## Повторение до 60 с

### PCA → MLP

- Тип дыхания: Апноэ смешанное
- Основание: MLP выбрала класс с наибольшей оценкой после PCA. Оценки модели: Апноэ смешанное 93.9%, Апноэ рефлекторное 5.4%, Эупноэ 0.4%.
- Оценка уверенности алгоритма: 93.9%
- Интервал анализа: 0.009–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_51_33__1_1_400_5.000000/stats.csv frames=301 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=27.273
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=true original_frames=301 playback_frames=660 repeated_frames=359
class=mixed_apnea confidence=0.939023 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=experimental_model_not_clinically_validated
interval_start_s=0.009 interval_end_s=59.909 signal_samples=660
model_method=mlp_tanh
model_patient_type=newborn
model_window_samples=600
model_sample_rate_hz=10.0
model_window_s=59.9
probability.obstructive_apnea=0.0002524216222055936
probability.reflex_apnea=0.05375949545214738
probability.mixed_apnea=0.939022829177662
probability.central_apnea=4.2239053064269484e-05
probability.bradypnea=0.00011872310988766739
probability.gasping=0.0002801707777268573
probability.dyspnea=0.0009015395638950288
probability.restrictive=0.00014014458748176398
probability.periodic=0.0007757159010489493
probability.tachypnea=0.00029958804092209464
probability.eupnea=0.004407132713958625
```

### Welch/FFT

- Тип дыхания: Диспноэ
- Основание: Энергия дыхательного диапазона достаточна, концентрация возле пика ниже порога.
- Оценка уверенности алгоритма: 60.8%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_51_33__1_1_400_5.000000/stats.csv frames=301 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=27.273
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=true original_frames=301 playback_frames=660 repeated_frames=359
class=dyspnea confidence=0.607934 algorithm=spectral-temporal-welch-1.1.0 reason=experimental_spectral_classifier
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
min_window_s=30.0
analyzed_samples=660
detrended_range=8154.325555715407
energy_floor=1.5717300509023222e-12
rms_reference=2868.162442664626
respiratory_power=2078323328.1705961
wider_band_power=2229597009.750557
gasping_bursts=1
gasping_inactive_fraction=0.00303030303030305
gasping_longest_gap_s=0.18181818181818182
gasping_crest_factor=2.2630325708898087
gasping_median_burst_s=59.81818181818182
peak_frequency_hz=0.8333333333333334
respiratory_rate_bpm=50.0
spectral_quality=0.9321520073276
peak_concentration=0.34311172937475654
longest_pause_s=0.0
modulation_score=0.4123470590583124
envelope_cv=0.18860123234538684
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

- Тип дыхания: Тахипноэ
- Основание: Подтверждённых циклов: 44. Медианная ЧД 47.143 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 95.0%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_51_33__1_1_400_5.000000/stats.csv frames=301 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=27.273
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=true original_frames=301 playback_frames=660 repeated_frames=359
class=tachypnea confidence=0.95 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_rate_above_limit
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=44
complete_cycles=44
reference_amplitude=6699.367973357085
amplitude_threshold=1004.9051960035628
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=47.143
period_relative_iqr=0.1785714285714286
```
