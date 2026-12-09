# 2024.03.02_time_14_48_20__1_1_400_5.000000/stats.csv

Исходных кадров: 43. Частота кадров: 11 Гц. От первого до последнего кадра: 3.818 с.

## Исходная запись

### PCA → MLP

- Тип дыхания: Не определено
- Основание: Модели требуется 59.9 с входного сигнала.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–3.818 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_48_20__1_1_400_5.000000/stats.csv frames=43 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=3.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=206
looped_playback=false
class=undetermined confidence=0 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=breathclf_insufficient_signal
interval_start_s=0.000 interval_end_s=3.818 signal_samples=43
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
- Интервал анализа: 0.000–3.818 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_48_20__1_1_400_5.000000/stats.csv frames=43 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=3.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=206
looped_playback=false
class=undetermined confidence=0 algorithm=spectral-temporal-welch-1.1.0 reason=spectral_insufficient_signal
interval_start_s=0.000 interval_end_s=3.818 signal_samples=43
input_samples=43
min_window_s=30.0
```

### Дыхательные циклы (MAD)

- Тип дыхания: Не определено
- Основание: Полные циклы с подходящими длительностью и амплитудой отсутствуют.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–3.818 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_48_20__1_1_400_5.000000/stats.csv frames=43 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=3.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=206
looped_playback=false
class=undetermined confidence=0 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_no_confirmed_cycles
interval_start_s=0.000 interval_end_s=3.818 signal_samples=43
input_samples=43
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=0
```

## Повторение до 60 с

### PCA → MLP

- Тип дыхания: Апноэ центральное
- Основание: MLP выбрала класс с наибольшей оценкой после PCA. Оценки модели: Апноэ центральное 61.0%, Брадипноэ 39.0%, Апноэ обструктивное 0.0%.
- Оценка уверенности алгоритма: 61.0%
- Интервал анализа: 0.009–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_48_20__1_1_400_5.000000/stats.csv frames=43 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=3.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=206
looped_playback=true original_frames=43 playback_frames=660 repeated_frames=617
class=central_apnea confidence=0.609605 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=experimental_model_not_clinically_validated
interval_start_s=0.009 interval_end_s=59.909 signal_samples=660
model_method=mlp_tanh
model_patient_type=newborn
model_window_samples=600
model_sample_rate_hz=10.0
model_window_s=59.9
probability.obstructive_apnea=7.469722292752665e-05
probability.reflex_apnea=2.5184401431959026e-06
probability.mixed_apnea=4.932002892168657e-09
probability.central_apnea=0.6096048162606303
probability.bradypnea=0.3902587095213606
probability.gasping=1.4347317995401438e-05
probability.dyspnea=2.6586886077357054e-09
probability.restrictive=2.7795727395246416e-06
probability.periodic=5.121945358281652e-06
probability.tachypnea=5.422714762944239e-06
probability.eupnea=3.15794133905055e-05
```

### Welch/FFT

- Тип дыхания: Эупноэ
- Основание: Спектральный пик соответствует ЧД 15.0 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 74.9%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_48_20__1_1_400_5.000000/stats.csv frames=43 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=3.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=206
looped_playback=true original_frames=43 playback_frames=660 repeated_frames=617
class=eupnea confidence=0.74889 algorithm=spectral-temporal-welch-1.1.0 reason=experimental_spectral_classifier
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
min_window_s=30.0
analyzed_samples=660
detrended_range=241442.8542120654
energy_floor=6.112497548158499e-11
rms_reference=116614.3309293878
respiratory_power=1489081765377.788
wider_band_power=1808250042906.4136
gasping_bursts=17
gasping_inactive_fraction=0.24242424242424243
gasping_longest_gap_s=1.3636363636363635
gasping_crest_factor=3.087645787434524
gasping_median_burst_s=3.0
peak_frequency_hz=0.25
respiratory_rate_bpm=15.0
spectral_quality=0.8234932835861439
peak_concentration=0.5262600174305845
longest_pause_s=0.0
modulation_score=0.05643608900117478
envelope_cv=0.5640436750050297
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
- Основание: Подтверждённых циклов: 14. Медианная ЧД 18.592 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 95.0%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_48_20__1_1_400_5.000000/stats.csv frames=43 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=3.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=206
looped_playback=true original_frames=43 playback_frames=660 repeated_frames=617
class=eupnea confidence=0.95 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_regular_rate_in_range
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=14
complete_cycles=14
reference_amplitude=31090.971041417164
amplitude_threshold=4663.645656212574
pause_limit_s=10.0
longest_pause_s=0.9090909090909091
periodic_intervals=0
respiratory_rate_bpm=18.592
period_relative_iqr=0.0
```
