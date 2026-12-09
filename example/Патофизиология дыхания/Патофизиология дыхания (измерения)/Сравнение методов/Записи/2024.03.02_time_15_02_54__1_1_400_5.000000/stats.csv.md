# 2024.03.02_time_15_02_54__1_1_400_5.000000/stats.csv

Исходных кадров: 176. Частота кадров: 11 Гц. От первого до последнего кадра: 15.909 с.

## Исходная запись

### PCA → MLP

- Тип дыхания: Не определено
- Основание: Модели требуется 59.9 с входного сигнала.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–15.909 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_15_02_54__1_1_400_5.000000/stats.csv frames=176 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=15.909
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=203
looped_playback=false
class=undetermined confidence=0 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=breathclf_insufficient_signal
interval_start_s=0.000 interval_end_s=15.909 signal_samples=176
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
- Интервал анализа: 0.000–15.909 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_15_02_54__1_1_400_5.000000/stats.csv frames=176 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=15.909
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=203
looped_playback=false
class=undetermined confidence=0 algorithm=spectral-temporal-welch-1.1.0 reason=spectral_insufficient_signal
interval_start_s=0.000 interval_end_s=15.909 signal_samples=176
input_samples=176
min_window_s=30.0
```

### Дыхательные циклы (MAD)

- Тип дыхания: Не определено
- Основание: Разброс длительностей циклов выше порога. Медианная ЧД 24.906 в мин.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–15.909 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_15_02_54__1_1_400_5.000000/stats.csv frames=176 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=15.909
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=203
looped_playback=false
class=undetermined confidence=0 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_irregular_periods
interval_start_s=0.000 interval_end_s=15.909 signal_samples=176
input_samples=176
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=6
complete_cycles=4
reference_amplitude=4898.559000568243
amplitude_threshold=734.7838500852365
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=24.906
period_relative_iqr=0.9056603773584905
```

## Повторение до 60 с

### PCA → MLP

- Тип дыхания: Брадипноэ
- Основание: MLP выбрала класс с наибольшей оценкой после PCA. Оценки модели: Брадипноэ 74.4%, Апноэ центральное 25.6%, Эупноэ 0.0%.
- Оценка уверенности алгоритма: 74.4%
- Интервал анализа: 0.009–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_15_02_54__1_1_400_5.000000/stats.csv frames=176 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=15.909
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=203
looped_playback=true original_frames=176 playback_frames=660 repeated_frames=484
class=bradypnea confidence=0.744429 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=experimental_model_not_clinically_validated
interval_start_s=0.009 interval_end_s=59.909 signal_samples=660
model_method=mlp_tanh
model_patient_type=newborn
model_window_samples=600
model_sample_rate_hz=10.0
model_window_s=59.9
probability.obstructive_apnea=5.137749559822616e-06
probability.reflex_apnea=1.0415761917665024e-06
probability.mixed_apnea=1.973608256330042e-09
probability.central_apnea=0.2555427591189048
probability.bradypnea=0.7444285287861758
probability.gasping=1.7795977388939407e-06
probability.dyspnea=2.7058011845274016e-09
probability.restrictive=5.3152357734066e-07
probability.periodic=1.362237736303804e-06
probability.tachypnea=2.102726369131494e-06
probability.eupnea=1.675200433656627e-05
```

### Welch/FFT

- Тип дыхания: Эупноэ
- Основание: Спектральный пик соответствует ЧД 15.0 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 76.2%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_15_02_54__1_1_400_5.000000/stats.csv frames=176 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=15.909
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=203
looped_playback=true original_frames=176 playback_frames=660 repeated_frames=484
class=eupnea confidence=0.762179 algorithm=spectral-temporal-welch-1.1.0 reason=experimental_spectral_classifier
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
min_window_s=30.0
analyzed_samples=660
detrended_range=11497.332250766529
energy_floor=1.7606013610867189e-12
rms_reference=4194.138620480855
respiratory_power=4094683366.206413
wider_band_power=4531481958.787994
gasping_bursts=7
gasping_inactive_fraction=0.0696969696969697
gasping_longest_gap_s=0.9090909090909091
gasping_crest_factor=2.424192568453127
gasping_median_burst_s=8.454545454545455
peak_frequency_hz=0.25
respiratory_rate_bpm=15.0
spectral_quality=0.9036080036168986
peak_concentration=0.5184487830742562
longest_pause_s=0.09090909090909091
modulation_score=0.23197522008941376
envelope_cv=0.3047594352116156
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
- Основание: Разброс длительностей циклов выше порога. Медианная ЧД 24.444 в мин.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_15_02_54__1_1_400_5.000000/stats.csv frames=176 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=15.909
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=203
looped_playback=true original_frames=176 playback_frames=660 repeated_frames=484
class=undetermined confidence=0 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_irregular_periods
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=25
complete_cycles=17
reference_amplitude=5520.377803369833
amplitude_threshold=828.0566705054749
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=24.444
period_relative_iqr=0.7777777777777778
```
