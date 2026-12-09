# 2024.03.02_time_14_56_59__1_1_400_5.000000/stats.csv

Исходных кадров: 116. Частота кадров: 11 Гц. От первого до последнего кадра: 10.455 с.

## Исходная запись

### PCA → MLP

- Тип дыхания: Не определено
- Основание: Модели требуется 59.9 с входного сигнала.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–10.455 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_56_59__1_1_400_5.000000/stats.csv frames=116 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=10.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=false
class=undetermined confidence=0 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=breathclf_insufficient_signal
interval_start_s=0.000 interval_end_s=10.455 signal_samples=116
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
- Интервал анализа: 0.000–10.455 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_56_59__1_1_400_5.000000/stats.csv frames=116 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=10.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=false
class=undetermined confidence=0 algorithm=spectral-temporal-welch-1.1.0 reason=spectral_insufficient_signal
interval_start_s=0.000 interval_end_s=10.455 signal_samples=116
input_samples=116
min_window_s=30.0
```

### Дыхательные циклы (MAD)

- Тип дыхания: Тахипноэ
- Основание: Подтверждённых циклов: 6. Медианная ЧД 53.878 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 79.0%
- Интервал анализа: 0.000–10.455 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_56_59__1_1_400_5.000000/stats.csv frames=116 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=10.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=false
class=tachypnea confidence=0.79 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_rate_above_limit
interval_start_s=0.000 interval_end_s=10.455 signal_samples=116
input_samples=116
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=8
complete_cycles=6
reference_amplitude=4717.722882150489
amplitude_threshold=707.6584323225733
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=53.878
period_relative_iqr=0.10204081632653071
```

## Повторение до 60 с

### PCA → MLP

- Тип дыхания: Апноэ смешанное
- Основание: MLP выбрала класс с наибольшей оценкой после PCA. Оценки модели: Апноэ смешанное 87.8%, Апноэ рефлекторное 9.8%, Диспноэ 1.0%.
- Оценка уверенности алгоритма: 87.8%
- Интервал анализа: 0.009–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_56_59__1_1_400_5.000000/stats.csv frames=116 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=10.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=true original_frames=116 playback_frames=660 repeated_frames=544
class=mixed_apnea confidence=0.877869 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=experimental_model_not_clinically_validated
interval_start_s=0.009 interval_end_s=59.909 signal_samples=660
model_method=mlp_tanh
model_patient_type=newborn
model_window_samples=600
model_sample_rate_hz=10.0
model_window_s=59.9
probability.obstructive_apnea=0.0008033667143547672
probability.reflex_apnea=0.09821807235588666
probability.mixed_apnea=0.8778693875846654
probability.central_apnea=3.0439649704611946e-05
probability.bradypnea=0.0002009066271500604
probability.gasping=0.002733064813127489
probability.dyspnea=0.010490134442228464
probability.restrictive=0.0003257122918280946
probability.periodic=0.0010287375021573672
probability.tachypnea=0.0017553566740497947
probability.eupnea=0.006544821344847283
```

### Welch/FFT

- Тип дыхания: Тахипноэ
- Основание: Спектральный пик соответствует ЧД 51.0 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 82.4%
- Интервал анализа: -0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_56_59__1_1_400_5.000000/stats.csv frames=116 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=10.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=true original_frames=116 playback_frames=660 repeated_frames=544
class=tachypnea confidence=0.823724 algorithm=spectral-temporal-welch-1.1.0 reason=experimental_spectral_classifier
interval_start_s=-0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
min_window_s=30.0
analyzed_samples=660
detrended_range=5742.635788042911
energy_floor=1.1052477666328162e-12
rms_reference=2207.8037408336886
respiratory_power=907296722.4066005
wider_band_power=1089693893.945227
gasping_bursts=7
gasping_inactive_fraction=0.1393939393939394
gasping_longest_gap_s=1.9090909090909092
gasping_crest_factor=2.554700838599738
gasping_median_burst_s=9.0
peak_frequency_hz=0.85
respiratory_rate_bpm=51.0
spectral_quality=0.8326161387596116
peak_concentration=0.47771626666527
longest_pause_s=0.0
modulation_score=0.008894791552041181
envelope_cv=0.37339551460688863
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
- Основание: Разброс длительностей циклов выше порога. Медианная ЧД 52.8 в мин.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: -0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_56_59__1_1_400_5.000000/stats.csv frames=116 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=10.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=true original_frames=116 playback_frames=660 repeated_frames=544
class=undetermined confidence=0 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_irregular_periods
interval_start_s=-0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=50
complete_cycles=39
reference_amplitude=4303.212009271148
amplitude_threshold=645.4818013906722
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=52.8
period_relative_iqr=0.36000000000000004
```
