"""Общие виджеты счётчиков мониторинга и использования электродной системы."""

from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QVBoxLayout
from PySide6.QtCore import Qt

from ..styles import C, FONT_LABEL, FONT_VALUE, FONT_SMALL, monospace_font_style
from ..i18n import t, i18n
from .metric_value_label import MetricValueLabel

# Крупные счётчики для 12″ дисплея (вертикальные пары на главном / анализе)
_LABEL_FONT = FONT_LABEL + 12   # ~30 px
_VALUE_FONT = FONT_VALUE + 12   # ~36 px

# Компактная горизонтальная панель (отладка / качество сигнала)
_BAR_LABEL_FONT = round(FONT_SMALL * 1.75)   # ~28 px (+75 %)
_BAR_VALUE_FONT = FONT_VALUE                 # 24 px


class DurationCounter(QWidget):
    """Строка: метка и значение HH:MM:SS (горизонтально или вертикально)."""

    def __init__(
        self,
        label_key: str,
        stacked: bool = False,
        large: bool = False,
        single_line_label: bool = False,
        label_font_size: int | None = None,
        parent=None,
    ):
        super().__init__(parent)
        self._label_key = label_key
        self._stacked = stacked

        if stacked:
            lay = QVBoxLayout(self)
            lay.setContentsMargins(0, 2, 0, 2)
            lay.setSpacing(2)
            label_font = FONT_LABEL + (6 if large else 0)
            value_font = FONT_VALUE + (8 if large else 0)
        else:
            lay = QHBoxLayout(self)
            lay.setContentsMargins(0, 2, 0, 2)
            lay.setSpacing(8)
            label_font = _LABEL_FONT
            value_font = _VALUE_FONT

        if label_font_size is not None:
            label_font = int(label_font_size)

        self._lbl = QLabel(t(label_key))
        self._lbl.setWordWrap(stacked and not single_line_label)
        if stacked:
            self._lbl.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self._lbl.setStyleSheet(
            f"color:{C['text_dim']};font-size:{label_font}px;background:transparent;"
        )

        self._val = MetricValueLabel("00:00:00")
        self._val.setSizePolicy(self._lbl.sizePolicy())
        if stacked:
            self._val.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self._value_style = (
            f"font-size:{value_font}px;{monospace_font_style()}"
            "font-weight:bold;background:transparent;"
        )
        self._limit_reached = False
        self._val.setStyleSheet(f"color:{C['text']};{self._value_style}")

        if stacked:
            lay.addWidget(self._lbl, stretch=1)
            lay.addWidget(self._val, alignment=Qt.AlignLeft | Qt.AlignBottom)
        else:
            lay.addWidget(self._lbl)
            lay.addWidget(self._val)
            lay.addStretch()

        i18n.language_changed.connect(self.retranslate)

    def set_value(self, text: str, limit_reached: bool = False):
        self._val.setText(text)
        if self._limit_reached != limit_reached:
            self._limit_reached = limit_reached
            color = C["alarm_text"] if limit_reached else C["text"]
            self._val.setStyleSheet(f"color:{color};{self._value_style}")

    def _fit_label(self) -> None:
        if self._lbl.wordWrap() and self.width() > 0:
            self._lbl.setMinimumHeight(self._lbl.heightForWidth(self.width()))

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._fit_label()

    def retranslate(self):
        self._lbl.setText(t(self._label_key))
        if self.isVisible():
            self._fit_label()


class DurationCounterPair(QWidget):
    """Два счётчика, расположенные вертикально или рядом друг с другом."""

    def __init__(
        self,
        stacked: bool = False,
        large: bool = False,
        horizontal: bool = False,
        single_line_labels: bool = False,
        label_font_size: int | None = None,
        parent=None,
    ):
        super().__init__(parent)
        lay = QHBoxLayout(self) if horizontal else QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(24 if horizontal else 4)

        self.cnt_eit = DurationCounter(
            "param_eit_duration",
            stacked=stacked,
            large=large,
            single_line_label=single_line_labels,
            label_font_size=label_font_size,
        )
        self.cnt_es = DurationCounter(
            "param_es_time",
            stacked=stacked,
            large=large,
            single_line_label=single_line_labels,
            label_font_size=label_font_size,
        )
        lay.addWidget(self.cnt_eit, stretch=2 if horizontal else 0)
        lay.addWidget(self.cnt_es, stretch=3 if horizontal else 0)

    def set_values(
        self, eit: str, es: str, eit_limit_reached: bool = False, es_limit_reached: bool = False,
    ):
        self.cnt_eit.set_value(eit, eit_limit_reached)
        self.cnt_es.set_value(es, es_limit_reached)

    def retranslate(self):
        self.cnt_eit.retranslate()
        self.cnt_es.retranslate()


class DurationCounterBar(QWidget):
    """Горизонтальная панель с двумя счётчиками (экраны отладки / качества сигнала)."""

    def __init__(self, parent=None, *, font_increase: int = 0):
        super().__init__(parent)
        self._font_increase = font_increase
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 4, 0, 4)
        lay.setSpacing(24)
        self._eit_limit_reached = False
        self._es_limit_reached = False

        mon_block, self._lbl_mon, self._val_mon = self._make_counter_block(
            "param_eit_duration",
        )
        lay.addWidget(mon_block, stretch=1)

        es_block, self._lbl_es, self._val_es = self._make_counter_block(
            "param_es_time",
        )
        lay.addWidget(es_block, stretch=1)

        i18n.language_changed.connect(self.retranslate)

    def _make_counter_block(self, label_key: str):
        block = QWidget()
        block.setStyleSheet("background:transparent;")
        vlay = QVBoxLayout(block)
        vlay.setContentsMargins(0, 0, 0, 0)
        vlay.setSpacing(4)

        lbl = QLabel(t(label_key))
        lbl.setWordWrap(True)
        lbl.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        lbl.setStyleSheet(
            f"color:{C['text_dim']};font-size:{_BAR_LABEL_FONT + self._font_increase}px;background:transparent;"
        )

        val = QLabel("00:00:00")
        val.setStyleSheet(self._boxed_style())

        vlay.addWidget(lbl, stretch=1)
        vlay.addWidget(val, alignment=Qt.AlignLeft)
        return block, lbl, val

    def _boxed_style(self, limit_reached: bool = False) -> str:
        color = C["alarm_text"] if limit_reached else C["text"]
        return (
            f"color:{color};font-size:{_BAR_VALUE_FONT + self._font_increase}px;font-weight:bold;"
            f"{monospace_font_style()}background:{C['bg_card']};"
            f"border:1px solid {C['border']};padding:6px 16px;border-radius:4px;"
        )

    def set_values(
        self, eit: str, es: str, eit_limit_reached: bool = False, es_limit_reached: bool = False,
    ):
        self._val_mon.setText(eit)
        self._val_es.setText(es)
        if self._eit_limit_reached != eit_limit_reached:
            self._eit_limit_reached = eit_limit_reached
            self._val_mon.setStyleSheet(self._boxed_style(eit_limit_reached))
        if self._es_limit_reached != es_limit_reached:
            self._es_limit_reached = es_limit_reached
            self._val_es.setStyleSheet(self._boxed_style(es_limit_reached))

    def retranslate(self):
        self._lbl_mon.setText(t("param_eit_duration"))
        self._lbl_es.setText(t("param_es_time"))
        self._fit_labels()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._fit_labels()

    def _fit_labels(self) -> None:
        column_width = max(1, (self.width() - self.layout().spacing()) // 2)
        for label in (self._lbl_mon, self._lbl_es):
            label.setMinimumHeight(label.heightForWidth(column_width))
