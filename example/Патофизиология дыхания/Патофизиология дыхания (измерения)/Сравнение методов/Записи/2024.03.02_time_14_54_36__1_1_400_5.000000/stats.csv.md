# 2024.03.02_time_14_54_36__1_1_400_5.000000/stats.csv

Исходных кадров: 281. Частота кадров: 11 Гц. От первого до последнего кадра: 25.455 с.

## Исходная запись

### PCA → MLP

- Тип дыхания: Не определено
- Основание: Модели требуется 59.9 с входного сигнала.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–25.455 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_54_36__1_1_400_5.000000/stats.csv frames=281 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=25.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=205
looped_playback=false
class=undetermined confidence=0 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=breathclf_insufficient_signal
interval_start_s=0.000 interval_end_s=25.455 signal_samples=281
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
- Интервал анализа: 0.000–25.455 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_54_36__1_1_400_5.000000/stats.csv frames=281 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=25.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=205
looped_playback=false
class=undetermined confidence=0 algorithm=spectral-temporal-welch-1.1.0 reason=spectral_insufficient_signal
interval_start_s=0.000 interval_end_s=25.455 signal_samples=281
input_samples=281
min_window_s=30.0
```

### Дыхательные циклы (MAD)

- Тип дыхания: Не определено
- Основание: Разброс длительностей циклов выше порога. Медианная ЧД 49.811 в мин.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: 0.000–25.455 с от начала воспроизведения
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_54_36__1_1_400_5.000000/stats.csv frames=281 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=25.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=205
looped_playback=false
class=undetermined confidence=0 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_irregular_periods
interval_start_s=0.000 interval_end_s=25.455 signal_samples=281
input_samples=281
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=19
complete_cycles=16
reference_amplitude=4391.572815442107
amplitude_threshold=658.735922316316
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=49.811
period_relative_iqr=0.4999999999999999
```

## Повторение до 60 с

### PCA → MLP

- Тип дыхания: Апноэ смешанное
- Основание: MLP выбрала класс с наибольшей оценкой после PCA. Оценки модели: Апноэ смешанное 91.4%, Эупноэ 2.7%, Апноэ рефлекторное 2.5%.
- Оценка уверенности алгоритма: 91.4%
- Интервал анализа: 0.009–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_54_36__1_1_400_5.000000/stats.csv frames=281 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=25.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=205
looped_playback=true original_frames=281 playback_frames=660 repeated_frames=379
class=mixed_apnea confidence=0.91441 algorithm=breathclf-0.0.4-mlp_tanh-20261103T112718 reason=experimental_model_not_clinically_validated
interval_start_s=0.009 interval_end_s=59.909 signal_samples=660
model_method=mlp_tanh
model_patient_type=newborn
model_window_samples=600
model_sample_rate_hz=10.0
model_window_s=59.9
probability.obstructive_apnea=0.0007983881032356988
probability.reflex_apnea=0.025019843299125055
probability.mixed_apnea=0.9144100749665641
probability.central_apnea=0.0010089803723031144
probability.bradypnea=0.0020015602496358414
probability.gasping=0.002499551090475003
probability.dyspnea=0.012893943270058227
probability.restrictive=0.008483709964943409
probability.periodic=0.0006233776983224953
probability.tachypnea=0.0052701106529128225
probability.eupnea=0.026990460332424124
```

### Welch/FFT

- Тип дыхания: Периодическое дыхание
- Основание: Медленная модуляция и изменчивость RMS-огибающей достигли порогов.
- Оценка уверенности алгоритма: 72.5%
- Интервал анализа: -0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_54_36__1_1_400_5.000000/stats.csv frames=281 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=25.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=205
looped_playback=true original_frames=281 playback_frames=660 repeated_frames=379
class=periodic confidence=0.725313 algorithm=spectral-temporal-welch-1.1.0 reason=experimental_spectral_classifier
interval_start_s=-0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
min_window_s=30.0
analyzed_samples=660
detrended_range=6234.603875794557
energy_floor=1.3761802222411752e-12
rms_reference=2207.886523325117
respiratory_power=686058315.7503953
wider_band_power=1226779757.0429182
gasping_bursts=5
gasping_inactive_fraction=0.1106060606060606
gasping_longest_gap_s=2.0
gasping_crest_factor=2.6795274627238705
gasping_median_burst_s=12.636363636363637
peak_frequency_hz=0.08333333333333333
respiratory_rate_bpm=5.0
spectral_quality=0.5592351127508814
peak_concentration=0.5016441877426265
longest_pause_s=0.0
modulation_score=0.6046296119918639
envelope_cv=0.31846522683863837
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
- Основание: Разброс длительностей циклов выше порога. Медианная ЧД 49.811 в мин.
- Оценка уверенности алгоритма: 0.0%
- Интервал анализа: -0.000–59.909 с от начала воспроизведения
- Запись зациклена. Стыки повторов могут влиять на оценку частоты и класса.
- Частота кадров задана для анализа: 11 Гц. В файле она отсутствует.

```text
file=/Users/stas/my/eit/eit_project_5_proto_system/example/Патофизиология дыхания/Патофизиология дыхания (измерения)/2024.03.02_time_14_54_36__1_1_400_5.000000/stats.csv frames=281 channels=208 sample_rate_hz=11 rate_source=fallback duration_s=25.455
reconstruction=eit-greit-fem-research-1.2.0 protocol=adjacent-16x13-hypothesis-v1 geometry=adult-ellipse-v1 reference_frames=11 active_channels=205
looped_playback=true original_frames=281 playback_frames=660 repeated_frames=379
class=undetermined confidence=0 algorithm=eit-breathing-cycles-mad-1.0.0 reason=cycles_irregular_periods
interval_start_s=-0.000 interval_end_s=59.909 signal_samples=660
input_samples=660
minimum_complete_cycles=3
search_min_bpm=5.0
search_max_bpm=120.0
bradypnea_limit_bpm=10.0
tachypnea_limit_bpm=30.0
candidate_cycles=45
complete_cycles=34
reference_amplitude=4733.568699643439
amplitude_threshold=710.0353049465158
pause_limit_s=10.0
longest_pause_s=0.0
periodic_intervals=0
respiratory_rate_bpm=49.811
period_relative_iqr=0.5283018867924528
```
