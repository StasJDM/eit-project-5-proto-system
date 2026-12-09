# 2024.03.02_time_14_44_50__1_1_400_5.000000/stats.csv

Исходных кадров: 90. Частота кадров: 11 Гц. От первого до последнего кадра: 8.091 с.

## Исходная запись

### PCA → MLP

- Тип дыхания: Не определено
- Основание: Модели требуется 59.9 с входного сигнала.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–8.091 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_44_50__1_1_400_5.000000/stats.csv frames=90 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=8.091
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=false
class=undetermined confidence=0 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=breathclf_insufficient_signal
interval_start_s=0.000 interval_end_s=8.091 signal_samples=90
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
- Интервал анализа: 0.000–8.091 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_44_50__1_1_400_5.000000/stats.csv frames=90 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=8.091
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=false
class=undetermined confidence=0 algorithm=spectral-temporal-welch-1.1.0 reason=spectral_insufficient_signal
interval_start_s=0.000 interval_end_s=8.091 signal_samples=90
input_samples=90
min_window_s=30.0
```

### Дыхательные циклы (MAD)

- Тип дыхания: Тахипноэ
- Основание: Подтверждённых циклов: 6. Медианная ЧД 60.0 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 79.0%
- Интервал анализа: 0.000–8.091 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_44_50__1_1_400_5.000000/stats.csv frames=90 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=8.091
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=false
class=tachypnea confidence=0.79 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_rate_above_limit
interval_start_s=0.000 interval_end_s=8.091 signal_samples=90
input_samples=90
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=6
complete_cycles=6
reference_amplitude=2064.995545462445
amplitude_threshold=309.7493318193668
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=60.0
period_relative_iqr=0.2272727272727273
```

## Повторение до 60 с

### PCA → MLP

- Тип дыхания: Брадипноэ
- Основание: MLP выбрала класс с наибольшей оценкой после PCA. Оценки модели: Брадипноэ 63.6%, Апноэ центральное 36.4%, Эупноэ 0.0%.
- Оценка уверенности алгоритма: 63.6%
- Интервал анализа: 0.009–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_44_50__1_1_400_5.000000/stats.csv frames=90 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=8.091
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=true original_frames=90 playback_frames=660 repeated_frames=570
class=bradypnea confidence=0.636461 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=experimental_model_not_clinically_validated
interval_start_s=0.009 interval_end_s=59.909 signal_samples=660
model_method=mlp_tanh
model_patient_type=newborn
model_window_samples=600
model_sample_rate_hz=10.0
model_window_s=59.9
probability.obstructive_apnea=8.247968699108281e-06
probability.reflex_apnea=7.321374410158859e-07
probability.mixed_apnea=1.2496916557670275e-09
probability.central_apnea=0.3635106512226212
probability.bradypnea=0.6364612074647588
probability.gasping=4.191938521622053e-06
probability.dyspnea=4.250623648248517e-09
probability.restrictive=5.47999199104162e-07
probability.periodic=1.564752999460659e-06
probability.tachypnea=1.981158075043118e-06
probability.eupnea=1.0869857369454718e-05
```

### Welch/FFT

- Тип дыхания: Брадипноэ
- Основание: Спектральный пик соответствует ЧД 7.0 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 79.7%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_44_50__1_1_400_5.000000/stats.csv frames=90 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=8.091
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=true original_frames=90 playback_frames=660 repeated_frames=570
class=bradypnea confidence=0.797075 algorithm=spectral-temporal-welch-1.1.0 reason=experimental_spectral_classifier
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
min_window_s=30.0
analyzed_samples=660
detrended_range=7743.675665138162
energy_floor=1.2157880130549942e-12
rms_reference=2507.6428553783717
respiratory_power=1545020218.0909681
wider_band_power=1592552988.2116263
gasping_bursts=8
gasping_inactive_fraction=0.203030303030303
gasping_longest_gap_s=1.8181818181818181
gasping_crest_factor=2.4944099771975257
gasping_median_burst_s=6.454545454545454
peak_frequency_hz=0.11666666666666667
respiratory_rate_bpm=7.0
spectral_quality=0.9701530997885128
peak_concentration=0.5515552097085626
longest_pause_s=0.0
modulation_score=0.0026873175425989556
envelope_cv=0.4467626641306147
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
- Основание: Разброс длительностей циклов выше порога. Медианная ЧД 57.391 в мин.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_44_50__1_1_400_5.000000/stats.csv frames=90 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=8.091
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=true original_frames=90 playback_frames=660 repeated_frames=570
class=undetermined confidence=0 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_irregular_periods
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=50
complete_cycles=50
reference_amplitude=2549.0156417538346
amplitude_threshold=382.35234626307516
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=57.391
period_relative_iqr=0.4782608695652174
```
