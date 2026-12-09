# 2024.03.02_time_14_45_36__1_1_400_5.000000/stats.csv

Исходных кадров: 296. Частота кадров: 11 Гц. От первого до последнего кадра: 26.818 с.

## Исходная запись

### PCA → MLP

- Тип дыхания: Не определено
- Основание: Модели требуется 59.9 с входного сигнала.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–26.818 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_45_36__1_1_400_5.000000/stats.csv frames=296 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=26.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=207
looped_playback=false
class=undetermined confidence=0 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=breathclf_insufficient_signal
interval_start_s=0.000 interval_end_s=26.818 signal_samples=296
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
- Интервал анализа: 0.000–26.818 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_45_36__1_1_400_5.000000/stats.csv frames=296 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=26.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=207
looped_playback=false
class=undetermined confidence=0 algorithm=spectral-temporal-welch-1.1.0 reason=spectral_insufficient_signal
interval_start_s=0.000 interval_end_s=26.818 signal_samples=296
input_samples=296
min_window_s=30.0
```

### Дыхательные циклы (MAD)

- Тип дыхания: Тахипноэ
- Основание: Подтверждённых циклов: 23. Медианная ЧД 60.0 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 95.0%
- Интервал анализа: 0.000–26.818 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_45_36__1_1_400_5.000000/stats.csv frames=296 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=26.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=207
looped_playback=false
class=tachypnea confidence=0.95 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_rate_above_limit
interval_start_s=0.000 interval_end_s=26.818 signal_samples=296
input_samples=296
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=25
complete_cycles=23
reference_amplitude=2115.9346905421444
amplitude_threshold=317.39020358132166
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=60.0
period_relative_iqr=0.13636363636363624
```

## Повторение до 60 с

### PCA → MLP

- Тип дыхания: Апноэ центральное
- Основание: MLP выбрала класс с наибольшей оценкой после PCA. Оценки модели: Апноэ центральное 59.8%, Апноэ обструктивное 32.7%, Тахипноэ 5.8%.
- Оценка уверенности алгоритма: 59.8%
- Интервал анализа: 0.009–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_45_36__1_1_400_5.000000/stats.csv frames=296 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=26.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=207
looped_playback=true original_frames=296 playback_frames=660 repeated_frames=364
class=central_apnea confidence=0.598157 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=experimental_model_not_clinically_validated
interval_start_s=0.009 interval_end_s=59.909 signal_samples=660
model_method=mlp_tanh
model_patient_type=newborn
model_window_samples=600
model_sample_rate_hz=10.0
model_window_s=59.9
probability.obstructive_apnea=0.32705521823741646
probability.reflex_apnea=7.968792491432518e-05
probability.mixed_apnea=7.63111418393027e-07
probability.central_apnea=0.5981567151405663
probability.bradypnea=0.007394896594275015
probability.gasping=0.0060613832426788744
probability.dyspnea=0.0001577900807062878
probability.restrictive=0.001300172776946916
probability.periodic=0.0008426424881606104
probability.tachypnea=0.05820193037480609
probability.eupnea=0.0007488000281108431
```

### Welch/FFT

- Тип дыхания: Периодическое дыхание
- Основание: Медленная модуляция и изменчивость RMS-огибающей достигли порогов.
- Оценка уверенности алгоритма: 80.1%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_45_36__1_1_400_5.000000/stats.csv frames=296 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=26.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=207
looped_playback=true original_frames=296 playback_frames=660 repeated_frames=364
class=periodic confidence=0.801272 algorithm=spectral-temporal-welch-1.1.0 reason=experimental_spectral_classifier
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
min_window_s=30.0
analyzed_samples=660
detrended_range=4549.250625361131
energy_floor=1.0093061129805613e-12
rms_reference=1655.0437982621208
respiratory_power=314801551.1134033
wider_band_power=679875598.8852628
gasping_bursts=3
gasping_inactive_fraction=0.028787878787878807
gasping_longest_gap_s=0.7272727272727273
gasping_crest_factor=2.464941077528519
gasping_median_burst_s=23.545454545454547
peak_frequency_hz=0.9666666666666667
respiratory_rate_bpm=58.0
spectral_quality=0.4630281651960418
peak_concentration=0.2896795892492309
longest_pause_s=0.0
modulation_score=0.8106750191045956
envelope_cv=0.3376784267262583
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
- Основание: Подтверждённых циклов: 52. Медианная ЧД 58.667 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 95.0%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_45_36__1_1_400_5.000000/stats.csv frames=296 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=26.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=207
looped_playback=true original_frames=296 playback_frames=660 repeated_frames=364
class=tachypnea confidence=0.95 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_rate_above_limit
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=57
complete_cycles=52
reference_amplitude=2115.9346905421444
amplitude_threshold=317.39020358132166
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=58.667
period_relative_iqr=0.13333333333333322
```
