# 2024.03.02_time_14_57_59__1_1_400_5.000000/stats.csv

Исходных кадров: 296. Частота кадров: 11 Гц. От первого до последнего кадра: 26.818 с.

## Исходная запись

### PCA → MLP

- Тип дыхания: Не определено
- Основание: Модели требуется 59.9 с входного сигнала.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–26.818 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_57_59__1_1_400_5.000000/stats.csv frames=296 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=26.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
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
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_57_59__1_1_400_5.000000/stats.csv frames=296 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=26.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=false
class=undetermined confidence=0 algorithm=spectral-temporal-welch-1.1.0 reason=spectral_insufficient_signal
interval_start_s=0.000 interval_end_s=26.818 signal_samples=296
input_samples=296
min_window_s=30.0
```

### Дыхательные циклы (MAD)

- Тип дыхания: Тахипноэ
- Основание: Подтверждённых циклов: 11. Медианная ЧД 52.8 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 95.0%
- Интервал анализа: 0.000–26.818 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_57_59__1_1_400_5.000000/stats.csv frames=296 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=26.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=false
class=tachypnea confidence=0.95 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_rate_above_limit
interval_start_s=0.000 interval_end_s=26.818 signal_samples=296
input_samples=296
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=14
complete_cycles=11
reference_amplitude=7277.230518160923
amplitude_threshold=1091.5845777241384
pause_limit_s=10.0
longest_pause_s=0.45454545454545453
periodic_intervals=0
respiratory_rate_bpm=52.8
period_relative_iqr=0.2
```

## Повторение до 60 с

### PCA → MLP

- Тип дыхания: Апноэ смешанное
- Основание: MLP выбрала класс с наибольшей оценкой после PCA. Оценки модели: Апноэ смешанное 75.3%, Апноэ рефлекторное 10.6%, Диспноэ 8.2%.
- Оценка уверенности алгоритма: 75.3%
- Интервал анализа: 0.009–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_57_59__1_1_400_5.000000/stats.csv frames=296 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=26.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=true original_frames=296 playback_frames=660 repeated_frames=364
class=mixed_apnea confidence=0.753331 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=experimental_model_not_clinically_validated
interval_start_s=0.009 interval_end_s=59.909 signal_samples=660
model_method=mlp_tanh
model_patient_type=newborn
model_window_samples=600
model_sample_rate_hz=10.0
model_window_s=59.9
probability.obstructive_apnea=0.002736225287306925
probability.reflex_apnea=0.105621277596502
probability.mixed_apnea=0.7533306972328945
probability.central_apnea=0.00016246014334573425
probability.bradypnea=0.0014803072863792807
probability.gasping=0.03191746118121801
probability.dyspnea=0.08230652629462568
probability.restrictive=0.001071538322297272
probability.periodic=0.002017540896818403
probability.tachypnea=0.007716480648085205
probability.eupnea=0.011639485110527146
```

### Welch/FFT

- Тип дыхания: Диспноэ
- Основание: Энергия дыхательного диапазона достаточна, концентрация возле пика ниже порога.
- Оценка уверенности алгоритма: 54.3%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_57_59__1_1_400_5.000000/stats.csv frames=296 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=26.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=true original_frames=296 playback_frames=660 repeated_frames=364
class=dyspnea confidence=0.542769 algorithm=spectral-temporal-welch-1.1.0 reason=experimental_spectral_classifier
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
min_window_s=30.0
analyzed_samples=660
detrended_range=8930.626928417892
energy_floor=1.3365290065697378e-12
rms_reference=3369.233062005981
respiratory_power=2206356194.7631245
wider_band_power=2532321264.9543815
gasping_bursts=10
gasping_inactive_fraction=0.1803030303030303
gasping_longest_gap_s=3.0
gasping_crest_factor=3.0249808266215297
gasping_median_burst_s=4.454545454545454
peak_frequency_hz=0.15
respiratory_rate_bpm=9.0
spectral_quality=0.8712781530912393
peak_concentration=0.44389105187229994
longest_pause_s=0.0
modulation_score=0.31671101634008686
envelope_cv=0.3767808463512536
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
- Основание: Подтверждённых циклов: 24. Медианная ЧД 52.8 в мин. Границы обычной ЧД: 10–30 в мин.
- Оценка уверенности алгоритма: 95.0%
- Интервал анализа: 0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_57_59__1_1_400_5.000000/stats.csv frames=296 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=26.818
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=208
looped_playback=true original_frames=296 playback_frames=660 repeated_frames=364
class=tachypnea confidence=0.95 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_rate_above_limit
interval_start_s=0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=32
complete_cycles=24
reference_amplitude=7784.738366008221
amplitude_threshold=1167.7107549012333
pause_limit_s=10.0
longest_pause_s=0.45454545454545453
periodic_intervals=0
respiratory_rate_bpm=52.8
period_relative_iqr=0.2
```
