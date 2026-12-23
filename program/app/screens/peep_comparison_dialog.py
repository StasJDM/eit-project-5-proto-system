"""Expanded comparison of two steps from the pixel-compliance titration."""

import numpy as np
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QScroller,
    QVBoxLayout, QWidget,
)

from ..application import DEFAULT_DISPLAY_DECIMAL_PLACES
from ..i18n import i18n, t
from ..styles import C, FONT_MEDICAL_VALUE, FONT_SMALL
from ..ui_text import format_display_number
from .peep_compliance_tab import (
    _COLLAPSE_COLOR, _COMPLIANCE_COLOR, _REFERENCE_COLOR, _SELECTED_COLOR,
    _DemoMap, _DemoPlot, _DynamicDemoMap, _heatmap_image, _panel_layout, _style_panel,
)

_GAIN_COLOR = "#67d9ad"
_LOSS_COLOR = "#ff9974"


class PeepComparisonDialog(QDialog):
    def __init__(self, data, result, selected_step: int, parent=None):
        super().__init__(parent)
        self._data = data
        self._result = result
        self._steps = [0, selected_step]
        self._decimal_places = DEFAULT_DISPLAY_DECIMAL_PLACES
        self._blocks: dict[str, QWidget] = {}
        self._labels: list[tuple[QLabel, str]] = []
        self._step_controls = []
        self._pixel_compliance = result.pixel_compliance_ml_per_cm_h2o
        self._change_limit = float(np.ptp(self._pixel_compliance, axis=0).max()) or 1.0

        self.setWindowModality(Qt.WindowModal)
        self.setObjectName("peep_comparison_dialog")
        self.setStyleSheet(f"QDialog#peep_comparison_dialog {{background:{C['bg_main']};}}")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(14, 8, 14, 12)
        header = QHBoxLayout()
        header.addWidget(self._label("peep_compare_source"), 1)
        self._close_button = QPushButton()
        self._close_button.setMinimumHeight(44)
        self._close_button.clicked.connect(self.reject)
        header.addWidget(self._close_button)
        outer.addLayout(header)

        self._scroll = QScrollArea()
        self._scroll.setFrameShape(QScrollArea.NoFrame)
        self._scroll.setWidgetResizable(True)
        QScroller.grabGesture(self._scroll.viewport(), QScroller.TouchGesture)
        panel = QWidget()
        self._scroll.setWidget(panel)
        outer.addWidget(self._scroll)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        selectors = self._panel("selectors", layout, QHBoxLayout)
        for column, (key, color) in enumerate((
            ("peep_compare_reference", _REFERENCE_COLOR),
            ("peep_compare_selected", _SELECTED_COLOR),
        )):
            controls = QVBoxLayout()
            caption = self._label(key, color=color, bold=True)
            caption.setAlignment(Qt.AlignCenter)
            controls.addWidget(caption)
            row = QHBoxLayout()
            row.setContentsMargins(0, 0, 0, 0)
            row.setSpacing(8)
            lower = QPushButton("−")
            higher = QPushButton("+")
            value = self._label(color=color, bold=True, size=FONT_MEDICAL_VALUE)
            value.setAlignment(Qt.AlignCenter)
            for button, shift in ((lower, 1), (higher, -1)):
                button.setMinimumSize(48, 44)
                button.clicked.connect(
                    lambda checked=False, index=column, delta=shift: self._shift_step(index, delta)
                )
            row.addStretch(1)
            row.addWidget(lower)
            row.addWidget(value)
            row.addWidget(higher)
            row.addStretch(1)
            controls.addLayout(row)
            selectors.addLayout(controls, 1)
            self._step_controls.append((lower, value, higher))
        self._zoom = QPushButton()
        self._zoom.setCheckable(True)
        self._zoom.setMinimumHeight(44)
        self._zoom.toggled.connect(self._update_plots)
        selectors.addWidget(self._zoom, 0, Qt.AlignVCenter)

        upper = QHBoxLayout()
        upper.setSpacing(8)
        layout.addLayout(upper, 1)
        self._charts = QWidget()
        charts = QVBoxLayout(self._charts)
        charts.setContentsMargins(0, 0, 0, 0)
        charts.setSpacing(8)
        upper.addWidget(self._charts, 3)

        pressures = self._data.peep_cm_h2o
        impedance, _ = self._data.waveforms()
        peep_trace = np.repeat(pressures, len(impedance) // len(pressures))
        self._aeration_plot = _DemoPlot(
            pressures, (-60, -15, 30), waveform=impedance, color=_COLLAPSE_COLOR,
            step_duration=data.step_duration_seconds,
        )
        self._pressure_plot = _DemoPlot(
            pressures, (4, 10, 16, 22), waveform=peep_trace, color=_COMPLIANCE_COLOR,
            step_duration=data.step_duration_seconds,
        )
        for name, title, plot in (
            ("aeration", "peep_demo_aeration", self._aeration_plot),
            ("pressure", "peep_demo_pressure_value", self._pressure_plot),
        ):
            card = self._panel(name, charts, QVBoxLayout, stretch=1)
            card.addWidget(self._label(title, bold=True))
            card.addWidget(plot, 1)

        metrics = self._panel("metrics", upper, QGridLayout, stretch=2)
        metrics.setHorizontalSpacing(12)
        metrics.setVerticalSpacing(4)
        metrics.setColumnStretch(0, 2)
        for column, (key, color) in enumerate((
            ("peep_compare_reference", _REFERENCE_COLOR),
            ("peep_compare_selected", _SELECTED_COLOR),
        ), start=1):
            title = self._label(key, color=color, bold=True)
            title.setAlignment(Qt.AlignCenter)
            metrics.addWidget(title, 0, column)
            metrics.setColumnStretch(column, 1)

        peep = np.asarray(pressures)
        plateau = np.asarray(data.plateau_cm_h2o)
        tidal = data.tidal_impedance_au
        total = tidal.sum(axis=(1, 2))
        height, width = tidal.shape[1:]
        regional = np.stack((
            tidal[:, :height // 2, :].sum(axis=(1, 2)),
            tidal[:, :, :width // 2].sum(axis=(1, 2)),
        ))
        first_share = np.divide(
            100 * regional, total, out=np.full_like(regional, np.nan), where=total > 0,
        )
        ap_share, lr_share = np.stack((first_share, 100 - first_share), axis=-1)
        self._metric_rows = []
        for row, (key, values, suffix) in enumerate((
            ("peep_demo_pressure_value", peep, ""),
            ("peep_compare_plateau", plateau, ""),
            ("peep_compare_driving_pressure", plateau - peep, ""),
            ("peep_compare_tidal_volume", total * data.ml_per_impedance_unit, ""),
            ("peep_compare_compliance_unit", result.compliance_ml_per_cm_h2o, ""),
            ("peep_demo_collapse", result.collapse_percent, "%"),
            ("peep_demo_overdistension", result.overdistension_percent, "%"),
            ("peep_demo_ap", ap_share, "%"),
            ("peep_demo_lr", lr_share, "%"),
        ), start=1):
            metrics.addWidget(self._label(key), row, 0)
            cells = []
            for column, color in enumerate((_REFERENCE_COLOR, _SELECTED_COLOR), start=1):
                cell = self._label(color=color, bold=True)
                cell.setAlignment(Qt.AlignCenter)
                metrics.addWidget(cell, row, column)
                cells.append(cell)
            self._metric_rows.append((values, suffix, cells))

        self._maps = QWidget()
        layout.addWidget(self._maps)
        maps = QHBoxLayout(self._maps)
        maps.setContentsMargins(0, 0, 0, 0)
        maps.setSpacing(8)
        tidal_limit = float(tidal.max())
        mask = result.lung_mask
        images = tuple(_heatmap_image(values, mask, tidal_limit, _COLLAPSE_COLOR) for values in tidal)
        empty_image = _heatmap_image(np.zeros_like(tidal[0]), mask, tidal_limit, _COLLAPSE_COLOR)
        self._reference_map = _DemoMap(images)
        self._selected_map = _DemoMap(images)
        self._change_map = _DemoMap((empty_image,))
        self._dynamic_map = _DynamicDemoMap(
            images, empty_image, data.breath_fraction, data.sample_rate_hz,
        )
        for name, key, view in (
            ("reference_map", "peep_compare_reference_map", self._reference_map),
            ("selected_map", "peep_compare_selected_map", self._selected_map),
            ("change_map", "peep_compare_change_map", self._change_map),
            ("dynamic_map", "peep_demo_dynamic_map", self._dynamic_map),
        ):
            card = self._panel(name, maps, QVBoxLayout, stretch=1)
            card.addWidget(self._label(key, bold=True))
            card.addWidget(view, 1)
            if view is self._change_map:
                legend = QHBoxLayout()
                legend.addWidget(self._label("peep_compare_loss", color=_LOSS_COLOR), 1)
                legend.addWidget(self._label("peep_compare_gain", color=_GAIN_COLOR), 1)
                card.addLayout(legend)

        i18n.language_changed.connect(self.retranslate)
        self.retranslate()
        self._update_comparison()

    def _label(self, key=None, *, color=C["text"], bold=False, size=FONT_SMALL):
        label = QLabel(wordWrap=True)
        weight = "bold" if bold else "normal"
        label.setStyleSheet(f"color:{color};font-size:{size}px;font-weight:{weight};")
        if key is not None:
            self._labels.append((label, key))
        return label

    def _panel(self, name, parent, layout_type, *, stretch=0):
        widget = QWidget()
        _style_panel(widget, f"peep_compare_{name}")
        self._blocks[f"peep.compare_{name}"] = widget
        parent.addWidget(widget, stretch)
        return _panel_layout(widget, layout_type)

    def _shift_step(self, column: int, delta: int) -> None:
        self._steps[column] += delta
        self._update_comparison()

    def _update_comparison(self) -> None:
        reference, selected = self._steps
        self._reference_map.set_step(reference)
        self._selected_map.set_step(selected)
        self._dynamic_map.set_step(selected)
        difference = self._pixel_compliance[selected] - self._pixel_compliance[reference]
        self._change_map.set_image(_heatmap_image(
            difference, self._result.lung_mask, self._change_limit, _GAIN_COLOR,
            negative_color=_LOSS_COLOR,
        ))
        self._update_plots()
        self._update_numbers()

    def _update_plots(self) -> None:
        for plot in (self._aeration_plot, self._pressure_plot):
            plot.set_comparison(*self._steps, zoomed=self._zoom.isChecked())
        self._zoom.setText(t(
            "peep_compare_zoom_reset" if self._zoom.isChecked() else "peep_compare_zoom",
        ))

    def _update_numbers(self) -> None:
        pressures = self._data.peep_cm_h2o
        for step, (lower, value, higher) in zip(self._steps, self._step_controls):
            lower.setEnabled(step < len(pressures) - 1)
            higher.setEnabled(step > 0)
            value.setText(t("peep_compare_peep").format(value=pressures[step]))
        for values, suffix, cells in self._metric_rows:
            for step, cell in zip(self._steps, cells):
                numbers = np.atleast_1d(values[step])
                if np.isfinite(numbers).all():
                    cell.setText(" / ".join(
                        format_display_number(number, self._decimal_places) + suffix
                        for number in numbers
                    ))
                else:
                    cell.setText("—")

    def retranslate(self) -> None:
        self.setWindowTitle(t("peep_compare_title"))
        self._close_button.setText(t("peep_compare_close"))
        for label, key in self._labels:
            label.setText(t(key))
        for (lower, _, higher), step_key in zip(
            self._step_controls, ("peep_compare_reference", "peep_compare_selected"),
        ):
            for button, action_key in (
                (lower, "peep_demo_lower_pressure"), (higher, "peep_demo_higher_pressure"),
            ):
                label = f"{t(step_key)} · {t(action_key)}"
                button.setAccessibleName(label)
                button.setToolTip(label)
        self._update_plots()
        self._update_numbers()

    def set_decimal_places(self, decimal_places: int) -> None:
        self._decimal_places = decimal_places
        self._update_numbers()

    def apply_visibility(self, visible) -> None:
        for key, block in self._blocks.items():
            block.setVisible(visible(key))
        for container in (self._charts, self._maps):
            container.setVisible(any(
                block.parentWidget() is container and not block.isHidden()
                for block in self._blocks.values()
            ))
