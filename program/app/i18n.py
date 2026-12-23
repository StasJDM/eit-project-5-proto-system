"""Lightweight internationalisation module.

Usage:
    from app.i18n import t, i18n

    # In widget constructor:
    self.setText(t("btn_start"))

    # React to language changes:
    i18n.language_changed.connect(self.retranslate)

    def retranslate(self):
        self.setText(t("btn_start"))

Adding new strings:
    1. Add a new key to STRINGS (all 4 languages required).
    2. Add the same key to translations.md table.
"""

from PySide6.QtCore import QObject, Signal

# ── Supported languages ──────────────────────────────────────────────────────
LANGUAGES: dict[str, str] = {
    "ru": "RU",
    "en": "EN",
    "zh": "ZN",
    "vi": "VI",
}

_DEVICE_NAME = {
    "ru": "Прототип системы мониторинга состояния легких младенцев на основе электроимпедансной томографии",
    "en": "Prototype system for monitoring infant lung condition using electrical impedance tomography",
    "zh": "基于电阻抗断层成像的婴儿肺部状况监测系统原型",
    "vi": "Nguyên mẫu hệ thống theo dõi tình trạng phổi của trẻ nhũ nhi dựa trên chụp cắt lớp trở kháng điện",
}

# ── Translation table ─────────────────────────────────────────────────────────
# Keys are stable identifiers. Values are dicts lang → text.
# Source of truth is translations.md (generated from this dict).
STRINGS: dict[str, dict[str, str]] = {
    "svc_tab_general": {"ru": "Общий журнал", "en": "General log", "zh": "常规日志", "vi": "Nhật ký chung"},
    "sys_element_service_adverse_tab": {"ru": "Неблагоприятные события и явления", "en": "Adverse events and effects", "zh": "不良事件和表现", "vi": "Sự kiện và biểu hiện bất lợi"},
    "svc_classification_gost": {"ru": "Код и название по ГОСТ Р 55746-2015", "en": "Code and title in GOST R 55746-2015", "zh": "ГОСТ Р 55746-2015 代码和名称", "vi": "Mã và tên theo GOST R 55746-2015"},
    "svc_classification_imdrf": {"ru": "Код и название по IMDRF, приложение E", "en": "Code and title in IMDRF Annex E", "zh": "IMDRF 附录 E 代码和名称", "vi": "Mã và tên theo Phụ lục E của IMDRF"},
    "svc_classification_select": {"ru": "Выберите код и название", "en": "Select a code and title", "zh": "请选择代码和名称", "vi": "Chọn mã và tên"},
    "svc_code_1002": {"ru": "Отказ активации", "en": "Failure to activate", "zh": "启动失败", "vi": "Không kích hoạt được"},
    "svc_code_1005": {"ru": "Задержка активации", "en": "Delayed activation", "zh": "启动延迟", "vi": "Kích hoạt chậm"},
    "svc_code_1102": {"ru": "Проблема сети", "en": "Network problem", "zh": "网络问题", "vi": "Sự cố mạng"},
    "svc_code_1201": {"ru": "Проблема прикладной программы", "en": "Application software problem", "zh": "应用软件问题", "vi": "Sự cố phần mềm ứng dụng"},
    "svc_code_1300": {"ru": "Подключение или установка", "en": "Connection or installation", "zh": "连接或安装", "vi": "Kết nối hoặc lắp đặt"},
    "svc_code_2300": {"ru": "Прочие", "en": "Other", "zh": "其他", "vi": "Khác"},
    "svc_code_2402": {"ru": "Неправильный или неадекватный результат", "en": "Incorrect or inadequate result", "zh": "结果错误或不充分", "vi": "Kết quả sai hoặc không phù hợp"},
    "svc_code_2601": {"ru": "Проблема системы сигнализации изделия", "en": "Device alarm system problem", "zh": "设备报警系统问题", "vi": "Sự cố hệ thống cảnh báo của thiết bị"},
    "svc_code_2900": {"ru": "Ошибка применения", "en": "Use error", "zh": "使用错误", "vi": "Lỗi sử dụng"},
    "svc_code_E1704": {"ru": "Ожог", "en": "Burn(s)", "zh": "烧伤", "vi": "Bỏng"},
    "svc_code_E170501": {"ru": "Жжение кожи", "en": "Skin Burning Sensation", "zh": "皮肤灼热感", "vi": "Cảm giác nóng rát da"},
    "svc_code_E171601": {"ru": "Покраснение кожи (эритема)", "en": "Erythema", "zh": "皮肤红斑", "vi": "Ban đỏ"},
    "svc_code_E2311": {"ru": "Дискомфорт", "en": "Discomfort", "zh": "不适", "vi": "Khó chịu"},
    "svc_code_E2330": {"ru": "Боль", "en": "Pain", "zh": "疼痛", "vi": "Đau"},
    "svc_code_E2402": {"ru": "Подходящий термин или код отсутствует", "en": "Appropriate Term / Code Not Available", "zh": "无适用术语或代码", "vi": "Không có thuật ngữ hoặc mã phù hợp"},

    # ── Application ────────────────────────────────────────────────────────
    "app_title": _DEVICE_NAME,
    "chart_magnifier": {
        "ru": "Увеличить график",
        "en": "Magnify chart",
        "zh": "放大图表",
        "vi": "Phóng to biểu đồ",
    },
    "chart_zoom_title": {
        "ru": "Увеличенный график",
        "en": "Magnified chart",
        "zh": "放大的图表",
        "vi": "Biểu đồ phóng to",
    },
    "chart_zoom_in": {
        "ru": "Увеличить масштаб",
        "en": "Zoom in",
        "zh": "放大",
        "vi": "Phóng to",
    },
    "chart_zoom_out": {
        "ru": "Уменьшить масштаб",
        "en": "Zoom out",
        "zh": "缩小",
        "vi": "Thu nhỏ",
    },
    "chart_zoom_reset": {
        "ru": "100%",
        "en": "100%",
        "zh": "100%",
        "vi": "100%",
    },
    "chart_zoom_close": {
        "ru": "Закрыть увеличенный график",
        "en": "Close magnified chart",
        "zh": "关闭放大的图表",
        "vi": "Đóng biểu đồ phóng to",
    },

    # ── Header bar ─────────────────────────────────────────────────────────
    "hdr_adult": {
        "ru": "👤 Взрослый",
        "en": "👤 Adult",
        "zh": "👤 成人",
        "vi": "👤 Người lớn",
    },
    "hdr_child": {
        "ru": "🧒 Ребёнок",
        "en": "🧒 Child",
        "zh": "🧒 儿童",
        "vi": "🧒 Trẻ em",
    },
    "hdr_breath_normal": {
        "ru": "ТИП ДЫХАНИЯ: НОРМАЛЬНОЕ",
        "en": "BREATHING TYPE: NORMAL",
        "zh": "呼吸类型：正常",
        "vi": "LOẠI THỞ: BÌNH THƯỜNG",
    },
    "hdr_breath_identifying": {
        "ru": "Идентификация типа дыхания в процессе",
        "en": "Identifying breathing type",
        "zh": "正在识别呼吸类型",
        "vi": "Đang xác định kiểu thở",
    },
    "hdr_alarm": {
        "ru": "⚠  СИГНАЛ ТРЕВОГИ",
        "en": "⚠  ALARM",
        "zh": "⚠  警报",
        "vi": "⚠  BÁO ĐỘNG",
    },
    "hdr_eit_duration_alarm": {
        "ru": "Достигнут порог длительности ЭИТ",
        "en": "EIT time limit reached",
        "zh": "已达到 EIT 时限",
        "vi": "Đã đạt giới hạn thời gian EIT",
    },
    "hdr_electrode_usage_alarm": {
        "ru": "Достигнут порог времени использования ЭС",
        "en": "Electrode system usage limit reached",
        "zh": "已达到电极系统使用时限",
        "vi": "Đã đạt giới hạn sử dụng hệ điện cực",
    },
    "hdr_menu_tooltip": {
        "ru": "Главное меню",
        "en": "Main Menu",
        "zh": "主菜单",
        "vi": "Menu chính",
    },
    "hdr_live": {
        "ru": "Мониторинг в реальном времени",
        "en": "Live monitoring",
        "zh": "实时监测",
        "vi": "Theo dõi trực tiếp",
    },
    "hdr_playback": {
        "ru": "АРХИВ",
        "en": "REPLAY",
        "zh": "回放",
        "vi": "PHÁT LẠI",
    },
    "pat_playback": {
        "ru": "Просмотр",
        "en": "Playback",
        "zh": "回放",
        "vi": "Phát lại",
    },
    "pat_import_eit_json": {
        "ru": "Загрузить измерения ЭИТ из файла",
        "en": "Load EIT measurements from file",
        "zh": "从文件加载 EIT 测量",
        "vi": "Tải phép đo EIT từ tệp",
    },
    "pat_import_eit_json_hint": {
        "ru": "Исследовательская FEM/GREIT-реконструкция; порядок каналов и геометрия требуют подтверждения",
        "en": "Research FEM/GREIT reconstruction; channel order and geometry require confirmation",
        "zh": "研究性 FEM/GREIT 重建；通道顺序和几何形状需要确认",
        "vi": "Tái tạo FEM/GREIT nghiên cứu; thứ tự kênh và hình học cần được xác nhận",
    },
    "pat_import_eit_json_filter": {
        "ru": "Измерения ЭИТ (*.json *.csv *.xlsx)",
        "en": "EIT measurements (*.json *.csv *.xlsx)",
        "zh": "EIT 测量 (*.json *.csv *.xlsx)",
        "vi": "Phép đo EIT (*.json *.csv *.xlsx)",
    },
    "pat_import_eit_json_error": {
        "ru": "Файл не удалось проверить или реконструировать. Требуются кадры по 208 числовых каналов; в CSV и Excel один кадр должен занимать одну строку.",
        "en": "The file could not be validated or reconstructed. Frames must have 208 numeric channels; CSV and Excel require one frame per row.",
        "zh": "无法验证或重建文件。每帧必须包含 208 个数值通道；CSV 和 Excel 每行一帧。",
        "vi": "Không thể xác thực hoặc tái tạo tệp. Mỗi khung phải có 208 kênh số; CSV và Excel yêu cầu một khung trên mỗi hàng.",
    },
    "study_playback_unavailable": {
        "ru": "Запись исследования недоступна или повреждена.",
        "en": "The study recording is unavailable or damaged.",
        "zh": "检查记录不可用或已损坏。",
        "vi": "Bản ghi nghiên cứu không khả dụng hoặc bị hỏng.",
    },
    "playback_read_only": {
        "ru": "АРХИВ · только просмотр",
        "en": "ARCHIVE · read only",
        "zh": "存档 · 只读",
        "vi": "LƯU TRỮ · chỉ đọc",
    },
    "playback_pause": {
        "ru": "Пауза",
        "en": "Pause",
        "zh": "暂停",
        "vi": "Tạm dừng",
    },
    "playback_resume": {
        "ru": "Продолжить",
        "en": "Resume",
        "zh": "继续",
        "vi": "Tiếp tục",
    },
    "playback_close": {
        "ru": "Закрыть",
        "en": "Close",
        "zh": "关闭",
        "vi": "Đóng",
    },
    "monitor_quality_valid": {
        "ru": "Данные: качество в норме", "en": "Data quality: valid",
        "zh": "数据质量：正常", "vi": "Chất lượng dữ liệu: hợp lệ",
    },
    "monitor_quality_degraded": {
        "ru": "Данные: низкое качество", "en": "Data quality: degraded",
        "zh": "数据质量：较低", "vi": "Chất lượng dữ liệu: suy giảm",
    },
    "monitor_reason_reconstruction_hypothesis": {
        "ru": "FEM/GREIT-реконструкция рассчитана, но порядок каналов и геометрия прибора не подтверждены",
        "en": "FEM/GREIT reconstruction is calculated, but device channel order and geometry are unconfirmed",
        "zh": "FEM/GREIT 重建已计算，但设备通道顺序和几何形状尚未确认",
        "vi": "Đã tính tái tạo FEM/GREIT, nhưng thứ tự kênh và hình học thiết bị chưa được xác nhận",
    },
    "monitor_quality_stale": {
        "ru": "Данные: обновление приостановлено", "en": "Data: updates paused",
        "zh": "数据：更新已暂停", "vi": "Dữ liệu: cập nhật đã tạm dừng",
    },
    "monitor_quality_unavailable": {
        "ru": "Данные недоступны", "en": "Data unavailable",
        "zh": "数据不可用", "vi": "Dữ liệu không khả dụng",
    },
    "monitor_reason_insufficient": {
        "ru": "недостаточно данных", "en": "insufficient data",
        "zh": "数据不足", "vi": "không đủ dữ liệu",
    },
    "monitor_reason_cycles": {
        "ru": "недостаточно полных дыхательных циклов", "en": "not enough complete breathing cycles",
        "zh": "完整呼吸周期不足", "vi": "không đủ chu kỳ thở hoàn chỉnh",
    },
    "monitor_reason_no_breath": {
        "ru": "дыхательный сигнал не обнаружен", "en": "no breathing signal detected",
        "zh": "未检测到呼吸信号", "vi": "không phát hiện tín hiệu thở",
    },
    "monitor_reason_regional": {
        "ru": "регионарный сигнал недоступен", "en": "regional signal unavailable",
        "zh": "区域信号不可用", "vi": "tín hiệu khu vực không khả dụng",
    },
    "monitor_reason_source": {
        "ru": "источник не передаёт данные", "en": "source is not providing data",
        "zh": "数据源未提供数据", "vi": "nguồn không cung cấp dữ liệu",
    },
    "monitor_reason_source_quality": {
        "ru": "источник сообщил низкое качество", "en": "source reported low quality",
        "zh": "数据源报告质量较低", "vi": "nguồn báo chất lượng thấp",
    },
    "monitor_reason_artifact": {
        "ru": "обнаружен артефакт движения или сигнала", "en": "motion or signal artifact detected",
        "zh": "检测到运动或信号伪影", "vi": "phát hiện nhiễu do chuyển động hoặc tín hiệu",
    },
    "monitor_reason_paused": {
        "ru": "мониторинг приостановлен", "en": "monitoring is paused",
        "zh": "监测已暂停", "vi": "giám sát đã tạm dừng",
    },
    "monitor_reason_lost": {
        "ru": "поток данных потерян", "en": "data stream lost",
        "zh": "数据流已丢失", "vi": "mất luồng dữ liệu",
    },
    "marker_dialog_title": {
        "ru": "Маркер события", "en": "Event marker",
        "zh": "事件标记", "vi": "Đánh dấu sự kiện",
    },
    "marker_correction_title": {
        "ru": "Корректирующая запись", "en": "Correction entry",
        "zh": "更正记录", "vi": "Bản ghi hiệu chỉnh",
    },
    "marker_position": {
        "ru": "Позиция исследования", "en": "Study position",
        "zh": "检查位置", "vi": "Vị trí nghiên cứu",
    },
    "marker_type": {
        "ru": "Тип", "en": "Type", "zh": "类型", "vi": "Loại",
    },
    "marker_author": {
        "ru": "Автор", "en": "Author", "zh": "作者", "vi": "Tác giả",
    },
    "marker_description": {
        "ru": "Описание (необязательно)", "en": "Description (optional)",
        "zh": "描述（可选）", "vi": "Mô tả (không bắt buộc)",
    },
    "marker_description_hint": {
        "ru": "Что произошло во время мониторинга?", "en": "What happened during monitoring?",
        "zh": "监测期间发生了什么？", "vi": "Điều gì đã xảy ra trong quá trình giám sát?",
    },
    "marker_required": {
        "ru": "Укажите автора.", "en": "Enter an author.",
        "zh": "请输入作者。", "vi": "Nhập tác giả.",
    },
    "marker_type_cough": {
        "ru": "Кашель", "en": "Cough", "zh": "咳嗽", "vi": "Ho",
    },
    "marker_type_procedure": {
        "ru": "Манипуляция", "en": "Procedure", "zh": "操作", "vi": "Thủ thuật",
    },
    "marker_type_position": {
        "ru": "Смена положения", "en": "Position change", "zh": "体位改变", "vi": "Thay đổi tư thế",
    },
    "marker_type_suction": {
        "ru": "Санация", "en": "Suction", "zh": "吸痰", "vi": "Hút đờm",
    },
    "marker_type_note": {
        "ru": "Заметка оператора", "en": "Operator note", "zh": "操作员备注", "vi": "Ghi chú người vận hành",
    },
    "marker_type_other": {
        "ru": "Иное", "en": "Other", "zh": "其他", "vi": "Khác",
    },
    "marker_chart_prefix": {
        "ru": "С", "en": "E", "zh": "事", "vi": "S",
    },
    "marker_unavailable": {
        "ru": "Маркер можно создать только для активного исследования.",
        "en": "A marker can only be created for an active study.",
        "zh": "只能为正在进行的检查创建标记。",
        "vi": "Chỉ có thể tạo dấu cho nghiên cứu đang hoạt động.",
    },
    "marker_correction": {
        "ru": "Исправить", "en": "Correct", "zh": "更正", "vi": "Hiệu chỉnh",
    },
    "marker_corrects": {
        "ru": "Коррекция", "en": "Correction", "zh": "更正", "vi": "Hiệu chỉnh",
    },

    # ── Navigation panel ───────────────────────────────────────────────────
    "nav_main": {
        "ru": "🏠  Главное\nокно",
        "en": "🏠  Main\nwindow",
        "zh": "🏠  主\n窗口",
        "vi": "🏠  Cửa sổ\nchính",
    },
    "nav_express_monitoring": {
        "ru": "🫁  Экспресс\nмониторинг",
        "en": "🫁  Express\nmonitoring",
        "zh": "🫁  快速\n监测",
        "vi": "🫁  Giám sát\nnhanh",
    },
    "nav_patient": {
        "ru": "👤  Пациент",
        "en": "👤  Patient",
        "zh": "👤  患者",
        "vi": "👤  Bệnh nhân",
    },
    "nav_trends": {
        "ru": "📈  Тренды",
        "en": "📈  Trends",
        "zh": "📈  趋势",
        "vi": "📈  Xu hướng",
    },
    "nav_analysis": {
        "ru": "🔬  Анализ",
        "en": "🔬  Analysis",
        "zh": "🔬  分析",
        "vi": "🔬  Phân tích",
    },
    "nav_peep": {
        "ru": "PEEP", "en": "PEEP", "zh": "PEEP", "vi": "PEEP",
    },
    "nav_eit_settings": {
        "ru": "⚙  Настройки\nЭИТ",
        "en": "⚙  EIT\nSettings",
        "zh": "⚙  EIT\n设置",
        "vi": "⚙  Cài đặt\nEIT",
    },
    "nav_reports": {
        "ru": "📋  Отчёты",
        "en": "📋  Reports",
        "zh": "📋  报告",
        "vi": "📋  Báo cáo",
    },
    "nav_export": {
        "ru": "💾  Экспорт\nданных",
        "en": "💾  Export\ndata",
        "zh": "💾  导出\n数据",
        "vi": "💾  Xuất\ndữ liệu",
    },
    "nav_service": {
        "ru": "🔧  Служебная\nинформация",
        "en": "🔧  Service\ninformation",
        "zh": "🔧  服务\n信息",
        "vi": "🔧  Thông tin\ndịch vụ",
    },
    "nav_system": {
        "ru": "ℹ  Системная\nинформация",
        "en": "ℹ  System\ninformation",
        "zh": "ℹ  系统\n信息",
        "vi": "ℹ  Thông tin\nhệ thống",
    },
    "nav_debug": {
        "ru": "🛠  Отладка и\nТестирование",
        "en": "🛠  Debug &\nTesting",
        "zh": "🛠  调试与\n测试",
        "vi": "🛠  Gỡ lỗi &\nKiểm tra",
    },
    "nav_signal_quality": {
        "ru": "Качество\nсигнала ЭС",
        "en": "Signal\nquality ES",
        "zh": "信号\n质量",
        "vi": "Chất lượng\ntín hiệu",
    },

    # ── Lung visualisation ─────────────────────────────────────────────────
    "lung_breath_cycle": {
        "ru": "Дыхательный цикл",
        "en": "Breathing cycle",
        "zh": "呼吸周期",
        "vi": "Chu kỳ thở",
    },
    "lung_reconstruction_map": {
        "ru": "Карта реконструкции ΔZ",
        "en": "Reconstructed ΔZ map",
        "zh": "重建 ΔZ 图",
        "vi": "Bản đồ tái tạo ΔZ",
    },
    "lung_reconstruction_tooltip": {
        "ru": "Нажмите на карту, чтобы переключиться между ΔZ и относительной проводимостью σ.",
        "en": "Tap the map to switch between ΔZ and relative conductivity σ.",
        "zh": "点击图像可在 ΔZ 和相对电导率 σ 之间切换。",
        "vi": "Chạm vào bản đồ để chuyển đổi giữa ΔZ và độ dẫn điện tương đối σ.",
    },
    "lung_fullscreen_open_tooltip": {
        "ru": "Нажмите, чтобы развернуть на всё окно",
        "en": "Tap to expand to the whole window",
        "zh": "点击展开至整个窗口",
        "vi": "Chạm để mở rộng ra toàn cửa sổ",
    },
    "lung_fullscreen_close": {
        "ru": "Закрыть развёрнутый просмотр",
        "en": "Close expanded view",
        "zh": "关闭展开视图",
        "vi": "Đóng chế độ xem mở rộng",
    },
    "lung_absolute_conductivity_map": {
        "ru": "Проводимость σ (отн., а.е.)",
        "en": "Conductivity σ (relative, a.u.)",
        "zh": "电导率 σ（相对，任意单位）",
        "vi": "Độ dẫn điện σ (tương đối, đ.v.q.ư.)",
    },


    # ── Waveform section headers ───────────────────────────────────────────
    "wave_t_label": {
        "ru": "T  Глобальная аэрация",
        "en": "T  Global aeration",
        "zh": "T  全局通气",
        "vi": "T  Thông khí toàn thể",
    },
    "wave_r_label": {
        "ru": "R  Правое лёгкое",
        "en": "R  Right lung",
        "zh": "R  右肺",
        "vi": "R  Phổi phải",
    },
    "wave_l_label": {
        "ru": "L  Левое лёгкое",
        "en": "L  Left lung",
        "zh": "L  左肺",
        "vi": "L  Phổi trái",
    },
    "wave_rr_unit": {
        "ru": "вд/мин",
        "en": "br/min",
        "zh": "次/分",
        "vi": "lần/phút",
    },
    "wave_rr_short": {
        "ru": "ЧД", "en": "RR", "zh": "呼吸率", "vi": "NT",
    },
    "express_metric_rr": {
        "ru": "ЧД", "en": "Respiratory rate",
        "zh": "呼吸频率", "vi": "Tần số thở",
    },
    "express_metric_tvi": {
        "ru": "Приливная вентиляция TVi", "en": "Tidal ventilation TVi",
        "zh": "潮气通气量 TVi", "vi": "Thông khí khí lưu thông TVi",
    },
    "express_metric_mvi": {
        "ru": "Минутная вентиляция MVi", "en": "Minute ventilation MVi",
        "zh": "分钟通气量 MVi", "vi": "Thông khí phút MVi",
    },
    "express_metric_vd": {
        "ru": "Соотношение V/D", "en": "V/D ratio",
        "zh": "V/D 比值", "vi": "Tỷ lệ V/D",
    },
    "express_metric_lr": {
        "ru": "Соотношение L/R", "en": "L/R ratio",
        "zh": "L/R 比值", "vi": "Tỷ lệ L/R",
    },
    "express_metric_rl": {
        "ru": "Соотношение R/L", "en": "R/L ratio",
        "zh": "R/L 比值", "vi": "Tỷ lệ R/L",
    },
    "express_unit_au": {
        "ru": "а.е.", "en": "a.u.", "zh": "任意单位", "vi": "đ.v.q.ư.",
    },
    "express_unit_au_min": {
        "ru": "а.е./мин", "en": "a.u./min", "zh": "任意单位/分", "vi": "đ.v.q.ư./phút",
    },
    "wave_event_marker": {
        "ru": "⚑  МАРКЕР СОБЫТИЙ",
        "en": "⚑  EVENT MARKER",
        "zh": "⚑  事件标记",
        "vi": "⚑  ĐÁNH DẤU SỰ KIỆN",
    },
    "wave_trend": {
        "ru": "Тренд",
        "en": "Trend",
        "zh": "趋势",
        "vi": "Xu hướng",
    },

    # ── Left panel / parameters ────────────────────────────────────────────
    "param_eit_duration": {
        "ru": "Текущая длительность мониторинга",
        "en": "Current monitoring duration",
        "zh": "当前监测时长",
        "vi": "Thời lượng giám sát hiện tại",
    },
    "param_es_time": {
        "ru": "Счетчик длительности использования электродной системы",
        "en": "Electrode system usage duration counter",
        "zh": "电极系统使用时长计数器",
        "vi": "Bộ đếm thời lượng sử dụng hệ thống điện cực",
    },
    "btn_start": {
        "ru": "▶  СТАРТ",
        "en": "▶  START",
        "zh": "▶  开始",
        "vi": "▶  BẮT ĐẦU",
    },
    "btn_stop": {
        "ru": "⏹  СТОП",
        "en": "⏹  STOP",
        "zh": "⏹  停止",
        "vi": "⏹  DỪNG",
    },
    "study_stop_title": {
        "ru": "Завершение исследования", "en": "Complete study",
        "zh": "结束检查", "vi": "Kết thúc nghiên cứu",
    },
    "study_stop_confirm": {
        "ru": "Завершить активное исследование? После завершения оно будет доступно только для просмотра и экспорта.",
        "en": "Complete the active study? Afterwards it will be available only for viewing and export.",
        "zh": "结束当前检查？结束后只能查看和导出。",
        "vi": "Kết thúc nghiên cứu đang hoạt động? Sau đó chỉ có thể xem và xuất.",
    },
    "study_action_error_title": {
        "ru": "Действие недоступно", "en": "Action unavailable",
        "zh": "操作不可用", "vi": "Thao tác không khả dụng",
    },
    "study_prepare_first": {
        "ru": "Сначала сохраните пациента и привяжите новое исследование.",
        "en": "Save the patient and link a new study first.",
        "zh": "请先保存患者并关联新的检查。",
        "vi": "Trước tiên hãy lưu bệnh nhân và liên kết nghiên cứu mới.",
    },
    "study_invalid_transition": {
        "ru": "Переход в это состояние исследования недопустим.",
        "en": "This study state transition is not allowed.",
        "zh": "不允许转换到此检查状态。",
        "vi": "Không cho phép chuyển sang trạng thái nghiên cứu này.",
    },
    "study_select_patient_first": {
        "ru": "Сначала сохраните или выберите пациента.",
        "en": "Save or select a patient first.",
        "zh": "请先保存或选择患者。",
        "vi": "Trước tiên hãy lưu hoặc chọn bệnh nhân.",
    },
    "study_finish_current_first": {
        "ru": "Сначала завершите текущее исследование.",
        "en": "Complete the current study first.",
        "zh": "请先结束当前检查。",
        "vi": "Hãy kết thúc nghiên cứu hiện tại trước.",
    },
    "study_active_other_patient": {
        "ru": "Нельзя сменить пациента во время активного исследования.",
        "en": "The patient cannot be changed during an active study.",
        "zh": "活动检查期间不能更换患者。",
        "vi": "Không thể đổi bệnh nhân trong khi nghiên cứu đang hoạt động.",
    },
    "study_linked_title": {
        "ru": "Исследование подготовлено", "en": "Study prepared",
        "zh": "检查已准备", "vi": "Nghiên cứu đã sẵn sàng",
    },
    "study_linked_message": {
        "ru": "Новое исследование привязано к выбранному пациенту и готово к запуску.",
        "en": "A new study is linked to the selected patient and ready to start.",
        "zh": "新检查已关联到所选患者，可以开始。",
        "vi": "Nghiên cứu mới đã được liên kết với bệnh nhân và sẵn sàng bắt đầu.",
    },
    "study_status_draft": {"ru": "Черновик", "en": "Draft", "zh": "草稿", "vi": "Bản nháp"},
    "study_status_ready": {"ru": "Готово", "en": "Ready", "zh": "就绪", "vi": "Sẵn sàng"},
    "study_status_running": {"ru": "Выполняется", "en": "Running", "zh": "进行中", "vi": "Đang chạy"},
    "study_status_paused": {"ru": "Приостановлено", "en": "Paused", "zh": "已暂停", "vi": "Tạm dừng"},
    "study_status_completed": {"ru": "Завершено", "en": "Completed", "zh": "已完成", "vi": "Hoàn thành"},
    "study_status_failed": {"ru": "Завершено аварийно", "en": "Failed", "zh": "异常结束", "vi": "Thất bại"},
    "study_conclusion_missing": {
        "ru": "Заключение не указано", "en": "No conclusion provided",
        "zh": "未提供结论", "vi": "Chưa có kết luận",
    },
    "study_conclusion_emergency": {
        "ru": "Аварийное завершение", "en": "Emergency termination",
        "zh": "紧急终止", "vi": "Kết thúc khẩn cấp",
    },
    "study_conclusion_restart": {
        "ru": "Прервано перезапуском приложения", "en": "Interrupted by application restart",
        "zh": "因应用重启而中断", "vi": "Bị gián đoạn do khởi động lại ứng dụng",
    },
    "study_conclusion_application_closed": {
        "ru": "Завершено при закрытии приложения",
        "en": "Completed when the application was closed",
        "zh": "应用关闭时结束",
        "vi": "Hoàn tất khi đóng ứng dụng",
    },
    "study_details_title": {
        "ru": "Исследование ЭИТ", "en": "EIT study",
        "zh": "EIT 检查", "vi": "Nghiên cứu EIT",
    },
    "study_details_date": {"ru": "Дата", "en": "Date", "zh": "日期", "vi": "Ngày"},
    "study_details_duration": {"ru": "Длительность", "en": "Duration", "zh": "时长", "vi": "Thời lượng"},
    "study_details_status": {"ru": "Статус", "en": "Status", "zh": "状态", "vi": "Trạng thái"},
    "study_details_conclusion": {"ru": "Заключение", "en": "Conclusion", "zh": "结论", "vi": "Kết luận"},
    "study_details_author": {"ru": "Автор", "en": "Author", "zh": "作者", "vi": "Tác giả"},

    # ── Patient screen ────────────────────────────────────────────────────
    "pat_card_title": {
        "ru": "Карточка пациента",
        "en": "Patient card",
        "zh": "患者卡",
        "vi": "Thẻ bệnh nhân",
    },
    "pat_personal_data_title": {
        "ru": "Персональные данные",
        "en": "Personal information",
        "zh": "个人信息",
        "vi": "Thông tin cá nhân",
    },
    "pat_measurements_title": {
        "ru": "Антропометрия",
        "en": "Body measurements",
        "zh": "人体测量",
        "vi": "Số đo cơ thể",
    },
    "pat_identifiers_title": {
        "ru": "Идентификаторы",
        "en": "Identifiers",
        "zh": "标识符",
        "vi": "Mã định danh",
    },
    "pat_last_name": {
        "ru": "Фамилия",
        "en": "Last name",
        "zh": "姓",
        "vi": "Họ",
    },
    "pat_first_name": {
        "ru": "Имя",
        "en": "First name",
        "zh": "名",
        "vi": "Tên",
    },
    "pat_patronymic": {
        "ru": "Отчество",
        "en": "Patronymic",
        "zh": "父名",
        "vi": "Tên đệm",
    },
    "pat_dob": {
        "ru": "Дата рождения",
        "en": "Date of birth",
        "zh": "出生日期",
        "vi": "Ngày sinh",
    },
    "pat_gender": {
        "ru": "Пол",
        "en": "Gender",
        "zh": "性别",
        "vi": "Giới tính",
    },
    "pat_gender_m": {
        "ru": "Мужской",
        "en": "Male",
        "zh": "男",
        "vi": "Nam",
    },
    "pat_gender_f": {
        "ru": "Женский",
        "en": "Female",
        "zh": "女",
        "vi": "Nữ",
    },
    "pat_record_num": {
        "ru": "Номер истории болезни",
        "en": "Medical record №",
        "zh": "病历号",
        "vi": "Số hồ sơ bệnh án",
    },
    "pat_weight": {
        "ru": "Вес, кг",
        "en": "Weight, kg",
        "zh": "体重 (千克)",
        "vi": "Cân nặng (kg)",
    },
    "pat_height": {
        "ru": "Рост, см",
        "en": "Height, cm",
        "zh": "身高 (厘米)",
        "vi": "Chiều cao (cm)",
    },
    "pat_id": {
        "ru": "ID",
        "en": "ID",
        "zh": "ID",
        "vi": "ID",
    },
    "pat_chest": {
        "ru": "Охват грудной клетки, см",
        "en": "Chest circumference, cm",
        "zh": "胸围 (厘米)",
        "vi": "Vòng ngực (cm)",
    },
    "pat_age": {
        "ru": "Полных лет",
        "en": "Age (full years)",
        "zh": "周岁",
        "vi": "Tuổi (tròn)",
    },
    "pat_assign_id": {
        "ru": "Присвоить код ID",
        "en": "Assign ID code",
        "zh": "分配ID代码",
        "vi": "Gán mã ID",
    },
    "pat_personal_title": {
        "ru": "Персонализация",
        "en": "Personalization",
        "zh": "个性化",
        "vi": "Cá nhân hóa",
    },
    "pat_lung_morph": {
        "ru": "Морфология лёгких\n(определить границы)",
        "en": "Lung morphology\n(define boundaries)",
        "zh": "肺形态学\n(确定边界)",
        "vi": "Hình thái phổi\n(xác định ranh giới)",
    },
    "pat_load_dicom": {
        "ru": "Загрузить снимок DICOM",
        "en": "Load DICOM image",
        "zh": "加载DICOM图像",
        "vi": "Tải ảnh DICOM",
    },
    "pat_preview": {
        "ru": "Предварительный\nпросмотр",
        "en": "Preview",
        "zh": "预览",
        "vi": "Xem trước",
    },
    "pat_clinical_title": {
        "ru": "Клинические данные",
        "en": "Clinical data",
        "zh": "临床数据",
        "vi": "Dữ liệu lâm sàng",
    },
    "pat_main_diag": {
        "ru": "Диагноз основной",
        "en": "Main diagnosis",
        "zh": "主要诊断",
        "vi": "Chẩn đoán chính",
    },
    "pat_accompany_diag": {
        "ru": "Диагноз сопутствующий",
        "en": "Accompanying diagnosis",
        "zh": "伴随诊断",
        "vi": "Chẩn đoán kèm theo",
    },
    "pat_icd_code": {
        "ru": "МКБ",
        "en": "ICD",
        "zh": "ICD",
        "vi": "ICD",
    },
    "pat_icd_code_10": {"ru": "МКБ-10", "en": "ICD-10", "zh": "ICD-10", "vi": "ICD-10"},
    "pat_icd_code_11": {"ru": "МКБ-11", "en": "ICD-11", "zh": "ICD-11", "vi": "ICD-11"},
    "pat_ivl": {
        "ru": "ИВЛ",
        "en": "Mechanical ventilation",
        "zh": "机械通气",
        "vi": "Thở máy",
    },
    "pat_yes": {
        "ru": "Да",
        "en": "Yes",
        "zh": "是",
        "vi": "Có",
    },
    "pat_no": {
        "ru": "Нет",
        "en": "No",
        "zh": "否",
        "vi": "Không",
    },
    "pat_details": {
        "ru": "Подробнее",
        "en": "Details",
        "zh": "详情",
        "vi": "Chi tiết",
    },
    "pat_history_title": {
        "ru": "История исследований",
        "en": "Study history",
        "zh": "检查历史",
        "vi": "Lịch sử nghiên cứu",
    },
    "pat_prev_study": {
        "ru": "Предыдущее исследование ЭИТ",
        "en": "Previous EIT study",
        "zh": "上次EIT检查",
        "vi": "Nghiên cứu EIT trước",
    },
    "pat_save_card": {
        "ru": "Сохранить карточку",
        "en": "Save card",
        "zh": "保存档案",
        "vi": "Lưu hồ sơ",
    },
    "pat_link_study": {
        "ru": "Привязать текущее исследование\nк выбранному пациенту",
        "en": "Link current study\nto selected patient",
        "zh": "将当前检查与\n所选患者关联",
        "vi": "Liên kết nghiên cứu hiện tại\nvới bệnh nhân đã chọn",
    },
    "pat_history_empty": {
        "ru": "У выбранного пациента пока нет исследований",
        "en": "The selected patient has no studies yet",
        "zh": "所选患者尚无检查记录",
        "vi": "Bệnh nhân đã chọn chưa có nghiên cứu",
    },
    "pat_icd_dialog_title": {
        "ru": "Выбор диагноза",
        "en": "Select diagnosis",
        "zh": "选择诊断",
        "vi": "Chọn chẩn đoán",
    },
    "pat_icd_search": {
        "ru": "Поиск по коду или названию",
        "en": "Search by code or title",
        "zh": "按代码或名称搜索",
        "vi": "Tìm theo mã hoặc tên",
    },
    "pat_invalid_diagnosis": {
        "ru": "Выберите диагноз из активного справочника МКБ",
        "en": "Select a diagnosis from the active ICD catalogue",
        "zh": "请从当前 ICD 目录中选择诊断",
        "vi": "Chọn chẩn đoán từ danh mục ICD đang hoạt động",
    },
    "pat_ivl_dialog_title": {
        "ru": "Параметры ИВЛ",
        "en": "Ventilation parameters",
        "zh": "机械通气参数",
        "vi": "Thông số thở máy",
    },
    "pat_ivl_mode": {"ru": "Режим", "en": "Mode", "zh": "模式", "vi": "Chế độ"},
    "pat_ivl_fio2": {"ru": "FiO₂", "en": "FiO₂", "zh": "FiO₂", "vi": "FiO₂"},
    "pat_ivl_peep": {"ru": "ПДКВ", "en": "PEEP", "zh": "PEEP", "vi": "PEEP"},
    "pat_unsaved_title": {
        "ru": "Несохранённые изменения", "en": "Unsaved changes",
        "zh": "未保存的更改", "vi": "Thay đổi chưa lưu",
    },
    "pat_unsaved_message": {
        "ru": "Закрыть карточку и отбросить несохранённые изменения?",
        "en": "Close the card and discard unsaved changes?",
        "zh": "关闭病历并放弃未保存的更改？",
        "vi": "Đóng hồ sơ và bỏ các thay đổi chưa lưu?",
    },
    "pat_unsaved_discard": {
        "ru": "Не сохранять",
        "en": "Don't save",
        "zh": "不保存",
        "vi": "Không lưu",
    },
    "pat_unsaved_cancel": {
        "ru": "Отмена",
        "en": "Cancel",
        "zh": "取消",
        "vi": "Hủy",
    },
    "pat_validation_title": {
        "ru": "Проверьте данные", "en": "Check the data",
        "zh": "检查数据", "vi": "Kiểm tra dữ liệu",
    },
    "pat_validation_message": {
        "ru": "Заполните обязательные поля корректными уникальными значениями.",
        "en": "Fill in required fields with valid unique values.",
        "zh": "请使用有效且唯一的值填写必填字段。",
        "vi": "Điền các trường bắt buộc bằng giá trị hợp lệ và duy nhất.",
    },
    "pat_error_required": {
        "ru": "Обязательное поле.", "en": "This field is required.",
        "zh": "此字段为必填项。", "vi": "Trường này là bắt buộc.",
    },
    "pat_error_name_format": {
        "ru": "Используйте имя без цифр.", "en": "Use a name without digits.",
        "zh": "姓名中不能包含数字。", "vi": "Tên không được chứa chữ số.",
    },
    "pat_error_birth_future": {
        "ru": "Дата рождения не может быть в будущем.",
        "en": "The date of birth cannot be in the future.",
        "zh": "出生日期不能晚于今天。", "vi": "Ngày sinh không thể ở tương lai.",
    },
    "pat_error_id_format": {
        "ru": "Введите от 3 до 32 латинских букв, цифр или символов . _ -",
        "en": "Enter 3–32 Latin letters, digits, or . _ -",
        "zh": "请输入 3–32 个拉丁字母、数字或 . _ -",
        "vi": "Nhập 3–32 chữ cái Latinh, chữ số hoặc . _ -",
    },
    "pat_error_duplicate": {
        "ru": "Такое значение уже используется.",
        "en": "This value is already in use.",
        "zh": "该值已被使用。", "vi": "Giá trị này đã được sử dụng.",
    },
    "pat_error_record_format": {
        "ru": "Введите номер истории болезни (до 64 символов).",
        "en": "Enter a medical record number (up to 64 characters).",
        "zh": "请输入病历号（最多 64 个字符）。",
        "vi": "Nhập số hồ sơ bệnh án (tối đa 64 ký tự).",
    },
    "pat_error_weight_range": {
        "ru": "Введите массу от 0,5 до 500 кг.",
        "en": "Enter a weight from 0.5 to 500 kg.",
        "zh": "请输入 0.5 至 500 千克的体重。",
        "vi": "Nhập cân nặng từ 0,5 đến 500 kg.",
    },
    "pat_error_height_range": {
        "ru": "Введите рост от 20 до 250 см.",
        "en": "Enter a height from 20 to 250 cm.",
        "zh": "请输入 20 至 250 厘米的身高。",
        "vi": "Nhập chiều cao từ 20 đến 250 cm.",
    },
    "pat_error_chest_range": {
        "ru": "Введите охват грудной клетки от 20 до 250 см.",
        "en": "Enter a chest circumference from 20 to 250 cm.",
        "zh": "请输入 20 至 250 厘米的胸围。",
        "vi": "Nhập vòng ngực từ 20 đến 250 cm.",
    },
    "pat_error_invalid_value": {
        "ru": "Проверьте значение поля.", "en": "Check this field value.",
        "zh": "请检查该字段的值。", "vi": "Kiểm tra giá trị của trường này.",
    },
    "pat_saved_title": {
        "ru": "Карточка сохранена", "en": "Card saved",
        "zh": "病历已保存", "vi": "Đã lưu hồ sơ",
    },
    "pat_saved_message": {
        "ru": "Данные пациента сохранены.", "en": "Patient data has been saved.",
        "zh": "患者数据已保存。", "vi": "Đã lưu dữ liệu bệnh nhân.",
    },

    # ── Screen titles ──────────────────────────────────────────────────────
    "screen_main": {
        "ru": "ГЛАВНОЕ ОКНО",
        "en": "MAIN WINDOW",
        "zh": "主窗口",
        "vi": "CỬA SỔ CHÍNH",
    },
    "screen_patient": {
        "ru": "ПАЦИЕНТ",
        "en": "PATIENT",
        "zh": "患者",
        "vi": "BỆNH NHÂN",
    },
    "screen_analysis": {
        "ru": "АНАЛИЗ",
        "en": "ANALYSIS",
        "zh": "分析",
        "vi": "PHÂN TÍCH",
    },
    "analysis_classifier_experimental": {
        "ru": "экспериментальный алгоритм",
        "en": "experimental algorithm",
        "zh": "实验算法",
        "vi": "thuật toán thử nghiệm",
    },
    "analysis_reason_experimental_model_not_clinically_validated": {
        "ru": "Модель breathclf интегрирована для исследовательского использования и не имеет подтверждённого статуса клинической валидации.",
        "en": "The integrated breathclf model is for research use and has no confirmed clinical validation status.",
        "zh": "集成的 breathclf 模型仅供研究使用，尚无确认的临床验证状态。",
        "vi": "Mô hình breathclf tích hợp chỉ dùng cho nghiên cứu và chưa có trạng thái xác nhận lâm sàng.",
    },
    "analysis_reason_breathclf_model_unavailable": {
        "ru": "Файл модели breathclf недоступен или несовместим.",
        "en": "The breathclf model file is unavailable or incompatible.",
        "zh": "breathclf 模型文件不可用或不兼容。",
        "vi": "Tệp mô hình breathclf không khả dụng hoặc không tương thích.",
    },
    "analysis_reason_breathclf_insufficient_signal": {
        "ru": "Для классификации требуется непрерывная глобальная кривая длительностью 60 секунд.",
        "en": "Classification requires a continuous 60-second global waveform.",
        "zh": "分类需要连续 60 秒的全局波形。",
        "vi": "Phân loại cần dạng sóng toàn thể liên tục trong 60 giây.",
    },
    "analysis_reason_breathclf_inference_failed": {
        "ru": "Модель не смогла обработать текущую кривую.",
        "en": "The model could not process the current waveform.",
        "zh": "模型无法处理当前波形。",
        "vi": "Mô hình không thể xử lý dạng sóng hiện tại.",
    },
    "analysis_reason_experimental_spectral_classifier": {
        "ru": "Спектрально-временной алгоритм предназначен для исследовательского использования и не прошёл клиническую валидацию.",
        "en": "The spectral-temporal algorithm is for research use and has not been clinically validated.",
        "zh": "频谱-时间算法仅供研究使用，尚未经过临床验证。",
        "vi": "Thuật toán phổ-thời gian chỉ dùng cho nghiên cứu và chưa được xác nhận lâm sàng.",
    },
    "analysis_reason_spectral_insufficient_signal": {
        "ru": "Для спектрального анализа требуется не менее 30 секунд непрерывного сигнала.",
        "en": "Spectral analysis requires at least 30 seconds of continuous signal.",
        "zh": "频谱分析需要至少 30 秒的连续信号。",
        "vi": "Phân tích phổ cần ít nhất 30 giây tín hiệu liên tục.",
    },
    "analysis_reason_spectral_low_energy": {
        "ru": "Энергия дыхательного сигнала недостаточна для классификации.",
        "en": "Respiratory signal energy is insufficient for classification.",
        "zh": "呼吸信号能量不足，无法分类。",
        "vi": "Năng lượng tín hiệu hô hấp không đủ để phân loại.",
    },
    "analysis_reason_spectral_irregular_pattern": {
        "ru": "Спектр не содержит достаточно устойчивого дыхательного компонента.",
        "en": "The spectrum has no sufficiently stable respiratory component.",
        "zh": "频谱中没有足够稳定的呼吸成分。",
        "vi": "Phổ không có thành phần hô hấp đủ ổn định.",
    },
    "screen_trends": {
        "ru": "ТРЕНДЫ",
        "en": "TRENDS",
        "zh": "趋势",
        "vi": "XU HƯỚNG",
    },
    "screen_eit_settings": {
        "ru": "НАСТРОЙКИ ЭИТ",
        "en": "EIT SETTINGS",
        "zh": "EIT设置",
        "vi": "CÀI ĐẶT EIT",
    },
    "screen_service": {
        "ru": "СЛУЖЕБНАЯ ИНФОРМАЦИЯ",
        "en": "SERVICE INFORMATION",
        "zh": "服务信息",
        "vi": "THÔNG TIN DỊCH VỤ",
    },
    "screen_system": {
        "ru": "СИСТЕМНАЯ ИНФОРМАЦИЯ",
        "en": "SYSTEM INFORMATION",
        "zh": "系统信息",
        "vi": "THÔNG TIN HỆ THỐNG",
    },
    "screen_export": {
        "ru": "ЭКСПОРТ ДАННЫХ",
        "en": "EXPORT DATA",
        "zh": "导出数据",
        "vi": "XUẤT DỮ LIỆU",
    },
    "screen_reports": {
        "ru": "ОТЧЁТЫ",
        "en": "REPORTS",
        "zh": "报告",
        "vi": "BÁO CÁO",
    },
    "screen_debug": {
        "ru": "ОТЛАДКА И ТЕСТИРОВАНИЕ",
        "en": "DEBUG AND TESTING",
        "zh": "调试与测试",
        "vi": "GỠ LỖI VÀ KIỂM TRA",
    },

    # ── Screen subtitles (stubs) ───────────────────────────────────────────
    "sub_in_development": {
        "ru": "В разработке",
        "en": "In development",
        "zh": "开发中",
        "vi": "Đang phát triển",
    },
    "sub_patient": {
        "ru": "Ввод и редактирование данных пациента",
        "en": "Enter and edit patient data",
        "zh": "输入和编辑患者数据",
        "vi": "Nhập và chỉnh sửa dữ liệu bệnh nhân",
    },
    "sub_analysis": {
        "ru": "Детальный анализ параметров вентиляции",
        "en": "Detailed ventilation parameter analysis",
        "zh": "详细通气参数分析",
        "vi": "Phân tích chi tiết các thông số thông khí",
    },
    "sub_trends": {
        "ru": "Тренды глобальной и регионарной аэрации лёгких",
        "en": "Global and regional lung aeration trends",
        "zh": "全局和区域肺通气趋势",
        "vi": "Xu hướng thông khí phổi toàn thể và khu vực",
    },
    "sub_eit_settings": {
        "ru": "Конфигурация параметров электроимпедансной томографии",
        "en": "Electrical impedance tomography configuration",
        "zh": "电阻抗断层扫描配置",
        "vi": "Cấu hình chụp cắt lớp điện trở",
    },
    "sub_service": {
        "ru": "Протоколирование неблагоприятных событий",
        "en": "Adverse event logging",
        "zh": "不良事件记录",
        "vi": "Ghi nhật ký sự kiện bất lợi",
    },
    "sub_export": {
        "ru": "Экспорт данных мониторинга в внешние форматы",
        "en": "Export monitoring data to external formats",
        "zh": "将监测数据导出为外部格式",
        "vi": "Xuất dữ liệu giám sát sang định dạng ngoài",
    },
    "sub_reports": {
        "ru": "Формирование и просмотр клинических отчётов",
        "en": "Generate and view clinical reports",
        "zh": "生成和查看临床报告",
        "vi": "Tạo và xem báo cáo lâm sàng",
    },
    "sub_debug": {
        "ru": "Инструменты диагностики и тестирования системы",
        "en": "System diagnostics and testing tools",
        "zh": "系统诊断和测试工具",
        "vi": "Công cụ chẩn đoán và kiểm tra hệ thống",
    },

    # ── Trends screen ─────────────────────────────────────────────────────
    "trends_tab_global": {
        "ru": "Тренд ГЛОБАЛЬНОЙ аэрации",
        "en": "GLOBAL Aeration Trend",
        "zh": "全局通气趋势",
        "vi": "Xu hướng thông khí TOÀN THỂ",
    },
    "trends_tab_regional": {
        "ru": "Тренд РЕГИОНАРНОЙ аэрации",
        "en": "REGIONAL Aeration Trend",
        "zh": "区域通气趋势",
        "vi": "Xu hướng thông khí KHU VỰC",
    },
    "trends_tab_all": {
        "ru": "Все тренды АЭРАЦИИ",
        "en": "All Aeration Trends",
        "zh": "所有通气趋势",
        "vi": "Tất cả xu hướng thông khí",
    },
    "trends_dz": {
        "ru": "ΔZ,%",
        "en": "ΔZ,%",
        "zh": "ΔZ,%",
        "vi": "ΔZ,%",
    },
    "trends_trend": {
        "ru": "Тренд",
        "en": "Trend",
        "zh": "趋势",
        "vi": "Xu hướng",
    },
    "trends_table": {
        "ru": "Таблица",
        "en": "Table",
        "zh": "表格",
        "vi": "Bảng",
    },
    "trends_no_visible_metrics": {
        "ru": "Все параметры этой вкладки скрыты в инженерном меню.",
        "en": "All parameters on this tab are hidden in Engineering mode.",
        "zh": "此选项卡的所有参数均已在工程模式中隐藏。",
        "vi": "Tất cả thông số trên thẻ này đã bị ẩn trong chế độ kỹ thuật.",
    },
    "trends_previous_columns": {
        "ru": "Предыдущие столбцы",
        "en": "Previous columns",
        "zh": "上一组列",
        "vi": "Các cột trước",
    },
    "trends_next_columns": {
        "ru": "Следующие столбцы",
        "en": "Next columns",
        "zh": "下一组列",
        "vi": "Các cột tiếp theo",
    },
    "trends_following_latest": {
        "ru": "Последние данные",
        "en": "Latest data",
        "zh": "最新数据",
        "vi": "Dữ liệu mới nhất",
    },
    "trends_history_view": {
        "ru": "Просмотр истории",
        "en": "History view",
        "zh": "历史视图",
        "vi": "Xem lịch sử",
    },
    "trends_time_hours": {
        "ru": "Время, часы",
        "en": "Time, hours",
        "zh": "时间（小时）",
        "vi": "Thời gian, giờ",
    },
    "trends_time_min": {
        "ru": "Время, минуты",
        "en": "Time, minutes",
        "zh": "时间（分钟）",
        "vi": "Thời gian, phút",
    },
    "trends_time": {
        "ru": "Время",
        "en": "Time",
        "zh": "时间",
        "vi": "Thời gian",
    },
    "trends_btn_scale": {
        "ru": "Масштаб",
        "en": "Scale",
        "zh": "缩放",
        "vi": "Tỉ lệ",
    },
    "trends_btn_express": {
        "ru": "Экспресс-мониторинг",
        "en": "Express monitoring",
        "zh": "快速监测",
        "vi": "Giám sát nhanh",
    },
    "trends_btn_marker": {
        "ru": "Маркер событий",
        "en": "Event marker",
        "zh": "事件标记",
        "vi": "Đánh dấu sự kiện",
    },
    "trends_btn_exit": {
        "ru": "Выход",
        "en": "Exit",
        "zh": "退出",
        "vi": "Thoát",
    },
    "trends_right_short": {
        "ru": "Правое лёгкое (R)",
        "en": "Right lung (R)",
        "zh": "右肺 (R)",
        "vi": "Phổi phải (R)",
    },
    "trends_left_short": {
        "ru": "Левое лёгкое (L)",
        "en": "Left lung (L)",
        "zh": "左肺 (L)",
        "vi": "Phổi trái (L)",
    },
    "trends_global_label": {
        "ru": "GLOBAL",
        "en": "GLOBAL",
        "zh": "全局",
        "vi": "TOÀN THỂ",
    },
    "trends_reg_label": {
        "ru": "REG",
        "en": "REG",
        "zh": "区域",
        "vi": "KHU VỰC",
    },

    # ── System info screen ─────────────────────────────────────────────────
    "sys_lang_section": {
        "ru": "Язык интерфейса",
        "en": "Interface language",
        "zh": "界面语言",
        "vi": "Ngôn ngữ giao diện",
    },
    "sys_lang_current": {
        "ru": "Текущий язык:",
        "en": "Current language:",
        "zh": "当前语言:",
        "vi": "Ngôn ngữ hiện tại:",
    },
    "sys_lang_change_btn": {
        "ru": "Изменить язык",
        "en": "Change language",
        "zh": "更改语言",
        "vi": "Thay đổi ngôn ngữ",
    },
    "sys_tab_requirements": {
        "ru": "Системные требования",
        "en": "System requirements",
        "zh": "系统要求",
        "vi": "Yêu cầu hệ thống",
    },
    "sys_requirements_computer": {
        "ru": (
            "1) Программное обеспечение прототипа Системы должно функционировать на одноплатном "
            "персональном компьютере со следующими минимальными системными требованиями к "
            "персональному компьютеру: Intel или AMD x86-64 процессор, обладающий не менее 8 "
            "ядрами, кэшем уровня L3 размером не менее 6 Мб, тактовой частотой не менее 3,2 ГГц, не "
            "менее 12 ГБ оперативной памяти, не менее 2 ТБ свободного места на жестком диске."
        ),
        "en": (
            "1) The System prototype software must run on a single-board personal computer with "
            "the following minimum specifications: an Intel or AMD x86-64 processor with at least "
            "8 cores, 6 MB of L3 cache and a clock speed of 3.2 GHz, at least 12 GB of RAM, "
            "and at least 2 TB of free hard disk space."
        ),
        "zh": (
            "1) 系统原型软件必须在符合以下最低要求的单板个人计算机上运行："
            "Intel 或 AMD x86-64 处理器，至少 8 个核心，L3 缓存至少 6 MB，"
            "时钟频率至少 3.2 GHz，内存至少 12 GB，硬盘可用空间至少 2 TB。"
        ),
        "vi": (
            "1) Phần mềm nguyên mẫu Hệ thống phải chạy trên máy tính cá nhân một bo mạch có "
            "cấu hình tối thiểu sau: bộ xử lý Intel hoặc AMD x86-64 với ít nhất 8 lõi, "
            "bộ nhớ đệm L3 ít nhất 6 MB và xung nhịp ít nhất 3,2 GHz, RAM ít nhất 12 GB "
            "và ít nhất 2 TB dung lượng trống trên ổ cứng."
        ),
    },
    "sys_requirements_windows": {
        "ru": (
            "2) Программное обеспечение прототипа Системы должно функционировать под "
            "управлением операционной среды Windows не старше версии 10."
        ),
        "en": "2) The System prototype software must run on Windows 10 or later.",
        "zh": "2) 系统原型软件必须在 Windows 10 或更高版本上运行。",
        "vi": "2) Phần mềm nguyên mẫu Hệ thống phải chạy trên Windows 10 trở lên.",
    },
    "sys_requirements_usb": {
        "ru": "3) Прототип Системы должен иметь интерфейс передачи данных: USB.",
        "en": "3) The System prototype must have a USB data transfer interface.",
        "zh": "3) 系统原型必须配备 USB 数据传输接口。",
        "vi": "3) Nguyên mẫu Hệ thống phải có giao diện truyền dữ liệu USB.",
    },
    "sys_tab_information": {
        "ru": "Системная информация", "en": "System information",
        "zh": "系统信息", "vi": "Thông tin hệ thống",
    },
    "sys_tab_engineering": {
        "ru": "Инженерный режим", "en": "Engineering mode",
        "zh": "工程模式", "vi": "Chế độ kỹ thuật",
    },
    "sys_engineering_tab_general": {
        "ru": "Основные", "en": "General", "zh": "基本设置", "vi": "Chung",
    },
    "sys_engineering_tab_visibility": {
        "ru": "Вкладки", "en": "Tabs", "zh": "选项卡", "vi": "Thẻ",
    },
    "sys_engineering_tab_peep": {
        "ru": "PEEP", "en": "PEEP", "zh": "PEEP", "vi": "PEEP",
    },
    "sys_engineering_tab_section": {
        "ru": "Сечение", "en": "Cross-section", "zh": "截面", "vi": "Mặt cắt",
    },
    "sys_engineering_tab_appearance": {
        "ru": "Внешний вид", "en": "Appearance", "zh": "外观", "vi": "Giao diện",
    },
    "sys_engineering_tab_reference": {
        "ru": "Справка", "en": "Reference", "zh": "参考", "vi": "Tham khảo",
    },
    "sys_reference_title": {
        "ru": "Обозначения и сокращения", "en": "Symbols and abbreviations",
        "zh": "符号和缩写", "vi": "Ký hiệu và chữ viết tắt",
    },
    "sys_reference_hint": {
        "ru": "Краткая расшифровка обозначений, используемых на экранах мониторинга, анализа и трендов.",
        "en": "A quick reference for symbols used on monitoring, analysis, and trend screens.",
        "zh": "监测、分析和趋势界面中所用符号的简要说明。",
        "vi": "Giải thích nhanh các ký hiệu trên màn hình theo dõi, phân tích và xu hướng.",
    },
    "sys_reference_event": {
        "ru": "Событие мониторинга. Число после буквы — порядковый номер маркера в исследовании.",
        "en": "Monitoring event. The following number is the marker sequence within the study.",
        "zh": "监测事件。字母后的数字表示该检查中的标记顺序。",
        "vi": "Sự kiện theo dõi. Số sau chữ cái là thứ tự dấu mốc trong nghiên cứu.",
    },
    "sys_reference_delta_z": {
        "ru": "Изменение электрического импеданса относительно опорного состояния.",
        "en": "Electrical impedance change relative to the reference state.",
        "zh": "相对于参考状态的电阻抗变化。",
        "vi": "Thay đổi trở kháng điện so với trạng thái tham chiếu.",
    },
    "sys_reference_conductivity": {
        "ru": "Реконструированная относительная электрическая проводимость сечения.",
        "en": "Reconstructed relative electrical conductivity of the cross-section.",
        "zh": "截面的重建相对电导率。",
        "vi": "Độ dẫn điện tương đối được tái tạo của mặt cắt.",
    },
    "sys_reference_eeli": {
        "ru": "Конечно-экспираторный индекс импеданса лёгких — уровень в конце выдоха.",
        "en": "End-expiratory lung impedance index — the level at the end of expiration.",
        "zh": "呼气末肺阻抗指数，即呼气结束时的水平。",
        "vi": "Chỉ số trở kháng phổi cuối thì thở ra — mức tại cuối thì thở ra.",
    },
    "sys_reference_eili": {
        "ru": "Конечно-инспираторный индекс импеданса лёгких — уровень в конце вдоха.",
        "en": "End-inspiratory lung impedance index — the level at the end of inspiration.",
        "zh": "吸气末肺阻抗指数，即吸气结束时的水平。",
        "vi": "Chỉ số trở kháng phổi cuối thì hít vào — mức tại cuối thì hít vào.",
    },
    "sys_reference_tvi": {
        "ru": "Импедансная дыхательная вариация: разность EILI и EELI за дыхательный цикл, в условных единицах.",
        "en": "Impedance tidal variation: EILI minus EELI over one breath, in arbitrary units.",
        "zh": "阻抗潮气变化：一个呼吸周期内 EILI 与 EELI 之差，单位为任意单位。",
        "vi": "Biến thiên khí lưu thông theo trở kháng: EILI trừ EELI trong một nhịp thở, theo đơn vị quy ước.",
    },
    "sys_reference_mvi": {
        "ru": "Импедансная минутная вентиляция: TVi × RRi, в условных единицах в минуту; не литры в минуту.",
        "en": "Impedance minute ventilation: TVi × RRi in arbitrary units per minute; not litres per minute.",
        "zh": "阻抗分钟通气量：TVi × RRi，单位为任意单位/分钟，并非升/分钟。",
        "vi": "Thông khí phút theo trở kháng: TVi × RRi, đơn vị quy ước/phút; không phải lít/phút.",
    },
    "sys_reference_rr": {
        "ru": "Частота дыхания — количество дыхательных циклов в минуту.",
        "en": "Respiratory rate — the number of breathing cycles per minute.",
        "zh": "呼吸频率，即每分钟的呼吸周期数。",
        "vi": "Tần số thở — số chu kỳ hô hấp trong một phút.",
    },
    "sys_reference_rl": {
        "ru": "Отношение вентиляции правого лёгкого к вентиляции левого лёгкого, выраженное в процентах.",
        "en": "Right-lung ventilation divided by left-lung ventilation, expressed as a percentage.",
        "zh": "右肺通气量与左肺通气量之比，以百分比表示。",
        "vi": "Tỷ số thông khí phổi phải trên thông khí phổi trái, biểu thị bằng phần trăm.",
    },
    "sys_reference_vd": {
        "ru": "Отношение вентиляции вентральной области к вентиляции дорсальной области, выраженное в процентах.",
        "en": "Ventral-region ventilation divided by dorsal-region ventilation, expressed as a percentage.",
        "zh": "腹侧区域通气量与背侧区域通气量之比，以百分比表示。",
        "vi": "Tỷ số thông khí vùng bụng trên thông khí vùng lưng, biểu thị bằng phần trăm.",
    },
    "sys_reference_roi": {
        "ru": "Область интереса — выделенная часть реконструированного сечения для регионарного анализа.",
        "en": "Region of interest — a selected part of the reconstructed cross-section for regional analysis.",
        "zh": "感兴趣区域，即用于区域分析的重建截面选定部分。",
        "vi": "Vùng quan tâm — phần được chọn của mặt cắt tái tạo để phân tích khu vực.",
    },
    "sys_reference_n_percent": {
        "ru": "Доля вентиляции выбранной области в общей вентиляции, в процентах.",
        "en": "The selected region's share of total ventilation, in percent.",
        "zh": "所选区域占总通气量的百分比。",
        "vi": "Tỷ lệ thông khí của vùng được chọn trong tổng thông khí, tính bằng phần trăm.",
    },
    "sys_reference_peep": {
        "ru": "Положительное давление в конце выдоха.",
        "en": "Positive end-expiratory pressure.",
        "zh": "呼气末正压。",
        "vi": "Áp lực dương cuối thì thở ra.",
    },
    "sys_reference_rts": {
        "ru": "Регионарный дыхательный сигнал, используемый при расчёте карты тихих пространств.",
        "en": "Regional tidal signal used to calculate the Silent Spaces map.",
        "zh": "用于计算静默空间图的区域潮气信号。",
        "vi": "Tín hiệu khí lưu thông khu vực dùng để tính bản đồ vùng im lặng.",
    },
    "sys_reference_cov": {
        "ru": "Центр вентиляции — координата распределения вентиляции по выбранной оси.",
        "en": "Centre of ventilation — the ventilation-distribution coordinate along the selected axis.",
        "zh": "通气中心，即沿所选轴的通气分布坐标。",
        "vi": "Tâm thông khí — tọa độ phân bố thông khí theo trục đã chọn.",
    },
    "sys_reference_silent_spaces": {
        "ru": "Зависимые и независимые тихие пространства — области с низким регионарным дыхательным сигналом.",
        "en": "Dependent and non-dependent Silent Spaces — regions with low regional tidal signal.",
        "zh": "依赖区和非依赖区静默空间，即区域潮气信号较低的区域。",
        "vi": "Vùng im lặng phụ thuộc và không phụ thuộc — các vùng có tín hiệu khí lưu thông khu vực thấp.",
    },
    "sys_reference_fls": {
        "ru": "Функциональный размер лёгких — доля пикселей с зарегистрированной вентиляцией.",
        "en": "Functional lung size — the proportion of pixels with detected ventilation.",
        "zh": "功能肺大小，即检测到通气的像素比例。",
        "vi": "Kích thước phổi chức năng — tỷ lệ pixel phát hiện có thông khí.",
    },
    "sys_reference_trend_points": {
        "ru": "BB — точки по завершённым дыхательным циклам; TB — точки по временным интервалам.",
        "en": "BB — completed-breath points; TB — time-interval points.",
        "zh": "BB 表示完整呼吸周期点；TB 表示时间间隔点。",
        "vi": "BB — điểm theo chu kỳ thở hoàn chỉnh; TB — điểm theo khoảng thời gian.",
    },
    "sys_reference_au": {
        "ru": "Условные единицы: относительная величина без объёмной калибровки.",
        "en": "Arbitrary units: a relative value without volumetric calibration.",
        "zh": "任意单位：未经体积校准的相对值。",
        "vi": "Đơn vị quy ước: giá trị tương đối chưa hiệu chuẩn thể tích.",
    },
    "sys_section_profile": {
        "ru": "Профиль сечения", "en": "Cross-section profile",
        "zh": "截面配置", "vi": "Cấu hình mặt cắt",
    },
    "sys_section_copy": {
        "ru": "Создать копию", "en": "Create copy", "zh": "创建副本", "vi": "Tạo bản sao",
    },
    "sys_element_system_section_load_ct": {
        "ru": "Загрузить снимок КТ", "en": "Load CT image",
        "zh": "加载 CT 图像", "vi": "Tải ảnh CT",
    },
    "sys_section_ct_filter": {
        "ru": "Изображения (*.png *.jpg *.jpeg)", "en": "Images (*.png *.jpg *.jpeg)",
        "zh": "图像 (*.png *.jpg *.jpeg)", "vi": "Hình ảnh (*.png *.jpg *.jpeg)",
    },
    "sys_section_ct_preview": {
        "ru": "Просмотр снимка КТ", "en": "CT image preview",
        "zh": "CT 图像预览", "vi": "Xem trước ảnh CT",
    },
    "sys_section_ct_error": {
        "ru": "Не удалось открыть снимок. Выберите файл PNG или JPEG.",
        "en": "Could not open the image. Select a PNG or JPEG file.",
        "zh": "无法打开图像。请选择 PNG 或 JPEG 文件。",
        "vi": "Không thể mở ảnh. Hãy chọn tệp PNG hoặc JPEG.",
    },
    "sys_section_ct_close": {
        "ru": "Закрыть", "en": "Close", "zh": "关闭", "vi": "Đóng",
    },
    "sys_section_delete": {
        "ru": "Удалить", "en": "Delete", "zh": "删除", "vi": "Xóa",
    },
    "sys_section_save": {
        "ru": "Сохранить", "en": "Save", "zh": "保存", "vi": "Lưu",
    },
    "sys_section_reset": {
        "ru": "Сбросить", "en": "Reset", "zh": "重置", "vi": "Đặt lại",
    },
    "sys_section_undo": {
        "ru": "↶ Назад", "en": "↶ Undo", "zh": "↶ 撤销", "vi": "↶ Hoàn tác",
    },
    "sys_section_redo": {
        "ru": "↷ Вперёд", "en": "↷ Redo", "zh": "↷ 重做", "vi": "↷ Làm lại",
    },
    "sys_section_apply_blocked_tooltip": {
        "ru": "Сначала сохраните изменения модели сечения",
        "en": "Save the cross-section model changes before applying",
        "zh": "应用前请先保存截面模型更改",
        "vi": "Hãy lưu thay đổi mô hình mặt cắt trước khi áp dụng",
    },
    "sys_section_name": {
        "ru": "Название", "en": "Name", "zh": "名称", "vi": "Tên",
    },
    "sys_section_width": {
        "ru": "Ширина", "en": "Width", "zh": "宽度", "vi": "Chiều rộng",
    },
    "sys_section_height": {
        "ru": "Высота", "en": "Height", "zh": "高度", "vi": "Chiều cao",
    },
    "sys_section_rotation": {
        "ru": "Поворот", "en": "Rotation", "zh": "旋转", "vi": "Xoay",
    },
    "sys_section_lungs_enabled": {
        "ru": "Добавить лёгкие", "en": "Add lungs",
        "zh": "添加肺部", "vi": "Thêm phổi",
    },
    "sys_section_edit_target": {
        "ru": "Изменяемый контур", "en": "Contour to edit",
        "zh": "编辑轮廓", "vi": "Đường viền chỉnh sửa",
    },
    "sys_section_target_section": {
        "ru": "Сечение", "en": "Cross-section",
        "zh": "截面", "vi": "Mặt cắt",
    },
    "sys_section_target_left_lung": {
        "ru": "Левое лёгкое", "en": "Left lung",
        "zh": "左肺", "vi": "Phổi trái",
    },
    "sys_section_target_right_lung": {
        "ru": "Правое лёгкое", "en": "Right lung",
        "zh": "右肺", "vi": "Phổi phải",
    },
    "sys_section_vertical_symmetry": {
        "ru": "Вертикальная симметрия", "en": "Vertical symmetry",
        "zh": "垂直对称", "vi": "Đối xứng dọc",
    },
    "sys_section_horizontal_symmetry": {
        "ru": "Горизонтальная симметрия", "en": "Horizontal symmetry",
        "zh": "水平对称", "vi": "Đối xứng ngang",
    },
    "sys_section_smooth": {
        "ru": "Сгладить контур", "en": "Smooth contour",
        "zh": "平滑轮廓", "vi": "Làm mượt đường viền",
    },
    "sys_section_hint": {
        "ru": "Встроенные профили доступны только для просмотра. Создайте копию, чтобы изменить название и параметры. Для лёгкого: тяните за внутреннюю область, чтобы переместить его, или за жёлтые точки, чтобы изменить форму. Изменения можно сохранить, сбросить и отменить. Расчётная геометрия активного исследования не меняется до его остановки.",
        "en": "Built-in profiles are read-only. Create a copy to change the name and parameters. For a lung, drag its interior to move it or drag the yellow handles to reshape it. Changes can be saved, reset, undone, and redone. A running study keeps its geometry until stopped.",
        "zh": "内置配置仅供查看。请先创建副本再更改名称和参数。编辑肺部时，拖动内部区域可移动整个肺，拖动黄色控制点可改变形状。更改可保存、重置、撤销和重做。正在运行的研究会保留当前几何形状，直至停止。",
        "vi": "Cấu hình tích hợp chỉ để xem. Hãy tạo bản sao để đổi tên và tham số. Với phổi, kéo vùng bên trong để di chuyển toàn bộ hoặc kéo các điểm màu vàng để đổi hình dạng. Có thể lưu, đặt lại, hoàn tác và làm lại thay đổi. Nghiên cứu đang chạy giữ nguyên hình học cho đến khi dừng.",
    },
    "sys_visibility_preset": {
        "ru": "Профиль видимости", "en": "Visibility preset",
        "zh": "可见性预设", "vi": "Cấu hình hiển thị",
    },
    "sys_visibility_preset_dissertation": {
        "ru": "Диссертация", "en": "Dissertation",
        "zh": "学位论文", "vi": "Luận án",
    },
    "sys_visibility_preset_grant_device": {
        "ru": "Прибор грант", "en": "Grant device",
        "zh": "科研项目设备", "vi": "Thiết bị đề tài tài trợ",
    },
    "sys_visibility_preset_custom": {
        "ru": "Пользовательский", "en": "Custom",
        "zh": "自定义", "vi": "Tùy chỉnh",
    },
    "sys_visibility_preset_hint": {
        "ru": "Чтобы изменить видимость вкладок и элементов, выберите «Пользовательский».",
        "en": "Select Custom to change which tabs and elements are visible.",
        "zh": "选择“自定义”以更改显示的选项卡和元素。",
        "vi": "Chọn Tùy chỉnh để thay đổi các thẻ và phần tử được hiển thị.",
    },
    "sys_engineering_navigation_visibility": {
        "ru": "Вкладки интерфейса", "en": "Interface tabs",
        "zh": "界面选项卡", "vi": "Các thẻ giao diện",
    },
    "sys_engineering_main_visibility": {
        "ru": "Информация на главной странице", "en": "Main page information",
        "zh": "主页信息", "vi": "Thông tin trang chính",
    },
    "sys_engineering_show_main_trends": {
        "ru": "Отображать тренды", "en": "Show trends",
        "zh": "显示趋势", "vi": "Hiển thị xu hướng",
    },
    "sys_engineering_show_main_tvi": {
        "ru": "Отображать приливную вентиляцию (TVi)",
        "en": "Show tidal ventilation (TVi)",
        "zh": "显示潮气通气量 (TVi)",
        "vi": "Hiển thị thông khí khí lưu thông (TVi)",
    },
    "sys_engineering_element_visibility": {
        "ru": "Элементы каждой вкладки", "en": "Elements on each tab",
        "zh": "各选项卡元素", "vi": "Các phần tử trên mỗi thẻ",
    },
    "sys_engineering_configured_tab": {
        "ru": "Настраиваемая вкладка", "en": "Configured tab",
        "zh": "配置选项卡", "vi": "Thẻ được cấu hình",
    },
    "sys_element_main_quality": {"ru":"Полоса сведений о пациенте","en":"Patient information banner","zh":"患者信息栏","vi":"Thanh thông tin bệnh nhân"},
    "main_patient_label": {"ru":"Пациент","en":"Patient","zh":"患者","vi":"Bệnh nhân"},
    "main_patient_unidentified": {"ru":"Пациент не указан","en":"Patient unspecified","zh":"未指定患者","vi":"Chưa xác định bệnh nhân"},
    "sys_element_main_lung_map": {"ru":"Карта лёгких","en":"Lung map","zh":"肺部图","vi":"Bản đồ phổi"},
    "sys_element_main_total": {"ru":"Показатель T","en":"T value","zh":"T 指标","vi":"Chỉ số T"},
    "sys_element_main_regional": {"ru":"Показатели R и L","en":"R and L values","zh":"R 和 L 指标","vi":"Chỉ số R và L"},
    "sys_element_main_rl": {"ru":"Отображать R/L","en":"Show R/L","zh":"显示 R/L","vi":"Hiển thị R/L"},
    "sys_element_main_vd": {"ru":"Отображать V/D","en":"Show V/D","zh":"显示 V/D","vi":"Hiển thị V/D"},
    "sys_element_main_tvi": {"ru":"Отображать TVi","en":"Show TVi","zh":"显示 TVi","vi":"Hiển thị TVi"},
    "sys_element_main_eeli": {"ru":"Отображать EELI","en":"Show EELI","zh":"显示 EELI","vi":"Hiển thị EELI"},
    "sys_element_main_eili": {"ru":"Отображать EILI","en":"Show EILI","zh":"显示 EILI","vi":"Hiển thị EILI"},
    "sys_element_main_mvi": {"ru":"Отображать MVi","en":"Show MVi","zh":"显示 MVi","vi":"Hiển thị MVi"},
    "sys_element_main_global_waveform": {"ru":"Кривые глобальной аэрации","en":"Global aeration waveforms","zh":"全局通气曲线","vi":"Đường cong thông khí toàn thể"},
    "sys_element_main_velocity": {"ru":"График скорости V = dZ/dt","en":"Velocity chart V = dZ/dt","zh":"速度图 V = dZ/dt","vi":"Biểu đồ vận tốc V = dZ/dt"},
    "sys_element_main_regional_waveforms": {"ru":"Кривые регионарной вентиляции","en":"Regional ventilation waveforms","zh":"区域通气曲线","vi":"Đường cong thông khí khu vực"},
    "sys_element_main_respiratory_rate": {"ru":"ЧД","en":"Respiratory rate","zh":"呼吸频率","vi":"Tần số thở"},
    "sys_element_main_trends": {"ru":"Тренды","en":"Trends","zh":"趋势","vi":"Xu hướng"},
    "sys_element_main_controls": {"ru":"Кнопки и счётчики исследования","en":"Study controls and counters","zh":"检查控件和计时器","vi":"Điều khiển và bộ đếm nghiên cứu"},
    "sys_element_main_breathing_type": {
        "ru": "Тип дыхания в верхней панели",
        "en": "Breathing type in status bar",
        "zh": "状态栏中的呼吸类型",
        "vi": "Loại thở trên thanh trạng thái",
    },
    "sys_element_express_monitoring_lung_map": {"ru":"Крупная визуализация дыхания","en":"Large breathing visualisation","zh":"大型呼吸可视化","vi":"Hiển thị nhịp thở lớn"},
    "sys_element_express_monitoring_plethysmogram": {"ru":"Глобальная аэрация (плетизмограмма)","en":"Global aeration (plethysmogram)","zh":"全局通气（体积描记图）","vi":"Thông khí toàn thể (dạng sóng thể tích)"},
    "sys_element_express_monitoring_metrics": {"ru":"Основные параметры дыхания","en":"Core respiratory parameters","zh":"主要呼吸参数","vi":"Các thông số hô hấp chính"},
    "sys_element_express_monitoring_left_right_ratio": {"ru":"Соотношение L/R","en":"L/R ratio","zh":"L/R 比值","vi":"Tỷ lệ L/R"},
    "sys_element_patient_card": {"ru":"Карточка пациента","en":"Patient card","zh":"患者卡片","vi":"Thẻ bệnh nhân"},
    "sys_element_patient_personal": {"ru":"Персональные данные","en":"Personal information","zh":"个人信息","vi":"Thông tin cá nhân"},
    "sys_element_patient_measurements": {"ru":"Антропометрия","en":"Body measurements","zh":"人体测量","vi":"Số đo cơ thể"},
    "sys_element_patient_identifiers": {"ru":"Идентификаторы","en":"Identifiers","zh":"标识符","vi":"Mã định danh"},
    "sys_element_patient_clinical": {"ru":"Клинические данные","en":"Clinical data","zh":"临床数据","vi":"Dữ liệu lâm sàng"},
    "sys_element_patient_history": {"ru":"История исследований","en":"Study history","zh":"检查历史","vi":"Lịch sử nghiên cứu"},
    "sys_element_patient_controls": {"ru":"Действия с пациентом","en":"Patient actions","zh":"患者操作","vi":"Thao tác bệnh nhân"},
    "sys_element_trends_tabs": {"ru":"Вкладки трендов","en":"Trend tabs","zh":"趋势选项卡","vi":"Các thẻ xu hướng"},
    "sys_element_trends_period": {"ru":"Выбор исследования и периода","en":"Study and period selector","zh":"检查和周期选择","vi":"Chọn nghiên cứu và khoảng thời gian"},
    "sys_element_trends_charts": {"ru":"Графики и таблицы","en":"Charts and tables","zh":"图表和表格","vi":"Biểu đồ và bảng"},
    "sys_element_trends_controls": {"ru":"Кнопки управления трендами","en":"Trend controls","zh":"趋势控件","vi":"Điều khiển xu hướng"},
    "sys_element_analysis_tabs": {"ru":"Вкладки анализа","en":"Analysis tabs","zh":"分析选项卡","vi":"Các thẻ phân tích"},
    "sys_element_analysis_lung_map": {"ru":"Карта лёгких","en":"Lung map","zh":"肺部图","vi":"Bản đồ phổi"},
    "sys_element_analysis_metrics": {"ru":"Расчётные показатели","en":"Calculated metrics","zh":"计算指标","vi":"Các chỉ số tính toán"},
    "sys_element_analysis_waveforms": {"ru":"Кривые анализа","en":"Analysis waveforms","zh":"分析曲线","vi":"Đường cong phân tích"},
    "sys_element_analysis_classification": {"ru":"Классификация дыхания","en":"Breathing classification","zh":"呼吸分类","vi":"Phân loại hô hấp"},
    "sys_element_analysis_controls": {"ru":"Кнопки управления анализом","en":"Analysis controls","zh":"分析控件","vi":"Điều khiển phân tích"},
    "sys_element_analysis_breathing_tab": {"ru":"Вкладка «Тип дыхания»","en":"Breathing type tab","zh":"呼吸类型选项卡","vi":"Thẻ kiểu thở"},
    "sys_element_analysis_breathing_waveform": {"ru":"Глобальная плетизмограмма","en":"Global plethysmogram","zh":"全局容积描记波形","vi":"Dạng sóng thể tích toàn phổi"},
    "sys_element_analysis_breathing_rate": {"ru":"Частота дыхания на вкладке «Тип дыхания»","en":"Respiratory rate on the breathing type tab","zh":"呼吸类型选项卡中的呼吸频率","vi":"Tần số thở trên thẻ kiểu thở"},
    "sys_element_peep_map": {"ru":"Карта тихих пространств","en":"Silent Spaces map","zh":"静默空间图","vi":"Bản đồ vùng im lặng"},
    "sys_element_peep_legend": {"ru":"Легенда карты PEEP","en":"PEEP map legend","zh":"PEEP 图例","vi":"Chú giải bản đồ PEEP"},
    "sys_element_peep_cov_hom": {
        "ru": "Маркер CoVhom", "en": "CoVhom marker",
        "zh": "CoVhom 标记", "vi": "Dấu CoVhom",
    },
    "sys_element_peep_metrics": {"ru":"Показатели PEEP","en":"PEEP metrics","zh":"PEEP 指标","vi":"Các chỉ số PEEP"},
    "sys_element_peep_controls": {"ru":"Кнопки и счётчики PEEP","en":"PEEP controls and counters","zh":"PEEP 控件和计时器","vi":"Điều khiển và bộ đếm PEEP"},
    "sys_element_peep_tabs": {"ru": "Панель вкладок PEEP", "en": "PEEP tab selector", "zh": "PEEP 选项卡栏", "vi": "Thanh thẻ PEEP"},
    "sys_element_peep_silent_spaces_tab": {"ru": "Вкладка «Тихие пространства»", "en": "Silent Spaces tab", "zh": "静默空间选项卡", "vi": "Thẻ Vùng im lặng"},
    "sys_element_peep_compliance_tab": {"ru": "Вкладка «Комплайнс пикселей»", "en": "Pixel Compliance tab", "zh": "像素顺应性选项卡", "vi": "Thẻ Độ giãn nở theo điểm ảnh"},
    "sys_element_peep_demo_impedance": {"ru": "График глобальной аэрации", "en": "Global aeration waveform", "zh": "全肺充气波形", "vi": "Đường cong thông khí toàn phổi"},
    "sys_element_peep_demo_pressure": {"ru": "Кривые давления", "en": "Pressure waveform", "zh": "压力曲线", "vi": "Đường cong áp lực"},
    "sys_element_peep_demo_metrics": {"ru": "Ступень и показатели", "en": "Step and metrics", "zh": "阶梯和指标", "vi": "Bậc và chỉ số"},
    "sys_element_peep_demo_summary": {"ru": "Комплайнс пикселей — результат", "en": "Pixel compliance result", "zh": "像素顺应性结果", "vi": "Kết quả độ giãn nở theo điểm ảnh"},
    "sys_element_peep_demo_titration": {"ru": "График титрации", "en": "Titration chart", "zh": "滴定图", "vi": "Biểu đồ chuẩn độ"},
    "sys_element_peep_demo_collapse_map": {"ru": "Карта коллапса", "en": "Collapse map", "zh": "肺塌陷图", "vi": "Bản đồ xẹp phổi"},
    "sys_element_peep_demo_ventilation_map": {"ru": "Карта вентиляции", "en": "Ventilation map", "zh": "通气图", "vi": "Bản đồ thông khí"},
    "sys_element_peep_demo_dynamic_map": {"ru": "Динамическая карта", "en": "Dynamic map", "zh": "动态图", "vi": "Bản đồ động"},
    "sys_element_peep_demo_distribution": {"ru": "Соотношения A/P и L/R", "en": "A/P and L/R ratios", "zh": "A/P 和 L/R 比值", "vi": "Tỷ lệ A/P và L/R"},
    "sys_element_peep_comparison": {"ru": "Кнопка «Сравнить ступени»", "en": "Compare steps button", "zh": "比较阶梯按钮", "vi": "Nút So sánh các bậc"},
    "sys_element_peep_compare_selectors": {"ru": "Выбор ступеней", "en": "Step selectors", "zh": "阶梯选择器", "vi": "Bộ chọn bậc"},
    "sys_element_peep_compare_aeration": {"ru": "График аэрации", "en": "Aeration chart", "zh": "充气图", "vi": "Đồ thị thông khí"},
    "sys_element_peep_compare_pressure": {"ru": "График PEEP", "en": "PEEP chart", "zh": "PEEP 图", "vi": "Đồ thị PEEP"},
    "sys_element_peep_compare_reference_map": {"ru": "Опорная карта", "en": "Reference map", "zh": "参考图", "vi": "Bản đồ tham chiếu"},
    "sys_element_peep_compare_selected_map": {"ru": "Карта выбранной ступени", "en": "Selected step map", "zh": "选中阶梯图", "vi": "Bản đồ bậc đã chọn"},
    "sys_element_peep_compare_change_map": {"ru": "Карта изменения комплайнса", "en": "Compliance change map", "zh": "顺应性变化图", "vi": "Bản đồ thay đổi độ giãn nở"},
    "sys_element_peep_compare_dynamic_map": {"ru": "Динамическая карта", "en": "Dynamic map", "zh": "动态图", "vi": "Bản đồ động"},
    "sys_element_peep_compare_metrics": {"ru": "Таблица показателей", "en": "Metrics table", "zh": "指标表", "vi": "Bảng chỉ số"},
    "sys_element_peep_rvd_tab": {"ru": "Вкладка RVD", "en": "RVD tab", "zh": "RVD 选项卡", "vi": "Thẻ RVD"},
    "sys_element_peep_rvd_map": {"ru": "RVD: карта задержки", "en": "RVD delay map", "zh": "RVD 延迟图", "vi": "Bản đồ độ trễ RVD"},
    "sys_element_peep_rvd_curves": {"ru": "RVD: региональные кривые", "en": "RVD regional curves", "zh": "RVD 区域曲线", "vi": "Đường cong vùng RVD"},
    "sys_element_peep_rvd_metrics": {"ru": "RVD: числовые показатели", "en": "RVD numeric metrics", "zh": "RVD 数值指标", "vi": "Chỉ số RVD"},
    "sys_element_peep_rvd_regions": {"ru": "RVD: выбор региона", "en": "RVD region selector", "zh": "RVD 区域选择", "vi": "Chọn vùng RVD"},
    "sys_element_peep_eeli_tab": {"ru": "Вкладка «Падение EELI»", "en": "EELI loss tab", "zh": "EELI 下降选项卡", "vi": "Thẻ mức giảm EELI"},
    "sys_element_peep_eeli_summary": {"ru": "Падение EELI — результат", "en": "EELI loss result", "zh": "EELI 下降结果", "vi": "Kết quả mức giảm EELI"},
    "sys_element_peep_eeli_curves": {"ru": "Падение EELI — график", "en": "EELI loss chart", "zh": "EELI 下降图表", "vi": "Biểu đồ mức giảm EELI"},
    "sys_element_peep_eeli_impedance": {"ru": "Падение EELI — график аэрации", "en": "EELI loss aeration waveform", "zh": "EELI 下降通气波形", "vi": "Đường cong thông khí của mức giảm EELI"},
    "sys_element_peep_eeli_pressure": {"ru": "Падение EELI — график давления", "en": "EELI loss pressure waveform", "zh": "EELI 下降压力波形", "vi": "Đường cong áp lực của mức giảm EELI"},
    "sys_element_peep_eeli_metrics": {"ru": "Падение EELI — выбор ступени и показатели", "en": "EELI loss step and metrics", "zh": "EELI 下降阶梯与指标", "vi": "Bậc và chỉ số mức giảm EELI"},
    "eit_group_acquisition": {"ru":"Параметры ЭИТ","en":"EIT parameters","zh":"EIT 参数","vi":"Thông số EIT"},
    "eit_group_timers": {"ru":"Ограничения длительности","en":"Duration limits","zh":"时长限制","vi":"Giới hạn thời lượng"},
    "eit_group_diagnosis": {"ru":"Диагнозы","en":"Diagnoses","zh":"诊断","vi":"Chẩn đoán"},
    "eit_group_map": {"ru":"Динамическая визуализация","en":"Dynamic visualization","zh":"动态可视化","vi":"Hiển thị động"},
    "eit_group_presentation": {"ru":"Графическая информация","en":"Graphical information","zh":"图形信息","vi":"Thông tin đồ họa"},
    "eit_group_breathing": {"ru":"Анализ дыхания","en":"Breathing analysis","zh":"呼吸分析","vi":"Phân tích hô hấp"},
    "sys_element_eit_settings_trend_chart_mode": {"ru":"Представление трендов","en":"Trend presentation","zh":"趋势显示","vi":"Hiển thị xu hướng"},
    "sys_element_eit_settings_background_color": {"ru":"Цвет заднего фона","en":"Background colour","zh":"背景颜色","vi":"Màu nền"},
    "sys_element_eit_settings_waveform_fill": {"ru":"Заливка под графиками","en":"Fill below charts","zh":"图表下方填充","vi":"Tô vùng dưới biểu đồ"},
    "sys_element_eit_settings_acquisition": {"ru":"Параметры сбора ЭИТ","en":"EIT acquisition parameters","zh":"EIT 采集参数","vi":"Tham số thu nhận EIT"},
    "sys_element_eit_settings_visualization": {"ru":"Настройка визуализации","en":"Visualization settings","zh":"可视化设置","vi":"Cài đặt hiển thị"},
    "sys_element_eit_settings_breathing_types": {"ru":"Выбор типов дыхания","en":"Breathing type selection","zh":"呼吸类型选择","vi":"Chọn kiểu thở"},
    "sys_element_main_alarm_dialog": {"ru":"Модальное окно сигнализации","en":"Modal alarm warning","zh":"警报弹窗","vi":"Hộp thoại cảnh báo"},
    "eit_breathing_model_algorithm": {
        "ru": "Алгоритм распознавания дыхания",
        "en": "Breathing recognition algorithm",
        "zh": "呼吸识别算法",
        "vi": "Thuật toán nhận dạng kiểu thở",
    },
    "eit_breathing_model_system": {
        "ru": "По системным настройкам",
        "en": "Use system settings",
        "zh": "使用系统设置",
        "vi": "Dùng cài đặt hệ thống",
    },
    "eit_breathing_model_centroid": {
        "ru": "Метод ближайшего центра класса",
        "en": "Nearest centroid",
        "zh": "最近质心法",
        "vi": "Phương pháp trọng tâm gần nhất",
    },
    "eit_breathing_model_lda": {
        "ru": "Линейный дискриминантный анализ (LDA)",
        "en": "Linear discriminant analysis (LDA)",
        "zh": "线性判别分析（LDA）",
        "vi": "Phân tích biệt thức tuyến tính (LDA)",
    },
    "eit_breathing_model_logreg": {
        "ru": "Логистическая регрессия",
        "en": "Logistic regression",
        "zh": "逻辑回归",
        "vi": "Hồi quy logistic",
    },
    "eit_breathing_model_nb": {
        "ru": "Наивный байесовский классификатор",
        "en": "Naive Bayes",
        "zh": "朴素贝叶斯",
        "vi": "Bộ phân loại Bayes ngây thơ",
    },
    "eit_breathing_model_knn": {
        "ru": "Метод k ближайших соседей (kNN)",
        "en": "k-nearest neighbors (kNN)",
        "zh": "k 近邻法（kNN）",
        "vi": "k láng giềng gần nhất (kNN)",
    },
    "eit_breathing_model_svm": {
        "ru": "Метод опорных векторов (SVM)",
        "en": "Support vector machine (SVM)",
        "zh": "支持向量机（SVM）",
        "vi": "Máy vectơ hỗ trợ (SVM)",
    },
    "eit_breathing_model_cart": {
        "ru": "Дерево решений (CART)",
        "en": "Decision tree (CART)",
        "zh": "决策树（CART）",
        "vi": "Cây quyết định (CART)",
    },
    "eit_breathing_model_rf": {
        "ru": "Случайный лес",
        "en": "Random forest",
        "zh": "随机森林",
        "vi": "Rừng ngẫu nhiên",
    },
    "eit_breathing_model_gb": {
        "ru": "Градиентный бустинг",
        "en": "Gradient boosting",
        "zh": "梯度提升",
        "vi": "Tăng cường gradient",
    },
    "eit_breathing_model_mlp": {
        "ru": "Многослойный перцептрон (MLP)",
        "en": "Multilayer perceptron (MLP)",
        "zh": "多层感知机（MLP）",
        "vi": "Perceptron đa lớp (MLP)",
    },
    "sys_element_eit_settings_breathing_model_algorithm": {
        "ru": "Выбор алгоритма распознавания дыхания",
        "en": "Breathing recognition algorithm selection",
        "zh": "呼吸识别算法选择",
        "vi": "Chọn thuật toán nhận dạng kiểu thở",
    },
    "eit_breathing_types": {"ru":"Распознаваемые типы дыхания","en":"Breathing types to identify","zh":"要识别的呼吸类型","vi":"Các kiểu thở cần nhận dạng"},
    "eit_breathing_types_count": {"ru":"Выбрано: {count} из 11","en":"Selected: {count} of 11","zh":"已选择 {count} / 11 项","vi":"Đã chọn {count} / 11"},
    "alarm_dialog_title": {"ru":"Предупреждение","en":"Warning","zh":"警告","vi":"Cảnh báo"},
    "sq_contact_usable": {"ru":"Хороший контакт","en":"Good contact","zh":"接触良好","vi":"Tiếp xúc tốt"},
    "sq_contact_unusable": {"ru":"Плохой контакт или нет сигнала","en":"Poor contact or no signal","zh":"接触不良或无信号","vi":"Tiếp xúc kém hoặc mất tín hiệu"},
    "sys_element_eit_settings_pathology": {"ru":"Настройка патологии","en":"Pathology settings","zh":"病理设置","vi":"Cài đặt bệnh lý"},
    "sys_element_eit_settings_diagnosis": {"ru":"Справочник диагнозов","en":"Diagnosis catalogue","zh":"诊断目录","vi":"Danh mục chẩn đoán"},
    "sys_element_eit_settings_controls": {"ru":"Кнопки настроек ЭИТ","en":"EIT settings controls","zh":"EIT 设置控件","vi":"Điều khiển cài đặt EIT"},
    "sys_element_eit_settings_duration_limit": {
        "ru": "Настройка порога длительности ЭИТ",
        "en": "EIT time limit setting",
        "zh": "EIT 时限设置",
        "vi": "Cài đặt giới hạn thời gian EIT",
    },
    "sys_element_eit_settings_patient_tilt": {
        "ru": "Положение пациента",
        "en": "Patient position",
        "zh": "患者体位",
        "vi": "Tư thế bệnh nhân",
    },
    "sys_element_eit_settings_electrode_usage_limit": {
        "ru": "Настройка порога времени использования ЭС",
        "en": "Electrode system usage limit setting",
        "zh": "电极系统使用时限设置",
        "vi": "Cài đặt giới hạn sử dụng hệ điện cực",
    },
    "sys_element_main_alarm": {
        "ru": "Индикатор тревоги в верхней панели",
        "en": "Status bar alarm indicator",
        "zh": "状态栏警报指示",
        "vi": "Chỉ báo cảnh báo trên thanh trạng thái",
    },
    "sys_element_main_live_mode_icon": {
        "ru": "Пиктограмма младенца в верхней панели",
        "en": "Infant pictogram in the status bar",
        "zh": "状态栏中的婴儿图标",
        "vi": "Biểu tượng trẻ nhũ nhi trên thanh trạng thái",
    },
    "sys_element_reports_saved": {"ru":"Сохранённые отчёты","en":"Saved reports","zh":"已保存报告","vi":"Báo cáo đã lưu"},
    "sys_element_reports_form": {"ru":"Форма создания отчёта","en":"Report creation form","zh":"报告创建表单","vi":"Biểu mẫu tạo báo cáo"},
    "sys_element_reports_preview": {"ru":"Предпросмотр отчёта","en":"Report preview","zh":"报告预览","vi":"Xem trước báo cáo"},
    "sys_element_reports_pdf_download": {"ru":"Сохранение PDF отчёта","en":"Save report PDF","zh":"保存报告 PDF","vi":"Lưu PDF báo cáo"},
    "sys_element_reports_trend_charts": {"ru": "Графики в новых отчётах", "en": "Charts in new reports", "zh": "在新报告中显示趋势图", "vi": "Biểu đồ trong báo cáo mới"},
    "sys_element_reports_trend_table": {"ru": "Таблица трендов в новых отчётах", "en": "Trend table in new reports", "zh": "在新报告中显示趋势表", "vi": "Bảng xu hướng trong báo cáo mới"},
    "sys_element_reports_controls": {"ru":"Кнопки отчётов","en":"Report controls","zh":"报告控件","vi":"Điều khiển báo cáo"},
    "sys_element_export_format": {"ru":"Формат экспорта","en":"Export format","zh":"导出格式","vi":"Định dạng xuất"},
    "sys_element_export_categories": {"ru":"Категории данных","en":"Data categories","zh":"数据类别","vi":"Danh mục dữ liệu"},
    "sys_element_export_history": {"ru":"Выбор исследований","en":"Study selection","zh":"检查选择","vi":"Chọn nghiên cứu"},
    "sys_element_export_summary": {"ru":"Предупреждение и оценка размера","en":"Warning and size estimate","zh":"警告和大小估计","vi":"Cảnh báo và ước tính kích thước"},
    "sys_element_export_controls": {"ru":"Кнопки экспорта","en":"Export controls","zh":"导出控件","vi":"Điều khiển xuất"},
    "sys_element_service_title": {"ru":"Заголовок экрана","en":"Screen title","zh":"屏幕标题","vi":"Tiêu đề màn hình"},
    "sys_element_service_filters": {"ru":"Фильтры журнала","en":"Log filters","zh":"日志筛选器","vi":"Bộ lọc nhật ký"},
    "sys_element_service_events": {"ru":"Список событий","en":"Event list","zh":"事件列表","vi":"Danh sách sự kiện"},
    "sys_element_service_controls": {"ru":"Действия с журналом","en":"Log actions","zh":"日志操作","vi":"Thao tác nhật ký"},
    "sys_element_system_title": {"ru":"Заголовок экрана","en":"Screen title","zh":"屏幕标题","vi":"Tiêu đề màn hình"},
    "sys_element_system_requirements": {
        "ru": "Вкладка «Системные требования»",
        "en": "System requirements tab",
        "zh": "系统要求选项卡",
        "vi": "Thẻ Yêu cầu hệ thống",
    },
    "sys_element_system_information": {"ru":"Таблица системной информации","en":"System information table","zh":"系统信息表","vi":"Bảng thông tin hệ thống"},
    "sys_element_system_eit_measurement_pattern": {
        "ru": "Настройки ЭИТ · Схема измерений",
        "en": "EIT settings · Measurement pattern",
        "zh": "EIT 设置 · 测量模式",
        "vi": "Cài đặt EIT · Sơ đồ đo",
    },
    "eit_pattern_adjacent": {
        "ru": "Смежные пары (208 каналов)",
        "en": "Adjacent pairs (208 channels)",
        "zh": "相邻电极对（208 通道）",
        "vi": "Các cặp liền kề (208 kênh)",
    },
    "eit_pattern_disjoint_adjacent": {
        "ru": "Непересекающиеся пары (56 каналов)",
        "en": "Non-overlapping pairs (56 channels)",
        "zh": "不重叠的电极对（56 通道）",
        "vi": "Các cặp không trùng điện cực (56 kênh)",
    },
    "eit_pattern_hint": {
        "ru": "Применяется к новым исследованиям и при открытии файлов. Записи на 56 каналов автоматически используют свою схему.",
        "en": "Applies to new studies and when opening files. Recordings with 56 channels use their own pattern automatically.",
        "zh": "适用于新检查和打开的文件。56 通道记录自动使用其原有测量模式。",
        "vi": "Áp dụng cho nghiên cứu mới và khi mở tệp. Bản ghi 56 kênh tự động dùng sơ đồ đo riêng.",
    },
    "sys_element_debug_duration": {"ru":"Счётчики времени","en":"Duration counters","zh":"时长计数器","vi":"Bộ đếm thời gian"},
    "sys_element_debug_diagram": {"ru":"Схема электродов","en":"Electrode diagram","zh":"电极图","vi":"Sơ đồ điện cực"},
    "sys_element_debug_chart": {"ru":"График сигналов","en":"Signal chart","zh":"信号图","vi":"Biểu đồ tín hiệu"},
    "sys_element_debug_status": {"ru":"Статус контакта","en":"Contact status","zh":"接触状态","vi":"Trạng thái tiếp xúc"},
    "sys_element_debug_controls": {"ru":"Кнопки отладки","en":"Debug controls","zh":"调试控件","vi":"Điều khiển gỡ lỗi"},
    "sys_engineering_modes": {
        "ru": "Режимы работы", "en": "Operating modes",
        "zh": "工作模式", "vi": "Chế độ vận hành",
    },
    "sys_mode_adult": {
        "ru": "Взрослый", "en": "Adult", "zh": "成人", "vi": "Người lớn",
    },
    "sys_mode_infant": {
        "ru": "Младенец", "en": "Infant", "zh": "婴儿", "vi": "Trẻ sơ sinh",
    },
    "sys_mode_ventilation": {
        "ru": "ИВЛ", "en": "Mechanical ventilation", "zh": "机械通气", "vi": "Thở máy",
    },
    "sys_engineering_roi_count": {
        "ru": "Количество областей интереса (ROI):",
        "en": "Number of regions of interest (ROI):",
        "zh": "感兴趣区域 (ROI) 数量：",
        "vi": "Số vùng quan tâm (ROI):",
    },
    "sys_engineering_graph_period": {
        "ru": "Период отображения данных на графиках:",
        "en": "Data display period on charts:",
        "zh": "图表数据的显示时段：",
        "vi": "Khoảng thời gian hiển thị dữ liệu trên biểu đồ:",
    },
    "sys_engineering_graph_period_value": {
        "ru": "{seconds} с", "en": "{seconds} s",
        "zh": "{seconds} 秒", "vi": "{seconds} giây",
    },
    "eit_background_color": {
        "ru": "Цвет заднего фона:", "en": "Background colour:",
        "zh": "背景颜色：", "vi": "Màu nền:",
    },
    "eit_background_picker_title": {
        "ru": "Выбор цвета заднего фона", "en": "Select background colour",
        "zh": "选择背景颜色", "vi": "Chọn màu nền",
    },
    "eit_background_reset": {
        "ru": "По умолчанию", "en": "Reset to default",
        "zh": "恢复默认", "vi": "Đặt lại mặc định",
    },
    "eit_waveform_fill": {
        "ru": "Показывать заливку под графиками",
        "en": "Show fill below charts",
        "zh": "显示图表下方填充",
        "vi": "Hiển thị phần tô bên dưới biểu đồ",
    },
    "sys_engineering_tab_trends": {
        "ru": "Тренды", "en": "Trends", "zh": "趋势", "vi": "Xu hướng",
    },
    "sys_engineering_trend_point_mode": {
        "ru": "Источник точек тренда:", "en": "Trend point source:",
        "zh": "趋势点来源：", "vi": "Nguồn điểm xu hướng:",
    },
    "eit_trend_presentation": {
        "ru": "Представление трендов:", "en": "Trend presentation:",
        "zh": "趋势显示：", "vi": "Hiển thị xu hướng:",
    },
    "sys_element_system_breathing_identification": {
        "ru": "Идентификация типа дыхания",
        "en": "Breathing pattern identification",
        "zh": "呼吸类型识别",
        "vi": "Nhận dạng kiểu thở",
    },
    "sys_element_system_display_rounding": {
        "ru": "Знаков после запятой во всём приложении",
        "en": "Decimal places throughout the app",
        "zh": "应用中的小数位数",
        "vi": "Số chữ số thập phân trong toàn ứng dụng",
    },
    "sys_display_rounding_decrease": {
        "ru": "Уменьшить число знаков после запятой",
        "en": "Decrease decimal places",
        "zh": "减少小数位数",
        "vi": "Giảm số chữ số thập phân",
    },
    "sys_display_rounding_increase": {
        "ru": "Увеличить число знаков после запятой",
        "en": "Increase decimal places",
        "zh": "增加小数位数",
        "vi": "Tăng số chữ số thập phân",
    },
    "sys_engineering_trend_visibility": {
        "ru": "Рассчитываемые параметры трендов",
        "en": "Calculated trend parameters",
        "zh": "计算的趋势参数",
        "vi": "Thông số xu hướng được tính toán",
    },
    "sys_engineering_trend_visibility_hint": {
        "ru": "Снимите отметку, чтобы не рассчитывать и не отображать параметр в новых трендах. На остальных экранах параметр останется видимым.",
        "en": "Clear a parameter to stop calculating and displaying it in new trends. It remains visible on other screens.",
        "zh": "取消勾选后，新的趋势中将不再计算或显示该参数。该参数在其他屏幕上仍然可见。",
        "vi": "Bỏ chọn để ngừng tính toán và hiển thị thông số trong các xu hướng mới. Thông số vẫn hiển thị trên các màn hình khác.",
    },
    "sys_engineering_aeration_visibility": {
        "ru": "Глобальное отображение расчётных параметров аэрации",
        "en": "Global display of calculated aeration parameters",
        "zh": "全局显示计算的通气参数",
        "vi": "Hiển thị toàn cục các thông số thông khí tính toán",
    },
    "sys_engineering_aeration_visibility_hint": {
        "ru": "Снимите отметку, чтобы скрыть параметр во всём интерфейсе. Эта настройка не отключает его отдельный расчёт тренда.",
        "en": "Clear a parameter to hide it throughout the interface. This does not disable its separate trend calculation.",
        "zh": "取消勾选可在整个界面中隐藏该参数。此设置不会禁用其独立的趋势计算。",
        "vi": "Bỏ chọn để ẩn thông số trên toàn bộ giao diện. Cài đặt này không tắt phép tính xu hướng riêng của thông số.",
    },
    "sys_trend_chart_bars": {
        "ru": "Столбцовые диаграммы", "en": "Bar charts",
        "zh": "柱状图", "vi": "Biểu đồ cột",
    },
    "sys_trend_chart_lines": {
        "ru": "Графики", "en": "Line charts",
        "zh": "折线图", "vi": "Biểu đồ đường",
    },
    "sys_trend_points_interval": {
        "ru": "Интервалы 15 с (TB)", "en": "15-second intervals (TB)",
        "zh": "15 秒间隔 (TB)", "vi": "Khoảng 15 giây (TB)",
    },
    "sys_trend_points_breath_cycle": {
        "ru": "Завершённые дыхательные циклы (BB)",
        "en": "Completed breath cycles (BB)", "zh": "完整呼吸周期 (BB)",
        "vi": "Chu kỳ thở hoàn chỉnh (BB)",
    },
    "sys_engineering_trend_downsampling": {
        "ru": "Укрупнение длинных диапазонов:",
        "en": "Long-range aggregation:", "zh": "长范围聚合：",
        "vi": "Tổng hợp phạm vi dài:",
    },
    "sys_trend_downsampling_none": {
        "ru": "Без укрупнения", "en": "No aggregation", "zh": "不聚合",
        "vi": "Không tổng hợp",
    },
    "sys_trend_downsampling_adult": {
        "ru": "Медиана по руководству — взрослые",
        "en": "Manual median — adult", "zh": "手册中位数 — 成人",
        "vi": "Trung vị theo hướng dẫn — người lớn",
    },
    "sys_trend_downsampling_infant": {
        "ru": "Медиана по руководству — новорождённые",
        "en": "Manual median — neonatal", "zh": "手册中位数 — 新生儿",
        "vi": "Trung vị theo hướng dẫn — sơ sinh",
    },
    "sys_engineering_trend_configuration_hint": {
        "ru": "BB использует сохранённые точки завершённых циклов. TB использует 15-секундные агрегаты. Медианное укрупнение применяет коэффициенты руководства для выбранного диапазона времени.",
        "en": "BB uses persisted completed-cycle points. TB uses 15-second aggregates. Median aggregation applies the manual factors for the selected time range.",
        "zh": "BB 使用保存的完整周期点。TB 使用 15 秒聚合。中位数聚合按所选时间范围应用手册系数。",
        "vi": "BB dùng các điểm chu kỳ hoàn chỉnh đã lưu. TB dùng tổng hợp 15 giây. Tổng hợp trung vị áp dụng hệ số hướng dẫn cho khoảng thời gian đã chọn.",
    },
    "sys_engineering_peep_threshold": {
        "ru": "Порог тихих пространств:", "en": "Silent Spaces threshold:",
        "zh": "静默空间阈值：", "vi": "Ngưỡng vùng im lặng:",
    },
    "sys_engineering_peep_tab_visibility": {
        "ru": "Показывать PEEP в правом меню",
        "en": "Show PEEP in the right menu",
        "zh": "在右侧菜单中显示 PEEP",
        "vi": "Hiển thị PEEP trong menu bên phải",
    },
    "sys_engineering_peep_interval": {
        "ru": "Интервал анализа PEEP:", "en": "PEEP analysis interval:",
        "zh": "PEEP 分析区间：", "vi": "Khoảng phân tích PEEP:",
    },
    "sys_engineering_peep_gravity": {
        "ru": "Направление гравитации (0° вниз):", "en": "Gravity direction (0° down):",
        "zh": "重力方向（0° 向下）：", "vi": "Hướng trọng lực (0° xuống):",
    },
    "sys_engineering_peep_hint": {
        "ru": "По руководству RTS нормируется к максимальному пиксельному изменению, а значения RTS ≤ 10% относятся к тихим пространствам. Угол нужен для разделения DSS/NSS и координат CoV(v)/CoV(h); при наличии датчика положения его значение должно заменить инженерную установку.",
        "en": "Per the manual, RTS is normalized to the maximum pixel change and RTS ≤ 10% is classified as Silent Spaces. The angle defines DSS/NSS and CoV(v)/CoV(h); a position sensor should override this engineering setting when available.",
        "zh": "根据手册，RTS 按最大像素变化归一化，RTS ≤ 10% 归为静默空间。角度用于定义 DSS/NSS 和 CoV(v)/CoV(h)；有位置传感器时应覆盖此工程设置。",
        "vi": "Theo hướng dẫn, RTS được chuẩn hóa theo thay đổi pixel lớn nhất và RTS ≤ 10% được xếp là vùng im lặng. Góc xác định DSS/NSS và CoV(v)/CoV(h); cảm biến vị trí sẽ thay thế thiết lập này khi có.",
    },
    "sys_engineering_peak_detector": {
        "ru": "Алгоритм выделения вдоха и выдоха:",
        "en": "Inspiration/expiration detector:",
        "zh": "吸气/呼气检测算法：",
        "vi": "Thuật toán phát hiện hít vào/thở ra:",
    },
    "sys_engineering_breathing_identification": {
        "ru": "Метод идентификации типа дыхания:",
        "en": "Breathing-pattern identification method:",
        "zh": "呼吸类型识别方法：",
        "vi": "Phương pháp nhận dạng kiểu thở:",
    },
    "sys_breathing_identification_model": {
        "ru": "Модельный классификатор (breathclf)",
        "en": "Model classifier (breathclf)",
        "zh": "模型分类器 (breathclf)",
        "vi": "Bộ phân loại mô hình (breathclf)",
    },
    "sys_breathing_identification_spectral": {
        "ru": "Спектрально-временной (Welch/FFT)",
        "en": "Spectral-temporal (Welch/FFT)",
        "zh": "频谱-时间 (Welch/FFT)",
        "vi": "Phổ-thời gian (Welch/FFT)",
    },
    "sys_breathing_identification_neonatal": {
        "ru": "Неонатальный (экспериментальный)",
        "en": "Neonatal (experimental)",
        "zh": "新生儿（实验性）",
        "vi": "Sơ sinh (thử nghiệm)",
    },
    "analysis_neonatal_profile": {
        "ru": "Новорожденный", "en": "Newborn", "zh": "新生儿", "vi": "Sơ sinh",
    },
    "analysis_neonatal_periodic": {
        "ru": "Периодическое", "en": "Periodic breathing",
        "zh": "周期性呼吸", "vi": "Thở chu kỳ",
    },
    "analysis_neonatal_eit_pause": {
        "ru": "Пауза вентиляции по ЭИТ", "en": "Ventilation pause on EIT",
        "zh": "EIT 通气暂停", "vi": "Tạm ngừng thông khí trên EIT",
    },
    "analysis_neonatal_eit_weak_cycles": {
        "ru": "Слабые колебания ЭИТ", "en": "Weak EIT oscillations",
        "zh": "EIT 弱波动", "vi": "Dao động EIT yếu",
    },
    "analysis_neonatal_eit_pause_then_weak_cycles": {
        "ru": "Пауза и слабые колебания ЭИТ", "en": "EIT pause and weak oscillations",
        "zh": "EIT 暂停与弱波动", "vi": "Khoảng ngừng và dao động EIT yếu",
    },
    "analysis_neonatal_brief_eit_pauses": {
        "ru": "Короткие паузы ЭИТ ({count})", "en": "Brief EIT pauses ({count})",
        "zh": "EIT 短暂停顿（{count}）", "vi": "Khoảng ngừng EIT ngắn ({count})",
    },
    "analysis_neonatal_gasping_candidate": {
        "ru": "Возможный гаспинг", "en": "Possible gasping",
        "zh": "疑似喘息样呼吸", "vi": "Nghi thở ngáp",
    },
    "analysis_neonatal_dyspnea_candidate": {
        "ru": "Возможное диспноэ", "en": "Possible dyspnea",
        "zh": "疑似呼吸困难", "vi": "Nghi khó thở",
    },
    "analysis_neonatal_retraction_candidate": {
        "ru": "Возможные ретракции", "en": "Possible retractive breathing",
        "zh": "疑似回缩性呼吸", "vi": "Nghi thở có co rút",
    },
    "analysis_reason_neonatal_insufficient_signal": {
        "ru": "Недостаточно непрерывных данных.", "en": "Insufficient continuous data.",
        "zh": "连续数据不足。", "vi": "Không đủ dữ liệu liên tục.",
    },
    "analysis_reason_neonatal_no_confirmed_cycles": {
        "ru": "Недостаточно устойчивых дыхательных циклов.",
        "en": "Too few consistent breathing cycles.",
        "zh": "稳定的呼吸周期不足。", "vi": "Không đủ chu kỳ thở ổn định.",
    },
    "analysis_reason_neonatal_eit_pause": {
        "ru": "По ЭИТ обнаружена пауза вентиляции.",
        "en": "EIT detected a pause in ventilation.",
        "zh": "EIT 检测到通气暂停。", "vi": "EIT phát hiện khoảng ngừng thông khí.",
    },
    "analysis_reason_neonatal_eit_weak_cycles": {
        "ru": "После обычных циклов в ослабленном сигнале сохраняются слабые колебания. Для подтипа нужны данные о потоке и усилии.",
        "en": "Weak oscillations persist in the reduced signal after normal cycles. Subtyping requires airflow and effort data.",
        "zh": "正常周期之后，减弱的信号仍有弱波动。判定亚型需要气流与呼吸努力数据。",
        "vi": "Sau các chu kỳ thông thường, tín hiệu giảm vẫn có dao động yếu. Cần dữ liệu luồng khí và nỗ lực hô hấp để xác định thể.",
    },
    "analysis_reason_neonatal_eit_pause_then_weak_cycles": {
        "ru": "За ровным участком ЭИТ следуют слабые циклы. Для подтипа нужны данные о потоке и усилии.",
        "en": "Weak cycles follow a flat EIT segment. Subtyping requires airflow and effort data.",
        "zh": "EIT 平坦段之后出现弱周期。判定亚型需要气流与呼吸努力数据。",
        "vi": "Đoạn EIT phẳng tiếp theo là các chu kỳ yếu. Cần dữ liệu luồng khí và nỗ lực hô hấp để xác định thể.",
    },
    "analysis_reason_neonatal_rate": {
        "ru": "Класс рассчитан по частоте устойчивых циклов.",
        "en": "Class based on the rate of consistent cycles.",
        "zh": "按稳定呼吸周期的频率分类。", "vi": "Phân loại theo tần số các chu kỳ ổn định.",
    },
    "analysis_reason_neonatal_repeated_pauses": {
        "ru": "Чередование дыхательных циклов и пауз.",
        "en": "Breathing cycles alternate with pauses.",
        "zh": "呼吸周期与暂停交替出现。", "vi": "Các chu kỳ thở xen kẽ với khoảng ngừng.",
    },
    "analysis_reason_neonatal_gasping_candidate": {
        "ru": "Обнаружены редкие импульсы. Требуется подтверждение гаспинга.",
        "en": "Sparse bursts detected. Confirm gasping by observation.",
        "zh": "检测到稀疏脉冲，需要观察确认喘息样呼吸。",
        "vi": "Phát hiện các xung thưa. Cần quan sát để xác nhận thở ngáp.",
    },
    "analysis_reason_neonatal_dyspnea_candidate": {
        "ru": "Выдох удлинён относительно вдоха в большинстве циклов ЭИТ.",
        "en": "Expiration is prolonged relative to inspiration in most EIT cycles.",
        "zh": "多数 EIT 周期的呼气相相对于吸气相延长。",
        "vi": "Thì thở ra dài hơn thì hít vào trong phần lớn chu kỳ EIT.",
    },
    "analysis_reason_neonatal_retraction_candidate": {
        "ru": "У большинства циклов ЭИТ узкая вершина, характерная для синтетического шаблона дыхания с ретракцией.",
        "en": "Most EIT cycles have a narrow peak consistent with the synthetic retractive breathing pattern.",
        "zh": "多数 EIT 周期的窄峰与模拟的回缩性呼吸模式一致。",
        "vi": "Phần lớn chu kỳ EIT có đỉnh hẹp giống mẫu mô phỏng thở có co rút.",
    },
    "analysis_reason_neonatal_flow_and_effort": {
        "ru": "Подтип определён по потоку воздуха и дыхательному усилию.",
        "en": "Subtype based on airflow and respiratory effort.",
        "zh": "根据气流和呼吸努力判定亚型。", "vi": "Xác định thể dựa trên luồng khí và nỗ lực hô hấp.",
    },
    "analysis_reason_neonatal_apnea_effort_unknown": {
        "ru": "Поток отсутствует. Данных о дыхательном усилии недостаточно.",
        "en": "Airflow is absent. Respiratory effort data are insufficient.",
        "zh": "气流停止，呼吸努力数据不足。", "vi": "Không có luồng khí. Thiếu dữ liệu về nỗ lực hô hấp.",
    },
    "analysis_reason_neonatal_reflex_documented": {
        "ru": "Есть клиническая оценка рефлекторного механизма.",
        "en": "A clinician documented a reflex mechanism.",
        "zh": "临床人员记录了反射机制。", "vi": "Nhân viên lâm sàng đã ghi nhận cơ chế phản xạ.",
    },
    "analysis_reason_neonatal_observed_sign": {
        "ru": "Использован наблюдаемый клинический признак.",
        "en": "Classification uses an observed clinical sign.",
        "zh": "依据观察到的临床体征分类。", "vi": "Phân loại dựa trên dấu hiệu lâm sàng quan sát được.",
    },
    "sys_peak_detector_mad_mean": {
        "ru": "MAD-зона и среднее (новый, по умолчанию)",
        "en": "MAD zone and mean (new, default)",
        "zh": "MAD 区域与均值（新，默认）",
        "vi": "Vùng MAD và trung bình (mới, mặc định)",
    },
    "sys_peak_detector_derivative": {
        "ru": "По производной (предыдущий)",
        "en": "Derivative-based (previous)",
        "zh": "基于导数（上一版）",
        "vi": "Dựa trên đạo hàm (phiên bản trước)",
    },
    "sys_peak_detector_legacy": {
        "ru": "По локальным экстремумам (legacy)",
        "en": "Local extrema (legacy)",
        "zh": "局部极值（旧版）",
        "vi": "Cực trị cục bộ (phiên bản cũ)",
    },
    "sys_engineering_hint": {
        "ru": "Можно выбрать от 2 до 20 ROI с шагом 2 и алгоритм выделения дыхательных фаз. Изменения применяются к последующим расчётам; должен оставаться включён хотя бы один режим работы.",
        "en": "Select 2 to 20 ROIs in steps of 2 and the respiratory phase detector. Changes apply to subsequent calculations; at least one operating mode must remain enabled.",
        "zh": "可选择 2 至 20 个 ROI（步长为 2）和呼吸相位检测算法。更改将应用于后续计算；必须至少启用一种工作模式。",
        "vi": "Chọn từ 2 đến 20 ROI với bước 2 và thuật toán phát hiện pha hô hấp. Thay đổi áp dụng cho các phép tính tiếp theo; phải bật ít nhất một chế độ vận hành.",
    },
    "sys_engineering_apply": {
        "ru": "Применить", "en": "Apply", "zh": "应用", "vi": "Áp dụng",
    },
    "sys_engineering_saved": {
        "ru": "Сохранено", "en": "Saved", "zh": "已保存", "vi": "Đã lưu",
    },
    "sys_version": {
        "ru": "Версия ПО:",
        "en": "Software version:",
        "zh": "软件版本:",
        "vi": "Phiên bản phần mềm:",
    },
    "sys_device_id": {
        "ru": "ID устройства:",
        "en": "Device ID:",
        "zh": "设备ID:",
        "vi": "ID thiết bị:",
    },

    # Table 7.5 row labels
    "sys_lbl_sw_name": {
        "ru": "Наименование ПО",
        "en": "Software name",
        "zh": "软件名称",
        "vi": "Tên phần mềm",
    },
    "sys_lbl_version": {
        "ru": "Версия ПО",
        "en": "Software version",
        "zh": "软件版本",
        "vi": "Phiên bản phần mềm",
    },
    "sys_lbl_release_date": {
        "ru": "Дата выпуска",
        "en": "Release date",
        "zh": "发布日期",
        "vi": "Ngày phát hành",
    },
    "sys_lbl_serial": {
        "ru": "Серийный номер",
        "en": "Serial number",
        "zh": "序列号",
        "vi": "Số sê-ri",
    },
    "sys_lbl_device_model": {
        "ru": "Модель устройства ЭИТ",
        "en": "EIT device model",
        "zh": "EIT设备型号",
        "vi": "Mô hình thiết bị EIT",
    },
    "sys_lbl_electrodes": {
        "ru": "Количество электродов",
        "en": "Number of electrodes",
        "zh": "电极数量",
        "vi": "Số điện cực",
    },
    "sys_lbl_belts": {
        "ru": "Количество электродных поясов",
        "en": "Number of electrode belts",
        "zh": "电极带数",
        "vi": "Số vòng điện cực",
    },
    "sys_lbl_freq": {
        "ru": "Частота инжектируемого тока",
        "en": "Injected current frequency",
        "zh": "注入电流频率",
        "vi": "Tần số dòng tiêm",
    },
    "sys_lbl_current": {
        "ru": "Сила инжектируемого тока",
        "en": "Injected current amplitude",
        "zh": "注入电流强度",
        "vi": "Cường độ dòng tiêm",
    },
    "sys_lbl_battery": {
        "ru": "Заряд АКБ",
        "en": "Battery charge",
        "zh": "电池电量",
        "vi": "Mức pin",
    },
    "sys_lbl_datetime": {
        "ru": "Дата и время",
        "en": "Date and time",
        "zh": "日期和时间",
        "vi": "Ngày và giờ",
    },
    "sys_lbl_language": {
        "ru": "Язык интерфейса",
        "en": "Interface language",
        "zh": "界面语言",
        "vi": "Ngôn ngữ giao diện",
    },

    # Table 7.5 translated values
    "sys_val_sw_name": _DEVICE_NAME,
    "sys_val_freq": {
        "ru": "от 10 до 500 кГц ± 10%",
        "en": "10 to 500 kHz ± 10%",
        "zh": "10至500 kHz ± 10%",
        "vi": "10 đến 500 kHz ± 10%",
    },
    "sys_val_current": {
        "ru": "0,5 до 5 мА ± 10%",
        "en": "0.5 to 5 mA ± 10%",
        "zh": "0.5至5 mA ± 10%",
        "vi": "0,5 đến 5 mA ± 10%",
    },

    # Table column headers
    "sys_tbl_num": {
        "ru": "№ п/п",
        "en": "#",
        "zh": "序号",
        "vi": "STT",
    },
    "sys_tbl_param": {
        "ru": "Параметр",
        "en": "Parameter",
        "zh": "参数",
        "vi": "Thông số",
    },
    "sys_tbl_value": {
        "ru": "Формат данных",
        "en": "Data format",
        "zh": "数据格式",
        "vi": "Định dạng dữ liệu",
    },

    # ── Signal quality screen ──────────────────────────────────────────────
    "sq_btn_calibrate": {
        "ru": "Калибровка",
        "en": "Calibrate",
        "zh": "校准",
        "vi": "Hiệu chỉnh",
    },
    "sq_status_waiting": {
        "ru": "Ожидание данных диагностики электродов",
        "en": "Waiting for electrode diagnostics",
        "zh": "正在等待电极诊断数据",
        "vi": "Đang chờ dữ liệu chẩn đoán điện cực",
    },
    "sq_status_connection_verified": {
        "ru": "Прибор подтвердил подключение электродов. Уровни контакта недоступны.",
        "en": "The device confirmed electrode connection. Contact levels are unavailable.",
        "zh": "设备已确认电极连接。无接触质量等级数据。",
        "vi": "Thiết bị đã xác nhận kết nối điện cực. Không có dữ liệu mức tiếp xúc.",
    },
    "sq_status_ready": {
        "ru": "Пригодных измерений: {percent}% · старт разрешён",
        "en": "Usable measurements: {percent}% · start allowed",
        "zh": "可用测量：{percent}% · 允许开始",
        "vi": "Phép đo sử dụng được: {percent}% · được phép bắt đầu",
    },
    "sq_status_blocked": {
        "ru": "Пригодных измерений: {percent}% · старт заблокирован",
        "en": "Usable measurements: {percent}% · start blocked",
        "zh": "可用测量：{percent}% · 已阻止开始",
        "vi": "Phép đo sử dụng được: {percent}% · đã chặn bắt đầu",
    },
    "sq_calibration_running": {
        "ru": "Выполняется калибровка…",
        "en": "Calibration in progress…",
        "zh": "正在校准…",
        "vi": "Đang hiệu chỉnh…",
    },
    "sq_calibration_success": {
        "ru": "Калибровка завершена и сохранена в исследовании",
        "en": "Calibration completed and saved in the study",
        "zh": "校准完成并已保存到检查中",
        "vi": "Hiệu chỉnh hoàn tất và đã lưu vào nghiên cứu",
    },
    "sq_calibration_failed": {
        "ru": "Калибровка отклонена: проверьте электроды {electrodes}",
        "en": "Calibration failed: check electrodes {electrodes}",
        "zh": "校准失败：请检查电极 {electrodes}",
        "vi": "Hiệu chỉnh thất bại: kiểm tra điện cực {electrodes}",
    },
    "sq_calibration_no_study": {
        "ru": "Сначала подготовьте исследование пациента",
        "en": "Prepare a patient study before calibration",
        "zh": "请先准备患者检查",
        "vi": "Hãy chuẩn bị nghiên cứu bệnh nhân trước khi hiệu chỉnh",
    },
    "study_contact_quality_blocked": {
        "ru": "Старт запрещён: исправьте критически плохой контакт электродов.",
        "en": "Start blocked: correct critically poor electrode contact.",
        "zh": "无法开始：请修复严重不良的电极接触。",
        "vi": "Đã chặn bắt đầu: khắc phục tiếp xúc điện cực quá kém.",
    },
    "sq_quality_tech_error": {
        "ru": "Техническая ошибка",
        "en": "Technical error",
        "zh": "技术故障",
        "vi": "Lỗi kỹ thuật",
    },
    "sq_quality_insufficient": {
        "ru": "Недостаточно",
        "en": "Insufficient",
        "zh": "不足",
        "vi": "Không đủ",
    },
    "sq_quality_weak": {
        "ru": "Слабый",
        "en": "Weak",
        "zh": "弱",
        "vi": "Yếu",
    },
    "sq_quality_adequate": {
        "ru": "Адекватный",
        "en": "Adequate",
        "zh": "适中",
        "vi": "Phù hợp",
    },
    "sq_quality_strong": {
        "ru": "Сильный",
        "en": "Strong",
        "zh": "强",
        "vi": "Mạnh",
    },

    # ── EIT settings screen ────────────────────────────────────────────────
    "eit_duration_limit_label": {
        "ru": "Порог длительности ЭИТ",
        "en": "EIT time limit",
        "zh": "EIT 时限",
        "vi": "Giới hạn thời gian EIT",
    },
    "eit_electrode_usage_limit_label": {
        "ru": "Порог времени использования ЭС",
        "en": "Electrode system usage time limit",
        "zh": "电极系统使用时限",
        "vi": "Giới hạn thời gian sử dụng hệ điện cực",
    },
    "eit_duration_limit_off": {
        "ru": "Выключено",
        "en": "Off",
        "zh": "关闭",
        "vi": "Tắt",
    },
    "eit_duration_limit_minutes": {
        "ru": "мин",
        "en": "min",
        "zh": "分钟",
        "vi": "phút",
    },
    "eit_parameter_decrease": {
        "ru": "Уменьшить значение «{parameter}»",
        "en": "Decrease value for {parameter}",
        "zh": "减小“{parameter}”的值",
        "vi": "Giảm giá trị của {parameter}",
    },
    "eit_parameter_increase": {
        "ru": "Увеличить значение «{parameter}»",
        "en": "Increase value for {parameter}",
        "zh": "增大“{parameter}”的值",
        "vi": "Tăng giá trị của {parameter}",
    },
    "eit_current_label": {
        "ru": "Сила инжектируемого тока",
        "en": "Injected current amplitude",
        "zh": "注入电流强度",
        "vi": "Cường độ dòng tiêm",
    },
    "eit_current_placeholder": {
        "ru": "Сила тока",
        "en": "Current",
        "zh": "电流",
        "vi": "Dòng điện",
    },
    "eit_freq_label": {
        "ru": "Частота инжектируемого тока",
        "en": "Injected current frequency",
        "zh": "注入电流频率",
        "vi": "Tần số dòng tiêm",
    },
    "eit_freq_placeholder": {
        "ru": "Частота",
        "en": "Frequency",
        "zh": "频率",
        "vi": "Tần số",
    },
    "eit_electrodes_label": {
        "ru": "Количество электродов",
        "en": "Number of electrodes",
        "zh": "电极数量",
        "vi": "Số điện cực",
    },
    "eit_patient_tilt_label": {
        "ru": "Положение пациента (наклон вправо +)",
        "en": "Patient position (right tilt +)",
        "zh": "患者体位（右倾为正）",
        "vi": "Tư thế bệnh nhân (nghiêng phải +)",
    },
    "eit_unit_degrees": {"ru": "°", "en": "°", "zh": "°", "vi": "°"},
    "eit_belts_label": {
        "ru": "Количество электродных поясов",
        "en": "Number of electrode belts",
        "zh": "电极带数",
        "vi": "Số vòng điện cực",
    },
    "eit_electrode_order_label": {
        "ru": "Порядок нумерации электродов",
        "en": "Electrode numbering order",
        "zh": "电极编号顺序",
        "vi": "Thứ tự đánh số điện cực",
    },
    "eit_electrode_order_right_ccw": {
        "ru": "№1 справа → против часовой стрелки",
        "en": "No. 1 right → counter-clockwise",
        "zh": "1号在右侧 → 逆时针",
        "vi": "Số 1 bên phải → ngược chiều kim đồng hồ",
    },
    "eit_electrode_order_right_cw": {
        "ru": "№1 справа → по часовой стрелке",
        "en": "No. 1 right → clockwise",
        "zh": "1号在右侧 → 顺时针",
        "vi": "Số 1 bên phải → theo chiều kim đồng hồ",
    },
    "eit_electrode_order_sternum_cw": {
        "ru": "№1 у грудины → по часовой стрелке",
        "en": "No. 1 at sternum → clockwise",
        "zh": "1号在胸骨处 → 顺时针",
        "vi": "Số 1 tại xương ức → theo chiều kim đồng hồ",
    },
    "eit_electrode_order_sternum_ccw": {
        "ru": "№1 у грудины → против часовой стрелки",
        "en": "No. 1 at sternum → counter-clockwise",
        "zh": "1号在胸骨处 → 逆时针",
        "vi": "Số 1 tại xương ức → ngược chiều kim đồng hồ",
    },
    "eit_measurement_sequence_label": {
        "ru": "Последовательность измерений (16×13)",
        "en": "Measurement sequence (16×13)",
        "zh": "测量序列（16×13）",
        "vi": "Trình tự đo (16×13)",
    },
    "eit_sequence_adjacent_fixed": {
        "ru": "Смежная: фиксированный порядок",
        "en": "Adjacent: fixed order",
        "zh": "相邻：固定顺序",
        "vi": "Liền kề: thứ tự cố định",
    },
    "eit_sequence_adjacent_rotating": {
        "ru": "Смежная: вращающийся порядок (EIDORS)",
        "en": "Adjacent: rotating order (EIDORS)",
        "zh": "相邻：旋转顺序（EIDORS）",
        "vi": "Liền kề: thứ tự xoay (EIDORS)",
    },
    "eit_sequence_adjacent_reciprocal": {
        "ru": "Смежная: взаимный порядок",
        "en": "Adjacent: reciprocal order",
        "zh": "相邻：互易顺序",
        "vi": "Liền kề: thứ tự tương hỗ",
    },
    "eit_sequence_adjacent_reversed": {
        "ru": "Смежная: обратный обход",
        "en": "Adjacent: reverse scan",
        "zh": "相邻：反向扫描",
        "vi": "Liền kề: quét ngược",
    },
    "eit_unit_ma": {
        "ru": "мА",
        "en": "mA",
        "zh": "毫安",
        "vi": "mA",
    },
    "eit_unit_khz": {
        "ru": "кГц",
        "en": "kHz",
        "zh": "千赫",
        "vi": "kHz",
    },
    "eit_unit_pcs": {
        "ru": "шт",
        "en": "pcs",
        "zh": "个",
        "vi": "cái",
    },
    "eit_viz_color_label": {
        "ru": "Задание цвета динамической\nвизуализации дыхательного цикла",
        "en": "Colour mode of breathing\ncycle dynamic visualisation",
        "zh": "呼吸周期动态\n可视化颜色设置",
        "vi": "Màu sắc hình ảnh động\ncủa chu kỳ thở",
    },
    "eit_viz_2colors": {
        "ru": "2 цвета",
        "en": "2 colours",
        "zh": "2色",
        "vi": "2 màu",
    },
    "eit_viz_1color": {
        "ru": "1 цвет", "en": "1 colour", "zh": "1色", "vi": "1 màu",
    },
    "eit_color_map_label": {
        "ru": "Цветовая карта", "en": "Colour map", "zh": "色彩映射", "vi": "Bản đồ màu",
    },
    "eit_custom_color_low": {
        "ru": "Цвет 1", "en": "Colour 1", "zh": "颜色 1", "vi": "Màu 1",
    },
    "eit_custom_color_high": {
        "ru": "Цвет 2", "en": "Colour 2", "zh": "颜色 2", "vi": "Màu 2",
    },
    "eit_custom_color": {
        "ru": "Цвет", "en": "Colour", "zh": "颜色", "vi": "Màu",
    },
    "color_map_medical_blue_amber": {
        "ru": "Медицинская: синий — янтарный", "en": "Medical: blue — amber", "zh": "医疗：蓝色—琥珀色", "vi": "Y khoa: xanh lam — hổ phách",
    },
    "color_map_blue_red": {
        "ru": "Синий — красный", "en": "Blue — red", "zh": "蓝色—红色", "vi": "Xanh lam — đỏ",
    },
    "color_map_cyan_orange": {
        "ru": "Голубой — оранжевый", "en": "Cyan — orange", "zh": "青色—橙色", "vi": "Lục lam — cam",
    },
    "color_map_teal_coral": {
        "ru": "Бирюзовый — коралловый", "en": "Teal — coral", "zh": "蓝绿色—珊瑚色", "vi": "Xanh ngọc — san hô",
    },
    "color_map_indigo_yellow": {
        "ru": "Индиго — жёлтый", "en": "Indigo — yellow", "zh": "靛蓝—黄色", "vi": "Chàm — vàng",
    },
    "color_map_purple_lime": {
        "ru": "Фиолетовый — лайм", "en": "Purple — lime", "zh": "紫色—青柠色", "vi": "Tím — chanh",
    },
    "color_map_green_magenta": {
        "ru": "Зелёный — маджента", "en": "Green — magenta", "zh": "绿色—品红色", "vi": "Xanh lá — đỏ tía",
    },
    "color_map_navy_gold": {
        "ru": "Тёмно-синий — золотой", "en": "Navy — gold", "zh": "海军蓝—金色", "vi": "Xanh hải quân — vàng kim",
    },
    "color_map_ice_fire": {
        "ru": "Лёд — пламя", "en": "Ice — fire", "zh": "冰—火", "vi": "Băng — lửa",
    },
    "color_map_emerald_violet": {
        "ru": "Изумрудный — фиолетовый", "en": "Emerald — violet", "zh": "祖母绿—紫罗兰", "vi": "Lục bảo — tím",
    },
    "color_map_sky_rose": {
        "ru": "Небесный — розовый", "en": "Sky — rose", "zh": "天蓝—玫红", "vi": "Da trời — hồng",
    },
    "color_map_mint_ruby": {
        "ru": "Мятный — рубиновый", "en": "Mint — ruby", "zh": "薄荷色—红宝石色", "vi": "Bạc hà — hồng ngọc",
    },
    "color_map_azure_tangerine": {
        "ru": "Лазурный — мандариновый", "en": "Azure — tangerine", "zh": "天蓝—橘色", "vi": "Xanh da trời — quýt",
    },
    "color_map_turquoise_pink": {
        "ru": "Бирюзовый — розовый", "en": "Turquoise — pink", "zh": "绿松石色—粉色", "vi": "Ngọc lam — hồng",
    },
    "color_map_monochrome": {
        "ru": "Монохромная", "en": "Monochrome", "zh": "单色", "vi": "Đơn sắc",
    },
    "color_map_custom": {
        "ru": "Пользовательская", "en": "Custom", "zh": "自定义", "vi": "Tùy chỉnh",
    },
    "eit_viz_standard": {
        "ru": "Стандартное",
        "en": "Standard",
        "zh": "标准",
        "vi": "Tiêu chuẩn",
    },
    "eit_pathology_label": {
        "ru": "Идентификация и отображение типа\nпатологического дыхания",
        "en": "Identification and display of\npathological breathing type",
        "zh": "病理呼吸类型\n识别与显示",
        "vi": "Nhận dạng và hiển thị\nloại thở bệnh lý",
    },
    "eit_btn_save": {
        "ru": "Сохранить настройки ЭИТ",
        "en": "Save EIT settings",
        "zh": "保存 EIT 设置",
        "vi": "Lưu cài đặt EIT",
    },
    "eit_btn_reset": {
        "ru": "Сбросить настройки",
        "en": "Reset settings",
        "zh": "重置设置",
        "vi": "Đặt lại cài đặt",
    },
    "eit_reset_confirm_title": {
        "ru": "Сброс настроек ЭИТ",
        "en": "Reset EIT settings",
        "zh": "重置 EIT 设置",
        "vi": "Đặt lại cài đặt EIT",
    },
    "eit_reset_confirm_message": {
        "ru": "Восстановить настройки ЭИТ и оформления по умолчанию?",
        "en": "Restore the default EIT and appearance settings?",
        "zh": "恢复默认 EIT 设置与外观设置吗？",
        "vi": "Khôi phục cài đặt EIT và giao diện mặc định?",
    },

    # ── Export data screen ─────────────────────────────────────────────────
    "exp_format_title": {
        "ru": "Формат экспорта",
        "en": "Export format",
        "zh": "导出格式",
        "vi": "Định dạng xuất",
    },
    "exp_data_title": {
        "ru": "Состав данных",
        "en": "Data categories",
        "zh": "数据类别",
        "vi": "Danh mục dữ liệu",
    },
    "exp_history_title": {
        "ru": "История исследований",
        "en": "Study history",
        "zh": "检查历史",
        "vi": "Lịch sử nghiên cứu",
    },
    "exp_prev_study": {
        "ru": "Предыдущее исследование ЭИТ",
        "en": "Previous EIT study",
        "zh": "上次EIT检查",
        "vi": "Nghiên cứu EIT trước",
    },
    "exp_btn_details": {
        "ru": "Подробнее",
        "en": "Details",
        "zh": "详情",
        "vi": "Chi tiết",
    },
    "exp_btn_reset": {
        "ru": "Сбросить настройки",
        "en": "Reset settings",
        "zh": "重置设置",
        "vi": "Đặt lại cài đặt",
    },
    "exp_btn_generate": {
        "ru": "Сформировать",
        "en": "Generate",
        "zh": "生成",
        "vi": "Tạo",
    },

    # ── Analysis screen ───────────────────────────────────────────────────────
    "analysis_tab_pathology": {
        "ru": "Тип дыхания",
        "en": "Breathing type",
        "zh": "呼吸类型",
        "vi": "Kiểu thở",
    },
    "analysis_global_plethysmogram": {
        "ru": "Глобальная плетизмограмма",
        "en": "Global plethysmogram",
        "zh": "全局容积描记波形",
        "vi": "Dạng sóng thể tích toàn phổi",
    },
    "analysis_respiratory_rate": {
        "ru": "Частота дыхания",
        "en": "Respiratory rate",
        "zh": "呼吸频率",
        "vi": "Tần số thở",
    },
    "eit_diagnosis_catalog_label": {
        "ru": "Справочник диагнозов",
        "en": "Diagnosis catalogue",
        "zh": "诊断目录",
        "vi": "Danh mục chẩn đoán",
    },
    "eit_icd10": {"ru": "МКБ-10", "en": "ICD-10", "zh": "ICD-10", "vi": "ICD-10"},
    "eit_icd11": {"ru": "МКБ-11", "en": "ICD-11", "zh": "ICD-11", "vi": "ICD-11"},
    "analysis_tab_global": {
        "ru": "Аэрация\nГЛОБАЛЬНАЯ",
        "en": "GLOBAL\nAeration",
        "zh": "全局\n通气",
        "vi": "Thông khí\nTOÀN THỂ",
    },
    "analysis_tab_regional": {
        "ru": "Аэрация\nРЕГИОНАРНАЯ",
        "en": "REGIONAL\nAeration",
        "zh": "区域\n通气",
        "vi": "Thông khí\nKHU VỰC",
    },
    "analysis_tab_peep": {
        "ru": "PEEP",
        "en": "PEEP",
        "zh": "PEEP",
        "vi": "PEEP",
    },
    "peep_silent_spaces": {"ru":"Тихие пространства","en":"Silent Spaces","zh":"静默空间","vi":"Vùng im lặng"},
    "peep_pixel_compliance": {"ru": "Комплайнс пикселей", "en": "Pixel Compliance", "zh": "像素顺应性", "vi": "Độ giãn nở theo điểm ảnh"},
    "peep_demo_pressure_value": {"ru": "PEEP, см вод. ст.", "en": "PEEP, cmH₂O", "zh": "PEEP，cmH₂O", "vi": "PEEP, cmH₂O"},
    "peep_demo_step": {"ru": "Ступень", "en": "Step", "zh": "阶梯", "vi": "Bậc"},
    "peep_demo_collapse": {"ru": "Коллапс", "en": "Collapse", "zh": "肺塌陷", "vi": "Xẹp phổi"},
    "peep_demo_step_duration": {"ru": "Длительность ступени", "en": "Step duration", "zh": "阶梯时长", "vi": "Thời lượng mỗi bậc"},
    "peep_demo_duration_cycles": {"ru": "{seconds} с · {cycles} циклов", "en": "{seconds} s · {cycles} breaths", "zh": "{seconds} 秒 · {cycles} 次呼吸", "vi": "{seconds} giây · {cycles} nhịp thở"},
    "peep_demo_lower_pressure": {"ru": "Выбрать ступень с меньшим PEEP", "en": "Select a lower PEEP step", "zh": "选择较低的 PEEP 阶梯", "vi": "Chọn bậc PEEP thấp hơn"},
    "peep_demo_higher_pressure": {"ru": "Выбрать ступень с большим PEEP", "en": "Select a higher PEEP step", "zh": "选择较高的 PEEP 阶梯", "vi": "Chọn bậc PEEP cao hơn"},
    "peep_demo_aeration": {"ru": "Глобальная аэрация (ΔZ), усл. ед.", "en": "Global aeration (ΔZ), a.u.", "zh": "全肺充气（ΔZ），任意单位", "vi": "Thông khí toàn phổi (ΔZ), đơn vị tùy ý"},
    "peep_demo_pressure": {"ru": "Давление в дыхательных путях, см вод. ст.", "en": "Airway pressure, cmH₂O", "zh": "气道压力，cmH₂O", "vi": "Áp lực đường thở, cmH₂O"},
    "peep_demo_titration": {"ru": "Титрация PEEP", "en": "PEEP titration", "zh": "PEEP 滴定", "vi": "Chuẩn độ PEEP"},
    "peep_demo_overdistension": {"ru": "Перерастяжение", "en": "Overdistension", "zh": "过度膨胀", "vi": "Căng giãn quá mức"},
    "peep_demo_compliance": {"ru": "Комплайнс", "en": "Compliance", "zh": "顺应性", "vi": "Độ giãn nở"},
    "peep_demo_compliance_unit": {"ru": "мл/см вод. ст.", "en": "mL/cmH₂O", "zh": "mL/cmH₂O", "vi": "mL/cmH₂O"},
    "peep_demo_collapse_map": {"ru": "Карта коллапса", "en": "Collapse map", "zh": "肺塌陷图", "vi": "Bản đồ xẹp phổi"},
    "peep_demo_ventilation_map": {"ru": "Карта вентиляции", "en": "Ventilation map", "zh": "通气图", "vi": "Bản đồ thông khí"},
    "peep_demo_dynamic_map": {"ru": "Динамическая карта", "en": "Dynamic map", "zh": "动态图", "vi": "Bản đồ động"},
    "peep_demo_ap": {"ru": "A / P", "en": "A / P", "zh": "A / P", "vi": "A / P"},
    "peep_demo_lr": {"ru": "L / R", "en": "L / R", "zh": "L / R", "vi": "L / R"},
    "peep_rvd_tab": {"ru": "RVD", "en": "RVD", "zh": "RVD", "vi": "RVD"},
    "peep_compare_open": {"ru": "Сравнить ступени", "en": "Compare steps", "zh": "比较阶梯", "vi": "So sánh các bậc"},
    "peep_compare_title": {"ru": "Сравнение ступеней PEEP", "en": "PEEP step comparison", "zh": "PEEP 阶梯比较", "vi": "So sánh các bậc PEEP"},
    "peep_compare_source": {"ru": "Синтетическая титрация PEEP", "en": "Synthetic PEEP titration", "zh": "合成 PEEP 滴定", "vi": "Chuẩn độ PEEP mô phỏng"},
    "peep_compare_close": {"ru": "Закрыть", "en": "Close", "zh": "关闭", "vi": "Đóng"},
    "peep_compare_reference": {"ru": "Опорная", "en": "Reference", "zh": "参考阶梯", "vi": "Tham chiếu"},
    "peep_compare_selected": {"ru": "Выбранная", "en": "Selected", "zh": "选中阶梯", "vi": "Được chọn"},
    "peep_compare_peep": {"ru": "PEEP {value}", "en": "PEEP {value}", "zh": "PEEP {value}", "vi": "PEEP {value}"},
    "peep_compare_zoom": {"ru": "Приблизить", "en": "Zoom in", "zh": "放大", "vi": "Phóng to"},
    "peep_compare_zoom_reset": {"ru": "Вся титрация", "en": "Full titration", "zh": "完整滴定", "vi": "Toàn bộ chuẩn độ"},
    "peep_compare_plateau": {"ru": "Давление плато, см вод. ст.", "en": "Plateau pressure, cmH₂O", "zh": "平台压，cmH₂O", "vi": "Áp lực bình nguyên, cmH₂O"},
    "peep_compare_driving_pressure": {"ru": "Движущее давление, см вод. ст.", "en": "Driving pressure, cmH₂O", "zh": "驱动压，cmH₂O", "vi": "Áp lực đẩy, cmH₂O"},
    "peep_compare_tidal_volume": {"ru": "Дыхательный объём, мл", "en": "Tidal volume, mL", "zh": "潮气量，mL", "vi": "Thể tích khí lưu thông, mL"},
    "peep_compare_compliance_unit": {"ru": "Комплайнс, мл/см вод. ст.", "en": "Compliance, mL/cmH₂O", "zh": "顺应性，mL/cmH₂O", "vi": "Độ giãn nở, mL/cmH₂O"},
    "peep_compare_reference_map": {"ru": "Вентиляция на опорной", "en": "Reference ventilation", "zh": "参考阶梯通气", "vi": "Thông khí tham chiếu"},
    "peep_compare_selected_map": {"ru": "Вентиляция на выбранной", "en": "Selected ventilation", "zh": "选中阶梯通气", "vi": "Thông khí tại bậc chọn"},
    "peep_compare_change_map": {"ru": "Изменение комплайнса", "en": "Compliance change", "zh": "顺应性变化", "vi": "Thay đổi độ giãn nở"},
    "peep_compare_gain": {"ru": "+ Прирост", "en": "+ Increase", "zh": "+ 增加", "vi": "+ Tăng"},
    "peep_compare_loss": {"ru": "− Снижение", "en": "− Decrease", "zh": "− 减少", "vi": "− Giảm"},
    "peep_eeli_tab": {"ru": "Падение EELI", "en": "EELI loss", "zh": "EELI 下降", "vi": "Mức giảm EELI"},
    "peep_eeli_source": {"ru": "Синтетическая титрация · глобальный EELI", "en": "Synthetic titration · global EELI", "zh": "模拟滴定 · 全局 EELI", "vi": "Chuẩn độ mô phỏng · EELI toàn phổi"},
    "peep_crossing_title": {"ru": "Точка пересечения", "en": "Intersection", "zh": "交点", "vi": "Giao điểm"},
    "peep_demo_no_crossing": {"ru": "В этом диапазоне нет единственной точки пересечения", "en": "No unique intersection in this range", "zh": "此范围内无唯一交点", "vi": "Không có giao điểm duy nhất trong khoảng này"},
    "peep_eeli_chart": {"ru": "Падение EELI (сплошная) и перерастяжение (пунктир), %", "en": "EELI loss (solid) and overdistension (dashed), %", "zh": "EELI 下降（实线）与过度膨胀（虚线），%", "vi": "Mức giảm EELI (nét liền) và căng giãn quá mức (nét đứt), %"},
    "peep_eeli_loss": {"ru": "Падение EELI", "en": "EELI loss", "zh": "EELI 下降", "vi": "Mức giảm EELI"},
    "peep_rvd_map": {"ru": "Карта задержки вентиляции", "en": "Ventilation delay map", "zh": "通气延迟图", "vi": "Bản đồ độ trễ thông khí"},
    "peep_rvd_curves": {"ru": "Региональные кривые ΔZ, %", "en": "Regional ΔZ curves, %", "zh": "区域 ΔZ 曲线，%", "vi": "Đường cong ΔZ theo vùng, %"},
    "peep_rvd_inspiration": {"ru": "Доля времени вдоха", "en": "Fraction of inspiratory time", "zh": "吸气时间占比", "vi": "Tỷ lệ thời gian hít vào"},
    "peep_rvd_unavailable": {"ru": "Недостаточно данных для расчёта RVD", "en": "Not enough data to calculate RVD", "zh": "RVD 计算数据不足", "vi": "Không đủ dữ liệu để tính RVD"},
    "peep_rvd_mean": {"ru": "Средний RVD", "en": "Mean RVD", "zh": "平均 RVD", "vi": "RVD trung bình"},
    "peep_rvd_sd": {"ru": "Разброс RVD (SD)", "en": "RVD spread (SD)", "zh": "RVD 标准差", "vi": "Độ lệch chuẩn RVD"},
    "peep_rvd_threshold": {"ru": "Порог амплитуды ΔZ", "en": "ΔZ amplitude threshold", "zh": "ΔZ 幅值阈值", "vi": "Ngưỡng biên độ ΔZ"},
    "peep_rvd_percentage_points": {"ru": "п. п.", "en": "pp", "zh": "百分点", "vi": "điểm %"},
    "peep_rvd_ventral_left": {"ru": "Передняя слева", "en": "Ventral left", "zh": "左前区", "vi": "Trước trái"},
    "peep_rvd_ventral_right": {"ru": "Передняя справа", "en": "Ventral right", "zh": "右前区", "vi": "Trước phải"},
    "peep_rvd_dorsal_left": {"ru": "Задняя слева", "en": "Dorsal left", "zh": "左后区", "vi": "Sau trái"},
    "peep_rvd_dorsal_right": {"ru": "Задняя справа", "en": "Dorsal right", "zh": "右后区", "vi": "Sau phải"},
    "peep_legend_silent": {
        "ru": "Тихие пространства (DSS/NSS)", "en": "Silent Spaces (DSS/NSS)",
        "zh": "静默空间（DSS/NSS）", "vi": "Vùng im lặng (DSS/NSS)",
    },
    "peep_legend_functional": {
        "ru": "Функциональные области лёгких (FLS)", "en": "Functional Lung Spaces (FLS)",
        "zh": "功能性肺区（FLS）", "vi": "Vùng phổi chức năng (FLS)",
    },
    "peep_legend_horizon": {
        "ru": "Горизонт вентиляции", "en": "Horizon of Ventilation",
        "zh": "通气水平线", "vi": "Đường chân trời thông khí",
    },
    "peep_legend_center": {
        "ru": "Центр вентиляции", "en": "Center of Ventilation",
        "zh": "通气中心", "vi": "Trung tâm thông khí",
    },
    "peep_legend_cov_hom": {
        "ru": "Центр однородной вентиляции (CoVhom)",
        "en": "Center of homogeneous ventilation (CoVhom)",
        "zh": "均匀通气中心（CoVhom）",
        "vi": "Trung tâm thông khí đồng nhất (CoVhom)",
    },
    "peep_not_available": {"ru":"Недостаточно данных для расчёта PEEP","en":"Not enough data for PEEP calculation","zh":"PEEP 计算数据不足","vi":"Không đủ dữ liệu để tính PEEP"},
    "peep_no_lung_roi": {
        "ru": "В профиле сечения нет области лёгких для расчёта PEEP",
        "en": "The section profile has no lung region for PEEP calculation",
        "zh": "截面配置中没有可用于 PEEP 计算的肺区",
        "vi": "Cấu hình mặt cắt không có vùng phổi để tính PEEP",
    },
    "analysis_seconds_short": {
        "ru": "с", "en": "s", "zh": "秒", "vi": "giây",
    },
    "analysis_breathing_identification_disabled": {
        "ru": "Идентификация типа дыхания выключена",
        "en": "Breathing pattern identification is off",
        "zh": "呼吸类型识别已关闭",
        "vi": "Tính năng nhận dạng kiểu thở đã tắt",
    },
    "analysis_current_type": {
        "ru": "Текущий тип дыхания",
        "en": "Current breathing type",
        "zh": "当前呼吸类型",
        "vi": "Loại thở hiện tại",
    },
    "analysis_bt_undetermined": {
        "ru": "Не определено", "en": "Undetermined",
        "zh": "未确定", "vi": "Chưa xác định",
    },
    "analysis_bt_eupnea":            {"ru": "Эупноэ",                   "en": "Eupnea",               "zh": "正常呼吸",       "vi": "Thở bình thường"},
    "analysis_bt_periodic":          {"ru": "Периодическое дыхание",    "en": "Periodic breathing",   "zh": "周期性呼吸",     "vi": "Thở tuần hoàn"},
    "analysis_bt_tachypnea":         {"ru": "Тахипноэ",                 "en": "Tachypnea",            "zh": "呼吸急促",       "vi": "Thở nhanh"},
    "analysis_bt_retraction":        {"ru": "Дыхание с ретракцией",     "en": "Retractive breathing", "zh": "回缩性呼吸",     "vi": "Thở có co rút"},
    "analysis_bt_gasping":           {"ru": "Гаспинг",                  "en": "Gasping",              "zh": "喘息",           "vi": "Thở hổn hển"},
    "analysis_bt_bradypnea":         {"ru": "Брадипноэ",                "en": "Bradypnea",            "zh": "呼吸缓慢",       "vi": "Thở chậm"},
    "analysis_bt_dyspnea":           {"ru": "Диспноэ",                  "en": "Dyspnea",              "zh": "呼吸困难",       "vi": "Khó thở"},
    "analysis_bt_apnea_central":     {"ru": "Апноэ центральное",        "en": "Central apnea",        "zh": "中枢性呼吸暂停", "vi": "Ngừng thở trung ương"},
    "analysis_bt_apnea_obstructive": {"ru": "Апноэ обструктивное",      "en": "Obstructive apnea",    "zh": "阻塞性呼吸暂停", "vi": "Ngừng thở tắc nghẽn"},
    "analysis_bt_apnea_mixed":       {"ru": "Апноэ смешанное",          "en": "Mixed apnea",          "zh": "混合性呼吸暂停", "vi": "Ngừng thở hỗn hợp"},
    "analysis_bt_apnea_reflex":      {"ru": "Апноэ рефлекторное",       "en": "Reflex apnea",         "zh": "反射性呼吸暂停", "vi": "Ngừng thở phản xạ"},
    # legacy keys kept for compatibility
    "analysis_bt_apnea":       {"ru": "Апноэ",                      "en": "Apnea",                "zh": "呼吸暂停",   "vi": "Ngừng thở"},
    "analysis_bt_apneustic":   {"ru": "Апнейстическое",             "en": "Apneustic",            "zh": "长吸气式",   "vi": "Thở ngưng mạnh"},
    "analysis_bt_biot":        {"ru": "Биота",                      "en": "Biot's",               "zh": "比奥式",     "vi": "Thở Biot"},
    "analysis_bt_cheyne":      {"ru": "Чейна-Стокса",               "en": "Cheyne-Stokes",        "zh": "陈-施式",    "vi": "Cheyne-Stokes"},
    "analysis_bt_restrictive": {"ru": "Дыхание с рестрикцией",      "en": "Restrictive breathing","zh": "限制性呼吸", "vi": "Thở hạn chế"},

    # ── Reports screen ────────────────────────────────────────────────────────
    "rep_saved_reports": {
        "ru": "Сохранённые отчёты",
        "en": "Saved reports",
        "zh": "已保存报告",
        "vi": "Báo cáo đã lưu",
    },
    "rep_create_new": {
        "ru": "Сформировать новый отчёт",
        "en": "Create new report",
        "zh": "创建新报告",
        "vi": "Tạo báo cáo mới",
    },
    "rep_period": {
        "ru": "Период (UTC)",
        "en": "Period (UTC)",
        "zh": "时间段（UTC）",
        "vi": "Khoảng thời gian (UTC)",
    },
    "rep_period_from": {
        "ru": "С",
        "en": "From",
        "zh": "从",
        "vi": "Từ",
    },
    "rep_period_to": {
        "ru": "По",
        "en": "To",
        "zh": "至",
        "vi": "Đến",
    },
    "rep_patient": {
        "ru": "Пациент",
        "en": "Patient",
        "zh": "患者",
        "vi": "Bệnh nhân",
    },
    "rep_study_id": {"ru": "ID исследования", "en": "Study ID", "zh": "检查 ID", "vi": "Mã nghiên cứu"},
    "sys_element_reports_kind_selector": {"ru": "Тип отчёта", "en": "Report type", "zh": "报告类型", "vi": "Loại báo cáo"},
    "rep_kind_study": {"ru": "Отчёт по исследованию", "en": "Study report", "zh": "检查报告", "vi": "Báo cáo nghiên cứu"},
    "rep_kind_adverse": {
        "ru": "Отчёт о неблагоприятных событиях и явлениях",
        "en": "Adverse events and effects report",
        "zh": "不良事件和表现报告",
        "vi": "Báo cáo sự kiện và biểu hiện bất lợi",
    },
    "rep_metrics": {"ru": "Показатели", "en": "Metrics", "zh": "指标", "vi": "Chỉ số"},
    "rep_metric": {"ru": "Показатель", "en": "Metric", "zh": "指标", "vi": "Chỉ số"},
    "rep_value": {"ru": "Значение", "en": "Value", "zh": "值", "vi": "Giá trị"},
    "rep_unit": {"ru": "Единица измерения", "en": "Unit", "zh": "单位", "vi": "Đơn vị"},
    "rep_global_aeration": {"ru": "Глобальная аэрация", "en": "Global aeration", "zh": "全肺充气", "vi": "Mức độ chứa khí toàn phổi"},
    "rep_roi": {"ru": "Область интереса {number}", "en": "Region of interest {number}", "zh": "感兴趣区域 {number}", "vi": "Vùng quan tâm {number}"},
    "rep_breathing_type": {"ru": "Тип дыхания", "en": "Breathing type", "zh": "呼吸类型", "vi": "Kiểu thở"},
    "rep_trends": {"ru": "Тренды", "en": "Trends", "zh": "趋势", "vi": "Xu hướng"},
    "rep_intervals": {"ru": "Число интервалов", "en": "Interval count", "zh": "间隔数", "vi": "Số khoảng thời gian"},
    "rep_quality": {"ru": "Качество данных", "en": "Data quality", "zh": "数据质量", "vi": "Chất lượng dữ liệu"},
    "rep_quality_valid": {"ru": "В норме", "en": "Valid", "zh": "正常", "vi": "Hợp lệ"},
    "rep_quality_degraded": {"ru": "Сниженное", "en": "Degraded", "zh": "较低", "vi": "Suy giảm"},
    "rep_quality_stale": {"ru": "Без обновления", "en": "Stale", "zh": "未更新", "vi": "Chưa cập nhật"},
    "rep_quality_unavailable": {"ru": "Недоступно", "en": "Unavailable", "zh": "不可用", "vi": "Không khả dụng"},
    "rep_events": {"ru": "События", "en": "Events", "zh": "事件", "vi": "Sự kiện"},
    "rep_event_time": {"ru": "Время (UTC)", "en": "Time (UTC)", "zh": "时间（UTC）", "vi": "Thời gian (UTC)"},
    "rep_event_type": {"ru": "Тип", "en": "Type", "zh": "类型", "vi": "Loại"},
    "rep_event_description": {"ru": "Описание", "en": "Description", "zh": "描述", "vi": "Mô tả"},
    "rep_event_system": {"ru": "Системное событие", "en": "System event", "zh": "系统事件", "vi": "Sự kiện hệ thống"},
    "rep_event_alarm": {"ru": "Тревога", "en": "Alarm", "zh": "报警", "vi": "Cảnh báo"},
    "rep_event_operator": {"ru": "Оператор", "en": "Operator", "zh": "操作员", "vi": "Thao tác viên"},
    "rep_no_events": {"ru": "Нет зарегистрированных событий", "en": "No recorded events", "zh": "无记录事件", "vi": "Không có sự kiện đã ghi nhận"},
    "rep_page": {"ru": "Страница", "en": "Page", "zh": "页", "vi": "Trang"},
    "rep_software_prototype": _DEVICE_NAME,
    "rep_medical_record": {"ru": "Номер медкарты", "en": "Medical record number", "zh": "病历号", "vi": "Số hồ sơ bệnh án"},
    "rep_study_status": {"ru": "Статус исследования", "en": "Study status", "zh": "检查状态", "vi": "Trạng thái nghiên cứu"},
    "rep_source": {"ru": "Источник данных", "en": "Data source", "zh": "数据来源", "vi": "Nguồn dữ liệu"},
    "rep_test_data": {"ru": "Тестовый режим", "en": "Test mode", "zh": "测试模式", "vi": "Chế độ thử nghiệm"},
    "rep_session_duration": {"ru": "Длительность исследования", "en": "Study duration", "zh": "检查时长", "vi": "Thời lượng nghiên cứu"},
    "rep_active_duration": {"ru": "Время без пауз", "en": "Time excluding pauses", "zh": "扣除暂停后的时长", "vi": "Thời gian không tính lúc tạm dừng"},
    "rep_period_duration": {"ru": "Длительность периода отчёта", "en": "Report period duration", "zh": "报告时段长度", "vi": "Thời lượng kỳ báo cáo"},
    "rep_average": {"ru": "Среднее", "en": "Mean", "zh": "平均值", "vi": "Trung bình"},
    "rep_min": {"ru": "Минимум", "en": "Minimum", "zh": "最小值", "vi": "Tối thiểu"},
    "rep_max": {"ru": "Максимум", "en": "Maximum", "zh": "最大值", "vi": "Tối đa"},
    "rep_stats_basis": {
        "ru": "Сводка по интервалам, целиком входящим в период отчёта. Для каждого показателя учтены доступные значения из интервалов с нормальным качеством.",
        "en": "The summary covers intervals fully inside the report period. Each metric uses available values from intervals marked valid.",
        "zh": "汇总仅包含完全位于报告时段内的间隔。各项指标均使用质量标记为正常的间隔中的可用值。",
        "vi": "Bản tổng hợp dùng các khoảng nằm trọn trong kỳ báo cáo. Mỗi chỉ số dùng các giá trị có sẵn từ những khoảng có chất lượng hợp lệ.",
    },
    "rep_global_signal": {"ru": "Глобальный сигнал ЭИТ", "en": "Global EIT signal", "zh": "全局 EIT 信号", "vi": "Tín hiệu EIT toàn phổi"},
    "rep_metric_eeli": {"ru": "EELI", "en": "EELI", "zh": "EELI", "vi": "EELI"},
    "rep_metric_tvi": {"ru": "TVi", "en": "TVi", "zh": "TVi", "vi": "TVi"},
    "rep_regions": {"ru": "Области интереса", "en": "Regions of interest", "zh": "感兴趣区域", "vi": "Các vùng quan tâm"},
    "rep_right_distribution": {"ru": "Доля правого лёгкого", "en": "Right lung share", "zh": "右肺占比", "vi": "Tỷ lệ phổi phải"},
    "rep_left_distribution": {"ru": "Доля левого лёгкого", "en": "Left lung share", "zh": "左肺占比", "vi": "Tỷ lệ phổi trái"},
    "rep_trend_charts": {"ru": "Графики трендов", "en": "Trend charts", "zh": "趋势图", "vi": "Biểu đồ xu hướng"},
    "rep_chart_period": {
        "ru": "Данные на графиках с {start} по {end}.",
        "en": "Chart data from {start} to {end}.",
        "zh": "图表数据时段为 {start} 至 {end}。",
        "vi": "Dữ liệu trên biểu đồ từ {start} đến {end}.",
    },
    "rep_chart_basis": {
        "ru": "Столбцы показывают значения интервалов с нормальным качеством. Ширина столбца соответствует длительности интервала.",
        "en": "Bars show the values of intervals with valid data. Each bar spans its interval.",
        "zh": "柱形表示质量正常的间隔数值，柱宽对应间隔时长。",
        "vi": "Các cột biểu thị giá trị của những khoảng hợp lệ. Chiều rộng mỗi cột tương ứng với thời lượng của khoảng đó.",
    },
    "rep_no_chart_data": {"ru": "Нет доступных значений для графиков.", "en": "No values available to plot.", "zh": "没有可用于绘图的数值。", "vi": "Không có giá trị để vẽ biểu đồ."},
    "rep_trend_table": {"ru": "Таблица трендов", "en": "Trend table", "zh": "趋势表", "vi": "Bảng xu hướng"},
    "rep_no_intervals": {"ru": "Нет полных сохранённых интервалов за выбранный период.", "en": "There are no complete stored intervals in the selected period.", "zh": "所选时段内没有完整的已保存间隔。", "vi": "Không có khoảng đã lưu nào nằm trọn trong thời gian đã chọn."},
    "rep_elapsed": {"ru": "Время от начала периода", "en": "Elapsed time in report period", "zh": "报告时段内的经过时间", "vi": "Thời gian từ đầu kỳ báo cáo"},
    "rep_valid_total": {"ru": "В норме / всего", "en": "Valid / total", "zh": "正常 / 总数", "vi": "Hợp lệ / tổng số"},
    "rep_trend_table_single": {
        "ru": "Одна строка на сохранённый интервал. Значения отображаются для интервалов с нормальным качеством.",
        "en": "One row per stored interval. Values are shown for intervals marked valid.",
        "zh": "每行对应一个已保存间隔。仅显示质量标记为正常的间隔的数值。",
        "vi": "Mỗi hàng tương ứng với một khoảng đã lưu. Chỉ hiển thị giá trị của những khoảng hợp lệ.",
    },
    "rep_trend_table_grouped": {
        "ru": "Соседние интервалы объединены в строки. В каждой строке показаны средние по значениям нормального качества.",
        "en": "Adjacent intervals are grouped into rows. Each row shows mean values from intervals marked valid.",
        "zh": "相邻间隔合并在同一行。每行显示质量标记为正常的间隔的平均值。",
        "vi": "Các khoảng liền kề được nhóm thành từng hàng. Mỗi hàng hiển thị giá trị trung bình của các khoảng hợp lệ.",
    },
    "rep_minutes": {"ru": "мин", "en": "min", "zh": "分", "vi": "phút"},
    "rep_seconds": {"ru": "с", "en": "s", "zh": "秒", "vi": "giây"},
    "rep_hours": {"ru": "ч", "en": "h", "zh": "时", "vi": "giờ"},
    "rep_days": {"ru": "д", "en": "d", "zh": "天", "vi": "ngày"},
    "rep_indicators": {
        "ru": "Набор показателей",
        "en": "Indicator set",
        "zh": "指标集",
        "vi": "Bộ chỉ số",
    },
    "rep_report_name": {
        "ru": "Наименование отчёта",
        "en": "Report name",
        "zh": "报告名称",
        "vi": "Tên báo cáo",
    },
    "rep_btn_view": {
        "ru": "Просмотр",
        "en": "View",
        "zh": "查看",
        "vi": "Xem",
    },
    "rep_btn_save_pdf": {
        "ru": "Сохранить PDF", "en": "Save PDF",
        "zh": "保存 PDF", "vi": "Lưu PDF",
    },
    "rep_pdf_preview": {
        "ru": "Просмотр отчёта PDF", "en": "PDF report preview",
        "zh": "预览 PDF 报告", "vi": "Xem trước báo cáo PDF",
    },
    "rep_pdf_filter": {
        "ru": "Документы PDF (*.pdf)", "en": "PDF documents (*.pdf)",
        "zh": "PDF 文档 (*.pdf)", "vi": "Tài liệu PDF (*.pdf)",
    },
    "rep_btn_close": {
        "ru": "Закрыть", "en": "Close", "zh": "关闭", "vi": "Đóng",
    },
    "rep_btn_print": {
        "ru": "Печать",
        "en": "Print",
        "zh": "打印",
        "vi": "In",
    },
    "rep_btn_generate": {
        "ru": "Сформировать отчёт",
        "en": "Generate report",
        "zh": "生成报告",
        "vi": "Tạo báo cáo",
    },
    "rep_btn_reset": {
        "ru": "Сбросить параметры",
        "en": "Reset parameters",
        "zh": "重置参数",
        "vi": "Đặt lại thông số",
    },
    "rep_preview_title": {
        "ru": "Предварительный просмотр",
        "en": "Preview",
        "zh": "预览",
        "vi": "Xem trước",
    },
    "rep_preview_empty": {
        "ru": "Выберите отчёт из списка\nили сформируйте новый",
        "en": "Select a report from the list\nor create a new one",
        "zh": "从列表中选择报告\n或创建新报告",
        "vi": "Chọn báo cáo từ danh sách\nhoặc tạo báo cáo mới",
    },
    "rep_new_btn": {
        "ru": "+ Новый отчёт",
        "en": "+ New report",
        "zh": "+ 新报告",
        "vi": "+ Báo cáo mới",
    },
    "rep_conclusion": {
        "ru": "ЗАКЛЮЧЕНИЕ",
        "en": "CONCLUSION",
        "zh": "结论",
        "vi": "KẾT LUẬN",
    },
    "rep_indicators_section": {
        "ru": "ПОКАЗАТЕЛИ ВЕНТИЛЯЦИИ",
        "en": "VENTILATION INDICATORS",
        "zh": "通气指标",
        "vi": "CHỈ SỐ THÔNG KHÍ",
    },
    "rep_eit_study": {
        "ru": "Исследование ЭИТ",
        "en": "EIT Study",
        "zh": "EIT检查",
        "vi": "Nghiên cứu EIT",
    },

    # ── Service info screen ───────────────────────────────────────────────────
    "svc_filter_type": {
        "ru": "Фильтр по типу:",
        "en": "Filter by type:",
        "zh": "按类型筛选:",
        "vi": "Lọc theo loại:",
    },
    "svc_filter_period": {
        "ru": "Период:",
        "en": "Period:",
        "zh": "时间范围:",
        "vi": "Khoảng thời gian:",
    },
    "svc_filter_to": {
        "ru": "—",
        "en": "to",
        "zh": "至",
        "vi": "đến",
    },
    "svc_filter_all": {
        "ru": "Все типы",
        "en": "All types",
        "zh": "所有类型",
        "vi": "Tất cả loại",
    },
    "svc_btn_reset_filter": {
        "ru": "Сбросить",
        "en": "Reset",
        "zh": "重置",
        "vi": "Đặt lại",
    },
    "svc_btn_add": {
        "ru": "+ Добавить событие",
        "en": "+ Add event",
        "zh": "+ 添加事件",
        "vi": "+ Thêm sự kiện",
    },
    "svc_col_num": {
        "ru": "№",
        "en": "#",
        "zh": "序",
        "vi": "STT",
    },
    "svc_col_datetime": {
        "ru": "Дата / Время",
        "en": "Date / Time",
        "zh": "日期 / 时间",
        "vi": "Ngày / Giờ",
    },
    "svc_col_type": {
        "ru": "Тип",
        "en": "Type",
        "zh": "类型",
        "vi": "Loại",
    },
    "svc_col_desc": {
        "ru": "Описание",
        "en": "Description",
        "zh": "描述",
        "vi": "Mô tả",
    },
    "svc_no_events": {
        "ru": "Нет зарегистрированных событий",
        "en": "No events recorded",
        "zh": "暂无记录事件",
        "vi": "Không có sự kiện nào",
    },
    # Event type labels
    "svc_type_tech_error": {
        "ru": "Техническая ошибка",
        "en": "Technical error",
        "zh": "技术故障",
        "vi": "Lỗi kỹ thuật",
    },
    "svc_type_adverse_event": {
        "ru": "Неблагоприятное событие",
        "en": "Adverse event",
        "zh": "不良事件",
        "vi": "Sự kiện bất lợi",
    },
    "svc_type_adverse_phenom": {
        "ru": "Неблагоприятное явление",
        "en": "Adverse phenomenon",
        "zh": "不良现象",
        "vi": "Hiện tượng bất lợi",
    },
    "svc_type_operator_note": {
        "ru": "Замечание оператора",
        "en": "Operator note",
        "zh": "操作员备注",
        "vi": "Ghi chú của thao tác viên",
    },
    # Add event dialog
    "svc_dlg_title": {
        "ru": "Добавить событие",
        "en": "Add event",
        "zh": "添加事件",
        "vi": "Thêm sự kiện",
    },
    "svc_dlg_datetime": {
        "ru": "Дата и время:",
        "en": "Date and time:",
        "zh": "日期和时间:",
        "vi": "Ngày và giờ:",
    },
    "svc_dlg_type": {
        "ru": "Тип события:",
        "en": "Event type:",
        "zh": "事件类型:",
        "vi": "Loại sự kiện:",
    },
    "svc_dlg_desc": {
        "ru": "Описание:",
        "en": "Description:",
        "zh": "描述:",
        "vi": "Mô tả:",
    },
    "svc_dlg_desc_hint": {
        "ru": "Введите описание события...",
        "en": "Enter event description...",
        "zh": "请输入事件描述...",
        "vi": "Nhập mô tả sự kiện...",
    },
    "svc_dlg_save": {
        "ru": "Сохранить",
        "en": "Save",
        "zh": "保存",
        "vi": "Lưu",
    },
    "svc_dlg_cancel": {
        "ru": "Отмена",
        "en": "Cancel",
        "zh": "取消",
        "vi": "Hủy",
    },
    "svc_session_label": {
        "ru": "Протокол событий текущего сеанса",
        "en": "Current session event log",
        "zh": "当前会话事件记录",
        "vi": "Nhật ký sự kiện phiên hiện tại",
    },
    "svc_all_studies_label": {
        "ru": "Протокол событий всех исследований",
        "en": "All studies event log",
        "zh": "所有检查事件记录",
        "vi": "Nhật ký sự kiện của tất cả nghiên cứu",
    },
    "svc_scope_current": {
        "ru": "Текущее исследование",
        "en": "Current study",
        "zh": "当前检查",
        "vi": "Nghiên cứu hiện tại",
    },
    "svc_scope_all": {
        "ru": "Все исследования",
        "en": "All studies",
        "zh": "所有检查",
        "vi": "Tất cả nghiên cứu",
    },
    "svc_study_ref": {
        "ru": "Исследование",
        "en": "Study",
        "zh": "检查",
        "vi": "Nghiên cứu",
    },

    # ── Language selector dialog ────────────────────────────────────────────
    "dlg_lang_title": {
        "ru": "Выбор языка интерфейса",
        "en": "Select interface language",
        "zh": "选择界面语言",
        "vi": "Chọn ngôn ngữ giao diện",
    },
    "dlg_lang_confirm": {
        "ru": "Применить",
        "en": "Apply",
        "zh": "应用",
        "vi": "Áp dụng",
    },
    "dlg_lang_cancel": {
        "ru": "Отмена",
        "en": "Cancel",
        "zh": "取消",
        "vi": "Hủy",
    },

    # ── Shared UI presentation ────────────────────────────────────────────
    "common_ok": {"ru": "ОК", "en": "OK", "zh": "确定", "vi": "Đồng ý"},
    "common_cancel": {"ru": "Отмена", "en": "Cancel", "zh": "取消", "vi": "Hủy"},
    "common_yes": {"ru": "Да", "en": "Yes", "zh": "是", "vi": "Có"},
    "common_no": {"ru": "Нет", "en": "No", "zh": "否", "vi": "Không"},
    "monitor_reason_unknown": {
        "ru": "причина не определена", "en": "reason not specified",
        "zh": "原因未指定", "vi": "chưa xác định nguyên nhân",
    },
    "ui_reason_label": {"ru": "Причина", "en": "Reason", "zh": "原因", "vi": "Nguyên nhân"},
    "ui_algorithm_version": {
        "ru": "Версия алгоритма", "en": "Algorithm version",
        "zh": "算法版本", "vi": "Phiên bản thuật toán",
    },
    "study_status_unknown": {
        "ru": "Статус не определён", "en": "Unknown status",
        "zh": "状态未知", "vi": "Trạng thái không xác định",
    },
    "study_conclusion_start_failed": {
        "ru": "Не удалось начать мониторинг", "en": "Monitoring failed to start",
        "zh": "监测启动失败", "vi": "Không thể bắt đầu giám sát",
    },
    "sys_mode_simulation": {
        "ru": "Симуляция", "en": "Simulation", "zh": "模拟", "vi": "Mô phỏng",
    },
    "sys_mode_device": {
        "ru": "Устройство", "en": "Device", "zh": "设备", "vi": "Thiết bị",
    },
    "sys_mode_fromfile": {
        "ru": "Из файла", "en": "From file", "zh": "来自文件", "vi": "Từ tệp",
    },
    "sys_not_configured": {
        "ru": "не настроено", "en": "not configured",
        "zh": "未配置", "vi": "chưa cấu hình",
    },
    "svc_search_placeholder": {
        "ru": "Поиск", "en": "Search", "zh": "搜索", "vi": "Tìm kiếm",
    },
    "exp_category_metadata": {
        "ru": "Метаданные и пациент", "en": "Metadata and patient",
        "zh": "元数据和患者", "vi": "Siêu dữ liệu và bệnh nhân",
    },
    "exp_category_metrics": {
        "ru": "Итоговые показатели", "en": "Summary metrics",
        "zh": "汇总指标", "vi": "Chỉ số tổng hợp",
    },
    "exp_category_trends": {"ru": "Тренды", "en": "Trends", "zh": "趋势", "vi": "Xu hướng"},
    "exp_category_events": {"ru": "События", "en": "Events", "zh": "事件", "vi": "Sự kiện"},
    "exp_category_raw": {
        "ru": "Сырые данные", "en": "Raw data", "zh": "原始数据", "vi": "Dữ liệu thô",
    },
    "exp_privacy_warning": {
        "ru": "Экспорт может содержать персональные данные.",
        "en": "The export may contain personal data.",
        "zh": "导出内容可能包含个人数据。",
        "vi": "Dữ liệu xuất có thể chứa thông tin cá nhân.",
    },
    "exp_no_studies": {
        "ru": "Нет сохранённых исследований", "en": "No saved studies",
        "zh": "没有已保存的检查", "vi": "Không có nghiên cứu đã lưu",
    },
    "exp_estimate": {
        "ru": "Выбрано исследований: {count}; оценка размера: {size}",
        "en": "Selected studies: {count}; estimated size: {size}",
        "zh": "已选检查：{count}；预计大小：{size}",
        "vi": "Nghiên cứu đã chọn: {count}; dung lượng ước tính: {size}",
    },
    "exp_detail_patient": {"ru": "Пациент", "en": "Patient", "zh": "患者", "vi": "Bệnh nhân"},
    "exp_detail_status": {"ru": "Статус", "en": "Status", "zh": "状态", "vi": "Trạng thái"},
    "exp_detail_created": {"ru": "Создано", "en": "Created", "zh": "创建时间", "vi": "Đã tạo"},
    "exp_detail_conclusion": {"ru": "Заключение", "en": "Conclusion", "zh": "结论", "vi": "Kết luận"},
    "exp_selection_error": {
        "ru": "Выберите хотя бы одно исследование и категорию данных.",
        "en": "Select at least one study and one data category.",
        "zh": "请至少选择一项检查和一个数据类别。",
        "vi": "Chọn ít nhất một nghiên cứu và một loại dữ liệu.",
    },
    "exp_generation_error": {
        "ru": "Не удалось сформировать экспорт. Подробности записаны в технический журнал.",
        "en": "The export could not be generated. Details were written to the technical log.",
        "zh": "无法生成导出。详细信息已写入技术日志。",
        "vi": "Không thể tạo bản xuất. Chi tiết đã được ghi vào nhật ký kỹ thuật.",
    },
    "exp_saved": {
        "ru": "Экспорт сохранён:\n{path}", "en": "Export saved:\n{path}",
        "zh": "导出已保存：\n{path}", "vi": "Đã lưu bản xuất:\n{path}",
    },
    "rep_default_title": {
        "ru": "Отчёт ЭИТ", "en": "EIT report", "zh": "EIT 报告", "vi": "Báo cáo EIT",
    },
    "rep_generation_error": {
        "ru": "Не удалось сформировать отчёт. Проверьте выбранное исследование и период.",
        "en": "The report could not be generated. Check the selected study and period.",
        "zh": "无法生成报告。请检查所选检查和时间段。",
        "vi": "Không thể tạo báo cáo. Hãy kiểm tra nghiên cứu và khoảng thời gian đã chọn.",
    },
    "rep_preview_error": {
        "ru": "Не удалось открыть предварительный просмотр отчёта.",
        "en": "The report preview could not be opened.",
        "zh": "无法打开报告预览。", "vi": "Không thể mở bản xem trước báo cáo.",
    },
    "rep_pdf_save_error": {
        "ru": "Не удалось сохранить PDF. Проверьте доступ к выбранной папке и свободное место.",
        "en": "Could not save the PDF. Check access to the selected folder and available space.",
        "zh": "无法保存 PDF。请检查所选文件夹的访问权限和可用空间。",
        "vi": "Không thể lưu PDF. Hãy kiểm tra quyền truy cập thư mục đã chọn và dung lượng còn trống.",
    },
    "rep_print_error": {
        "ru": "Не удалось напечатать отчёт.", "en": "The report could not be printed.",
        "zh": "无法打印报告。", "vi": "Không thể in báo cáo.",
    },
}


# ── I18n singleton ────────────────────────────────────────────────────────────

class _I18n(QObject):
    language_changed = Signal(str)   # emits new language code ("ru", "en", …)

    def __init__(self):
        super().__init__()
        self._lang = "ru"

    @property
    def lang(self) -> str:
        return self._lang

    def set_language(self, lang: str):
        if lang in LANGUAGES and lang != self._lang:
            self._lang = lang
            self.language_changed.emit(lang)

    def t(self, key: str, *, language: str | None = None) -> str:
        entry = STRINGS.get(key)
        if entry is None:
            return f"[{key}]"
        return entry.get(language or self._lang) or entry.get("ru") or f"[{key}]"


# Module-level singleton — import and use directly
i18n = _I18n()


def t(key: str, *, language: str | None = None) -> str:
    """Translate using an explicit language or the current interface language."""
    return i18n.t(key, language=language)
