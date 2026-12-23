# Таблица переводов интерфейса / UI Translation Table

> **Источник правды** — файл `program/app/i18n.py` (словарь `STRINGS`).
> Эта таблица синхронизируется с кодом вручную.  
> При добавлении нового элемента интерфейса — добавить строку в обе таблицы.

---

## Правило добавления нового элемента

1. Придумать стабильный ключ на английском (snake_case): `my_button_label`
2. Добавить запись в `STRINGS` в `program/app/i18n.py` со всеми 4 языками
3. Добавить строку в таблицу ниже
4. В виджете использовать `t("my_button_label")` вместо хардкода строки
5. Реализовать метод `retranslate()` в виджете и подключить к `i18n.language_changed`

---

## Коды языков

| Код | Язык |
|-----|------|
| RU | Русский |
| EN | English |
| ZN | 中文 |
| VI | Tiếng Việt |

---

## Таблица строк

| Ключ | Русский | English | 中文 | Tiếng Việt |
|---|---|---|---|---|
| **Приложение** | | | | |
| `app_title` | Прототип системы мониторинга состояния легких младенцев на основе электроимпедансной томографии | Prototype system for monitoring infant lung condition using electrical impedance tomography | 基于电阻抗断层成像的婴儿肺部状况监测系统原型 | Nguyên mẫu hệ thống theo dõi tình trạng phổi của trẻ nhũ nhi dựa trên chụp cắt lớp trở kháng điện |
| `chart_magnifier` | Увеличить график | Magnify chart | 放大图表 | Phóng to biểu đồ |
| `chart_zoom_title` | Увеличенный график | Magnified chart | 放大的图表 | Biểu đồ phóng to |
| `chart_zoom_in` | Увеличить масштаб | Zoom in | 放大 | Phóng to |
| `chart_zoom_out` | Уменьшить масштаб | Zoom out | 缩小 | Thu nhỏ |
| `chart_zoom_reset` | 100% | 100% | 100% | 100% |
| `chart_zoom_close` | Закрыть увеличенный график | Close magnified chart | 关闭放大的图表 | Đóng biểu đồ phóng to |
| **Верхняя панель (HeaderBar)** | | | | |
| `hdr_adult` | 👤 Взрослый | 👤 Adult | 👤 成人 | 👤 Người lớn |
| `hdr_alarm` | ⚠  СИГНАЛ ТРЕВОГИ | ⚠  ALARM | ⚠  警报 | ⚠  BÁO ĐỘNG |
| `hdr_eit_duration_alarm` | Достигнут порог длительности ЭИТ | EIT time limit reached | 已达到 EIT 时限 | Đã đạt giới hạn thời gian EIT |
| `hdr_electrode_usage_alarm` | Достигнут порог времени использования ЭС | Electrode system usage limit reached | 已达到电极系统使用时限 | Đã đạt giới hạn sử dụng hệ điện cực |
| `hdr_breath_identifying` | Идентификация типа дыхания в процессе | Identifying breathing type | 正在识别呼吸类型 | Đang xác định kiểu thở |
| `hdr_breath_normal` | ТИП ДЫХАНИЯ: НОРМАЛЬНОЕ | BREATHING TYPE: NORMAL | 呼吸类型：正常 | LOẠI THỞ: BÌNH THƯỜNG |
| `hdr_child` | 🧒 Ребёнок | 🧒 Child | 🧒 儿童 | 🧒 Trẻ em |
| `hdr_live` | Мониторинг в реальном времени | Live monitoring | 实时监测 | Theo dõi trực tiếp |
| `hdr_menu_tooltip` | Главное меню | Main Menu | 主菜单 | Menu chính |
| `hdr_playback` | АРХИВ | REPLAY | 回放 | PHÁT LẠI |
| **Навигационная панель (NavPanel)** | | | | |
| `nav_analysis` | 🔬  Анализ | 🔬  Analysis | 🔬  分析 | 🔬  Phân tích |
| `nav_peep` | PEEP | PEEP | PEEP | PEEP |
| `nav_debug` | 🛠  Отладка и Тестирование | 🛠  Debug & Testing | 🛠  调试与 测试 | 🛠  Gỡ lỗi & Kiểm tra |
| `nav_eit_settings` | ⚙  Настройки ЭИТ | ⚙  EIT Settings | ⚙  EIT 设置 | ⚙  Cài đặt EIT |
| `nav_export` | 💾  Экспорт данных | 💾  Export data | 💾  导出 数据 | 💾  Xuất dữ liệu |
| `nav_main` | 🏠  Главное окно | 🏠  Main window | 🏠  主 窗口 | 🏠  Cửa sổ chính |
| `nav_patient` | 👤  Пациент | 👤  Patient | 👤  患者 | 👤  Bệnh nhân |
| `nav_reports` | 📋  Отчёты | 📋  Reports | 📋  报告 | 📋  Báo cáo |
| `nav_service` | 🔧  Служебная информация | 🔧  Service information | 🔧  服务 信息 | 🔧  Thông tin dịch vụ |
| `nav_signal_quality` | Качество сигнала ЭС | Signal quality ES | 信号 质量 | Chất lượng tín hiệu |
| `nav_system` | ℹ  Системная информация | ℹ  System information | ℹ  系统 信息 | ℹ  Thông tin hệ thống |
| `nav_trends` | 📈  Тренды | 📈  Trends | 📈  趋势 | 📈  Xu hướng |
| **Визуализация лёгких (LungVizWidget)** | | | | |
| `lung_breath_cycle` | Дыхательный цикл | Breathing cycle | 呼吸周期 | Chu kỳ thở |
| `lung_reconstruction_map` | Карта реконструкции ΔZ | Reconstructed ΔZ map | 重建 ΔZ 图 | Bản đồ tái tạo ΔZ |
| `lung_reconstruction_tooltip` | Нажмите на карту, чтобы переключиться между ΔZ и относительной проводимостью σ. | Tap the map to switch between ΔZ and relative conductivity σ. | 点击图像可在 ΔZ 和相对电导率 σ 之间切换。 | Chạm vào bản đồ để chuyển đổi giữa ΔZ và độ dẫn điện tương đối σ. |
| `lung_fullscreen_open_tooltip` | Нажмите, чтобы развернуть на всё окно | Tap to expand to the whole window | 点击展开至整个窗口 | Chạm để mở rộng ra toàn cửa sổ |
| `lung_fullscreen_close` | Закрыть развёрнутый просмотр | Close expanded view | 关闭展开视图 | Đóng chế độ xem mở rộng |
| **Панель кривых (WaveformPanel)** | | | | |
| `wave_event_marker` | ⚑  МАРКЕР СОБЫТИЙ | ⚑  EVENT MARKER | ⚑  事件标记 | ⚑  ĐÁNH DẤU SỰ KIỆN |
| `wave_l_label` | L  Левое лёгкое | L  Left lung | L  左肺 | L  Phổi trái |
| `wave_r_label` | R  Правое лёгкое | R  Right lung | R  右肺 | R  Phổi phải |
| `wave_rr_unit` | вд/мин | br/min | 次/分 | lần/phút |
| `wave_rr_short` | ЧД | RR | 呼吸率 | NT |
| `express_metric_rr` | ЧД | Respiratory rate | 呼吸频率 | Tần số thở |
| `wave_t_label` | T  Глобальная аэрация | T  Global aeration | T  全局通气 | T  Thông khí toàn thể |
| `wave_trend` | Тренд | Trend | 趋势 | Xu hướng |
| **Экспресс мониторинг** | | | | |
| `express_metric_vd` | Соотношение V/D | V/D ratio | V/D 比值 | Tỷ lệ V/D |
| `express_metric_lr` | Соотношение L/R | L/R ratio | L/R 比值 | Tỷ lệ L/R |
| **Левая панель / общие кнопки** | | | | |
| `btn_start` | ▶  СТАРТ | ▶  START | ▶  开始 | ▶  BẮT ĐẦU |
| `btn_stop` | ⏹  СТОП | ⏹  STOP | ⏹  停止 | ⏹  DỪNG |
| `study_stop_title` | Завершение исследования | Complete study | 结束检查 | Kết thúc nghiên cứu |
| `study_stop_confirm` | Завершить активное исследование? После завершения оно будет доступно только для просмотра и экспорта. | Complete the active study? Afterwards it will be available only for viewing and export. | 结束当前检查？结束后只能查看和导出。 | Kết thúc nghiên cứu đang hoạt động? Sau đó chỉ có thể xem và xuất. |
| `study_action_error_title` | Действие недоступно | Action unavailable | 操作不可用 | Thao tác không khả dụng |
| `study_prepare_first` | Сначала сохраните пациента и привяжите новое исследование. | Save the patient and link a new study first. | 请先保存患者并关联新的检查。 | Trước tiên hãy lưu bệnh nhân và liên kết nghiên cứu mới. |
| `study_invalid_transition` | Переход в это состояние исследования недопустим. | This study state transition is not allowed. | 不允许转换到此检查状态。 | Không cho phép chuyển sang trạng thái nghiên cứu này. |
| `study_contact_quality_blocked` | Старт запрещён: исправьте критически плохой контакт электродов. | Start blocked: correct critically poor electrode contact. | 无法开始：请修复严重不良的电极接触。 | Đã chặn bắt đầu: khắc phục tiếp xúc điện cực quá kém. |
| `study_playback_unavailable` | Запись исследования недоступна или повреждена. | The study recording is unavailable or damaged. | 检查记录不可用或已损坏。 | Bản ghi nghiên cứu không khả dụng hoặc bị hỏng. |
| `study_select_patient_first` | Сначала сохраните или выберите пациента. | Save or select a patient first. | 请先保存或选择患者。 | Trước tiên hãy lưu hoặc chọn bệnh nhân. |
| `study_finish_current_first` | Сначала завершите текущее исследование. | Complete the current study first. | 请先结束当前检查。 | Hãy kết thúc nghiên cứu hiện tại trước. |
| `study_active_other_patient` | Нельзя сменить пациента во время активного исследования. | The patient cannot be changed during an active study. | 活动检查期间不能更换患者。 | Không thể đổi bệnh nhân trong khi nghiên cứu đang hoạt động. |
| `study_linked_title` | Исследование подготовлено | Study prepared | 检查已准备 | Nghiên cứu đã sẵn sàng |
| `study_linked_message` | Новое исследование привязано к выбранному пациенту и готово к запуску. | A new study is linked to the selected patient and ready to start. | 新检查已关联到所选患者，可以开始。 | Nghiên cứu mới đã được liên kết với bệnh nhân và sẵn sàng bắt đầu. |
| `study_status_draft` | Черновик | Draft | 草稿 | Bản nháp |
| `study_status_ready` | Готово | Ready | 就绪 | Sẵn sàng |
| `study_status_running` | Выполняется | Running | 进行中 | Đang chạy |
| `study_status_paused` | Приостановлено | Paused | 已暂停 | Tạm dừng |
| `study_status_completed` | Завершено | Completed | 已完成 | Hoàn thành |
| `study_status_failed` | Завершено аварийно | Failed | 异常结束 | Thất bại |
| `study_conclusion_missing` | Заключение не указано | No conclusion provided | 未提供结论 | Chưa có kết luận |
| `study_conclusion_emergency` | Аварийное завершение | Emergency termination | 紧急终止 | Kết thúc khẩn cấp |
| `study_conclusion_restart` | Прервано перезапуском приложения | Interrupted by application restart | 因应用重启而中断 | Bị gián đoạn do khởi động lại ứng dụng |
| `study_conclusion_application_closed` | Завершено при закрытии приложения | Completed when the application was closed | 应用关闭时结束 | Hoàn tất khi đóng ứng dụng |
| `study_details_title` | Исследование ЭИТ | EIT study | EIT 检查 | Nghiên cứu EIT |
| `study_details_date` | Дата | Date | 日期 | Ngày |
| `study_details_duration` | Длительность | Duration | 时长 | Thời lượng |
| `study_details_status` | Статус | Status | 状态 | Trạng thái |
| `study_details_conclusion` | Заключение | Conclusion | 结论 | Kết luận |
| `study_details_author` | Автор | Author | 作者 | Tác giả |
| `param_eit_duration` | Текущая длительность мониторинга | Current monitoring duration | 当前监测时长 | Thời lượng giám sát hiện tại |
| `param_es_time` | Счетчик длительности использования электродной системы | Electrode system usage duration counter | 电极系统使用时长计数器 | Bộ đếm thời lượng sử dụng hệ thống điện cực |
| **Заголовки экранов** | | | | |
| `screen_analysis` | АНАЛИЗ | ANALYSIS | 分析 | PHÂN TÍCH |
| `screen_debug` | ОТЛАДКА И ТЕСТИРОВАНИЕ | DEBUG AND TESTING | 调试与测试 | GỠ LỖI VÀ KIỂM TRA |
| `screen_eit_settings` | НАСТРОЙКИ ЭИТ | EIT SETTINGS | EIT设置 | CÀI ĐẶT EIT |
| `screen_export` | ЭКСПОРТ ДАННЫХ | EXPORT DATA | 导出数据 | XUẤT DỮ LIỆU |
| `screen_main` | ГЛАВНОЕ ОКНО | MAIN WINDOW | 主窗口 | CỬA SỔ CHÍNH |
| `screen_patient` | ПАЦИЕНТ | PATIENT | 患者 | BỆNH NHÂN |
| `screen_reports` | ОТЧЁТЫ | REPORTS | 报告 | BÁO CÁO |
| `screen_service` | СЛУЖЕБНАЯ ИНФОРМАЦИЯ | SERVICE INFORMATION | 服务信息 | THÔNG TIN DỊCH VỤ |
| `screen_system` | СИСТЕМНАЯ ИНФОРМАЦИЯ | SYSTEM INFORMATION | 系统信息 | THÔNG TIN HỆ THỐNG |
| `screen_trends` | ТРЕНДЫ | TRENDS | 趋势 | XU HƯỚNG |
| **Подзаголовки экранов** | | | | |
| `sub_analysis` | Детальный анализ параметров вентиляции | Detailed ventilation parameter analysis | 详细通气参数分析 | Phân tích chi tiết các thông số thông khí |
| `sub_debug` | Инструменты диагностики и тестирования системы | System diagnostics and testing tools | 系统诊断和测试工具 | Công cụ chẩn đoán và kiểm tra hệ thống |
| `sub_eit_settings` | Конфигурация параметров электроимпедансной томографии | Electrical impedance tomography configuration | 电阻抗断层扫描配置 | Cấu hình chụp cắt lớp điện trở |
| `sub_export` | Экспорт данных мониторинга в внешние форматы | Export monitoring data to external formats | 将监测数据导出为外部格式 | Xuất dữ liệu giám sát sang định dạng ngoài |
| `sub_in_development` | В разработке | In development | 开发中 | Đang phát triển |
| `sub_patient` | Ввод и редактирование данных пациента | Enter and edit patient data | 输入和编辑患者数据 | Nhập và chỉnh sửa dữ liệu bệnh nhân |
| `sub_reports` | Формирование и просмотр клинических отчётов | Generate and view clinical reports | 生成和查看临床报告 | Tạo và xem báo cáo lâm sàng |
| `sub_service` | Протоколирование неблагоприятных событий | Adverse event logging | 不良事件记录 | Ghi nhật ký sự kiện bất lợi |
| `sub_trends` | Тренды глобальной и регионарной аэрации лёгких | Global and regional lung aeration trends | 全局和区域肺通气趋势 | Xu hướng thông khí phổi toàn thể và khu vực |
| **Экран «Пациент»** | | | | |
| `pat_accompany_diag` | Диагноз сопутствующий | Accompanying diagnosis | 伴随诊断 | Chẩn đoán kèm theo |
| `pat_age` | Полных лет | Age (full years) | 周岁 | Tuổi (tròn) |
| `pat_assign_id` | Присвоить код ID | Assign ID code | 分配ID代码 | Gán mã ID |
| `pat_card_title` | Карточка пациента | Patient card | 患者卡 | Thẻ bệnh nhân |
| `pat_chest` | Охват грудной клетки, см | Chest circumference, cm | 胸围 (厘米) | Vòng ngực (cm) |
| `pat_clinical_title` | Клинические данные | Clinical data | 临床数据 | Dữ liệu lâm sàng |
| `pat_details` | Подробнее | Details | 详情 | Chi tiết |
| `pat_dob` | Дата рождения | Date of birth | 出生日期 | Ngày sinh |
| `pat_first_name` | Имя | First name | 名 | Tên |
| `pat_gender` | Пол | Gender | 性别 | Giới tính |
| `pat_gender_f` | Женский | Female | 女 | Nữ |
| `pat_gender_m` | Мужской | Male | 男 | Nam |
| `pat_height` | Рост, см | Height, cm | 身高 (厘米) | Chiều cao (cm) |
| `pat_icd_code` | МКБ | ICD | ICD | ICD |
| `pat_icd_code_10` | МКБ-10 | ICD-10 | ICD-10 | ICD-10 |
| `pat_icd_code_11` | МКБ-11 | ICD-11 | ICD-11 | ICD-11 |
| `pat_id` | ID | ID | ID | ID |
| `pat_ivl` | ИВЛ | Mechanical ventilation | 机械通气 | Thở máy |
| `pat_last_name` | Фамилия | Last name | 姓 | Họ |
| `pat_link_study` | Привязать текущее исследование к выбранному пациенту | Link current study to selected patient | 将当前检查与 所选患者关联 | Liên kết nghiên cứu hiện tại với bệnh nhân đã chọn |
| `pat_history_empty` | У выбранного пациента пока нет исследований | The selected patient has no studies yet | 所选患者尚无检查记录 | Bệnh nhân đã chọn chưa có nghiên cứu |
| `pat_icd_dialog_title` | Выбор диагноза | Select diagnosis | 选择诊断 | Chọn chẩn đoán |
| `pat_icd_search` | Поиск по коду или названию | Search by code or title | 按代码或名称搜索 | Tìm theo mã hoặc tên |
| `pat_invalid_diagnosis` | Выберите диагноз из активного справочника МКБ | Select a diagnosis from the active ICD catalogue | 请从当前 ICD 目录中选择诊断 | Chọn chẩn đoán từ danh mục ICD đang hoạt động |
| `pat_ivl_dialog_title` | Параметры ИВЛ | Ventilation parameters | 机械通气参数 | Thông số thở máy |
| `pat_ivl_mode` | Режим | Mode | 模式 | Chế độ |
| `pat_ivl_fio2` | FiO₂ | FiO₂ | FiO₂ | FiO₂ |
| `pat_ivl_peep` | ПДКВ | PEEP | PEEP | PEEP |
| `pat_unsaved_title` | Несохранённые изменения | Unsaved changes | 未保存的更改 | Thay đổi chưa lưu |
| `pat_unsaved_message` | Закрыть карточку и отбросить несохранённые изменения? | Close the card and discard unsaved changes? | 关闭病历并放弃未保存的更改？ | Đóng hồ sơ và bỏ các thay đổi chưa lưu? |
| `pat_unsaved_discard` | Не сохранять | Don't save | 不保存 | Không lưu |
| `pat_unsaved_cancel` | Отмена | Cancel | 取消 | Hủy |
| `pat_validation_title` | Проверьте данные | Check the data | 检查数据 | Kiểm tra dữ liệu |
| `pat_validation_message` | Заполните обязательные поля корректными уникальными значениями. | Fill in required fields with valid unique values. | 请使用有效且唯一的值填写必填字段。 | Điền các trường bắt buộc bằng giá trị hợp lệ và duy nhất. |
| `pat_error_required` | Обязательное поле. | This field is required. | 此字段为必填项。 | Trường này là bắt buộc. |
| `pat_error_name_format` | Используйте имя без цифр. | Use a name without digits. | 姓名中不能包含数字。 | Tên không được chứa chữ số. |
| `pat_error_birth_future` | Дата рождения не может быть в будущем. | The date of birth cannot be in the future. | 出生日期不能晚于今天。 | Ngày sinh không thể ở tương lai. |
| `pat_error_id_format` | Введите от 3 до 32 латинских букв, цифр или символов . _ - | Enter 3–32 Latin letters, digits, or . _ - | 请输入 3–32 个拉丁字母、数字或 . _ - | Nhập 3–32 chữ cái Latinh, chữ số hoặc . _ - |
| `pat_error_duplicate` | Такое значение уже используется. | This value is already in use. | 该值已被使用。 | Giá trị này đã được sử dụng. |
| `pat_error_record_format` | Введите номер истории болезни (до 64 символов). | Enter a medical record number (up to 64 characters). | 请输入病历号（最多 64 个字符）。 | Nhập số hồ sơ bệnh án (tối đa 64 ký tự). |
| `pat_error_weight_range` | Введите массу от 0,5 до 500 кг. | Enter a weight from 0.5 to 500 kg. | 请输入 0.5 至 500 千克的体重。 | Nhập cân nặng từ 0,5 đến 500 kg. |
| `pat_error_height_range` | Введите рост от 20 до 250 см. | Enter a height from 20 to 250 cm. | 请输入 20 至 250 厘米的身高。 | Nhập chiều cao từ 20 đến 250 cm. |
| `pat_error_chest_range` | Введите охват грудной клетки от 20 до 250 см. | Enter a chest circumference from 20 to 250 cm. | 请输入 20 至 250 厘米的胸围。 | Nhập vòng ngực từ 20 đến 250 cm. |
| `pat_error_invalid_value` | Проверьте значение поля. | Check this field value. | 请检查该字段的值。 | Kiểm tra giá trị của trường này. |
| `pat_saved_title` | Карточка сохранена | Card saved | 病历已保存 | Đã lưu hồ sơ |
| `pat_saved_message` | Данные пациента сохранены. | Patient data has been saved. | 患者数据已保存。 | Đã lưu dữ liệu bệnh nhân. |
| `pat_load_dicom` | Загрузить снимок DICOM | Load DICOM image | 加载DICOM图像 | Tải ảnh DICOM |
| `pat_lung_morph` | Морфология лёгких (определить границы) | Lung morphology (define boundaries) | 肺形态学 (确定边界) | Hình thái phổi (xác định ranh giới) |
| `pat_main_diag` | Диагноз основной | Main diagnosis | 主要诊断 | Chẩn đoán chính |
| `pat_save_card` | Сохранить карточку | Save card | 保存档案 | Lưu hồ sơ |
| `pat_no` | Нет | No | 否 | Không |
| `pat_patronymic` | Отчество | Patronymic | 父名 | Tên đệm |
| `pat_personal_title` | Персонализация | Personalization | 个性化 | Cá nhân hóa |
| `pat_prev_study` | Предыдущее исследование ЭИТ | Previous EIT study | 上次EIT检查 | Nghiên cứu EIT trước |
| `pat_preview` | Предварительный просмотр | Preview | 预览 | Xem trước |
| `pat_playback` | Просмотр | Playback | 回放 | Phát lại |
| `pat_import_eit_json` | Загрузить измерения ЭИТ из файла | Load EIT measurements from file | 从文件加载 EIT 测量 | Tải phép đo EIT từ tệp |
| `pat_import_eit_json_hint` | Исследовательская FEM/GREIT-реконструкция; порядок каналов и геометрия требуют подтверждения | Research FEM/GREIT reconstruction; channel order and geometry require confirmation | 研究性 FEM/GREIT 重建；通道顺序和几何形状需要确认 | Tái tạo FEM/GREIT nghiên cứu; thứ tự kênh và hình học cần được xác nhận |
| `pat_import_eit_json_filter` | Измерения ЭИТ (*.json *.csv *.xlsx) | EIT measurements (*.json *.csv *.xlsx) | EIT 测量 (*.json *.csv *.xlsx) | Phép đo EIT (*.json *.csv *.xlsx) |
| `pat_import_eit_json_error` | Файл не удалось проверить или реконструировать. Требуются кадры по 208 числовых каналов; в CSV и Excel один кадр должен занимать одну строку. | The file could not be validated or reconstructed. Frames must have 208 numeric channels; CSV and Excel require one frame per row. | 无法验证或重建文件。每帧必须包含 208 个数值通道；CSV 和 Excel 每行一帧。 | Không thể xác thực hoặc tái tạo tệp. Mỗi khung phải có 208 kênh số; CSV và Excel yêu cầu một khung trên mỗi hàng. |
| `pat_record_num` | Номер истории болезни | Medical record № | 病历号 | Số hồ sơ bệnh án |
| **Воспроизведение исследования** | | | | |
| `playback_read_only` | АРХИВ · только просмотр | ARCHIVE · read only | 存档 · 只读 | LƯU TRỮ · chỉ đọc |
| `playback_pause` | Пауза | Pause | 暂停 | Tạm dừng |
| `playback_resume` | Продолжить | Resume | 继续 | Tiếp tục |
| `playback_close` | Закрыть | Close | 关闭 | Đóng |
| `pat_weight` | Вес, кг | Weight, kg | 体重 (千克) | Cân nặng (kg) |
| `pat_yes` | Да | Yes | 是 | Có |
| **Экран «Тренды»** | | | | |
| `trends_btn_exit` | Выход | Exit | 退出 | Thoát |
| `trends_btn_express` | Экспресс-мониторинг | Express monitoring | 快速监测 | Giám sát nhanh |
| `trends_btn_marker` | Маркер событий | Event marker | 事件标记 | Đánh dấu sự kiện |
| `trends_btn_scale` | Масштаб | Scale | 缩放 | Tỉ lệ |
| `trends_dz` | ΔZ,% | ΔZ,% | ΔZ,% | ΔZ,% |
| `trends_global_label` | GLOBAL | GLOBAL | 全局 | TOÀN THỂ |
| `trends_left_short` | Левое лёгкое (L) | Left lung (L) | 左肺 (L) | Phổi trái (L) |
| `trends_reg_label` | REG | REG | 区域 | KHU VỰC |
| `trends_right_short` | Правое лёгкое (R) | Right lung (R) | 右肺 (R) | Phổi phải (R) |
| `trends_tab_all` | Все тренды АЭРАЦИИ | All Aeration Trends | 所有通气趋势 | Tất cả xu hướng thông khí |
| `trends_tab_global` | Тренд ГЛОБАЛЬНОЙ аэрации | GLOBAL Aeration Trend | 全局通气趋势 | Xu hướng thông khí TOÀN THỂ |
| `trends_tab_regional` | Тренд РЕГИОНАРНОЙ аэрации | REGIONAL Aeration Trend | 区域通气趋势 | Xu hướng thông khí KHU VỰC |
| `trends_table` | Таблица | Table | 表格 | Bảng |
| `trends_time` | Время | Time | 时间 | Thời gian |
| `trends_time_hours` | Время, часы | Time, hours | 时间（小时） | Thời gian, giờ |
| `trends_time_min` | Время, минуты | Time, minutes | 时间（分钟） | Thời gian, phút |
| `trends_trend` | Тренд | Trend | 趋势 | Xu hướng |
| **Экран «Анализ»** | | | | |
| `analysis_bt_apnea` | Апноэ | Apnea | 呼吸暂停 | Ngừng thở |
| `analysis_neonatal_eit_weak_cycles` | Слабые колебания ЭИТ | Weak EIT oscillations | EIT 弱波动 | Dao động EIT yếu |
| `analysis_neonatal_eit_pause_then_weak_cycles` | Пауза и слабые колебания ЭИТ | EIT pause and weak oscillations | EIT 暂停与弱波动 | Khoảng ngừng và dao động EIT yếu |
| `analysis_neonatal_brief_eit_pauses` | Короткие паузы ЭИТ ({count}) | Brief EIT pauses ({count}) | EIT 短暂停顿（{count}） | Khoảng ngừng EIT ngắn ({count}) |
| `analysis_reason_neonatal_eit_weak_cycles` | После обычных циклов в ослабленном сигнале сохраняются слабые колебания. Для подтипа нужны данные о потоке и усилии. | Weak oscillations persist in the reduced signal after normal cycles. Subtyping requires airflow and effort data. | 正常周期之后，减弱的信号仍有弱波动。判定亚型需要气流与呼吸努力数据。 | Sau các chu kỳ thông thường, tín hiệu giảm vẫn có dao động yếu. Cần dữ liệu luồng khí và nỗ lực hô hấp để xác định thể. |
| `analysis_reason_neonatal_eit_pause_then_weak_cycles` | За ровным участком ЭИТ следуют слабые циклы. Для подтипа нужны данные о потоке и усилии. | Weak cycles follow a flat EIT segment. Subtyping requires airflow and effort data. | EIT 平坦段之后出现弱周期。判定亚型需要气流与呼吸努力数据。 | Đoạn EIT phẳng tiếp theo là các chu kỳ yếu. Cần dữ liệu luồng khí và nỗ lực hô hấp để xác định thể. |
| `analysis_bt_apneustic` | Апнейстическое | Apneustic | 长吸气式 | Thở ngưng mạnh |
| `analysis_bt_biot` | Биота | Biot's | 比奥式 | Thở Biot |
| `analysis_bt_bradypnea` | Брадипноэ | Bradypnea | 呼吸缓慢 | Thở chậm |
| `analysis_bt_cheyne` | Чейна-Стокса | Cheyne-Stokes | 陈-施式 | Cheyne-Stokes |
| `analysis_bt_dyspnea` | Диспноэ | Dyspnea | 呼吸困难 | Khó thở |
| `analysis_neonatal_dyspnea_candidate` | Возможное диспноэ | Possible dyspnea | 疑似呼吸困难 | Nghi khó thở |
| `analysis_reason_neonatal_dyspnea_candidate` | Выдох удлинён относительно вдоха в большинстве циклов ЭИТ. | Expiration is prolonged relative to inspiration in most EIT cycles. | 多数 EIT 周期的呼气相相对于吸气相延长。 | Thì thở ra dài hơn thì hít vào trong phần lớn chu kỳ EIT. |
| `analysis_neonatal_retraction_candidate` | Возможные ретракции | Possible retractive breathing | 疑似回缩性呼吸 | Nghi thở có co rút |
| `analysis_reason_neonatal_retraction_candidate` | У большинства циклов ЭИТ узкая вершина, характерная для синтетического шаблона дыхания с ретракцией. | Most EIT cycles have a narrow peak consistent with the synthetic retractive breathing pattern. | 多数 EIT 周期的窄峰与模拟的回缩性呼吸模式一致。 | Phần lớn chu kỳ EIT có đỉnh hẹp giống mẫu mô phỏng thở có co rút. |
| `analysis_bt_eupnea` | Эупноэ | Eupnea | 正常呼吸 | Thở bình thường |
| `analysis_bt_gasping` | Гаспинг | Gasping | 喘息 | Thở hổn hển |
| `analysis_bt_periodic` | Периодическое дыхание | Periodic breathing | 周期性呼吸 | Thở tuần hoàn |
| `analysis_bt_restrictive` | Дыхание с рестрикцией | Restrictive breathing | 限制性呼吸 | Thở hạn chế |
| `analysis_bt_tachypnea` | Тахипноэ | Tachypnea | 呼吸急促 | Thở nhanh |
| `analysis_breathing_identification_disabled` | Идентификация типа дыхания выключена | Breathing pattern identification is off | 呼吸类型识别已关闭 | Tính năng nhận dạng kiểu thở đã tắt |
| `analysis_current_type` | Текущий тип дыхания | Current breathing type | 当前呼吸类型 | Loại thở hiện tại |
| `analysis_tab_global` | Аэрация ГЛОБАЛЬНАЯ | GLOBAL Aeration | 全局 通气 | Thông khí TOÀN THỂ |
| `analysis_tab_pathology` | Тип дыхания | Breathing type | 呼吸类型 | Kiểu thở |
| `analysis_global_plethysmogram` | Глобальная плетизмограмма | Global plethysmogram | 全局容积描记波形 | Dạng sóng thể tích toàn phổi |
| `analysis_respiratory_rate` | Частота дыхания | Respiratory rate | 呼吸频率 | Tần số thở |
| `analysis_tab_regional` | Аэрация РЕГИОНАРНАЯ | REGIONAL Aeration | 区域 通气 | Thông khí KHU VỰC |
| **Экран «Настройки ЭИТ»** | | | | |
| `eit_group_acquisition` | Параметры ЭИТ | EIT parameters | EIT 参数 | Thông số EIT |
| `eit_group_map` | Динамическая визуализация | Dynamic visualization | 动态可视化 | Hiển thị động |
| `eit_group_presentation` | Графическая информация | Graphical information | 图形信息 | Thông tin đồ họa |
| `eit_breathing_model_algorithm` | Алгоритм распознавания дыхания | Breathing recognition algorithm | 呼吸识别算法 | Thuật toán nhận dạng kiểu thở |
| `eit_breathing_model_system` | По системным настройкам | Use system settings | 使用系统设置 | Dùng cài đặt hệ thống |
| `eit_breathing_model_centroid` | Метод ближайшего центра класса | Nearest centroid | 最近质心法 | Phương pháp trọng tâm gần nhất |
| `eit_breathing_model_lda` | Линейный дискриминантный анализ (LDA) | Linear discriminant analysis (LDA) | 线性判别分析（LDA） | Phân tích biệt thức tuyến tính (LDA) |
| `eit_breathing_model_logreg` | Логистическая регрессия | Logistic regression | 逻辑回归 | Hồi quy logistic |
| `eit_breathing_model_nb` | Наивный байесовский классификатор | Naive Bayes | 朴素贝叶斯 | Bộ phân loại Bayes ngây thơ |
| `eit_breathing_model_knn` | Метод k ближайших соседей (kNN) | k-nearest neighbors (kNN) | k 近邻法（kNN） | k láng giềng gần nhất (kNN) |
| `eit_breathing_model_svm` | Метод опорных векторов (SVM) | Support vector machine (SVM) | 支持向量机（SVM） | Máy vectơ hỗ trợ (SVM) |
| `eit_breathing_model_cart` | Дерево решений (CART) | Decision tree (CART) | 决策树（CART） | Cây quyết định (CART) |
| `eit_breathing_model_rf` | Случайный лес | Random forest | 随机森林 | Rừng ngẫu nhiên |
| `eit_breathing_model_gb` | Градиентный бустинг | Gradient boosting | 梯度提升 | Tăng cường gradient |
| `eit_breathing_model_mlp` | Многослойный перцептрон (MLP) | Multilayer perceptron (MLP) | 多层感知机（MLP） | Perceptron đa lớp (MLP) |
| `sys_element_eit_settings_breathing_model_algorithm` | Выбор алгоритма распознавания дыхания | Breathing recognition algorithm selection | 呼吸识别算法选择 | Chọn thuật toán nhận dạng kiểu thở |
| `eit_belts_label` | Количество электродных поясов | Number of electrode belts | 电极带数 | Số vòng điện cực |
| `eit_patient_tilt_label` | Положение пациента (наклон вправо +) | Patient position (right tilt +) | 患者体位（右倾为正） | Tư thế bệnh nhân (nghiêng phải +) |
| `eit_unit_degrees` | ° | ° | ° | ° |
| `eit_btn_reset` | Сбросить настройки | Reset settings | 重置设置 | Đặt lại cài đặt |
| `eit_btn_save` | Сохранить настройки ЭИТ | Save EIT settings | 保存 EIT 设置 | Lưu cài đặt EIT |
| `eit_current_label` | Сила инжектируемого тока | Injected current amplitude | 注入电流强度 | Cường độ dòng tiêm |
| `eit_current_placeholder` | Сила тока | Current | 电流 | Dòng điện |
| `eit_duration_limit_label` | Порог длительности ЭИТ | EIT time limit | EIT 时限 | Giới hạn thời gian EIT |
| `eit_electrode_usage_limit_label` | Порог времени использования ЭС | Electrode system usage time limit | 电极系统使用时限 | Giới hạn thời gian sử dụng hệ điện cực |
| `eit_duration_limit_off` | Выключено | Off | 关闭 | Tắt |
| `eit_duration_limit_minutes` | мин | min | 分钟 | phút |
| `eit_parameter_decrease` | Уменьшить значение «{parameter}» | Decrease value for {parameter} | 减小“{parameter}”的值 | Giảm giá trị của {parameter} |
| `eit_parameter_increase` | Увеличить значение «{parameter}» | Increase value for {parameter} | 增大“{parameter}”的值 | Tăng giá trị của {parameter} |
| `eit_electrodes_label` | Количество электродов | Number of electrodes | 电极数量 | Số điện cực |
| `eit_freq_label` | Частота инжектируемого тока | Injected current frequency | 注入电流频率 | Tần số dòng tiêm |
| `eit_freq_placeholder` | Частота | Frequency | 频率 | Tần số |
| `eit_pathology_label` | Идентификация и отображение типа патологического дыхания | Identification and display of pathological breathing type | 病理呼吸类型 识别与显示 | Nhận dạng và hiển thị loại thở bệnh lý |
| `eit_diagnosis_catalog_label` | Справочник диагнозов | Diagnosis catalogue | 诊断目录 | Danh mục chẩn đoán |
| `eit_icd10` | МКБ-10 | ICD-10 | ICD-10 | ICD-10 |
| `eit_icd11` | МКБ-11 | ICD-11 | ICD-11 | ICD-11 |
| `eit_unit_khz` | кГц | kHz | 千赫 | kHz |
| `eit_unit_ma` | мА | mA | 毫安 | mA |
| `eit_unit_pcs` | шт | pcs | 个 | cái |
| `eit_color_map_label` | Цветовая карта | Colour map | 色彩映射 | Bản đồ màu |
| `eit_custom_color_low` | Цвет 1 | Colour 1 | 颜色 1 | Màu 1 |
| `eit_custom_color_high` | Цвет 2 | Colour 2 | 颜色 2 | Màu 2 |
| `eit_custom_color` | Цвет | Colour | 颜色 | Màu |
| `eit_viz_1color` | 1 цвет | 1 colour | 1色 | 1 màu |
| `eit_viz_2colors` | 2 цвета | 2 colours | 2色 | 2 màu |
| `eit_viz_color_label` | Задание цвета динамической визуализации дыхательного цикла | Colour mode of breathing cycle dynamic visualisation | 呼吸周期动态 可视化颜色设置 | Màu sắc hình ảnh động của chu kỳ thở |
| `eit_viz_standard` | Стандартное | Standard | 标准 | Tiêu chuẩn |
| `color_map_medical_blue_amber` | Медицинская: синий — янтарный | Medical: blue — amber | 医疗：蓝色—琥珀色 | Y khoa: xanh lam — hổ phách |
| `color_map_blue_red` | Синий — красный | Blue — red | 蓝色—红色 | Xanh lam — đỏ |
| `color_map_cyan_orange` | Голубой — оранжевый | Cyan — orange | 青色—橙色 | Lục lam — cam |
| `color_map_teal_coral` | Бирюзовый — коралловый | Teal — coral | 蓝绿色—珊瑚色 | Xanh ngọc — san hô |
| `color_map_indigo_yellow` | Индиго — жёлтый | Indigo — yellow | 靛蓝—黄色 | Chàm — vàng |
| `color_map_purple_lime` | Фиолетовый — лайм | Purple — lime | 紫色—青柠色 | Tím — chanh |
| `color_map_green_magenta` | Зелёный — маджента | Green — magenta | 绿色—品红色 | Xanh lá — đỏ tía |
| `color_map_navy_gold` | Тёмно-синий — золотой | Navy — gold | 海军蓝—金色 | Xanh hải quân — vàng kim |
| `color_map_ice_fire` | Лёд — пламя | Ice — fire | 冰—火 | Băng — lửa |
| `color_map_emerald_violet` | Изумрудный — фиолетовый | Emerald — violet | 祖母绿—紫罗兰 | Lục bảo — tím |
| `color_map_sky_rose` | Небесный — розовый | Sky — rose | 天蓝—玫红 | Da trời — hồng |
| `color_map_mint_ruby` | Мятный — рубиновый | Mint — ruby | 薄荷色—红宝石色 | Bạc hà — hồng ngọc |
| `color_map_azure_tangerine` | Лазурный — мандариновый | Azure — tangerine | 天蓝—橘色 | Xanh da trời — quýt |
| `color_map_turquoise_pink` | Бирюзовый — розовый | Turquoise — pink | 绿松石色—粉色 | Ngọc lam — hồng |
| `color_map_monochrome` | Монохромная | Monochrome | 单色 | Đơn sắc |
| `color_map_custom` | Пользовательская | Custom | 自定义 | Tùy chỉnh |
| **Экран «Экспорт данных»** | | | | |
| `exp_btn_details` | Подробнее | Details | 详情 | Chi tiết |
| `exp_btn_generate` | Сформировать | Generate | 生成 | Tạo |
| `exp_btn_reset` | Сбросить настройки | Reset settings | 重置设置 | Đặt lại cài đặt |
| `exp_format_title` | Формат экспорта | Export format | 导出格式 | Định dạng xuất |
| `exp_history_title` | История исследований | Study history | 检查历史 | Lịch sử nghiên cứu |
| `exp_prev_study` | Предыдущее исследование ЭИТ | Previous EIT study | 上次EIT检查 | Nghiên cứu EIT trước |
| **Экран «Отчёты»** | | | | |
| `rep_btn_generate` | Сформировать отчёт | Generate report | 生成报告 | Tạo báo cáo |
| `rep_btn_print` | Печать | Print | 打印 | In |
| `rep_btn_reset` | Сбросить параметры | Reset parameters | 重置参数 | Đặt lại thông số |
| `rep_btn_view` | Просмотр | View | 查看 | Xem |
| `rep_conclusion` | ЗАКЛЮЧЕНИЕ | CONCLUSION | 结论 | KẾT LUẬN |
| `rep_create_new` | Сформировать новый отчёт | Create new report | 创建新报告 | Tạo báo cáo mới |
| `rep_eit_study` | Исследование ЭИТ | EIT Study | EIT检查 | Nghiên cứu EIT |
| `rep_indicators` | Набор показателей | Indicator set | 指标集 | Bộ chỉ số |
| `rep_indicators_section` | ПОКАЗАТЕЛИ ВЕНТИЛЯЦИИ | VENTILATION INDICATORS | 通气指标 | CHỈ SỐ THÔNG KHÍ |
| `rep_new_btn` | + Новый отчёт | + New report | + 新报告 | + Báo cáo mới |
| `rep_patient` | Пациент | Patient | 患者 | Bệnh nhân |
| `rep_study_id` | ID исследования | Study ID | 检查 ID | Mã nghiên cứu |
| `rep_metrics` | Показатели | Metrics | 指标 | Chỉ số |
| `rep_metric` | Показатель | Metric | 指标 | Chỉ số |
| `rep_value` | Значение | Value | 值 | Giá trị |
| `rep_unit` | Единица измерения | Unit | 单位 | Đơn vị |
| `rep_global_aeration` | Глобальная аэрация | Global aeration | 全肺充气 | Mức độ chứa khí toàn phổi |
| `rep_roi` | Область интереса {number} | Region of interest {number} | 感兴趣区域 {number} | Vùng quan tâm {number} |
| `rep_breathing_type` | Тип дыхания | Breathing type | 呼吸类型 | Kiểu thở |
| `rep_trends` | Тренды | Trends | 趋势 | Xu hướng |
| `rep_intervals` | Число интервалов | Interval count | 间隔数 | Số khoảng thời gian |
| `rep_quality` | Качество данных | Data quality | 数据质量 | Chất lượng dữ liệu |
| `rep_quality_valid` | В норме | Valid | 正常 | Hợp lệ |
| `rep_quality_degraded` | Сниженное | Degraded | 较低 | Suy giảm |
| `rep_quality_stale` | Без обновления | Stale | 未更新 | Chưa cập nhật |
| `rep_quality_unavailable` | Недоступно | Unavailable | 不可用 | Không khả dụng |
| `sys_element_reports_kind_selector` | Тип отчёта | Report type | 报告类型 | Loại báo cáo |
| `rep_kind_study` | Отчёт по исследованию | Study report | 检查报告 | Báo cáo nghiên cứu |
| `rep_kind_adverse` | Отчёт о неблагоприятных событиях и явлениях | Adverse events and effects report | 不良事件和表现报告 | Báo cáo sự kiện và biểu hiện bất lợi |
| `rep_events` | События | Events | 事件 | Sự kiện |
| `rep_event_time` | Время (UTC) | Time (UTC) | 时间（UTC） | Thời gian (UTC) |
| `rep_event_type` | Тип | Type | 类型 | Loại |
| `rep_event_description` | Описание | Description | 描述 | Mô tả |
| `rep_event_system` | Системное событие | System event | 系统事件 | Sự kiện hệ thống |
| `rep_event_alarm` | Тревога | Alarm | 报警 | Cảnh báo |
| `rep_event_operator` | Оператор | Operator | 操作员 | Thao tác viên |
| `rep_no_events` | Нет зарегистрированных событий | No recorded events | 无记录事件 | Không có sự kiện đã ghi nhận |
| `rep_page` | Страница | Page | 页 | Trang |
| `rep_software_prototype` | Прототип системы мониторинга состояния легких младенцев на основе электроимпедансной томографии | Prototype system for monitoring infant lung condition using electrical impedance tomography | 基于电阻抗断层成像的婴儿肺部状况监测系统原型 | Nguyên mẫu hệ thống theo dõi tình trạng phổi của trẻ nhũ nhi dựa trên chụp cắt lớp trở kháng điện |
| `rep_medical_record` | Номер медкарты | Medical record number | 病历号 | Số hồ sơ bệnh án |
| `rep_study_status` | Статус исследования | Study status | 检查状态 | Trạng thái nghiên cứu |
| `rep_source` | Источник данных | Data source | 数据来源 | Nguồn dữ liệu |
| `rep_test_data` | Тестовый режим | Test mode | 测试模式 | Chế độ thử nghiệm |
| `rep_session_duration` | Длительность исследования | Study duration | 检查时长 | Thời lượng nghiên cứu |
| `rep_active_duration` | Время без пауз | Time excluding pauses | 扣除暂停后的时长 | Thời gian không tính lúc tạm dừng |
| `rep_period_duration` | Длительность периода отчёта | Report period duration | 报告时段长度 | Thời lượng kỳ báo cáo |
| `rep_average` | Среднее | Mean | 平均值 | Trung bình |
| `rep_min` | Минимум | Minimum | 最小值 | Tối thiểu |
| `rep_max` | Максимум | Maximum | 最大值 | Tối đa |
| `rep_stats_basis` | Сводка по интервалам, целиком входящим в период отчёта. Для каждого показателя учтены доступные значения из интервалов с нормальным качеством. | The summary covers intervals fully inside the report period. Each metric uses available values from intervals marked valid. | 汇总仅包含完全位于报告时段内的间隔。各项指标均使用质量标记为正常的间隔中的可用值。 | Bản tổng hợp dùng các khoảng nằm trọn trong kỳ báo cáo. Mỗi chỉ số dùng các giá trị có sẵn từ những khoảng có chất lượng hợp lệ. |
| `rep_global_signal` | Глобальный сигнал ЭИТ | Global EIT signal | 全局 EIT 信号 | Tín hiệu EIT toàn phổi |
| `rep_metric_eeli` | EELI | EELI | EELI | EELI |
| `rep_metric_tvi` | TVi | TVi | TVi | TVi |
| `rep_regions` | Области интереса | Regions of interest | 感兴趣区域 | Các vùng quan tâm |
| `rep_right_distribution` | Доля правого лёгкого | Right lung share | 右肺占比 | Tỷ lệ phổi phải |
| `rep_left_distribution` | Доля левого лёгкого | Left lung share | 左肺占比 | Tỷ lệ phổi trái |
| `rep_trend_charts` | Графики трендов | Trend charts | 趋势图 | Biểu đồ xu hướng |
| `rep_chart_period` | Данные на графиках с {start} по {end}. | Chart data from {start} to {end}. | 图表数据时段为 {start} 至 {end}。 | Dữ liệu trên biểu đồ từ {start} đến {end}. |
| `rep_chart_basis` | Столбцы показывают значения интервалов с нормальным качеством. Ширина столбца соответствует длительности интервала. | Bars show the values of intervals with valid data. Each bar spans its interval. | 柱形表示质量正常的间隔数值，柱宽对应间隔时长。 | Các cột biểu thị giá trị của những khoảng hợp lệ. Chiều rộng mỗi cột tương ứng với thời lượng của khoảng đó. |
| `rep_no_chart_data` | Нет доступных значений для графиков. | No values available to plot. | 没有可用于绘图的数值。 | Không có giá trị để vẽ biểu đồ. |
| `rep_trend_table` | Таблица трендов | Trend table | 趋势表 | Bảng xu hướng |
| `rep_no_intervals` | Нет полных сохранённых интервалов за выбранный период. | There are no complete stored intervals in the selected period. | 所选时段内没有完整的已保存间隔。 | Không có khoảng đã lưu nào nằm trọn trong thời gian đã chọn. |
| `rep_elapsed` | Время от начала периода | Elapsed time in report period | 报告时段内的经过时间 | Thời gian từ đầu kỳ báo cáo |
| `rep_valid_total` | В норме / всего | Valid / total | 正常 / 总数 | Hợp lệ / tổng số |
| `rep_trend_table_single` | Одна строка на сохранённый интервал. Значения отображаются для интервалов с нормальным качеством. | One row per stored interval. Values are shown for intervals marked valid. | 每行对应一个已保存间隔。仅显示质量标记为正常的间隔的数值。 | Mỗi hàng tương ứng với một khoảng đã lưu. Chỉ hiển thị giá trị của những khoảng hợp lệ. |
| `rep_trend_table_grouped` | Соседние интервалы объединены в строки. В каждой строке показаны средние по значениям нормального качества. | Adjacent intervals are grouped into rows. Each row shows mean values from intervals marked valid. | 相邻间隔合并在同一行。每行显示质量标记为正常的间隔的平均值。 | Các khoảng liền kề được nhóm thành từng hàng. Mỗi hàng hiển thị giá trị trung bình của các khoảng hợp lệ. |
| `rep_minutes` | мин | min | 分 | phút |
| `rep_seconds` | с | s | 秒 | giây |
| `rep_hours` | ч | h | 时 | giờ |
| `rep_days` | д | d | 天 | ngày |
| `sys_element_reports_trend_charts` | Графики в новых отчётах | Charts in new reports | 在新报告中显示趋势图 | Biểu đồ trong báo cáo mới |
| `sys_element_reports_trend_table` | Таблица трендов в новых отчётах | Trend table in new reports | 在新报告中显示趋势表 | Bảng xu hướng trong báo cáo mới |
| `rep_period` | Период (UTC) | Period (UTC) | 时间段（UTC） | Khoảng thời gian (UTC) |
| `rep_period_from` | С | From | 从 | Từ |
| `rep_period_to` | По | To | 至 | Đến |
| `rep_preview_empty` | Выберите отчёт из списка или сформируйте новый | Select a report from the list or create a new one | 从列表中选择报告 或创建新报告 | Chọn báo cáo từ danh sách hoặc tạo báo cáo mới |
| `rep_preview_title` | Предварительный просмотр | Preview | 预览 | Xem trước |
| `rep_report_name` | Наименование отчёта | Report name | 报告名称 | Tên báo cáo |
| `rep_saved_reports` | Сохранённые отчёты | Saved reports | 已保存报告 | Báo cáo đã lưu |
| **Экран «Служебная информация»** | | | | |
| `svc_btn_add` | + Добавить событие | + Add event | + 添加事件 | + Thêm sự kiện |
| `svc_all_studies_label` | Протокол событий всех исследований | All studies event log | 所有检查事件记录 | Nhật ký sự kiện của tất cả nghiên cứu |
| `svc_btn_reset_filter` | Сбросить | Reset | 重置 | Đặt lại |
| `svc_col_datetime` | Дата / Время | Date / Time | 日期 / 时间 | Ngày / Giờ |
| `svc_col_desc` | Описание | Description | 描述 | Mô tả |
| `svc_col_num` | № | # | 序 | STT |
| `svc_col_type` | Тип | Type | 类型 | Loại |
| `svc_dlg_cancel` | Отмена | Cancel | 取消 | Hủy |
| `svc_dlg_datetime` | Дата и время: | Date and time: | 日期和时间: | Ngày và giờ: |
| `svc_dlg_desc` | Описание: | Description: | 描述: | Mô tả: |
| `svc_dlg_desc_hint` | Введите описание события... | Enter event description... | 请输入事件描述... | Nhập mô tả sự kiện... |
| `svc_dlg_save` | Сохранить | Save | 保存 | Lưu |
| `svc_dlg_title` | Добавить событие | Add event | 添加事件 | Thêm sự kiện |
| `svc_dlg_type` | Тип события: | Event type: | 事件类型: | Loại sự kiện: |
| `svc_filter_all` | Все типы | All types | 所有类型 | Tất cả loại |
| `svc_filter_period` | Период: | Period: | 时间范围: | Khoảng thời gian: |
| `svc_filter_to` | — | to | 至 | đến |
| `svc_filter_type` | Фильтр по типу: | Filter by type: | 按类型筛选: | Lọc theo loại: |
| `svc_no_events` | Нет зарегистрированных событий | No events recorded | 暂无记录事件 | Không có sự kiện nào |
| `svc_scope_all` | Все исследования | All studies | 所有检查 | Tất cả nghiên cứu |
| `svc_scope_current` | Текущее исследование | Current study | 当前检查 | Nghiên cứu hiện tại |
| `svc_session_label` | Протокол событий текущего сеанса | Current session event log | 当前会话事件记录 | Nhật ký sự kiện phiên hiện tại |
| `svc_study_ref` | Исследование | Study | 检查 | Nghiên cứu |
| `svc_type_adverse_event` | Неблагоприятное событие | Adverse event | 不良事件 | Sự kiện bất lợi |
| `svc_type_adverse_phenom` | Неблагоприятное явление | Adverse phenomenon | 不良现象 | Hiện tượng bất lợi |
| `svc_type_operator_note` | Замечание оператора | Operator note | 操作员备注 | Ghi chú của thao tác viên |
| `svc_type_tech_error` | Техническая ошибка | Technical error | 技术故障 | Lỗi kỹ thuật |
| `svc_tab_general` | Общий журнал | General log | 常规日志 | Nhật ký chung |
| `sys_element_service_adverse_tab` | Неблагоприятные события и явления | Adverse events and effects | 不良事件和表现 | Sự kiện và biểu hiện bất lợi |
| `svc_classification_gost` | Код и название по ГОСТ Р 55746-2015 | Code and title in GOST R 55746-2015 | ГОСТ Р 55746-2015 代码和名称 | Mã và tên theo GOST R 55746-2015 |
| `svc_classification_imdrf` | Код и название по IMDRF, приложение E | Code and title in IMDRF Annex E | IMDRF 附录 E 代码和名称 | Mã và tên theo Phụ lục E của IMDRF |
| `svc_classification_select` | Выберите код и название | Select a code and title | 请选择代码和名称 | Chọn mã và tên |
| `svc_code_1002` | Отказ активации | Failure to activate | 启动失败 | Không kích hoạt được |
| `svc_code_1005` | Задержка активации | Delayed activation | 启动延迟 | Kích hoạt chậm |
| `svc_code_1102` | Проблема сети | Network problem | 网络问题 | Sự cố mạng |
| `svc_code_1201` | Проблема прикладной программы | Application software problem | 应用软件问题 | Sự cố phần mềm ứng dụng |
| `svc_code_1300` | Подключение или установка | Connection or installation | 连接或安装 | Kết nối hoặc lắp đặt |
| `svc_code_2300` | Прочие | Other | 其他 | Khác |
| `svc_code_2402` | Неправильный или неадекватный результат | Incorrect or inadequate result | 结果错误或不充分 | Kết quả sai hoặc không phù hợp |
| `svc_code_2601` | Проблема системы сигнализации изделия | Device alarm system problem | 设备报警系统问题 | Sự cố hệ thống cảnh báo của thiết bị |
| `svc_code_2900` | Ошибка применения | Use error | 使用错误 | Lỗi sử dụng |
| `svc_code_E1704` | Ожог | Burn(s) | 烧伤 | Bỏng |
| `svc_code_E170501` | Жжение кожи | Skin Burning Sensation | 皮肤灼热感 | Cảm giác nóng rát da |
| `svc_code_E171601` | Покраснение кожи (эритема) | Erythema | 皮肤红斑 | Ban đỏ |
| `svc_code_E2311` | Дискомфорт | Discomfort | 不适 | Khó chịu |
| `svc_code_E2330` | Боль | Pain | 疼痛 | Đau |
| `svc_code_E2402` | Подходящий термин или код отсутствует | Appropriate Term / Code Not Available | 无适用术语或代码 | Không có thuật ngữ hoặc mã phù hợp |
| **Экран «Качество сигнала»** | | | | |
| `sq_btn_calibrate` | Калибровка | Calibrate | 校准 | Hiệu chỉnh |
| `sq_calibration_failed` | Калибровка отклонена: проверьте электроды {electrodes} | Calibration failed: check electrodes {electrodes} | 校准失败：请检查电极 {electrodes} | Hiệu chỉnh thất bại: kiểm tra điện cực {electrodes} |
| `sq_calibration_no_study` | Сначала подготовьте исследование пациента | Prepare a patient study before calibration | 请先准备患者检查 | Hãy chuẩn bị nghiên cứu bệnh nhân trước khi hiệu chỉnh |
| `sq_calibration_running` | Выполняется калибровка… | Calibration in progress… | 正在校准… | Đang hiệu chỉnh… |
| `sq_calibration_success` | Калибровка завершена и сохранена в исследовании | Calibration completed and saved in the study | 校准完成并已保存到检查中 | Hiệu chỉnh hoàn tất và đã lưu vào nghiên cứu |
| `sq_quality_adequate` | Адекватный | Adequate | 适中 | Phù hợp |
| `sq_quality_insufficient` | Недостаточно | Insufficient | 不足 | Không đủ |
| `sq_quality_strong` | Сильный | Strong | 强 | Mạnh |
| `sq_quality_tech_error` | Техническая ошибка | Technical error | 技术故障 | Lỗi kỹ thuật |
| `sq_quality_weak` | Слабый | Weak | 弱 | Yếu |
| `sq_status_blocked` | Пригодных измерений: {percent}% · старт заблокирован | Usable measurements: {percent}% · start blocked | 可用测量：{percent}% · 已阻止开始 | Phép đo sử dụng được: {percent}% · đã chặn bắt đầu |
| `sq_status_ready` | Пригодных измерений: {percent}% · старт разрешён | Usable measurements: {percent}% · start allowed | 可用测量：{percent}% · 允许开始 | Phép đo sử dụng được: {percent}% · được phép bắt đầu |
| `sq_status_waiting` | Ожидание данных диагностики электродов | Waiting for electrode diagnostics | 正在等待电极诊断数据 | Đang chờ dữ liệu chẩn đoán điện cực |
| **Экран «Системная информация»** | | | | |
| `sys_device_id` | ID устройства: | Device ID: | 设备ID: | ID thiết bị: |
| `sys_element_main_mvi` | Отображать MVi | Show MVi | 显示 MVi | Hiển thị MVi |
| `sys_element_main_breathing_type` | Тип дыхания в верхней панели | Breathing type in status bar | 状态栏中的呼吸类型 | Loại thở trên thanh trạng thái |
| `sys_element_main_alarm` | Индикатор тревоги в верхней панели | Status bar alarm indicator | 状态栏警报指示 | Chỉ báo cảnh báo trên thanh trạng thái |
| `sys_element_main_live_mode_icon` | Пиктограмма младенца в верхней панели | Infant pictogram in the status bar | 状态栏中的婴儿图标 | Biểu tượng trẻ nhũ nhi trên thanh trạng thái |
| `sys_element_eit_settings_duration_limit` | Настройка порога длительности ЭИТ | EIT time limit setting | EIT 时限设置 | Cài đặt giới hạn thời gian EIT |
| `sys_element_eit_settings_electrode_usage_limit` | Настройка порога времени использования ЭС | Electrode system usage limit setting | 电极系统使用时限设置 | Cài đặt giới hạn sử dụng hệ điện cực |
| `sys_element_eit_settings_patient_tilt` | Положение пациента | Patient position | 患者体位 | Tư thế bệnh nhân |
| `sys_engineering_graph_period` | Период отображения данных на графиках: | Data display period on charts: | 图表数据的显示时段： | Khoảng thời gian hiển thị dữ liệu trên biểu đồ: |
| `sys_engineering_graph_period_value` | {seconds} с | {seconds} s | {seconds} 秒 | {seconds} giây |
| `sys_engineering_tab_appearance` | Внешний вид | Appearance | 外观 | Giao diện |
| `sys_engineering_tab_reference` | Справка | Reference | 参考 | Tham khảo |
| `sys_reference_title` | Обозначения и сокращения | Symbols and abbreviations | 符号和缩写 | Ký hiệu và chữ viết tắt |
| `sys_reference_hint` | Краткая расшифровка обозначений, используемых на экранах мониторинга, анализа и трендов. | A quick reference for symbols used on monitoring, analysis, and trend screens. | 监测、分析和趋势界面中所用符号的简要说明。 | Giải thích nhanh các ký hiệu trên màn hình theo dõi, phân tích và xu hướng. |
| `sys_reference_event` | Событие мониторинга. Число после буквы — порядковый номер маркера в исследовании. | Monitoring event. The following number is the marker sequence within the study. | 监测事件。字母后的数字表示该检查中的标记顺序。 | Sự kiện theo dõi. Số sau chữ cái là thứ tự dấu mốc trong nghiên cứu. |
| `sys_reference_delta_z` | Изменение электрического импеданса относительно опорного состояния. | Electrical impedance change relative to the reference state. | 相对于参考状态的电阻抗变化。 | Thay đổi trở kháng điện so với trạng thái tham chiếu. |
| `sys_reference_conductivity` | Реконструированная относительная электрическая проводимость сечения. | Reconstructed relative electrical conductivity of the cross-section. | 截面的重建相对电导率。 | Độ dẫn điện tương đối được tái tạo của mặt cắt. |
| `sys_reference_eeli` | Конечно-экспираторный индекс импеданса лёгких — уровень в конце выдоха. | End-expiratory lung impedance index — the level at the end of expiration. | 呼气末肺阻抗指数，即呼气结束时的水平。 | Chỉ số trở kháng phổi cuối thì thở ra — mức tại cuối thì thở ra. |
| `sys_reference_eili` | Конечно-инспираторный индекс импеданса лёгких — уровень в конце вдоха. | End-inspiratory lung impedance index — the level at the end of inspiration. | 吸气末肺阻抗指数，即吸气结束时的水平。 | Chỉ số trở kháng phổi cuối thì hít vào — mức tại cuối thì hít vào. |
| `sys_reference_tvi` | Импедансная дыхательная вариация: разность EILI и EELI за дыхательный цикл, в условных единицах. | Impedance tidal variation: EILI minus EELI over one breath, in arbitrary units. | 阻抗潮气变化：一个呼吸周期内 EILI 与 EELI 之差，单位为任意单位。 | Biến thiên khí lưu thông theo trở kháng: EILI trừ EELI trong một nhịp thở, theo đơn vị quy ước. |
| `sys_reference_mvi` | Импедансная минутная вентиляция: TVi × RRi, в условных единицах в минуту; не литры в минуту. | Impedance minute ventilation: TVi × RRi in arbitrary units per minute; not litres per minute. | 阻抗分钟通气量：TVi × RRi，单位为任意单位/分钟，并非升/分钟。 | Thông khí phút theo trở kháng: TVi × RRi, đơn vị quy ước/phút; không phải lít/phút. |
| `sys_reference_rr` | Частота дыхания — количество дыхательных циклов в минуту. | Respiratory rate — the number of breathing cycles per minute. | 呼吸频率，即每分钟的呼吸周期数。 | Tần số thở — số chu kỳ hô hấp trong một phút. |
| `sys_reference_rl` | Отношение вентиляции правого лёгкого к вентиляции левого лёгкого. | Right-lung ventilation divided by left-lung ventilation. | 右肺通气量与左肺通气量之比。 | Tỷ số thông khí phổi phải trên thông khí phổi trái. |
| `sys_reference_vd` | Отношение вентиляции вентральной области к вентиляции дорсальной области. | Ventral-region ventilation divided by dorsal-region ventilation. | 腹侧区域通气量与背侧区域通气量之比。 | Tỷ số thông khí vùng bụng trên thông khí vùng lưng. |
| `sys_reference_roi` | Область интереса — выделенная часть реконструированного сечения для регионарного анализа. | Region of interest — a selected part of the reconstructed cross-section for regional analysis. | 感兴趣区域，即用于区域分析的重建截面选定部分。 | Vùng quan tâm — phần được chọn của mặt cắt tái tạo để phân tích khu vực. |
| `sys_reference_n_percent` | Доля вентиляции выбранной области в общей вентиляции, в процентах. | The selected region's share of total ventilation, in percent. | 所选区域占总通气量的百分比。 | Tỷ lệ thông khí của vùng được chọn trong tổng thông khí, tính bằng phần trăm. |
| `sys_reference_peep` | Положительное давление в конце выдоха. | Positive end-expiratory pressure. | 呼气末正压。 | Áp lực dương cuối thì thở ra. |
| `sys_reference_rts` | Регионарный дыхательный сигнал, используемый при расчёте карты тихих пространств. | Regional tidal signal used to calculate the Silent Spaces map. | 用于计算静默空间图的区域潮气信号。 | Tín hiệu khí lưu thông khu vực dùng để tính bản đồ vùng im lặng. |
| `sys_reference_cov` | Центр вентиляции — координата распределения вентиляции по выбранной оси. | Centre of ventilation — the ventilation-distribution coordinate along the selected axis. | 通气中心，即沿所选轴的通气分布坐标。 | Tâm thông khí — tọa độ phân bố thông khí theo trục đã chọn. |
| `sys_reference_silent_spaces` | Зависимые и независимые тихие пространства — области с низким регионарным дыхательным сигналом. | Dependent and non-dependent Silent Spaces — regions with low regional tidal signal. | 依赖区和非依赖区静默空间，即区域潮气信号较低的区域。 | Vùng im lặng phụ thuộc và không phụ thuộc — các vùng có tín hiệu khí lưu thông khu vực thấp. |
| `sys_reference_fls` | Функциональный размер лёгких — доля пикселей с зарегистрированной вентиляцией. | Functional lung size — the proportion of pixels with detected ventilation. | 功能肺大小，即检测到通气的像素比例。 | Kích thước phổi chức năng — tỷ lệ pixel phát hiện có thông khí. |
| `sys_reference_trend_points` | BB — точки по завершённым дыхательным циклам; TB — точки по временным интервалам. | BB — completed-breath points; TB — time-interval points. | BB 表示完整呼吸周期点；TB 表示时间间隔点。 | BB — điểm theo chu kỳ thở hoàn chỉnh; TB — điểm theo khoảng thời gian. |
| `sys_reference_au` | Условные единицы: относительная величина без объёмной калибровки. | Arbitrary units: a relative value without volumetric calibration. | 任意单位：未经体积校准的相对值。 | Đơn vị quy ước: giá trị tương đối chưa hiệu chuẩn thể tích. |
| `eit_background_color` | Цвет заднего фона: | Background colour: | 背景颜色： | Màu nền: |
| `eit_background_picker_title` | Выбор цвета заднего фона | Select background colour | 选择背景颜色 | Chọn màu nền |
| `eit_background_reset` | По умолчанию | Reset to default | 恢复默认 | Đặt lại mặc định |
| `eit_waveform_fill` | Показывать заливку под графиками | Show fill below charts | 显示图表下方填充 | Hiển thị phần tô bên dưới biểu đồ |
| `sys_element_system_breathing_identification` | Идентификация типа дыхания | Breathing pattern identification | 呼吸类型识别 | Nhận dạng kiểu thở |
| `sys_element_analysis_breathing_tab` | Вкладка «Тип дыхания» | Breathing type tab | 呼吸类型选项卡 | Thẻ kiểu thở |
| `sys_element_analysis_breathing_waveform` | Глобальная плетизмограмма | Global plethysmogram | 全局容积描记波形 | Dạng sóng thể tích toàn phổi |
| `sys_element_analysis_breathing_rate` | Частота дыхания на вкладке «Тип дыхания» | Respiratory rate on the breathing type tab | 呼吸类型选项卡中的呼吸频率 | Tần số thở trên thẻ kiểu thở |
| `sys_element_system_section_load_ct` | Загрузить снимок КТ | Load CT image | 加载 CT 图像 | Tải ảnh CT |
| `sys_section_ct_filter` | Изображения (*.png *.jpg *.jpeg) | Images (*.png *.jpg *.jpeg) | 图像 (*.png *.jpg *.jpeg) | Hình ảnh (*.png *.jpg *.jpeg) |
| `sys_section_ct_preview` | Просмотр снимка КТ | CT image preview | CT 图像预览 | Xem trước ảnh CT |
| `sys_section_ct_error` | Не удалось открыть снимок. Выберите файл PNG или JPEG. | Could not open the image. Select a PNG or JPEG file. | 无法打开图像。请选择 PNG 或 JPEG 文件。 | Không thể mở ảnh. Hãy chọn tệp PNG hoặc JPEG. |
| `sys_section_ct_close` | Закрыть | Close | 关闭 | Đóng |
| `sys_engineering_peep_tab_visibility` | Показывать PEEP в правом меню | Show PEEP in the right menu | 在右侧菜单中显示 PEEP | Hiển thị PEEP trong menu bên phải |
| `sys_element_peep_map` | Карта тихих пространств | Silent Spaces map | 静默空间图 | Bản đồ vùng im lặng |
| `sys_element_peep_legend` | Легенда карты PEEP | PEEP map legend | PEEP 图例 | Chú giải bản đồ PEEP |
| `sys_element_peep_cov_hom` | Маркер CoVhom | CoVhom marker | CoVhom 标记 | Dấu CoVhom |
| `sys_element_peep_metrics` | Показатели PEEP | PEEP metrics | PEEP 指标 | Các chỉ số PEEP |
| `sys_element_peep_controls` | Кнопки и счётчики PEEP | PEEP controls and counters | PEEP 控件和计时器 | Điều khiển và bộ đếm PEEP |
| `sys_element_peep_tabs` | Панель вкладок PEEP | PEEP tab selector | PEEP 选项卡栏 | Thanh thẻ PEEP |
| `sys_element_peep_silent_spaces_tab` | Вкладка «Тихие пространства» | Silent Spaces tab | 静默空间选项卡 | Thẻ Vùng im lặng |
| `sys_element_peep_compliance_tab` | Вкладка «Комплайнс пикселей» | Pixel Compliance tab | 像素顺应性选项卡 | Thẻ Độ giãn nở theo điểm ảnh |
| `sys_element_peep_demo_impedance` | График глобальной аэрации | Global aeration waveform | 全肺充气波形 | Đường cong thông khí toàn phổi |
| `sys_element_peep_demo_pressure` | Кривые давления | Pressure waveform | 压力曲线 | Đường cong áp lực |
| `sys_element_peep_demo_metrics` | Ступень и показатели | Step and metrics | 阶梯和指标 | Bậc và chỉ số |
| `sys_element_peep_demo_summary` | Комплайнс пикселей — результат | Pixel compliance result | 像素顺应性结果 | Kết quả độ giãn nở theo điểm ảnh |
| `sys_element_peep_demo_titration` | График титрации | Titration chart | 滴定图 | Biểu đồ chuẩn độ |
| `sys_element_peep_demo_collapse_map` | Карта коллапса | Collapse map | 肺塌陷图 | Bản đồ xẹp phổi |
| `sys_element_peep_demo_ventilation_map` | Карта вентиляции | Ventilation map | 通气图 | Bản đồ thông khí |
| `sys_element_peep_demo_dynamic_map` | Динамическая карта | Dynamic map | 动态图 | Bản đồ động |
| `sys_element_peep_demo_distribution` | Соотношения A/P и L/R | A/P and L/R ratios | A/P 和 L/R 比值 | Tỷ lệ A/P và L/R |
| `sys_element_peep_comparison` | Кнопка «Сравнить ступени» | Compare steps button | 比较阶梯按钮 | Nút So sánh các bậc |
| `sys_element_peep_compare_selectors` | Сравнение ступеней — выбор ступеней | Step comparison selectors | 阶梯比较选择器 | Bộ chọn bậc để so sánh |
| `sys_element_peep_compare_aeration` | Сравнение ступеней — график аэрации | Step comparison aeration chart | 阶梯比较充气图 | Đồ thị thông khí khi so sánh bậc |
| `sys_element_peep_compare_pressure` | Сравнение ступеней — график PEEP | Step comparison PEEP chart | 阶梯比较 PEEP 图 | Đồ thị PEEP khi so sánh bậc |
| `sys_element_peep_compare_reference_map` | Сравнение ступеней — опорная карта | Step comparison reference map | 阶梯比较参考图 | Bản đồ tham chiếu khi so sánh bậc |
| `sys_element_peep_compare_selected_map` | Сравнение ступеней — карта выбранной ступени | Step comparison selected map | 阶梯比较选中阶梯图 | Bản đồ bậc được chọn để so sánh |
| `sys_element_peep_compare_change_map` | Сравнение ступеней — карта изменения комплайнса | Step comparison compliance change map | 阶梯比较顺应性变化图 | Bản đồ thay đổi độ giãn nở khi so sánh bậc |
| `sys_element_peep_compare_dynamic_map` | Сравнение ступеней — динамическая карта | Step comparison dynamic map | 阶梯比较动态图 | Bản đồ động khi so sánh bậc |
| `sys_element_peep_compare_metrics` | Сравнение ступеней — таблица показателей | Step comparison metrics table | 阶梯比较指标表 | Bảng chỉ số so sánh các bậc |
| `sys_element_peep_rvd_tab` | Вкладка RVD | RVD tab | RVD 选项卡 | Thẻ RVD |
| `sys_element_peep_rvd_map` | RVD: карта задержки | RVD delay map | RVD 延迟图 | Bản đồ độ trễ RVD |
| `sys_element_peep_rvd_curves` | RVD: региональные кривые | RVD regional curves | RVD 区域曲线 | Đường cong vùng RVD |
| `sys_element_peep_rvd_metrics` | RVD: числовые показатели | RVD numeric metrics | RVD 数值指标 | Chỉ số RVD |
| `sys_element_peep_rvd_regions` | RVD: выбор региона | RVD region selector | RVD 区域选择 | Chọn vùng RVD |
| `sys_element_peep_eeli_tab` | Вкладка «Падение EELI» | EELI loss tab | EELI 下降选项卡 | Thẻ mức giảm EELI |
| `sys_element_peep_eeli_summary` | Падение EELI — результат | EELI loss result | EELI 下降结果 | Kết quả mức giảm EELI |
| `sys_element_peep_eeli_curves` | Падение EELI — график | EELI loss chart | EELI 下降图表 | Biểu đồ mức giảm EELI |
| `sys_element_peep_eeli_metrics` | Падение EELI — выбор ступени и показатели | EELI loss step and metrics | EELI 下降阶梯与指标 | Bậc và chỉ số mức giảm EELI |
| `sys_element_peep_eeli_impedance` | Падение EELI — график аэрации | EELI loss aeration waveform | EELI 下降通气波形 | Đường cong thông khí của mức giảm EELI |
| `sys_element_peep_eeli_pressure` | Падение EELI — график давления | EELI loss pressure waveform | EELI 下降压力波形 | Đường cong áp lực của mức giảm EELI |
| `peep_pixel_compliance` | Комплайнс пикселей | Pixel Compliance | 像素顺应性 | Độ giãn nở theo điểm ảnh |
| `peep_demo_pressure_value` | PEEP, см вод. ст. | PEEP, cmH₂O | PEEP，cmH₂O | PEEP, cmH₂O |
| `peep_demo_step` | Ступень | Step | 阶梯 | Bậc |
| `peep_demo_collapse` | Коллапс | Collapse | 肺塌陷 | Xẹp phổi |
| `peep_demo_step_duration` | Длительность ступени | Step duration | 阶梯时长 | Thời lượng mỗi bậc |
| `peep_demo_duration_cycles` | {seconds} с · {cycles} циклов | {seconds} s · {cycles} breaths | {seconds} 秒 · {cycles} 次呼吸 | {seconds} giây · {cycles} nhịp thở |
| `peep_demo_lower_pressure` | Выбрать ступень с меньшим PEEP | Select a lower PEEP step | 选择较低的 PEEP 阶梯 | Chọn bậc PEEP thấp hơn |
| `peep_demo_higher_pressure` | Выбрать ступень с большим PEEP | Select a higher PEEP step | 选择较高的 PEEP 阶梯 | Chọn bậc PEEP cao hơn |
| `peep_demo_aeration` | Глобальная аэрация (ΔZ), усл. ед. | Global aeration (ΔZ), a.u. | 全肺充气（ΔZ），任意单位 | Thông khí toàn phổi (ΔZ), đơn vị tùy ý |
| `peep_demo_pressure` | Давление в дыхательных путях, см вод. ст. | Airway pressure, cmH₂O | 气道压力，cmH₂O | Áp lực đường thở, cmH₂O |
| `peep_demo_titration` | Титрация PEEP | PEEP titration | PEEP 滴定 | Chuẩn độ PEEP |
| `peep_demo_overdistension` | Перерастяжение | Overdistension | 过度膨胀 | Căng giãn quá mức |
| `peep_demo_compliance` | Комплайнс | Compliance | 顺应性 | Độ giãn nở |
| `peep_demo_compliance_unit` | мл/см вод. ст. | mL/cmH₂O | mL/cmH₂O | mL/cmH₂O |
| `peep_demo_collapse_map` | Карта коллапса | Collapse map | 肺塌陷图 | Bản đồ xẹp phổi |
| `peep_demo_ventilation_map` | Карта вентиляции | Ventilation map | 通气图 | Bản đồ thông khí |
| `peep_demo_dynamic_map` | Динамическая карта | Dynamic map | 动态图 | Bản đồ động |
| `peep_demo_ap` | A / P | A / P | A / P | A / P |
| `peep_demo_lr` | L / R | L / R | L / R | L / R |
| `peep_rvd_tab` | RVD | RVD | RVD | RVD |
| `peep_rvd_map` | Карта задержки вентиляции | Ventilation delay map | 通气延迟图 | Bản đồ độ trễ thông khí |
| `peep_rvd_curves` | Региональные кривые ΔZ, % | Regional ΔZ curves, % | 区域 ΔZ 曲线，% | Đường cong ΔZ theo vùng, % |
| `peep_rvd_inspiration` | Доля времени вдоха | Fraction of inspiratory time | 吸气时间占比 | Tỷ lệ thời gian hít vào |
| `peep_rvd_unavailable` | Недостаточно данных для расчёта RVD | Not enough data to calculate RVD | RVD 计算数据不足 | Không đủ dữ liệu để tính RVD |
| `peep_rvd_mean` | Средний RVD | Mean RVD | 平均 RVD | RVD trung bình |
| `peep_rvd_sd` | Разброс RVD (SD) | RVD spread (SD) | RVD 标准差 | Độ lệch chuẩn RVD |
| `peep_rvd_threshold` | Порог амплитуды ΔZ | ΔZ amplitude threshold | ΔZ 幅值阈值 | Ngưỡng biên độ ΔZ |
| `peep_rvd_percentage_points` | п. п. | pp | 百分点 | điểm % |
| `peep_rvd_ventral_left` | Передняя слева | Ventral left | 左前区 | Trước trái |
| `peep_rvd_ventral_right` | Передняя справа | Ventral right | 右前区 | Trước phải |
| `peep_rvd_dorsal_left` | Задняя слева | Dorsal left | 左后区 | Sau trái |
| `peep_rvd_dorsal_right` | Задняя справа | Dorsal right | 右后区 | Sau phải |
| `peep_compare_open` | Сравнить ступени | Compare steps | 比较阶梯 | So sánh các bậc |
| `peep_compare_title` | Сравнение ступеней PEEP | PEEP step comparison | PEEP 阶梯比较 | So sánh các bậc PEEP |
| `peep_compare_source` | Синтетическая титрация PEEP | Synthetic PEEP titration | 合成 PEEP 滴定 | Chuẩn độ PEEP mô phỏng |
| `peep_compare_close` | Закрыть | Close | 关闭 | Đóng |
| `peep_compare_reference` | Опорная | Reference | 参考阶梯 | Tham chiếu |
| `peep_compare_selected` | Выбранная | Selected | 选中阶梯 | Được chọn |
| `peep_compare_peep` | PEEP {value} | PEEP {value} | PEEP {value} | PEEP {value} |
| `peep_compare_zoom` | Приблизить | Zoom in | 放大 | Phóng to |
| `peep_compare_zoom_reset` | Вся титрация | Full titration | 完整滴定 | Toàn bộ chuẩn độ |
| `peep_compare_plateau` | Давление плато, см вод. ст. | Plateau pressure, cmH₂O | 平台压，cmH₂O | Áp lực bình nguyên, cmH₂O |
| `peep_compare_driving_pressure` | Движущее давление, см вод. ст. | Driving pressure, cmH₂O | 驱动压，cmH₂O | Áp lực đẩy, cmH₂O |
| `peep_compare_tidal_volume` | Дыхательный объём, мл | Tidal volume, mL | 潮气量，mL | Thể tích khí lưu thông, mL |
| `peep_compare_compliance_unit` | Комплайнс, мл/см вод. ст. | Compliance, mL/cmH₂O | 顺应性，mL/cmH₂O | Độ giãn nở, mL/cmH₂O |
| `peep_compare_reference_map` | Вентиляция на опорной | Reference ventilation | 参考阶梯通气 | Thông khí tham chiếu |
| `peep_compare_selected_map` | Вентиляция на выбранной | Selected ventilation | 选中阶梯通气 | Thông khí tại bậc chọn |
| `peep_compare_change_map` | Изменение комплайнса | Compliance change | 顺应性变化 | Thay đổi độ giãn nở |
| `peep_compare_gain` | + Прирост | + Increase | + 增加 | + Tăng |
| `peep_compare_loss` | − Снижение | − Decrease | − 减少 | − Giảm |
| `peep_eeli_tab` | Падение EELI | EELI loss | EELI 下降 | Mức giảm EELI |
| `peep_eeli_source` | Синтетическая титрация · глобальный EELI | Synthetic titration · global EELI | 模拟滴定 · 全局 EELI | Chuẩn độ mô phỏng · EELI toàn phổi |
| `peep_crossing_title` | Точка пересечения | Intersection | 交点 | Giao điểm |
| `peep_demo_no_crossing` | В этом диапазоне нет единственной точки пересечения | No unique intersection in this range | 此范围内无唯一交点 | Không có giao điểm duy nhất trong khoảng này |
| `peep_eeli_chart` | Падение EELI (сплошная) и перерастяжение (пунктир), % | EELI loss (solid) and overdistension (dashed), % | EELI 下降（实线）与过度膨胀（虚线），% | Mức giảm EELI (nét liền) và căng giãn quá mức (nét đứt), % |
| `peep_eeli_loss` | Падение EELI | EELI loss | EELI 下降 | Mức giảm EELI |
| `peep_legend_silent` | Тихие пространства (DSS/NSS) | Silent Spaces (DSS/NSS) | 静默空间（DSS/NSS） | Vùng im lặng (DSS/NSS) |
| `peep_legend_functional` | Функциональные области лёгких (FLS) | Functional Lung Spaces (FLS) | 功能性肺区（FLS） | Vùng phổi chức năng (FLS) |
| `peep_legend_horizon` | Горизонт вентиляции | Horizon of Ventilation | 通气水平线 | Đường chân trời thông khí |
| `peep_legend_center` | Центр вентиляции | Center of Ventilation | 通气中心 | Trung tâm thông khí |
| `peep_legend_cov_hom` | Центр однородной вентиляции (CoVhom) | Center of homogeneous ventilation (CoVhom) | 均匀通气中心（CoVhom） | Trung tâm thông khí đồng nhất (CoVhom) |
| `peep_no_lung_roi` | В профиле сечения нет области лёгких для расчёта PEEP | The section profile has no lung region for PEEP calculation | 截面配置中没有可用于 PEEP 计算的肺区 | Cấu hình mặt cắt không có vùng phổi để tính PEEP |
| `sys_engineering_tab_trends` | Тренды | Trends | 趋势 | Xu hướng |
| `eit_trend_presentation` | Представление трендов: | Trend presentation: | 趋势显示： | Hiển thị xu hướng: |
| `sys_engineering_trend_rounding` | Знаков после запятой в трендах: | Decimal places in trends: | 趋势小数位数： | Số chữ số thập phân trong xu hướng: |
| `sys_engineering_trend_visibility` | Рассчитываемые параметры трендов | Calculated trend parameters | 计算的趋势参数 | Thông số xu hướng được tính toán |
| `sys_engineering_trend_visibility_hint` | Снимите отметку, чтобы не рассчитывать и не отображать параметр в новых трендах. На остальных экранах параметр останется видимым. | Clear a parameter to stop calculating and displaying it in new trends. It remains visible on other screens. | 取消勾选后，新的趋势中将不再计算或显示该参数。该参数在其他屏幕上仍然可见。 | Bỏ chọn để ngừng tính toán và hiển thị thông số trong các xu hướng mới. Thông số vẫn hiển thị trên các màn hình khác. |
| `sys_engineering_aeration_visibility` | Глобальное отображение расчётных параметров аэрации | Global display of calculated aeration parameters | 全局显示计算的通气参数 | Hiển thị toàn cục các thông số thông khí tính toán |
| `sys_engineering_aeration_visibility_hint` | Снимите отметку, чтобы скрыть параметр во всём интерфейсе. Эта настройка не отключает его отдельный расчёт тренда. | Clear a parameter to hide it throughout the interface. This does not disable its separate trend calculation. | 取消勾选可在整个界面中隐藏该参数。此设置不会禁用其独立的趋势计算。 | Bỏ chọn để ẩn thông số trên toàn bộ giao diện. Cài đặt này không tắt phép tính xu hướng riêng của thông số. |
| `trends_no_visible_metrics` | Все параметры этой вкладки скрыты в инженерном меню. | All parameters on this tab are hidden in Engineering mode. | 此选项卡的所有参数均已在工程模式中隐藏。 | Tất cả thông số trên thẻ này đã bị ẩn trong chế độ kỹ thuật. |
| `trends_previous_columns` | Предыдущие столбцы | Previous columns | 上一组列 | Các cột trước |
| `trends_next_columns` | Следующие столбцы | Next columns | 下一组列 | Các cột tiếp theo |
| `trends_following_latest` | Последние данные | Latest data | 最新数据 | Dữ liệu mới nhất |
| `trends_history_view` | Просмотр истории | History view | 历史视图 | Xem lịch sử |
| `sys_trend_chart_bars` | Столбцовые диаграммы | Bar charts | 柱状图 | Biểu đồ cột |
| `sys_trend_chart_lines` | Графики | Line charts | 折线图 | Biểu đồ đường |
| `sys_engineering_trend_point_mode` | Источник точек тренда: | Trend point source: | 趋势点来源： | Nguồn điểm xu hướng: |
| `sys_trend_points_interval` | Интервалы 15 с (TB) | 15-second intervals (TB) | 15 秒间隔 (TB) | Khoảng 15 giây (TB) |
| `sys_trend_points_breath_cycle` | Завершённые дыхательные циклы (BB) | Completed breath cycles (BB) | 完整呼吸周期 (BB) | Chu kỳ thở hoàn chỉnh (BB) |
| `sys_engineering_trend_downsampling` | Укрупнение длинных диапазонов: | Long-range aggregation: | 长范围聚合： | Tổng hợp phạm vi dài: |
| `sys_trend_downsampling_none` | Без укрупнения | No aggregation | 不聚合 | Không tổng hợp |
| `sys_trend_downsampling_adult` | Медиана по руководству — взрослые | Manual median — adult | 手册中位数 — 成人 | Trung vị theo hướng dẫn — người lớn |
| `sys_trend_downsampling_infant` | Медиана по руководству — новорождённые | Manual median — neonatal | 手册中位数 — 新生儿 | Trung vị theo hướng dẫn — sơ sinh |
| `sys_engineering_trend_configuration_hint` | BB использует сохранённые точки завершённых циклов. TB использует 15-секундные агрегаты. Медианное укрупнение применяет коэффициенты руководства для выбранного диапазона времени. | BB uses persisted completed-cycle points. TB uses 15-second aggregates. Median aggregation applies the manual factors for the selected time range. | BB 使用保存的完整周期点。TB 使用 15 秒聚合。中位数聚合按所选时间范围应用手册系数。 | BB dùng các điểm chu kỳ hoàn chỉnh đã lưu. TB dùng tổng hợp 15 giây. Tổng hợp trung vị áp dụng hệ số hướng dẫn cho khoảng thời gian đã chọn. |
| `sys_element_main_velocity` | График скорости V = dZ/dt | Velocity chart V = dZ/dt | 速度图 V = dZ/dt | Biểu đồ vận tốc V = dZ/dt |
| `sys_element_express_monitoring_left_right_ratio` | Соотношение L/R | L/R ratio | L/R 比值 | Tỷ lệ L/R |
| `sys_lang_change_btn` | Изменить язык | Change language | 更改语言 | Thay đổi ngôn ngữ |
| `sys_lang_current` | Текущий язык: | Current language: | 当前语言: | Ngôn ngữ hiện tại: |
| `sys_lang_section` | Язык интерфейса | Interface language | 界面语言 | Ngôn ngữ giao diện |
| `sys_lbl_battery` | Заряд АКБ | Battery charge | 电池电量 | Mức pin |
| `sys_lbl_belts` | Количество электродных поясов | Number of electrode belts | 电极带数 | Số vòng điện cực |
| `sys_lbl_current` | Сила инжектируемого тока | Injected current amplitude | 注入电流强度 | Cường độ dòng tiêm |
| `sys_lbl_datetime` | Дата и время | Date and time | 日期和时间 | Ngày và giờ |
| `sys_lbl_device_model` | Модель устройства ЭИТ | EIT device model | EIT设备型号 | Mô hình thiết bị EIT |
| `sys_lbl_electrodes` | Количество электродов | Number of electrodes | 电极数量 | Số điện cực |
| `sys_lbl_freq` | Частота инжектируемого тока | Injected current frequency | 注入电流频率 | Tần số dòng tiêm |
| `sys_lbl_language` | Язык интерфейса | Interface language | 界面语言 | Ngôn ngữ giao diện |
| `sys_lbl_release_date` | Дата выпуска | Release date | 发布日期 | Ngày phát hành |
| `sys_lbl_serial` | Серийный номер | Serial number | 序列号 | Số sê-ri |
| `sys_lbl_sw_name` | Наименование ПО | Software name | 软件名称 | Tên phần mềm |
| `sys_lbl_version` | Версия ПО | Software version | 软件版本 | Phiên bản phần mềm |
| `sys_tbl_num` | № п/п | # | 序号 | STT |
| `sys_tbl_param` | Параметр | Parameter | 参数 | Thông số |
| `sys_tbl_value` | Формат данных | Data format | 数据格式 | Định dạng dữ liệu |
| `sys_val_current` | 0,5 до 5 мА ± 10% | 0.5 to 5 mA ± 10% | 0.5至5 mA ± 10% | 0,5 đến 5 mA ± 10% |
| `sys_val_freq` | от 10 до 500 кГц ± 10% | 10 to 500 kHz ± 10% | 10至500 kHz ± 10% | 10 đến 500 kHz ± 10% |
| `sys_val_sw_name` | Прототип системы мониторинга состояния легких младенцев на основе электроимпедансной томографии | Prototype system for monitoring infant lung condition using electrical impedance tomography | 基于电阻抗断层成像的婴儿肺部状况监测系统原型 | Nguyên mẫu hệ thống theo dõi tình trạng phổi của trẻ nhũ nhi dựa trên chụp cắt lớp trở kháng điện |
| `sys_version` | Версия ПО: | Software version: | 软件版本: | Phiên bản phần mềm: |
| **Диалог выбора языка** | | | | |
| `dlg_lang_cancel` | Отмена | Cancel | 取消 | Hủy |
| `common_ok` | ОК | OK | 确定 | Đồng ý |
| `common_cancel` | Отмена | Cancel | 取消 | Hủy |
| `common_yes` | Да | Yes | 是 | Có |
| `common_no` | Нет | No | 否 | Không |
| `monitor_reason_unknown` | причина не определена | reason not specified | 原因未指定 | chưa xác định nguyên nhân |
| `ui_reason_label` | Причина | Reason | 原因 | Nguyên nhân |
| `ui_algorithm_version` | Версия алгоритма | Algorithm version | 算法版本 | Phiên bản thuật toán |
| `sys_element_main_quality` | Полоса сведений о пациенте | Patient information banner | 患者信息栏 | Thanh thông tin bệnh nhân |
| `main_patient_label` | Пациент | Patient | 患者 | Bệnh nhân |
| `main_patient_unidentified` | Пациент не указан | Patient unspecified | 未指定患者 | Chưa xác định bệnh nhân |
| `study_status_unknown` | Статус не определён | Unknown status | 状态未知 | Trạng thái không xác định |
| `study_conclusion_start_failed` | Не удалось начать мониторинг | Monitoring failed to start | 监测启动失败 | Không thể bắt đầu giám sát |
| `sys_mode_simulation` | Симуляция | Simulation | 模拟 | Mô phỏng |
| `sys_mode_device` | Устройство | Device | 设备 | Thiết bị |
| `sys_mode_fromfile` | Из файла | From file | 来自文件 | Từ tệp |
| `sys_not_configured` | не настроено | not configured | 未配置 | chưa cấu hình |
| `svc_search_placeholder` | Поиск | Search | 搜索 | Tìm kiếm |
| `exp_category_metadata` | Метаданные и пациент | Metadata and patient | 元数据和患者 | Siêu dữ liệu và bệnh nhân |
| `exp_category_metrics` | Итоговые показатели | Summary metrics | 汇总指标 | Chỉ số tổng hợp |
| `exp_category_trends` | Тренды | Trends | 趋势 | Xu hướng |
| `exp_category_events` | События | Events | 事件 | Sự kiện |
| `exp_category_raw` | Сырые данные | Raw data | 原始数据 | Dữ liệu thô |
| `exp_privacy_warning` | Экспорт может содержать персональные данные. | The export may contain personal data. | 导出内容可能包含个人数据。 | Dữ liệu xuất có thể chứa thông tin cá nhân. |
| `exp_no_studies` | Нет сохранённых исследований | No saved studies | 没有已保存的检查 | Không có nghiên cứu đã lưu |
| `exp_estimate` | Выбрано исследований: {count}; оценка размера: {size} | Selected studies: {count}; estimated size: {size} | 已选检查：{count}；预计大小：{size} | Nghiên cứu đã chọn: {count}; dung lượng ước tính: {size} |
| `exp_detail_patient` | Пациент | Patient | 患者 | Bệnh nhân |
| `exp_detail_status` | Статус | Status | 状态 | Trạng thái |
| `exp_detail_created` | Создано | Created | 创建时间 | Đã tạo |
| `exp_detail_conclusion` | Заключение | Conclusion | 结论 | Kết luận |
| `exp_selection_error` | Выберите хотя бы одно исследование и категорию данных. | Select at least one study and one data category. | 请至少选择一项检查和一个数据类别。 | Chọn ít nhất một nghiên cứu và một loại dữ liệu. |
| `exp_generation_error` | Не удалось сформировать экспорт. Подробности записаны в технический журнал. | The export could not be generated. Details were written to the technical log. | 无法生成导出。详细信息已写入技术日志。 | Không thể tạo bản xuất. Chi tiết đã được ghi vào nhật ký kỹ thuật. |
| `exp_saved` | Экспорт сохранён: {path} | Export saved: {path} | 导出已保存：{path} | Đã lưu bản xuất: {path} |
| `rep_default_title` | Отчёт ЭИТ | EIT report | EIT 报告 | Báo cáo EIT |
| `rep_generation_error` | Не удалось сформировать отчёт. Проверьте выбранное исследование и период. | The report could not be generated. Check the selected study and period. | 无法生成报告。请检查所选检查和时间段。 | Không thể tạo báo cáo. Hãy kiểm tra nghiên cứu và khoảng thời gian đã chọn. |
| `rep_preview_error` | Не удалось открыть предварительный просмотр отчёта. | The report preview could not be opened. | 无法打开报告预览。 | Không thể mở bản xem trước báo cáo. |
| `rep_print_error` | Не удалось напечатать отчёт. | The report could not be printed. | 无法打印报告。 | Không thể in báo cáo. |
| `dlg_lang_confirm` | Применить | Apply | 应用 | Áp dụng |
| `dlg_lang_title` | Выбор языка интерфейса | Select interface language | 选择界面语言 | Chọn ngôn ngữ giao diện |

---

## Термины технического задания

Термины из ТЗ (п. 5–8), для которых в интерфейсе уже есть переводы в `STRINGS`.
Источник терминов: `../eit_project_4_monitoring/docs/tech_task.md`.

| Термин (RU) | Русский | English | 中文 | Tiếng Việt | Ключ |
|---|---|---|---|---|---|
| ЭИТ | ЭИТ | EIT | EIT | EIT | `screen_eit_settings` |
| Электроимпедансная томография | электроимпедансной томографии | Electrical impedance tomography | 电阻抗断层扫描 | chụp cắt lớp điện trở | `sub_eit_settings` |
| ЭС (электродная система) | ЭС | ES | 电极系统 | hệ điện cực | `param_es_time` |
| ПО (программное обеспечение) | ПО | Software | 软件 | phần mềm | `sys_lbl_sw_name` |
| Прототип системы мониторинга состояния легких младенцев на основе электроимпедансной томографии | Прототип системы мониторинга состояния легких младенцев на основе электроимпедансной томографии | Prototype system for monitoring infant lung condition using electrical impedance tomography | 基于电阻抗断层成像的婴儿肺部状况监测系统原型 | Nguyên mẫu hệ thống theo dõi tình trạng phổi của trẻ nhũ nhi dựa trên chụp cắt lớp trở kháng điện | `app_title` |
| Пациент | Пациент | Patient | 患者 | Bệnh nhân | `screen_patient` |
| Глобальная аэрация | Глобальная аэрация | Global aeration | 全局通气 | Thông khí toàn thể | `wave_t_label` |
| Регионарная аэрация | Аэрация РЕГИОНАРНАЯ | REGIONAL Aeration | 区域通气 | Thông khí KHU VỰC | `analysis_tab_regional` |
| GLOBAL (глобальная) | GLOBAL | GLOBAL | 全局 | TOÀN THỂ | `trends_global_label` |
| REG (регионарная) | REG | REG | 区域 | KHU VỰC | `trends_reg_label` |
| Тренд | Тренд | Trend | 趋势 | Xu hướng | `wave_trend` |
| Тренды | Тренды | Trends | 趋势 | Xu hướng | `screen_trends` |
| Дыхательный цикл | Дыхательный цикл | Breathing cycle | 呼吸周期 | Chu kỳ thở | `lung_breath_cycle` |
| Визуализация дыхательного цикла | динамической визуализации дыхательного цикла | breathing cycle dynamic visualisation | 呼吸周期动态可视化 | hình ảnh động của chu kỳ thở | `eit_viz_color_label` |
| ЧД | вд/мин | br/min | 次/分 | lần/phút | `wave_rr_unit` |
| Тип дыхания | тип дыхания | breathing type | 呼吸类型 | loại thở | `analysis_current_type` |
| Эупноэ | Эупноэ | Eupnea | 正常呼吸 | Thở bình thường | `analysis_bt_eupnea` |
| Тахипноэ | Тахипноэ | Tachypnea | 呼吸急促 | Thở nhanh | `analysis_bt_tachypnea` |
| Брадипноэ | Брадипноэ | Bradypnea | 呼吸缓慢 | Thở chậm | `analysis_bt_bradypnea` |
| Апноэ | Апноэ | Apnea | 呼吸暂停 | Ngừng thở | `analysis_bt_apnea` |
| Вентиляция | ПОКАЗАТЕЛИ ВЕНТИЛЯЦИИ | VENTILATION INDICATORS | 通气指标 | CHỈ SỐ THÔNG KHÍ | `rep_indicators_section` |
| Параметры вентиляции | параметров вентиляции | ventilation parameter | 通气参数 | thông số thông khí | `sub_analysis` |
| Левое лёгкое | Левое лёгкое | Left lung | 左肺 | Phổi trái | `wave_l_label` |
| Правое лёгкое | Правое лёгкое | Right lung | 右肺 | Phổi phải | `wave_r_label` |
| Мониторинг | мониторинга | Monitoring | 监测 | giám sát | `param_eit_duration` |
| Текущая длительность мониторинга | Текущая длительность мониторинга | Current monitoring duration | 当前监测时长 | Thời lượng giám sát hiện tại | `param_eit_duration` |
| Порог длительности ЭИТ | Порог длительности ЭИТ | EIT time limit | EIT 时限 | Giới hạn thời gian EIT | `eit_duration_limit_label` |
| Счетчик длительности использования электродной системы | Счетчик длительности использования электродной системы | Electrode system usage duration counter | 电极系统使用时长计数器 | Bộ đếm thời lượng sử dụng hệ thống điện cực | `param_es_time` |
| Исследование ЭИТ | Исследование ЭИТ | EIT Study | EIT检查 | Nghiên cứu EIT | `rep_eit_study` |
| ИВЛ | ИВЛ | Mechanical ventilation | 机械通气 | Thở máy | `pat_ivl` |
| Маркер событий | Маркер событий | Event marker | 事件标记 | Đánh dấu sự kiện | `trends_btn_marker` |
| Сигнал тревоги | СИГНАЛ ТРЕВОГИ | ALARM | 警报 | BÁO ĐỘNG | `hdr_alarm` |
| Неблагоприятное событие | Неблагоприятное событие | Adverse event | 不良事件 | Sự kiện bất lợi | `svc_type_adverse_event` |
| Неблагоприятное явление | Неблагоприятное явление | Adverse phenomenon | 不良现象 | Hiện tượng bất lợi | `svc_type_adverse_phenom` |
| ΔZ (изменение импеданса) | ΔZ,% | ΔZ,% | ΔZ,% | ΔZ,% | `trends_dz` |
| Электрод | электродов | electrodes | 电极 | điện cực | `eit_electrodes_label` |
| Электродный пояс | электродных поясов | electrode belts | 电极带 | vòng điện cực | `eit_belts_label` |
| Прототип системы мониторинга состояния легких младенцев на основе электроимпедансной томографии | Прототип системы мониторинга состояния легких младенцев на основе электроимпедансной томографии | Prototype system for monitoring infant lung condition using electrical impedance tomography | 基于电阻抗断层成像的婴儿肺部状况监测系统原型 | Nguyên mẫu hệ thống theo dõi tình trạng phổi của trẻ nhũ nhi dựa trên chụp cắt lớp trở kháng điện | `sys_val_sw_name` |
| Качество данных | Данные: качество в норме | Data quality: valid | 数据质量：正常 | Chất lượng dữ liệu: hợp lệ | `monitor_quality_valid` |
| Низкое качество данных | Данные: низкое качество | Data quality: degraded | 数据质量：较低 | Chất lượng dữ liệu: suy giảm | `monitor_quality_degraded` |
| Гипотезы реконструкции | FEM/GREIT-реконструкция рассчитана, но порядок каналов и геометрия прибора не подтверждены | FEM/GREIT reconstruction is calculated, but device channel order and geometry are unconfirmed | FEM/GREIT 重建已计算，但设备通道顺序和几何形状尚未确认 | Đã tính tái tạo FEM/GREIT, nhưng thứ tự kênh và hình học thiết bị chưa được xác nhận | `monitor_reason_reconstruction_hypothesis` |
| Обновление приостановлено | Данные: обновление приостановлено | Data: updates paused | 数据：更新已暂停 | Dữ liệu: cập nhật đã tạm dừng | `monitor_quality_stale` |
| Данные недоступны | Данные недоступны | Data unavailable | 数据不可用 | Dữ liệu không khả dụng | `monitor_quality_unavailable` |
| Маркер события | Маркер события | Event marker | 事件标记 | Đánh dấu sự kiện | `marker_dialog_title` |
| Иное | Иное | Other | 其他 | Khác | `marker_type_other` |
| Обозначение события на графике | С | E | 事 | S | `marker_chart_prefix` |
| Позиция исследования | Позиция исследования | Study position | 检查位置 | Vị trí nghiên cứu | `marker_position` |
| Корректирующая запись | Корректирующая запись | Correction entry | 更正记录 | Bản ghi hiệu chỉnh | `marker_correction_title` |
