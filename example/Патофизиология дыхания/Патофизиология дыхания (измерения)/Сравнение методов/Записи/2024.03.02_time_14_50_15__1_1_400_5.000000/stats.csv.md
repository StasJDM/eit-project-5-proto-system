# 2024.03.02_time_14_50_15__1_1_400_5.000000/stats.csv

Исходных кадров: 41. Частота кадров: 11 Гц. От первого до последнего кадра: 3.636 с.

## Исходная запись

### PCA → MLP

- Тип дыхания: Не определено
- Основание: Модели требуется 59.9 с входного сигнала.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–3.636 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_50_15__1_1_400_5.000000/stats.csv frames=41 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=3.636
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=203
looped_playback=false
class=undetermined confidence=0 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=breathclf_insufficient_signal
interval_start_s=0.000 interval_end_s=3.636 signal_samples=41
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
- Интервал анализа: 0.000–3.636 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_50_15__1_1_400_5.000000/stats.csv frames=41 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=3.636
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=203
looped_playback=false
class=undetermined confidence=0 algorithm=spectral-temporal-welch-1.1.0 reason=spectral_insufficient_signal
interval_start_s=0.000 interval_end_s=3.636 signal_samples=41
input_samples=41
min_window_s=30.0
```

### Дыхательные циклы (MAD)

- Тип дыхания: Не определено
- Основание: Подтверждённых циклов: 1. Для оценки ЧД требуется не менее 3.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–3.636 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_50_15__1_1_400_5.000000/stats.csv frames=41 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=3.636
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=203
looped_playback=false
class=undetermined confidence=0 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_too_few_complete_cycles
interval_start_s=0.000 interval_end_s=3.636 signal_samples=41
input_samples=41
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=1
complete_cycles=1
reference_amplitude=3171.225207964503
amplitude_threshold=475.6837811946755
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
```

## Повторение до 60 с

### PCA → MLP

- Тип дыхания: Апноэ центральное
- Основание: MLP выбрала класс с наибольшей оценкой после PCA. Оценки модели: Апноэ центральное 89.9%, Брадипноэ 7.7%, Апноэ обструктивное 1.3%.
- Оценка уверенности алгоритма: 89.9%
- Интервал анализа: 0.009–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_50_15__1_1_400_5.000000/stats.csv frames=41 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=3.636
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=203
looped_playback=true original_frames=41 playback_frames=660 repeated_frames=619
class=central_apnea confidence=0.899114 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=experimental_model_not_clinically_validated
interval_start_s=0.009 interval_end_s=59.909 signal_samples=660
model_method=mlp_tanh
model_patient_type=newborn
model_window_samples=600
model_sample_rate_hz=10.0
model_window_s=59.9
probability.obstructive_apnea=0.012860676670342415
probability.reflex_apnea=0.0001413741109958904
probability.mixed_apnea=9.664365800513938e-06
probability.central_apnea=0.8991141169623015
probability.bradypnea=0.07712402158515881
probability.gasping=0.0004781236910324051
probability.dyspnea=0.00012085150434541097
probability.restrictive=0.004852142444242014
probability.periodic=0.002505444052635686
probability.tachypnea=0.0014587370218114878
probability.eupnea=0.0013348475913339717
```

### Welch/FFT

- Тип дыхания: Эупноэ
- Основание: Спектральный пик соответствует ЧД 16.0 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 87.0%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_50_15__1_1_400_5.000000/stats.csv frames=41 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=3.636
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=203
looped_playback=true original_frames=41 playback_frames=660 repeated_frames=619
class=eupnea confidence=0.870481 algorithm=spectral-temporal-welch-1.1.0 reason=experimental_spectral_classifier
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
min_window_s=30.0
analyzed_samples=660
detrended_range=10344.75141174215
energy_floor=2.4462216764436004e-12
rms_reference=4549.400542396887
respiratory_power=4884637142.4237585
wider_band_power=4977530829.968084
gasping_bursts=1
gasping_inactive_fraction=0.0
gasping_longest_gap_s=0.0
gasping_crest_factor=1.7173430135281829
gasping_median_burst_s=60.0
peak_frequency_hz=0.26666666666666666
respiratory_rate_bpm=16.0
spectral_quality=0.9813373958459396
peak_concentration=0.7548957345187282
longest_pause_s=0.0
modulation_score=0.08808476236802042
envelope_cv=0.20217011544543692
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

- Тип дыхания: Не определено
- Основание: Разброс длительностей циклов выше порога. Медианная ЧД 38.824 в мин.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_50_15__1_1_400_5.000000/stats.csv frames=41 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=3.636
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=203
looped_playback=true original_frames=41 playback_frames=660 repeated_frames=619
class=undetermined confidence=0 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_irregular_periods
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=31
complete_cycles=31
reference_amplitude=3171.225207964503
amplitude_threshold=475.6837811946755
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=38.824
period_relative_iqr=0.41176470588235287
```
