"""Demonstration of PEEP selection using EELI and pixel compliance."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QPushButton, QScrollArea, QScroller, QVBoxLayout, QWidget,
)

from ..application import DEFAULT_DISPLAY_DECIMAL_PLACES
from ..application.eeli_peep import analyze_eeli_peep
from ..application.pixel_compliance import analyze_pixel_compliance
from ..i18n import t
from ..styles import C, FONT_SMALL
from ..ui_text import format_display_number
from .peep_compliance_tab import (
    _COLLAPSE_COLOR, _METRIC_CONTROL_HEIGHT, _OVERDISTENSION_COLOR, _DemoPlot, PeepCrossingCard,
    _metric_column, _metric_value, _panel_layout, _style_panel, demo_waveform_plots,
)


class PeepEeliTab(QWidget):
    def __init__(self, data, parent=None):
        super().__init__(parent)
        self._data = data
        self._decimal_places = DEFAULT_DISPLAY_DECIMAL_PLACES
        self._step = 0
        pressures = data.peep_cm_h2o
        self._overdistension = analyze_pixel_compliance(
            pressures, data.plateau_cm_h2o, data.tidal_impedance_au,
            ml_per_impedance_unit=data.ml_per_impedance_unit,
        ).overdistension_percent
        offsets = data.end_expiratory_impedance_au
        eeli = data.eeli_reference_au + (offsets - offsets[0])
        self._result = analyze_eeli_peep(pressures, eeli, self._overdistension)
        crossing_pressure = None
        if self._result.crossing is not None:
            crossing_pressure, _ = self._result.crossing
            self._step = min(
                range(len(pressures)), key=lambda index: abs(pressures[index] - crossing_pressure),
            )
        self._labels: list[tuple[QLabel, str]] = []
        self._blocks: dict[str, QWidget] = {}

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.NoFrame)
        QScroller.grabGesture(scroll.viewport(), QScroller.TouchGesture)
        root.addWidget(scroll)
        body = QWidget()
        scroll.setWidget(body)
        layout = QVBoxLayout(body)
        layout.setContentsMargins(14, 8, 14, 8)
        layout.setSpacing(8)

        metrics = self._panel("eeli_metrics", layout, QHBoxLayout)
        metrics.setContentsMargins(10, 1, 10, 1)
        pressure_metric = _metric_column(metrics, self._label("peep_demo_pressure_value"))
        pressure_row = QHBoxLayout()
        pressure_metric.addLayout(pressure_row)
        self._lower_pressure = QPushButton("−")
        self._higher_pressure = QPushButton("+")
        for button, shift in ((self._lower_pressure, 1), (self._higher_pressure, -1)):
            button.setMinimumSize(48, _METRIC_CONTROL_HEIGHT)
            button.clicked.connect(
                lambda checked=False, delta=shift: self._select_step(self._step + delta)
            )
        pressure_row.addWidget(self._lower_pressure)
        self._pressure = _metric_value(pressure_row)
        pressure_row.addWidget(self._higher_pressure)
        self._step_value = _metric_value(_metric_column(metrics, self._label("peep_demo_step")))
        self._loss_value = _metric_value(_metric_column(metrics, self._label("peep_eeli_loss")))
        self._duration = _metric_value(
            _metric_column(metrics, self._label("peep_demo_step_duration")),
        )
        self._duration.setWordWrap(True)

        columns = QHBoxLayout()
        columns.setSpacing(8)
        layout.addLayout(columns, 1)
        self._charts = QWidget()
        charts = QVBoxLayout(self._charts)
        charts.setContentsMargins(0, 0, 0, 0)
        charts.setSpacing(8)
        columns.addWidget(self._charts, 3)
        self._crossing_card = PeepCrossingCard(crossing_pressure)
        columns.addWidget(self._crossing_card, 1, Qt.AlignTop)
        self._blocks["peep.eeli_summary"] = self._crossing_card

        chart = self._panel("eeli_curves", charts, QVBoxLayout, stretch=1)
        header = QHBoxLayout()
        header.addWidget(self._label("peep_demo_titration", bold=True), 1)
        source = self._label("peep_eeli_source", color=C["text_dim"])
        source.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        header.addWidget(source, 2)
        chart.addLayout(header)
        legend = QHBoxLayout()
        self._collapse = self._label(color=_COLLAPSE_COLOR)
        self._overdistension_value = self._label(color=_OVERDISTENSION_COLOR)
        for label in (self._collapse, self._overdistension_value):
            legend.addWidget(label, 1)
        chart.addLayout(legend)
        self._plot = _DemoPlot(
            pressures, (0, 25, 50, 75, 100),
            traces=(
                (self._result.collapse_percent, _COLLAPSE_COLOR, Qt.SolidLine, False),
                (self._overdistension, _OVERDISTENSION_COLOR, Qt.DashLine, False),
            ),
            crossing=self._result.crossing,
        )
        chart.addWidget(self._plot, 1)
        axis_title = self._label("peep_demo_pressure_value")
        axis_title.setAlignment(Qt.AlignCenter)
        chart.addWidget(axis_title)

        self._impedance_plot, self._pressure_plot = demo_waveform_plots(data)
        self._waveform_titles = (
            ("peep_demo_aeration", self._impedance_plot),
            ("peep_demo_pressure", self._pressure_plot),
        )
        for (title_key, plot), key in zip(self._waveform_titles, ("eeli_impedance", "eeli_pressure")):
            panel = self._panel(key, charts, QVBoxLayout)
            panel.addWidget(self._label(title_key, bold=True))
            panel.addWidget(plot)
        self._select_step(self._step)

    def _label(self, key=None, *, color=C["text"], bold=False):
        label = QLabel(wordWrap=True)
        weight = "bold" if bold else "normal"
        label.setStyleSheet(f"color:{color};font-size:{FONT_SMALL}px;font-weight:{weight};")
        if key is not None:
            self._labels.append((label, key))
        return label

    def _panel(self, key, parent, layout_type, *, stretch=0):
        widget = QWidget()
        _style_panel(widget, key)
        layout = _panel_layout(widget, layout_type)
        self._blocks["peep." + key] = widget
        parent.addWidget(widget, stretch)
        return layout

    def _select_step(self, step: int) -> None:
        self._step = step
        self._lower_pressure.setEnabled(step < len(self._data.peep_cm_h2o) - 1)
        self._higher_pressure.setEnabled(step > 0)
        for plot in (self._plot, self._impedance_plot, self._pressure_plot):
            plot.set_step(step)
        self._update_values()

    def _update_values(self) -> None:
        step = self._step
        pressure = self._data.peep_cm_h2o[step]
        self._pressure.setText(format_display_number(pressure, self._decimal_places))
        self._step_value.setText(f"{step + 1}/{len(self._data.peep_cm_h2o)}")
        loss = format_display_number(self._result.collapse_percent[step], self._decimal_places)
        self._loss_value.setText(f"{loss}%")
        self._duration.setText(t("peep_demo_duration_cycles").format(
            seconds=f"{self._data.step_duration_seconds:g}", cycles=self._data.breaths_per_step,
        ))
        for label, key, value in (
            (self._collapse, "peep_eeli_loss", self._result.collapse_percent[step]),
            (self._overdistension_value, "peep_demo_overdistension", self._overdistension[step]),
        ):
            number = format_display_number(value, self._decimal_places)
            label.setText(f"{t(key)} · {number}%")

    def set_decimal_places(self, decimal_places: int) -> None:
        self._decimal_places = decimal_places
        self._crossing_card.set_decimal_places(decimal_places)
        self._update_values()

    def apply_visibility(self, visible) -> None:
        for key, block in self._blocks.items():
            block.setVisible(visible(key))
        self._charts.setVisible(any(
            not block.isHidden() for block in self._blocks.values() if block.parent() is self._charts
        ))

    def retranslate(self) -> None:
        self._crossing_card.retranslate()
        for label, key in self._labels:
            label.setText(t(key))
        self._plot.setAccessibleName(t("peep_eeli_chart"))
        for key, plot in self._waveform_titles:
            plot.setAccessibleName(t(key))
        for button, key in (
            (self._lower_pressure, "peep_demo_lower_pressure"),
            (self._higher_pressure, "peep_demo_higher_pressure"),
        ):
            button.setToolTip(t(key))
            button.setAccessibleName(t(key))
        self._update_values()
