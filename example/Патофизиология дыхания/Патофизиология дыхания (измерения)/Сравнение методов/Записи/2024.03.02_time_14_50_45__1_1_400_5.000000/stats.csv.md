# 2024.03.02_time_14_50_45__1_1_400_5.000000/stats.csv

Исходных кадров: 94. Частота кадров: 11 Гц. От первого до последнего кадра: 8.455 с.

## Исходная запись

### PCA → MLP

- Тип дыхания: Не определено
- Основание: Модели требуется 59.9 с входного сигнала.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–8.455 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_50_45__1_1_400_5.000000/stats.csv frames=94 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=8.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=204
looped_playback=false
class=undetermined confidence=0 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=breathclf_insufficient_signal
interval_start_s=0.000 interval_end_s=8.455 signal_samples=94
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
- Интервал анализа: 0.000–8.455 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_50_45__1_1_400_5.000000/stats.csv frames=94 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=8.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=204
looped_playback=false
class=undetermined confidence=0 algorithm=spectral-temporal-welch-1.1.0 reason=spectral_insufficient_signal
interval_start_s=0.000 interval_end_s=8.455 signal_samples=94
input_samples=94
min_window_s=30.0
```

### Дыхательные циклы (MAD)

- Тип дыхания: Не определено
- Основание: Разброс длительностей циклов выше порога. Медианная ЧД 26.4 в мин.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–8.455 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_50_45__1_1_400_5.000000/stats.csv frames=94 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=8.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=204
looped_playback=false
class=undetermined confidence=0 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_irregular_periods
interval_start_s=0.000 interval_end_s=8.455 signal_samples=94
input_samples=94
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=5
complete_cycles=3
reference_amplitude=1837.4165589197764
amplitude_threshold=275.61248383796647
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=26.4
period_relative_iqr=0.4199999999999999
```

## Повторение до 60 с

### PCA → MLP

- Тип дыхания: Апноэ центральное
- Основание: MLP выбрала класс с наибольшей оценкой после PCA. Оценки модели: Апноэ центральное 35.0%, Апноэ обструктивное 22.1%, Периодическое дыхание 20.7%.
- Оценка уверенности алгоритма: 35.0%
- Интервал анализа: 0.009–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_50_45__1_1_400_5.000000/stats.csv frames=94 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=8.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=204
looped_playback=true original_frames=94 playback_frames=660 repeated_frames=566
class=central_apnea confidence=0.349944 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=experimental_model_not_clinically_validated
interval_start_s=0.009 interval_end_s=59.909 signal_samples=660
model_method=mlp_tanh
model_patient_type=newborn
model_window_samples=600
model_sample_rate_hz=10.0
model_window_s=59.9
probability.obstructive_apnea=0.22127623110049618
probability.reflex_apnea=0.008040047454065169
probability.mixed_apnea=0.00017657569146098078
probability.central_apnea=0.3499438867928529
probability.bradypnea=0.11859547005229024
probability.gasping=0.02271609928463017
probability.dyspnea=0.005980357793491706
probability.restrictive=0.03790696784561446
probability.periodic=0.20701938488928806
probability.tachypnea=0.020730188308035618
probability.eupnea=0.007614790787774508
```

### Welch/FFT

- Тип дыхания: Брадипноэ
- Основание: Спектральный пик соответствует ЧД 7.0 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 85.9%
- Интервал анализа: -0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_50_45__1_1_400_5.000000/stats.csv frames=94 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=8.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=204
looped_playback=true original_frames=94 playback_frames=660 repeated_frames=566
class=bradypnea confidence=0.859077 algorithm=spectral-temporal-welch-1.1.0 reason=experimental_spectral_classifier
interval_start_s=-0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
min_window_s=30.0
analyzed_samples=660
detrended_range=12165.461526072471
energy_floor=3.29366692259504e-12
rms_reference=4924.272916048082
respiratory_power=5496593897.252056
wider_band_power=5565316349.381433
gasping_bursts=8
gasping_inactive_fraction=0.06818181818181823
gasping_longest_gap_s=0.6363636363636364
gasping_crest_factor=1.9250543355863492
gasping_median_burst_s=7.636363636363637
peak_frequency_hz=0.11666666666666667
respiratory_rate_bpm=7.0
spectral_quality=0.9876516539554818
peak_concentration=0.7187048540980653
longest_pause_s=0.0
modulation_score=0.0032390399666892126
envelope_cv=0.36203094731475854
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
- Основание: Разброс длительностей циклов выше порога. Медианная ЧД 26.4 в мин.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: -0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_50_45__1_1_400_5.000000/stats.csv frames=94 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=8.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=204
looped_playback=true original_frames=94 playback_frames=660 repeated_frames=566
class=undetermined confidence=0 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_irregular_periods
interval_start_s=-0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=41
complete_cycles=21
reference_amplitude=2158.3649316066612
amplitude_threshold=323.7547397409992
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=26.4
period_relative_iqr=0.7599999999999999
```
