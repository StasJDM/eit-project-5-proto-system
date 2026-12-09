# 2024.03.02_time_14_43_41__1_1_400_5.000000/stats.csv

Исходных кадров: 25. Частота кадров: 11 Гц. От первого до последнего кадра: 2.182 с.

## Исходная запись

### PCA → MLP

- Тип дыхания: Не определено
- Основание: Модели требуется 59.9 с входного сигнала.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–2.182 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_43_41__1_1_400_5.000000/stats.csv frames=25 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=2.182
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=197
looped_playback=false
class=undetermined confidence=0 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=breathclf_insufficient_signal
interval_start_s=0.000 interval_end_s=2.182 signal_samples=25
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
- Интервал анализа: 0.000–2.182 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_43_41__1_1_400_5.000000/stats.csv frames=25 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=2.182
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=197
looped_playback=false
class=undetermined confidence=0 algorithm=spectral-temporal-welch-1.1.0 reason=spectral_insufficient_signal
interval_start_s=0.000 interval_end_s=2.182 signal_samples=25
input_samples=25
min_window_s=30.0
```

### Дыхательные циклы (MAD)

- Тип дыхания: Не определено
- Основание: Подтверждённых циклов: 1. Для оценки ЧД требуется не менее 3.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–2.182 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_43_41__1_1_400_5.000000/stats.csv frames=25 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=2.182
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=197
looped_playback=false
class=undetermined confidence=0 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_too_few_complete_cycles
interval_start_s=0.000 interval_end_s=2.182 signal_samples=25
input_samples=25
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=2
complete_cycles=1
reference_amplitude=1435.6587439024293
amplitude_threshold=215.3488115853644
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
```

## Повторение до 60 с

### PCA → MLP

- Тип дыхания: Апноэ центральное
- Основание: MLP выбрала класс с наибольшей оценкой после PCA. Оценки модели: Апноэ центральное 73.6%, Апноэ обструктивное 11.8%, Брадипноэ 5.7%.
- Оценка уверенности алгоритма: 73.6%
- Интервал анализа: 0.009–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_43_41__1_1_400_5.000000/stats.csv frames=25 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=2.182
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=197
looped_playback=true original_frames=25 playback_frames=660 repeated_frames=635
class=central_apnea confidence=0.736323 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=experimental_model_not_clinically_validated
interval_start_s=0.009 interval_end_s=59.909 signal_samples=660
model_method=mlp_tanh
model_patient_type=newborn
model_window_samples=600
model_sample_rate_hz=10.0
model_window_s=59.9
probability.obstructive_apnea=0.1179307547998001
probability.reflex_apnea=0.0018847807916684983
probability.mixed_apnea=0.00022442014044610906
probability.central_apnea=0.7363227427844597
probability.bradypnea=0.05736153857228847
probability.gasping=0.0022764279000713154
probability.dyspnea=0.0018765561001553913
probability.restrictive=0.040744979227930724
probability.periodic=0.028949091436733417
probability.tachypnea=0.008556707815618125
probability.eupnea=0.0038720004308281696
```

### Welch/FFT

- Тип дыхания: Не определено
- Основание: Качество спектра или концентрация энергии возле пика ниже порога.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_43_41__1_1_400_5.000000/stats.csv frames=25 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=2.182
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=197
looped_playback=true original_frames=25 playback_frames=660 repeated_frames=635
class=undetermined confidence=0 algorithm=spectral-temporal-welch-1.1.0 reason=spectral_irregular_pattern
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
min_window_s=30.0
analyzed_samples=660
detrended_range=2549.623685287277
energy_floor=7.143468847286762e-13
rms_reference=830.5596328640532
respiratory_power=34556736.11514922
wider_band_power=189408757.1585158
gasping_bursts=1
gasping_inactive_fraction=0.0
gasping_longest_gap_s=0.0
gasping_crest_factor=2.2688527275154264
gasping_median_burst_s=60.0
peak_frequency_hz=0.43333333333333335
respiratory_rate_bpm=26.0
spectral_quality=0.18244529257023084
peak_concentration=0.7932093274270244
longest_pause_s=0.0
modulation_score=0.006249343630090457
envelope_cv=0.07205933927147687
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
- Основание: Разброс длительностей циклов выше порога. Медианная ЧД 88.0 в мин.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_43_41__1_1_400_5.000000/stats.csv frames=25 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=2.182
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=197
looped_playback=true original_frames=25 playback_frames=660 repeated_frames=635
class=undetermined confidence=0 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_irregular_periods
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=78
complete_cycles=77
reference_amplitude=1876.7537695144822
amplitude_threshold=281.5130654271723
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=88.0
period_relative_iqr=0.4666666666666668
```
