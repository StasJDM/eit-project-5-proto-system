import os
import unittest
from concurrent.futures import Future
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from types import SimpleNamespace
from unittest.mock import PropertyMock, patch

import numpy as np

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("EIT_DATA_MODE", "simulation")
os.environ.setdefault("EIT_DATABASE_PATH", ":memory:")
os.environ.setdefault("EIT_RAW_DATA_DIR", "/tmp/eit-test-frames")
os.environ.setdefault("EIT_EXPORT_DIR", "/tmp/eit-test-exports")

from PySide6.QtCore import QPoint, QRect, Qt, QTimer
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import (
    QApplication, QComboBox, QLabel, QLineEdit, QMessageBox, QPushButton, QScrollArea,
    QStyle, QStyleOptionButton, QStyleOptionComboBox,
)
from PySide6.QtTest import QSignalSpy, QTest

from app.main_window import MainWindow
from app.data_sources import SimulationDataSource
from app.domain import AcquisitionSettings, DataQuality, Patient
from app.domain.models import BREATHING_MODEL_ALGORITHMS
from app.application import (
    ALL_INTERFACE_ELEMENTS, EngineeringSettings, MetricAvailability, MonitoringSnapshot,
)
from app.application.breathing_classification import BreathingClass, BreathingClassificationResult
from app.application.neonatal_breathing import NEONATAL_ALGORITHM_VERSION
from app.application.rvd import RvdResult
from app.i18n import LANGUAGES, STRINGS, i18n, t
from app.reconstruction.geometry import geometry_profile
from app.screens.eit_settings_screen import EITSettingsScreen
from app.screens.event_marker_dialog import EventMarkerDialog
from app.screens.peep_rvd_tab import RvdMode
from app.screens.main_screen import (
    MAIN_LEFT_PANEL_MIN_WIDTH,
    MAIN_LEFT_PANEL_WIDTH,
    MAIN_LUNG_VIZ_EXPANDED_HEIGHT,
    MAIN_LUNG_VIZ_MIN_HEIGHT,
    LeftPanel,
)
from app.widgets.lung_viz import LungVizWidget
from app.widgets.waveform_panel import WaveformPanel
from app.styles import C, FONT_BTN_START, FONT_LABEL, FONT_MEDICAL_VALUE, FONT_VALUE
from app.ui_text import quality_reason_text, study_conclusion_text, study_status_text


class UiContractTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_eit_duration_limit_uses_active_time_and_updates_all_counters(self):
        window = MainWindow()
        previous_language = i18n.lang
        container = window._container
        lifecycle = container.study_lifecycle
        controller = container.monitoring_controller
        timers = window._session_timers
        settings = window._screens["eit_settings"]
        main = window._screens["main"]
        main_counter = main.left.counters.cnt_eit._val
        electrode_counter = main.left.counters.cnt_es._val
        analysis_counter = window._screens["analysis"]._global_tab._left.cnt_eit._val
        peep_counter = window._screens["peep"]._tab._bar.cnt_eit._val
        debug_counter = window._screens["debug"]._dur_bar._val_mon
        alarm = window.header.btn_alarm
        blink_timer = window.header._alarm_blink_timer
        counters = (main_counter, analysis_counter, peep_counter, debug_counter)
        now = datetime.now(timezone.utc) - timedelta(hours=1)

        def clock():
            return now

        try:
            with (
                patch.object(lifecycle, "_clock", clock),
                patch.object(container.session_clock, "_clock", clock),
            ):
                window._switch_screen("eit_settings")
                settings._duration_limit._increase.click()
                self.assertEqual(settings._duration_limit.spin.value(), 1)
                self.assertEqual(container.eit_settings.current.eit_duration_limit_minutes, 0)
                settings._btn_save.click()
                self.assertEqual(container.eit_settings.current.eit_duration_limit_minutes, 1)
                settings._btn_start.click()
                self.assertTrue(controller.is_running)

                now += timedelta(seconds=59)
                timers.refresh()
                self.assertEqual(main_counter.text(), "00:00:59")
                self.assertNotIn(C["alarm_text"], main_counter.styleSheet())
                self.assertEqual(alarm.text(), i18n.t("hdr_alarm"))

                controller.pause()
                now += timedelta(minutes=15)
                timers.refresh()
                self.assertEqual(main_counter.text(), "00:00:59")
                self.assertEqual(alarm.text(), i18n.t("hdr_alarm"))

                controller.resume()
                now += timedelta(seconds=1)
                timers._timer.timeout.emit()
                for counter in counters:
                    self.assertEqual(counter.text(), "00:01:00")
                    self.assertIn(C["alarm_text"], counter.styleSheet())
                self.assertNotIn(C["alarm_text"], electrode_counter.styleSheet())

                window.resize(window.minimumSize())
                window.show()
                for language in LANGUAGES:
                    with self.subTest(language=language):
                        i18n.set_language(language)
                        self.app.processEvents()
                        self.assertIn(i18n.t("hdr_eit_duration_alarm"), alarm.text())
                        self.assertGreaterEqual(alarm.width(), alarm.sizeHint().width())
                        row = settings._duration_limit
                        self.assertGreaterEqual(
                            row._label.height(), row._label.heightForWidth(row._label.width())
                        )
                        self.assertGreaterEqual(row.spin.width(), row.spin.sizeHint().width())
                        self.assertEqual(row.spin.suffix().strip(), i18n.t("eit_duration_limit_minutes"))

                controller.pause()
                self.assertIn(i18n.t("hdr_eit_duration_alarm"), alarm.text())
                settings._duration_limit._decrease.click()
                settings._btn_save.click()
                self.assertEqual(alarm.text(), i18n.t("hdr_alarm"))
                self.assertNotIn(C["alarm_text"], main_counter.styleSheet())
                settings._duration_limit._increase.click()
                settings._btn_save.click()
                self.assertIn(i18n.t("hdr_eit_duration_alarm"), alarm.text())

                engineering = container.engineering_settings
                options = engineering.current
                engineering.save(replace(options, visible_elements=tuple(
                    element for element in options.visible_elements
                    if element not in {"main.alarm", "eit_settings.duration_limit"}
                )))
                self.assertTrue(alarm.isHidden())
                self.assertFalse(blink_timer.isActive())
                self.assertTrue(settings._duration_limit.isHidden())
                engineering.save(options)
                self.assertFalse(alarm.isHidden())
                self.assertTrue(blink_timer.isActive())
                self.assertFalse(settings._duration_limit.isHidden())

                controller.stop()
                self.assertEqual(alarm.text(), i18n.t("hdr_alarm"))
                self.assertIn(C["alarm_text"], main_counter.styleSheet())
                main.left.btn_start.click()
                self.assertEqual(main_counter.text(), "00:00:00")
                self.assertNotIn(C["alarm_text"], main_counter.styleSheet())
                controller.stop()
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_electrode_usage_limit_carries_across_sessions_and_keeps_alarms_independent(self):
        window = MainWindow()
        previous_language = i18n.lang
        container = window._container
        settings = window._screens["eit_settings"]
        row = settings._electrode_usage_limit
        main_counters = window._screens["main"].left.counters
        analysis = window._screens["analysis"]
        electrode_counters = (
            main_counters.cnt_es._val,
            analysis._global_tab._left.cnt_es._val,
            analysis._reg_tab._bar.cnt_es._val,
            analysis._path_tab._bar.cnt_es._val,
            window._screens["peep"]._tab._bar.cnt_es._val,
            window._screens["debug"]._dur_bar._val_es,
        )
        eit_counter = main_counters.cnt_eit._val
        alarm = window.header.btn_alarm
        blink_timer = window.header._alarm_blink_timer
        controller = container.monitoring_controller
        timers = window._session_timers
        now = datetime.now(timezone.utc) - timedelta(hours=1)

        def clock():
            return now

        try:
            with (
                patch.object(container.study_lifecycle, "_clock", clock),
                patch.object(container.session_clock, "_clock", clock),
            ):
                window._switch_screen("eit_settings")
                window.resize(window.minimumSize())
                window.show()
                row._increase.click()
                settings._duration_limit.spin.setValue(2)
                self.assertEqual(container.eit_settings.current.electrode_usage_limit_minutes, 0)
                settings._btn_save.click()
                self.assertEqual(container.eit_settings.current.electrode_usage_limit_minutes, 1)
                self.assertEqual(container.eit_settings.current.eit_duration_limit_minutes, 2)
                settings._btn_start.click()

                now += timedelta(seconds=59)
                controller.pause()
                now += timedelta(minutes=15)
                timers.refresh()
                self.assertEqual(alarm.text(), i18n.t("hdr_alarm"))
                self.assertFalse(blink_timer.isActive())
                self.assertEqual(electrode_counters[0].text(), "00:00:59")
                self.assertNotIn(C["alarm_text"], electrode_counters[0].styleSheet())
                controller.stop()

                settings._btn_start.click()
                now += timedelta(seconds=1)
                timers.refresh()
                for counter in electrode_counters:
                    self.assertEqual(counter.text(), "00:01:00")
                    self.assertIn(C["alarm_text"], counter.styleSheet())
                self.assertEqual(eit_counter.text(), "00:00:01")
                self.assertNotIn(C["alarm_text"], eit_counter.styleSheet())
                self.assertIn(i18n.t("hdr_electrode_usage_alarm"), alarm.text())
                self.assertTrue(blink_timer.isActive())
                active_text = alarm.text()
                bright_style = alarm.styleSheet()
                self.assertIn(C["alarm"], bright_style)
                blink = QSignalSpy(blink_timer.timeout)
                self.assertTrue(blink.wait(2500))
                self.assertNotEqual(alarm.styleSheet(), bright_style)
                self.assertEqual(alarm.text(), active_text)
                self.assertTrue(alarm.isVisible())
                self.assertTrue(blink.wait(2500))
                self.assertEqual(alarm.styleSheet(), bright_style)

                now += timedelta(seconds=119)
                timers.refresh()
                self.assertIn(C["alarm_text"], eit_counter.styleSheet())
                for language in LANGUAGES:
                    with self.subTest(language=language):
                        i18n.set_language(language)
                        self.app.processEvents()
                        self.assertIn(i18n.t("hdr_eit_duration_alarm"), alarm.text())
                        self.assertIn(i18n.t("hdr_electrode_usage_alarm"), alarm.text())
                        self.assertGreaterEqual(alarm.width(), alarm.sizeHint().width())
                        self.assertGreaterEqual(alarm.height(), alarm.sizeHint().height())
                        self.assertEqual(row._label.text(), i18n.t("eit_electrode_usage_limit_label"))

                engineering = container.engineering_settings
                options = engineering.current
                engineering.save(replace(options, visible_elements=tuple(
                    element for element in options.visible_elements
                    if element != "eit_settings.electrode_usage_limit"
                )))
                self.assertTrue(row.isHidden())
                self.assertFalse(settings._duration_limit.isHidden())
                engineering.save(options)
                self.assertFalse(row.isHidden())

                row._decrease.click()
                settings._btn_save.click()
                self.assertNotIn(i18n.t("hdr_electrode_usage_alarm"), alarm.text())
                self.assertIn(i18n.t("hdr_eit_duration_alarm"), alarm.text())
                self.assertTrue(blink_timer.isActive())
                for counter in electrode_counters:
                    self.assertNotIn(C["alarm_text"], counter.styleSheet())
                row._increase.click()
                settings._btn_save.click()
                controller.stop()
                self.assertEqual(alarm.text(), i18n.t("hdr_alarm"))
                self.assertFalse(blink_timer.isActive())
                self.assertNotEqual(alarm.styleSheet(), bright_style)
                self.assertIn(C["alarm_text"], electrode_counters[0].styleSheet())
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_status_bar_shows_current_breathing_type_without_opening_analysis(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            container = window._container
            engineering = container.engineering_settings
            settings = engineering.save(replace(
                engineering.current, breathing_identification_enabled=True,
                breathing_identification_method="spectral",
            ))
            self.assertEqual(settings.breathing_identification_method, "spectral")
            header = window.header.lbl_breath_type
            analysis = window._screens["analysis"]._path_tab._type_lbl
            self.assertEqual(header.text(), i18n.t("analysis_bt_undetermined"))
            self.assertIs(window._stack.currentWidget(), window._screens["main"])

            container.monitoring.replace_source(
                SimulationDataSource(seed=19, playback_speed=1.0),
                AcquisitionSettings(),
            )
            window._breathing_timer.timeout.emit()

            window.resize(window.minimumSize())
            window.show()
            for language in LANGUAGES:
                with self.subTest(language=language, state="identifying"):
                    i18n.set_language(language)
                    self.app.processEvents()
                    self.assertEqual(header.text(), i18n.t("hdr_breath_identifying"))
                    self.assertLessEqual(header.heightForWidth(header.width()), header.height())

            container.monitoring.prime(5)
            window._breathing_timer.timeout.emit()
            self.assertEqual(header.text(), i18n.t("hdr_breath_identifying"))

            container.monitoring.replace_source(
                SimulationDataSource(seed=19, playback_speed=100.0),
                AcquisitionSettings(),
            )
            container.monitoring.prime(800)
            window._breathing_timer.timeout.emit()
            for _ in range(100):
                if header.text() == i18n.t("analysis_bt_eupnea"):
                    break
                QTest.qWait(20)

            for language in LANGUAGES:
                with self.subTest(language=language, state="classified"):
                    i18n.set_language(language)
                    self.app.processEvents()
                    detected = i18n.t("analysis_bt_eupnea")
                    self.assertEqual(header.text(), detected)
                    self.assertIn(detected, analysis.text())
                    self.assertLessEqual(header.heightForWidth(header.width()), header.height())

            engineering.save(replace(
                settings,
                visible_elements=tuple(
                    element for element in settings.visible_elements
                    if element != "main.breathing_type"
                ),
            ))
            self.assertTrue(header.isHidden())
            engineering.save(settings)
            self.assertFalse(header.isHidden())

            container.monitoring.stop()
            window._breathing_timer.timeout.emit()
            unknown = i18n.t("analysis_bt_undetermined")
            self.assertEqual(header.text(), unknown)
            self.assertIn(unknown, analysis.text())
            self.assertFalse(window.header._alarm_blink_timer.isActive())
        finally:
            window.close()
            i18n.set_language(previous_language)

    def test_eit_breathing_model_selection_switches_live_classifier(self):
        window = MainWindow()
        previous_language = i18n.lang
        container = window._container
        screen = window._screens["eit_settings"]
        system = window._screens["system"]
        combo = screen._breathing_model._combo
        analysis = window._screens["analysis"]._path_tab
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        fs = 25.0
        times = np.arange(600) / fs
        signal = (np.sin(2 * np.pi * times), fs, start, start + timedelta(seconds=times[-1]))
        try:
            window.resize(1280, 768)
            window._switch_screen("eit_settings")
            window.show()
            self.app.processEvents()
            screen.findChild(QScrollArea).ensureWidgetVisible(combo)
            QTest.mouseClick(combo, Qt.LeftButton, pos=combo.rect().center())
            view = combo.view()
            self.assertTrue(view.isVisible())
            self.app.processEvents()
            popup_image = view.viewport().grab().toImage()
            ratio = popup_image.devicePixelRatio()
            unselected_row = view.visualRect(combo.model().index(1, 0))
            background = popup_image.pixelColor(
                round((view.viewport().width() - 12) * ratio),
                round(unselected_row.center().y() * ratio),
            )
            self.assertLess(background.lightness(), 80)
            self.assertGreater(view.palette().color(QPalette.Text).lightness(), 200)
            QTest.qWait(500)
            last_item = combo.model().index(combo.count() - 1, 0)
            view.scrollTo(last_item)
            self.app.processEvents()
            QTest.mouseClick(view.viewport(), Qt.LeftButton, pos=view.visualRect(last_item).center())
            self.assertEqual(combo.currentData(), "mlp")
            options = ("system", *BREATHING_MODEL_ALGORITHMS)
            self.assertEqual(tuple(combo.itemData(i) for i in range(combo.count())), options)
            for language in LANGUAGES:
                i18n.set_language(language)
                for index, option in enumerate(options):
                    with self.subTest(language=language, option=option):
                        self.assertEqual(combo.itemText(index), STRINGS[f"eit_breathing_model_{option}"][language])
            with patch.object(container.monitoring, "read_breathing_signal", return_value=signal) as read:
                for option in BREATHING_MODEL_ALGORITHMS:
                    with self.subTest(model=option):
                        combo.setCurrentIndex(combo.findData(option))
                        screen._btn_save.click()
                        self.assertEqual(container.eit_settings.current.breathing_model_algorithm, option)
                        self.assertIsNotNone(window._breathing_job)
                        window._breathing_job[1].result(timeout=10)
                        window._poll_breathing_result()
                        result = window._breathing_result
                        self.assertIsNotNone(result)
                        self.assertEqual(result.algorithm_version, f"breathclf-0.0.6-newborn-features-flat-{option}")
                        self.assertEqual(result.reason, "experimental_model_not_clinically_validated")
                        self.assertIsNot(result.breathing_class, BreathingClass.UNDETERMINED)
                        self.assertIn(t(f"eit_breathing_model_{option}"), analysis._detail_lbl.text())
                        self.assertFalse(window.header.pathological_breathing)
                read.assert_called_with(contiguous=True)

            combo.setCurrentIndex(0)
            screen._btn_save.click()
            self.assertEqual(container.eit_settings.current.breathing_model_algorithm, "system")
            self.assertIn(t("sys_breathing_identification_neonatal"), analysis._detail_lbl.text())
            system._element_visibility_checks["eit_settings.breathing_model_algorithm"].setChecked(False)
            system._engineering_apply.click()
            self.assertTrue(screen._breathing_model.isHidden())
        finally:
            window.close()
            i18n.set_language(previous_language)

    def test_neonatal_breathing_selection_classifies_contiguous_samples(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            engineering = window._container.engineering_settings
            system = window._screens["system"]
            combo = system._breathing_identification_combo
            index = combo.findData("neonatal")
            self.assertGreaterEqual(index, 0)
            self.assertEqual(combo.currentIndex(), index)
            self.assertTrue(engineering.current.breathing_identification_enabled)
            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    self.app.processEvents()
                    self.assertEqual(combo.itemText(index), i18n.t("sys_breathing_identification_neonatal"))

            rate = 25.0
            times = np.arange(1000) / rate
            start = datetime(2026, 1, 1, tzinfo=timezone.utc)
            phase = times % 4
            waveform = np.select(
                (phase < 0.94, phase < 3.29),
                (np.sin(np.pi / 2 * phase / 0.94),
                 np.cos(np.pi / 2 * (phase - 0.94) / 2.35)),
            )
            signal = (
                waveform, rate, start,
                start + timedelta(seconds=float(times[-1])),
            )
            monitoring = window._container.monitoring
            with patch.object(monitoring, "read_breathing_signal", return_value=signal) as read:
                engineering.save(replace(
                    engineering.current, breathing_identification_enabled=True,
                    breathing_identification_method="neonatal",
                ))
                window._update_breathing_result()
                for _ in range(100):
                    if window._breathing_result is not None:
                        break
                    QTest.qWait(20)
                self.assertIsNotNone(window._breathing_result)
                read.assert_called_with(contiguous=True)

            self.assertIs(window._breathing_result.breathing_class, BreathingClass.DYSPNEA)
            self.assertEqual(window._breathing_result.reason, "neonatal_dyspnea_candidate")
            analysis = window._screens["analysis"]._path_tab._type_lbl
            for language in LANGUAGES:
                with self.subTest(result_language=language):
                    i18n.set_language(language)
                    label = STRINGS["analysis_neonatal_dyspnea_candidate"][language]
                    self.assertEqual(window.header.lbl_breath_type.text(), label)
                    self.assertIn(label, analysis.text())
                    self.assertEqual(
                        analysis.toolTip(), STRINGS["analysis_reason_neonatal_dyspnea_candidate"][language],
                    )
            self.assertFalse(window.header._alarm_blink_timer.isActive())
        finally:
            window.close()
            i18n.set_language(previous_language)

    def test_neonatal_waveform_descriptions_are_localized_without_alarm(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            engineering = window._container.engineering_settings
            engineering.save(replace(
                engineering.current, breathing_identification_enabled=True,
                breathing_identification_method="neonatal",
            ))
            start = datetime(2026, 1, 1, tzinfo=timezone.utc)
            path = window._screens["analysis"]._path_tab
            analysis = path._type_lbl
            for reason, breathing_class, confidence in (
                ("neonatal_retraction_candidate", BreathingClass.RETRACTIVE, 0.55),
                ("neonatal_eit_weak_cycles", BreathingClass.UNDETERMINED, 0),
                ("neonatal_eit_pause_then_weak_cycles", BreathingClass.UNDETERMINED, 0),
            ):
                result = BreathingClassificationResult(
                    breathing_class, confidence, start, start + timedelta(seconds=30),
                    NEONATAL_ALGORITHM_VERSION, reason,
                )
                window._show_breathing_result(result)
                for language in LANGUAGES:
                    with self.subTest(reason=reason, language=language):
                        i18n.set_language(language)
                        label = STRINGS[f"analysis_{reason}"][language]
                        self.assertEqual(window.header.lbl_breath_type.text(), label)
                        self.assertIn(label, analysis.text())
                        self.assertEqual(analysis.toolTip(), STRINGS[f"analysis_reason_{reason}"][language])
                        self.assertFalse(window.header._alarm_blink_timer.isActive())
            window._show_breathing_result(BreathingClassificationResult(
                BreathingClass.EUPNEA, 0.7, start, start + timedelta(seconds=30),
                NEONATAL_ALGORITHM_VERSION, "neonatal_rate", (("brief_eit_pauses", 4),),
            ))
            for language in LANGUAGES:
                with self.subTest(brief_pauses_language=language):
                    i18n.set_language(language)
                    self.assertIn(
                        STRINGS["analysis_neonatal_brief_eit_pauses"][language].format(count=4),
                        path._detail_lbl.text(),
                    )
                    self.assertEqual(window.header.lbl_breath_type.text(), STRINGS["analysis_bt_eupnea"][language])
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_breathing_tab_shows_live_global_waveform_and_neonatal_rate(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            container = window._container
            analysis = window._screens["analysis"]
            path = analysis._path_tab
            settings = container.engineering_settings.current
            times = np.arange(1000) / 25
            waveform = np.sin(2 * np.pi * 1.25 * times)
            start = datetime(2026, 1, 1, tzinfo=timezone.utc)
            result = container.breathing_classification.classify(
                waveform, 25, start, start + timedelta(seconds=float(times[-1])),
            )
            window.resize(window.minimumSize())
            window.show()
            window._switch_screen("analysis")
            analysis._switch_tab(0)
            window._breathing_timer.stop()
            window._show_breathing_result(result)
            view = container.monitoring.read_view()
            waves = {**view.waveforms, "global": waveform, "time": times}
            with patch.object(container.monitoring, "read_view", return_value=replace(view, waveforms=waves)):
                analysis._on_paint()
                for language in LANGUAGES:
                    with self.subTest(language=language):
                        i18n.set_language(language)
                        self.app.processEvents()
                        self.assertEqual(path._type_lbl.text(), t("analysis_bt_tachypnea"))
                        self.assertEqual(path._rate_lbl.text(), f"75 {t('wave_rr_unit')}")
                        self.assertEqual(path._waves._hdr_t._tag.text().strip(), t("analysis_global_plethysmogram"))
                        self.assertLessEqual(path._type_card.geometry().bottom(), path._rate_card.geometry().bottom())
                        self.assertLessEqual(path._type_card.geometry().bottom(), path._waves.geometry().top())
                        for label in (path._type_title, path._type_lbl, path._detail_lbl, path._rate_lbl):
                            self.assertLessEqual(label.heightForWidth(label.width()), label.height())

            np.testing.assert_array_equal(path._waves.row_global.canvas._data, waveform)
            self.assertFalse(path.findChildren(QComboBox))
            self.assertIsNone(container.breathing_classification.manual_assessment)

            for key, widget in (
                ("analysis.breathing_waveform", path._waves),
                ("analysis.breathing_rate", path._rate_card),
                ("analysis.classification", path._type_card),
                ("analysis.breathing_tab", analysis._btn_path),
            ):
                with self.subTest(element=key):
                    container.engineering_settings.save(replace(
                        settings, visible_elements=tuple(
                            element for element in settings.visible_elements if element != key
                        ),
                    ))
                    self.assertTrue(widget.isHidden())
                    if key == "analysis.breathing_tab":
                        self.assertIs(analysis._stack.currentWidget(), analysis._global_tab)
                    container.engineering_settings.save(settings)
                    self.assertFalse(widget.isHidden())
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_breathing_class_changes_only_after_three_new_matching_results(self):
        window = MainWindow()
        previous_language = i18n.lang
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        try:
            monitoring = SimpleNamespace(
                is_running=True, read_only=False, breathing_signal_revision=0,
            )
            header = window.header.lbl_breath_type
            alarm = window.header.btn_alarm
            blink_timer = window.header._alarm_blink_timer
            analysis = window._screens["analysis"]._path_tab._type_lbl
            expected_eupnea = i18n.t("analysis_bt_eupnea")
            expected_gasping = i18n.t("analysis_bt_gasping")
            sequence = (
                (BreathingClass.EUPNEA, expected_eupnea),
                (BreathingClass.GASPING, expected_eupnea),
                (BreathingClass.EUPNEA, expected_eupnea),
                (BreathingClass.GASPING, expected_eupnea),
                (BreathingClass.GASPING, expected_eupnea),
                (BreathingClass.GASPING, expected_gasping),
            )
            window.resize(window.minimumSize())
            window.show()
            idle_alarm_style = alarm.styleSheet()
            engineering = window._container.engineering_settings
            engineering.save(replace(engineering.current, breathing_identification_enabled=True))
            window._breathing_timer.stop()
            with patch.object(window._container, "monitoring", monitoring):
                for index, (breathing_class, expected_label) in enumerate(sequence):
                    end = start + timedelta(seconds=30 + index)
                    signal = (np.ones(750), 25.0, start, end)
                    monitoring.read_breathing_signal = lambda *, contiguous=False: signal
                    future = Future()
                    future.set_result(BreathingClassificationResult(
                        breathing_class, 0.8, start, end, "test",
                    ))
                    with patch.object(window._breathing_executor, "submit", return_value=future) as submit:
                        window._update_breathing_result()
                        window._poll_breathing_result()
                        window._update_breathing_result()
                        self.assertEqual(submit.call_count, 1)
                    self.assertEqual(header.text(), expected_label)
                    self.assertIn(expected_label, analysis.text())
                    self.assertEqual(blink_timer.isActive(), expected_label == expected_gasping)

                self.assertIn(C["alarm"], header.styleSheet())
                self.assertEqual(alarm.styleSheet(), idle_alarm_style)
                window._show_counter_alarms(True, False)
                bright_style = header.styleSheet()
                self.assertEqual(alarm.styleSheet(), bright_style)

                blink = QSignalSpy(blink_timer.timeout)
                self.assertTrue(blink.wait(2500))
                self.assertNotEqual(header.styleSheet(), bright_style)
                self.assertEqual(header.styleSheet(), alarm.styleSheet())
                self.assertTrue(blink.wait(2500))
                self.assertEqual(header.styleSheet(), bright_style)

                for language in LANGUAGES:
                    with self.subTest(language=language):
                        i18n.set_language(language)
                        self.app.processEvents()
                        self.assertEqual(header.text(), i18n.t("analysis_bt_gasping"))
                        self.assertLessEqual(header.heightForWidth(header.width()), header.height())

                window._show_counter_alarms(False, False)
                self.assertTrue(blink_timer.isActive())
                engineering = window._container.engineering_settings
                settings = engineering.current
                engineering.save(replace(settings, visible_elements=tuple(
                    element for element in settings.visible_elements
                    if element != "main.breathing_type"
                )))
                self.assertTrue(header.isHidden())
                self.assertFalse(blink_timer.isActive())
                engineering.save(settings)
                self.assertTrue(blink_timer.isActive())

                monitoring.is_running = False
                monitoring.read_breathing_signal = lambda *, contiguous=False: None
                window._update_breathing_result()
                self.assertEqual(header.text(), i18n.t("analysis_bt_undetermined"))
                self.assertFalse(blink_timer.isActive())
        finally:
            window.close()
            i18n.set_language(previous_language)

    def test_slow_breathing_classification_does_not_block_or_reappear_after_stop(self):
        window = MainWindow()
        entered, release = Event(), Event()
        try:
            container = window._container
            service = container.breathing_classification
            engineering = container.engineering_settings
            engineering.save(replace(engineering.current, breathing_identification_enabled=True))
            container.monitoring.replace_source(
                SimulationDataSource(seed=19, playback_speed=100.0),
                AcquisitionSettings(),
            )
            container.monitoring.prime(800)
            classify = service.classify

            def delayed_classification(*args):
                entered.set()
                if not release.wait(timeout=5):
                    raise TimeoutError("classification test was not released")
                return classify(*args)

            with patch.object(service, "classify", side_effect=delayed_classification) as delayed:
                window._breathing_timer.timeout.emit()
                self.assertTrue(entered.wait(timeout=2))
                heartbeat = []
                QTimer.singleShot(0, lambda: heartbeat.append(release.is_set()))
                self.app.processEvents()
                self.assertEqual(heartbeat, [False])
                window._breathing_timer.timeout.emit()
                self.assertEqual(delayed.call_count, 1)

                container.monitoring.stop()
                window._breathing_timer.timeout.emit()
                release.set()
                for _ in range(100):
                    if window._breathing_job is None:
                        break
                    QTest.qWait(20)
                self.assertIsNone(window._breathing_job)
                self.assertEqual(
                    window.header.lbl_breath_type.text(), i18n.t("analysis_bt_undetermined")
                )
        finally:
            release.set()
            window.close()

    def test_engineering_switch_pauses_breathing_identification_and_discards_pending_result(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            engineering = window._container.engineering_settings
            system = window._screens["system"]
            path = window._screens["analysis"]._path_tab
            check = system._breathing_identification_check
            header = window.header.lbl_breath_type
            window.resize(window.minimumSize())
            window.show()
            window._switch_screen("system")
            system._tabs.setCurrentWidget(system._engineering_tab)
            self.assertTrue(check.isChecked())
            QTest.mouseClick(check, Qt.LeftButton, pos=QPoint(28, check.height() // 2))
            QTest.mouseClick(system._engineering_apply, Qt.LeftButton)
            self.assertFalse(check.isChecked())
            self.assertTrue(header.isHidden())
            self.assertFalse(window._breathing_timer.isActive())
            self.assertFalse(path._waves.isHidden())

            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    self.app.processEvents()
                    self.assertEqual(check.text(), i18n.t("sys_element_system_breathing_identification"))
                    self.assertEqual(path._type_lbl.text(), i18n.t("analysis_breathing_identification_disabled"))
                    self.assertGreaterEqual(check.width(), check.sizeHint().width())
                    self.assertGreaterEqual(check.height(), 44)

            start = datetime(2026, 1, 1, tzinfo=timezone.utc)
            end = start + timedelta(seconds=30)
            signal = (np.ones(750), 25.0, start, end)
            future = Future()
            with (
                patch.object(window._container.monitoring, "read_breathing_signal", return_value=signal) as read,
                patch.object(window._breathing_executor, "submit", return_value=future) as submit,
            ):
                window._update_breathing_result()
                read.assert_not_called()
                QTest.mouseClick(check, Qt.LeftButton, pos=QPoint(28, check.height() // 2))
                QTest.mouseClick(system._engineering_apply, Qt.LeftButton)
                self.assertTrue(engineering.current.breathing_identification_enabled)
                self.assertFalse(header.isHidden())
                self.assertFalse(path._waves.isHidden())
                submit.assert_called_once()

                QTest.mouseClick(check, Qt.LeftButton, pos=QPoint(28, check.height() // 2))
                QTest.mouseClick(system._engineering_apply, Qt.LeftButton)
                self.assertFalse(engineering.current.breathing_identification_enabled)
                self.assertTrue(header.isHidden())
                self.assertFalse(window._breathing_timer.isActive())
                self.assertFalse(path._waves.isHidden())
                future.set_result(BreathingClassificationResult(
                    BreathingClass.GASPING, 0.8, start, end, "test",
                ))
                window._poll_breathing_result()
                self.assertIsNone(window._breathing_result)
                self.assertFalse(window.header._alarm_blink_timer.isActive())
                submit.assert_called_once()
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_navigation_order_matches_specification_with_existing_touch_targets(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            i18n.set_language("ru")
            window.resize(1280, 768)
            window.show()
            self.app.processEvents()
            self.assertEqual(window.minimumWidth(), 1280)
            self.assertEqual(window.minimumHeight(), 768)
            expected = (
                "main", "patient", "analysis", "trends", "eit_settings", "service",
                "system", "export", "reports", "debug", "express_monitoring", "peep",
            )
            self.assertEqual(set(window._screens), set(expected))
            layout = window._nav._scroll.widget().layout()
            self.assertEqual(layout.count(), len(expected))
            self.assertEqual(
                tuple(layout.itemAt(index).widget() for index in range(layout.count())),
                tuple(window._nav._item_frames[key] for key in expected),
            )
            for language in LANGUAGES:
                i18n.set_language(language)
                for key, button in window._nav._buttons.items():
                    with self.subTest(language=language, screen=key):
                        window._nav.set_active(key)
                        self.app.processEvents()
                        self.assertGreaterEqual(button.minimumHeight(), 44)
                        option = QStyleOptionButton()
                        button.initStyleOption(option)
                        area = button.style().subElementRect(QStyle.SE_PushButtonContents, option, button)
                        title = button.fontMetrics().size(Qt.TextShowMnemonic, button.text())
                        self.assertEqual(button.icon().isNull(), key == "peep")
                        icon_width = 0 if button.icon().isNull() else option.iconSize.width() + 4
                        self.assertGreaterEqual(area.width(), title.width() + icon_width)
                        self.assertGreaterEqual(area.height(), title.height() - 2)
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_status_bar_uses_an_infant_pictogram_in_live_mode(self):
        previous_language = i18n.lang
        window = MainWindow()
        try:
            window.resize(1280, 768)
            window.show()
            header = window.header
            badge = header.lbl_mode
            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    self.assertEqual(badge.text(), "")
                    self.assertFalse(badge.pixmap().isNull())
                    icon = badge.pixmap().toImage()
                    self.assertEqual(
                        icon.pixelColor(icon.width() // 2, icon.height() * 2 // 3).name(),
                        "#40c4ff",
                    )
                    self.assertEqual(badge.accessibleName(), t("hdr_live"))

                    header.set_playback_mode(True)
                    self.app.processEvents()
                    self.assertEqual(badge.text(), t("hdr_playback"))
                    self.assertGreaterEqual(badge.width(), badge.sizeHint().width())
                    header.set_playback_mode(False)

            engineering = window._screens["system"]
            engineering._element_visibility_checks["main.live_mode_icon"].setChecked(False)
            engineering._engineering_apply.click()
            self.assertTrue(badge.isHidden())
            self.assertTrue(header._mode_separator.isHidden())
            header.set_playback_mode(True)
            self.assertFalse(badge.isHidden())
            self.assertEqual(badge.text(), t("hdr_playback"))
        finally:
            window.close()
            i18n.set_language(previous_language)

    def test_express_monitoring_is_large_live_view_with_engineering_visibility(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            express = window._screens["express_monitoring"]
            self.assertGreaterEqual(express.lung_viz.minimumWidth(), 360)
            self.assertIn("font-size:46px", express.metric_rr.value.styleSheet())
            self.assertFalse(express.plethysmogram.row_global.canvas.isHidden())

            window._switch_screen("express_monitoring")
            window.show()
            cards = (
                express.metric_rr, express.metric_tvi, express.metric_mvi,
                express.metric_vd, express.metric_lr, express.metric_rl,
            )
            for language in LANGUAGES:
                i18n.set_language(language)
                for width, height in ((1280, 768), (1512, 982)):
                    with self.subTest(language=language, width=width, height=height):
                        window.resize(width, height)
                        self.app.processEvents()
                        lung = express._lung_panel.geometry()
                        plot = express._plethysmogram_panel.geometry()
                        metrics = express._metrics_panel.geometry()
                        self.assertLess(lung.bottom(), plot.top())
                        self.assertLess(max(lung.right(), plot.right()), metrics.left())
                        self.assertEqual(lung.top(), metrics.top())
                        self.assertEqual(plot.bottom(), metrics.bottom())
                        self.assertIn("V/D", express.metric_vd.title.text())
                        self.assertIn("L/R", express.metric_lr.title.text())

                        previous_bottom = -1
                        for card in cards:
                            self.assertTrue(card.isVisible())
                            self.assertEqual(card.x(), 0)
                            self.assertEqual(card.width(), metrics.width())
                            self.assertGreater(card.y(), previous_bottom)
                            self.assertGreaterEqual(
                                card.title.height(), card.title.heightForWidth(card.title.width()),
                            )
                            previous_bottom = card.geometry().bottom()
                        self.assertEqual(previous_bottom, metrics.height() - 1)

            current = window._container.engineering_settings.current
            window._container.engineering_settings.save(replace(
                current,
                visible_elements=tuple(
                    element for element in current.visible_elements
                    if element not in {
                        "express_monitoring.lung_map",
                        "express_monitoring.metrics",
                    }
                ),
            ))
            self.app.processEvents()
            self.assertTrue(express._lung_panel.isHidden())
            self.assertTrue(express._metrics_panel.isHidden())
            self.assertFalse(express._plethysmogram_panel.isHidden())
        finally:
            window.close()
            i18n.set_language(previous_language)

    def test_active_navigation_item_has_a_visible_surround(self):
        window = MainWindow()
        try:
            window._switch_screen("trends")
            self.app.processEvents()

            active_frame = window._nav._item_frames["trends"]
            self.assertTrue(active_frame.property("active"))
            self.assertIn(
                "background-color: #0b4f91",
                active_frame.styleSheet(),
            )
            self.assertIn("border-left: none", active_frame.styleSheet())
            self.assertIn(
                "background-color: #0b4f91",
                window._screen_surround.styleSheet(),
            )
            self.assertIn("border: 2px solid #2196f3", window._screen_surround.styleSheet())
            self.assertIn("border-right: none", window._screen_surround.styleSheet())
            left_layout = window.header.parentWidget().layout()
            self.assertGreater(
                left_layout.indexOf(window._screen_surround),
                left_layout.indexOf(window.header),
            )
            self.assertFalse(window._nav._item_frames["main"].property("active"))
        finally:
            window.close()

    def test_main_lung_visualization_fills_window_and_restores(self):
        window = MainWindow()
        try:
            window.show()
            self.app.processEvents()
            main = window._screens["main"]
            visualization = main.left.lung_viz
            source_parent = visualization.parentWidget()
            source_layout = source_parent.layout()
            source_index = source_layout.indexOf(visualization)

            QTest.mouseClick(visualization, Qt.LeftButton)
            self.app.processEvents()

            dialog = main._lung_fullscreen_dialog
            self.assertIsNotNone(dialog)
            self.assertFalse(dialog.isFullScreen())
            self.assertEqual(dialog.geometry(), window.geometry())
            self.assertIs(visualization.parentWidget(), dialog)
            self.assertGreaterEqual(dialog.close_button.width(), 48)
            self.assertEqual(dialog.close_button.text(), "×")

            dialog.close_button.click()
            self.app.processEvents()

            self.assertIsNone(main._lung_fullscreen_dialog)
            self.assertIs(visualization.parentWidget(), source_parent)
            self.assertEqual(source_layout.indexOf(visualization), source_index)
        finally:
            window.close()

    def test_eit_presentation_settings_apply_without_restart(self):
        window = MainWindow()
        try:
            window._switch_screen("eit_settings")
            screen = window._screens["eit_settings"]
            screen._background_color.set_value("#123456")
            screen._trend_presentation.set_value("lines")
            screen._waveform_fill._btn_b.click()
            screen._btn_save.click()
            self.app.processEvents()

            self.assertEqual(window._application_background_color, "#123456")
            self.assertIn("background-color: #123456", window.styleSheet())
            self.assertIn(
                "background-color:#123456",
                window._screens["patient"].styleSheet(),
            )
            self.assertEqual(window._screens["trends"]._trend_chart_mode, "lines")
            self.assertFalse(window._screens["trends"]._waveform_fill_enabled)
            self.assertFalse(window._screens["main"].waves._fill_enabled)

            service = window._container.engineering_settings
            hidden_keys = {
                "eit_settings.trend_chart_mode", "eit_settings.background_color",
                "eit_settings.waveform_fill",
            }
            service.save(replace(
                service.current,
                visible_elements=tuple(
                    element for element in service.current.visible_elements
                    if element not in hidden_keys
                ),
            ))
            self.assertTrue(screen._trend_presentation.isHidden())
            self.assertTrue(screen._background_color.isHidden())
            self.assertTrue(screen._waveform_fill.isHidden())
            self.assertTrue(screen._presentation_group.isHidden())
        finally:
            window.close()

    def test_eit_patient_tilt_applies_to_reconstruction_and_can_be_hidden(self):
        window = MainWindow()
        try:
            window.resize(1280, 768)
            window.show()
            window._switch_screen("eit_settings")
            settings = window._screens["eit_settings"]
            tilt = settings._patient_tilt
            main_map = window._screens["main"].left.lung_viz
            express_map = window._screens["express_monitoring"].lung_viz
            analysis_map = window._screens["analysis"]._global_tab._left.lung_viz
            peep_map = window._screens["peep"]._tab.map_widget
            rvd_map = window._screens["peep"]._rvd_tab._map
            contact_diagram = window._screens["debug"]._diagram
            self.assertEqual(tilt.spin.value(), 0)
            for _ in range(10):
                tilt._increase.click()
            self.assertEqual(tilt.spin.value(), 10)
            self.assertEqual(main_map._patient_tilt_degrees, 0)
            settings._btn_save.click()
            self.assertEqual(window._container.eit_settings.current.patient_tilt_degrees, 10)
            for widget in (main_map, express_map, analysis_map, peep_map, rvd_map, contact_diagram):
                self.assertEqual(widget._patient_tilt_degrees, 10)

            engineering = window._screens["system"]
            engineering._element_visibility_checks["eit_settings.patient_tilt"].setChecked(False)
            engineering._engineering_apply.click()
            self.assertTrue(tilt.isHidden())
            self.assertEqual(window._container.eit_settings.current.patient_tilt_degrees, 10)
        finally:
            window.close()

    def test_engineering_visibility_settings_apply_to_navigation_and_main_screen(self):
        window = MainWindow()
        try:
            current = window._container.engineering_settings.current
            window._container.engineering_settings.save(EngineeringSettings(
                work_modes=current.work_modes,
                roi_count=current.roi_count,
                peak_detection_method=current.peak_detection_method,
                visible_tabs=tuple(
                    tab for tab in current.visible_tabs if tab != "trends"
                ),
                show_main_trends=False,
                show_main_tvi=False,
            ))
            self.app.processEvents()

            main = window._screens["main"]
            self.assertTrue(window._nav._item_frames["trends"].isHidden())
            self.assertFalse(window._nav._buttons["main"].isHidden())
            self.assertFalse(window._nav._buttons["system"].isHidden())
            self.assertTrue(main.left.box_tvi.isHidden())
            self.assertTrue(main.waves.row_global.trend_box.isHidden())
            self.assertTrue(all(
                row.trend_box.isHidden()
                for row in main.waves.rows_l + main.waves.rows_r
            ))
        finally:
            window.close()

    def test_hidden_engineering_menu_keeps_engineering_settings_active(self):
        with patch.dict(os.environ, {"EIT_SHOW_ENGINEERING_MENU": "0"}):
            window = MainWindow()
        try:
            window._switch_screen("system")
            window.show()
            system = window._screens["system"]
            tabs = system._tabs
            engineering_index = tabs.indexOf(system._engineering_tab)
            self.assertFalse(tabs.isTabVisible(engineering_index))
            self.assertTrue(system._info_tab.isVisible())

            engineering = window._container.engineering_settings
            initial = engineering.current
            settings = replace(
                initial,
                visible_elements=tuple(
                    element for element in initial.visible_elements
                    if element not in {"main.global_waveform", "system.information"}
                ),
            )
            engineering.save(settings)
            self.app.processEvents()

            self.assertEqual(engineering.current, settings)
            self.assertTrue(window._screens["main"].waves.row_global.isHidden())
            self.assertFalse(system._info_tab.isVisible())
            self.assertFalse(tabs.isTabVisible(engineering_index))
            self.assertFalse(system._engineering_tab.isVisible())

            self.assertIs(tabs.currentWidget(), system._requirements_tab)
            engineering.save(initial)
            self.app.processEvents()
            self.assertTrue(tabs.isTabVisible(tabs.indexOf(system._info_tab)))
            tabs.setCurrentWidget(system._info_tab)
            self.assertTrue(system._info_tab.isVisible())
            self.assertFalse(tabs.isTabVisible(engineering_index))
        finally:
            window.close()

    def test_trend_roi_charts_follow_engineering_roi_count(self):
        window = MainWindow()
        try:
            service = window._container.engineering_settings
            trends = window._screens["trends"]

            service.save(replace(service.current, roi_count=4))
            self.app.processEvents()
            regional_codes = {
                code for _label, code, _unit in trends.tab_regional.metrics
            }
            self.assertEqual(len(trends.tab_regional.metrics), 10)
            self.assertEqual(len(trends.tab_all.metrics), 18)
            self.assertIn("roi_4_tvi_au", regional_codes)
            self.assertIn("roi_4_percent", regional_codes)
            self.assertNotIn("roi_5_tvi_au", regional_codes)

            service.save(replace(service.current, roi_count=20))
            self.app.processEvents()
            regional_codes = {
                code for _label, code, _unit in trends.tab_regional.metrics
            }
            self.assertEqual(len(trends.tab_regional.metrics), 42)
            self.assertEqual(len(trends.tab_all.metrics), 50)
            self.assertIn("roi_20_tvi_au", regional_codes)
            self.assertIn("roi_20_percent", regional_codes)
        finally:
            window.close()

    def test_trend_tab_shows_matching_numeric_table_and_charts(self):
        window = MainWindow()
        try:
            tab = window._screens["trends"].tab_global
            times = np.asarray([0.0, 15.0, 30.0])
            values = {
                code: np.asarray([index + 0.125, np.nan, index + 2.5])
                for index, (_label, code, _unit) in enumerate(tab.metrics)
            }
            tab.refresh({
                "metrics": values,
                "time": times,
                "axis_range": (0.0, 30.0),
            })

            self.assertEqual(tab.layout().stretch(0), tab.layout().stretch(2))
            self.assertEqual(tab.table.rowCount(), len(tab.metrics))
            self.assertEqual(tab.table.columnCount(), 3)
            self.assertEqual(tab.table.horizontalHeaderItem(1).text(), "15с")
            self.assertEqual(tab.table.item(0, 0).text(), "0")
            self.assertEqual(tab.table.item(0, 0).data(Qt.UserRole), 0.125)
            self.assertEqual(tab.table.item(0, 1).text(), "—")
            self.assertEqual(tab.table.item(0, 2).data(Qt.UserRole), 2.5)
            self.assertGreater(
                tab.table.horizontalHeader().font().pixelSize(),
                tab.table.font().pixelSize(),
            )
            self.assertGreater(
                tab.table.verticalHeader().font().pixelSize(),
                tab.table.font().pixelSize(),
            )
            self.assertGreaterEqual(tab.table.verticalHeader().minimumWidth(), 190)
            self.assertGreaterEqual(tab.table.horizontalHeader().minimumHeight(), 48)
            self.assertEqual(tab.table_panel.objectName(), "trend_table_panel")
            for color_key in ("bg_table", "bg_table_alt", "bg_table_header"):
                self.assertIn(C[color_key], tab.table.styleSheet())
            self.assertIn(C["bg_table"], tab.table_panel.styleSheet())
            rgb_sum = lambda color: sum(
                int(color[index:index + 2], 16) for index in (1, 3, 5)
            )
            self.assertGreater(rgb_sum(C["bg_table"]), rgb_sum(C["bg_main"]))
            np.testing.assert_allclose(
                tab.wave._data[0], values[tab.metrics[0][1]], equal_nan=True
            )
        finally:
            window.close()

    def test_respiratory_rate_labels_follow_interface_language(self):
        previous_language = i18n.lang
        window = MainWindow()
        try:
            main = window._screens["main"].left.box_rr
            express = window._screens["express_monitoring"].metric_rr
            analysis = window._screens["analysis"]._global_tab
            system = window._screens["system"]
            trends = window._screens["trends"]
            reference = next(
                code_label for key, _, _, code_label, _ in system._reference_rows
                if key == "wave_rr_short"
            )
            for language, short_name, unit in (
                ("en", "RR", "br/min"),
                ("zh", "呼吸率", "次/分"),
                ("vi", "NT", "lần/phút"),
                ("ru", "ЧД", "вд/мин"),
            ):
                with self.subTest(language=language):
                    i18n.set_language(language)
                    for label in (
                        main._lbl_title,
                        analysis._left.bx_rr.title,
                        analysis._waves.row_global._lbl_rr_title,
                        system._trend_visibility_checks["rr_bpm"],
                        system._aeration_visibility_checks["rr_bpm"],
                        reference,
                    ):
                        self.assertEqual(label.text(), short_name)
                    self.assertEqual(main._lbl_unit.text(), unit)
                    self.assertEqual(express.unit.text(), unit)
                    if language == "ru":
                        self.assertEqual(express.title.text(), short_name)
                        self.assertEqual(
                            system._element_visibility_checks["main.respiratory_rate"].text(),
                            short_name,
                        )
                    for tab in (trends.tab_global, trends.tab_all):
                        index = next(
                            i for i, (_, code, _) in enumerate(tab.metrics) if code == "rr_bpm"
                        )
                        caption = f"{short_name}, {unit}"
                        self.assertEqual(tab.table.verticalHeaderItem(index).text(), short_name)
                        self.assertEqual(tab.wave._channels[index][0], caption)
        finally:
            window.close()
            i18n.set_language(previous_language)

    def test_trend_table_arrows_pause_and_resume_latest_column_following(self):
        window = MainWindow()
        try:
            trends = window._screens["trends"]
            trends._timer.stop()
            window.resize(1280, 800)
            window._switch_screen("trends")
            window.show()
            self.app.processEvents()

            tab = trends.tab_global
            times = np.arange(0.0, 15.0 * 40, 15.0)
            values = {
                code: np.arange(times.size, dtype=float) + index
                for index, (_label, code, _unit) in enumerate(tab.metrics)
            }
            tab.refresh({
                "metrics": values,
                "time": times,
                "axis_range": (0.0, float(times[-1])),
            })
            QTest.qWait(20)
            self.app.processEvents()

            scrollbar = tab.table.horizontalScrollBar()
            self.assertGreater(scrollbar.maximum(), 0)
            self.assertEqual(scrollbar.value(), scrollbar.maximum())
            self.assertTrue(tab.table.follow_latest)
            self.assertGreaterEqual(tab.table_previous_button.width(), 64)
            self.assertGreaterEqual(tab.table_previous_button.height(), 48)
            self.assertTrue(tab.table_previous_button.isEnabled())
            self.assertFalse(tab.table_next_button.isEnabled())

            QTest.mouseClick(tab.table_previous_button, Qt.LeftButton)
            self.app.processEvents()
            history_position = scrollbar.value()
            self.assertLess(history_position, scrollbar.maximum())
            self.assertFalse(tab.table.follow_latest)
            self.assertEqual(tab.table_follow_label.text(), "Просмотр истории")

            extended_times = np.append(times, times[-1] + 15.0)
            extended_values = {
                code: np.append(series, series[-1] + 1.0)
                for code, series in values.items()
            }
            tab.refresh({
                "metrics": extended_values,
                "time": extended_times,
                "axis_range": (0.0, float(extended_times[-1])),
            })
            QTest.qWait(20)
            self.app.processEvents()
            self.assertEqual(scrollbar.value(), history_position)
            self.assertLess(scrollbar.value(), scrollbar.maximum())

            for _ in range(tab.table.columnCount() + 1):
                if not tab.table_next_button.isEnabled():
                    break
                QTest.mouseClick(tab.table_next_button, Qt.LeftButton)
                self.app.processEvents()
            self.assertEqual(scrollbar.value(), scrollbar.maximum())
            self.assertTrue(tab.table.follow_latest)
            self.assertEqual(tab.table_follow_label.text(), "Последние данные")

            newest_times = np.append(extended_times, extended_times[-1] + 15.0)
            newest_values = {
                code: np.append(series, series[-1] + 1.0)
                for code, series in extended_values.items()
            }
            tab.refresh({
                "metrics": newest_values,
                "time": newest_times,
                "axis_range": (0.0, float(newest_times[-1])),
            })
            QTest.qWait(20)
            self.app.processEvents()
            self.assertEqual(scrollbar.value(), scrollbar.maximum())
        finally:
            window.close()

    def test_engineering_element_visibility_applies_across_screens(self):
        window = MainWindow()
        try:
            current = window._container.engineering_settings.current
            hidden = {
                "main.rl",
                "main.mvi",
                "main.respiratory_rate",
                "main.velocity",
                "main.global_waveform",
                "patient.history",
                "trends.period",
                "analysis.lung_map",
                "peep.map",
                "eit_settings.visualization",
                "reports.preview",
                "export.summary",
                "service.filters",
                "system.information",
                "debug.chart",
            }
            window._container.engineering_settings.save(EngineeringSettings(
                work_modes=current.work_modes,
                roi_count=current.roi_count,
                peak_detection_method=current.peak_detection_method,
                visible_tabs=current.visible_tabs,
                visible_elements=tuple(
                    element for element in ALL_INTERFACE_ELEMENTS if element not in hidden
                ),
            ))
            self.app.processEvents()

            self.assertTrue(window._screens["main"].left.box_lr.isHidden())
            self.assertTrue(window._screens["main"].left.box_mvi.isHidden())
            self.assertTrue(window._screens["main"].left.box_rr.isHidden())
            self.assertTrue(window._screens["main"].waves.row_global.rr_box.isHidden())
            self.assertTrue(window._screens["main"].waves.row_global.isHidden())
            self.assertTrue(window._screens["main"].waves.row_velocity.isHidden())
            self.assertTrue(window._screens["patient"]._box_history.isHidden())
            self.assertTrue(window._screens["trends"]._selector.isHidden())
            analysis = window._screens["analysis"]
            self.assertTrue(analysis._global_tab._left.lung_viz.isHidden())
            self.assertFalse(analysis._reg_tab.findChildren(LungVizWidget))
            peep = window._screens["peep"]._tab
            self.assertTrue(peep.map_panel.isHidden())
            self.assertTrue(peep.legend.isHidden())
            self.assertTrue(window._screens["eit_settings"]._grp_color.isHidden())
            self.assertTrue(window._screens["reports"]._box_preview.isHidden())
            self.assertTrue(window._screens["export"]._privacy.isHidden())
            self.assertTrue(window._screens["service"]._combo_filter.isHidden())
            self.assertFalse(window._screens["system"]._tabs.isTabVisible(0))
            self.assertTrue(window._screens["debug"]._chart.isHidden())

            engineering = window._container.engineering_settings
            engineering.save(replace(
                engineering.current,
                visible_elements=tuple(
                    element for element in ALL_INTERFACE_ELEMENTS if element != "peep.legend"
                ),
            ))
            self.app.processEvents()
            self.assertFalse(peep.map_panel.isHidden())
            self.assertTrue(peep.legend.isHidden())
        finally:
            window.close()

    def test_cov_hom_visibility_switch_controls_the_marker_and_legend(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            engineering = window._screens["system"]
            checkbox = engineering._element_visibility_checks["peep.cov_hom"]
            peep = window._screens["peep"]._tab
            swatch, label = peep._legend_items["peep_legend_cov_hom"]
            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    self.assertEqual(label.text(), STRINGS["peep_legend_cov_hom"][language])
                    self.assertEqual(checkbox.text(), STRINGS["sys_element_peep_cov_hom"][language])

            self.assertTrue(checkbox.isChecked())
            checkbox.click()
            engineering._engineering_apply.click()
            self.assertTrue(swatch.isHidden())
            self.assertTrue(label.isHidden())
            self.assertFalse(peep.map_widget._cov_hom_visible)
            self.assertFalse(peep.map_panel.isHidden())
            self.assertFalse(peep.legend.isHidden())

            checkbox.click()
            engineering._engineering_apply.click()
            self.assertFalse(swatch.isHidden())
            self.assertFalse(label.isHidden())
            self.assertTrue(peep.map_widget._cov_hom_visible)
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_peep_uses_the_same_lung_widget_and_section_profile_as_monitoring(self):
        window = MainWindow()
        try:
            settings = window._container.engineering_settings
            profile = geometry_profile("infant_ellipse")
            settings.save(replace(settings.current, section_profile=profile))
            window._switch_screen("peep")
            main_map = window._screens["main"].left.lung_viz
            analysis_map = window._screens["analysis"]._global_tab._left.lung_viz
            tab = window._screens["peep"]._tab
            peep_map = tab.map_widget
            for other_map in (main_map, analysis_map):
                self.assertIs(type(peep_map), type(other_map))
                self.assertEqual(other_map._section_profile, profile)
            self.assertEqual(peep_map._section_profile, profile)
            self.assertEqual(tab.findChildren(type(peep_map)), [peep_map])
            self.assertFalse(peep_map.isHidden())
            self.assertCountEqual(
                tab.findChildren(QPushButton), [tab.btn_start, tab.btn_event]
            )
            self.assertFalse(tab.legend.isHidden())

            engineering = window._screens["system"]
            self.assertNotIn("peep.reconstruction", engineering._element_visibility_checks)
            checkbox = engineering._element_visibility_checks["peep.map"]
            checkbox.setChecked(False)
            engineering._engineering_apply.click()
            self.assertTrue(tab.map_panel.isHidden())
            self.assertTrue(tab.legend.isHidden())
        finally:
            window.close()

    def test_peep_demo_calculates_steps_independently_of_live_data(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            window.resize(1280, 768)
            window.show()
            window._switch_screen("peep")
            peep = window._screens["peep"]
            demo = peep._compliance_tab
            silent_button = peep._tab_buttons[peep._tab]
            demo_button = peep._tab_buttons[demo]
            self.assertIs(peep._stack.currentWidget(), peep._tab)
            QTest.mouseClick(demo_button, Qt.LeftButton)
            self.assertIs(peep._stack.currentWidget(), demo)
            collapse_map, _, dynamic_map = demo._map_widgets
            self.assertTrue(dynamic_map._timer.isActive())

            monitor = window._container.monitoring
            with patch.object(monitor, "read_view", wraps=monitor.read_view) as read_view:
                peep._refresh_tick()
                read_view.assert_not_called()
                self.assertEqual(demo._pressure_value.text(), "14")
                self.assertEqual(demo._titration_plot._crossing, demo._result.crossing)
                card = demo._crossing_card
                self.assertEqual(card._pressure.text(), "14.9")
                self.assertFalse(any("%" in label.text() for label in card.findChildren(QLabel)))
                for _ in range(3):
                    QTest.mouseClick(demo._lower_pressure, Qt.LeftButton)
                self.assertEqual(demo._pressure_value.text(), "8")
                self.assertEqual(demo._collapse_value.text(), "51%")
                self.assertIn("17", demo._legend_values[2].text())
                original_map = collapse_map._images[collapse_map._step]
                original_distribution = demo._distribution_values[0].text()
                QTest.mouseClick(demo._lower_pressure, Qt.LeftButton)
                self.assertEqual(demo._pressure_value.text(), "6")
                self.assertEqual(demo._step_value.text(), "8/8")
                self.assertEqual(demo._collapse_value.text(), "68%")
                self.assertNotEqual(collapse_map._images[collapse_map._step], original_map)
                self.assertNotEqual(demo._distribution_values[0].text(), original_distribution)
                self.assertFalse(demo._lower_pressure.isEnabled())
                QTest.mouseClick(demo._higher_pressure, Qt.LeftButton)
                self.assertEqual(demo._pressure_value.text(), "8")
                QTest.mouseClick(silent_button, Qt.LeftButton)
                self.assertIs(peep._stack.currentWidget(), peep._tab)
                self.assertFalse(dynamic_map._timer.isActive())
                read_view.assert_called()
            QTest.mouseClick(demo_button, Qt.LeftButton)

            scroll = demo.findChild(QScrollArea)
            engineering = window._screens["system"]
            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    self.app.processEvents()
                    self.assertEqual(silent_button.text(), STRINGS["peep_silent_spaces"][language])
                    self.assertEqual(demo_button.text(), STRINGS["peep_pixel_compliance"][language])
                    self.assertEqual(scroll.horizontalScrollBar().maximum(), 0)
                    self.assertEqual(card._title.text(), STRINGS["peep_crossing_title"][language])
                    collapse_card = demo._blocks["peep.demo_collapse_map"]
                    self.assertEqual(card.width(), collapse_card.width())
                    self.assertLess(card.geometry().bottom(), collapse_card.geometry().top())
                    for key in demo._blocks:
                        self.assertTrue(demo._blocks[key].isVisible())
                        label_key = "sys_element_" + key.replace(".", "_")
                        self.assertEqual(
                            engineering._element_visibility_checks[key].text(),
                            STRINGS[label_key][language],
                        )

            checks = engineering._element_visibility_checks
            checks["peep.demo_summary"].click()
            engineering._engineering_apply.click()
            self.assertTrue(card.isHidden())
            self.assertTrue(collapse_card.isVisible())
            checks["peep.demo_pressure"].click()
            engineering._engineering_apply.click()
            self.assertTrue(demo._blocks["peep.demo_pressure"].isHidden())
            self.assertTrue(demo._blocks["peep.demo_impedance"].isVisible())

            checks["peep.compliance_tab"].click()
            engineering._engineering_apply.click()
            self.assertTrue(demo_button.isHidden())
            self.assertIs(peep._stack.currentWidget(), peep._tab)
            checks["peep.compliance_tab"].click()
            checks["peep.silent_spaces_tab"].click()
            engineering._engineering_apply.click()
            self.assertTrue(silent_button.isHidden())
            self.assertIs(peep._stack.currentWidget(), demo)
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_peep_comparison_opens_and_updates_both_steps(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            window.resize(1280, 768)
            window.show()
            window._switch_screen("peep")
            peep = window._screens["peep"]
            tab = peep._compliance_tab
            peep._tab_buttons[tab].click()
            self.assertTrue(tab._comparison_button.isVisible())
            tab._comparison_button.click()
            self.app.processEvents()
            dialog = tab._comparison
            self.assertIsNotNone(dialog)
            self.assertTrue(dialog.isVisible())
            initial_step = tab._step
            self.assertEqual(dialog._steps, [0, initial_step])
            self.assertEqual(dialog._reference_map._step, 0)
            self.assertEqual(dialog._selected_map._step, initial_step)
            self.assertEqual(dialog._dynamic_map._step, initial_step)
            first_change = dialog._change_map._images[0]
            reference_lower, reference_value, reference_higher = dialog._step_controls[0]
            self.assertFalse(reference_higher.isEnabled())
            reference_lower.click()
            self.assertEqual(dialog._steps, [1, initial_step])
            self.assertEqual(reference_value.text(), "PEEP 18")
            self.assertNotEqual(dialog._change_map._images[0], first_change)
            dialog._step_controls[1][0].click()
            self.assertEqual(dialog._steps, [1, initial_step + 1])
            self.assertEqual(dialog._metric_rows[0][2][1].text(), "12")
            dialog._zoom.click()
            for plot in (dialog._aeration_plot, dialog._pressure_plot):
                self.assertEqual(plot._first_step, 1)
                self.assertEqual(plot._last_step, initial_step + 1)
                self.assertEqual(plot._reference_step, 1)
                self.assertEqual(plot._step, initial_step + 1)
                self.assertFalse(plot.grab().isNull())
            dialog._zoom.click()
            self.assertEqual(dialog._aeration_plot._first_step, 0)
            self.assertEqual(dialog._aeration_plot._last_step, len(tab._data.peep_cm_h2o) - 1)

            checks = window._screens["system"]._element_visibility_checks
            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    self.app.processEvents()
                    self.assertEqual(dialog.windowTitle(), STRINGS["peep_compare_title"][language])
                    self.assertEqual(dialog._scroll.horizontalScrollBar().maximum(), 0)
                    for key in ("peep.comparison", *dialog._blocks):
                        label_key = "sys_element_" + key.replace(".", "_")
                        self.assertEqual(checks[key].text(), STRINGS[label_key][language])

            dialog._close_button.click()
            self.assertIsNone(tab._comparison)
            self.assertEqual(tab._step, initial_step)
            checks["peep.compare_change_map"].click()
            window._screens["system"]._engineering_apply.click()
            tab._comparison_button.click()
            self.assertTrue(tab._comparison._blocks["peep.compare_change_map"].isHidden())
            self.assertTrue(tab._comparison._blocks["peep.compare_selected_map"].isVisible())
            tab._comparison.reject()
            checks["peep.comparison"].click()
            window._screens["system"]._engineering_apply.click()
            self.assertTrue(tab._comparison_button.isHidden())
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_peep_eeli_tab_uses_shared_demo_data_and_engineering_visibility(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            window.resize(1280, 768)
            window.show()
            window._switch_screen("peep")
            peep = window._screens["peep"]
            tab = peep._eeli_tab
            button = peep._tab_buttons[tab]
            self.assertEqual(peep._stack.indexOf(tab), 3)
            self.assertIs(tab._data, peep._compliance_tab._data)
            self.assertAlmostEqual(tab._result.crossing[0], 16.19724440)
            card = tab._crossing_card
            self.assertEqual(card._pressure.text(), "16.2")
            self.assertFalse(any("%" in label.text() for label in card.findChildren(QLabel)))
            for plot in (tab._impedance_plot, tab._pressure_plot):
                peer = (peep._compliance_tab._impedance_plot if plot is tab._impedance_plot
                        else peep._compliance_tab._pressure_plot)
                np.testing.assert_array_equal(plot._waveform, peer._waveform)
            QTest.mouseClick(button, Qt.LeftButton)
            self.assertIs(peep._stack.currentWidget(), tab)
            self.assertEqual(tab._data.peep_cm_h2o[tab._step], 16)
            QTest.mouseClick(tab._lower_pressure, Qt.LeftButton)
            self.assertEqual(tab._data.peep_cm_h2o[tab._step], 14)
            self.assertEqual(tab._pressure.text(), "14")
            self.assertEqual(tab._step_value.text(), "4/8")
            for plot in (tab._plot, tab._impedance_plot, tab._pressure_plot):
                self.assertEqual(plot._step, tab._step)

            checks = window._screens["system"]._element_visibility_checks
            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    self.app.processEvents()
                    self.assertEqual(button.text(), STRINGS["peep_eeli_tab"][language])
                    self.assertEqual(tab.findChild(QScrollArea).horizontalScrollBar().maximum(), 0)
                    self.assertEqual(card._title.text(), STRINGS["peep_crossing_title"][language])
                    self.assertGreater(card.x(), tab._charts.geometry().right())
                    self.assertLess(tab._blocks["peep.eeli_metrics"].geometry().bottom(), card.y())
                    panels = [tab._blocks[key].geometry() for key in
                              ("peep.eeli_curves", "peep.eeli_impedance", "peep.eeli_pressure")]
                    for upper, lower in zip(panels, panels[1:]):
                        self.assertEqual(upper.width(), lower.width())
                        self.assertLess(upper.bottom(), lower.top())
                    self.assertGreaterEqual(
                        tab._pressure.width(),
                        tab._pressure.fontMetrics().horizontalAdvance(tab._pressure.text()),
                    )
                    for peer in peep._tab_buttons.values():
                        self.assertGreaterEqual(
                            peer.width(), peer.fontMetrics().horizontalAdvance(peer.text()) + 20,
                        )
                    for key in ("peep.eeli_tab", *tab._blocks):
                        label_key = "sys_element_" + key.replace(".", "_")
                        self.assertEqual(checks[key].text(), STRINGS[label_key][language])

            apply = window._screens["system"]._engineering_apply
            for key, block in tab._blocks.items():
                checks[key].click()
                apply.click()
                self.assertTrue(block.isHidden())
            checks["peep.eeli_tab"].click()
            apply.click()
            self.assertTrue(button.isHidden())
            self.assertIs(peep._stack.currentWidget(), peep._tab)
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_peep_rvd_region_selection_and_engineering_visibility(self):
        with patch("app.screens.peep_screen.RVD_MODE", RvdMode.REAL):
            window = MainWindow()
        previous_language = i18n.lang
        try:
            window.resize(1280, 768)
            window.show()
            window._switch_screen("peep")
            peep = window._screens["peep"]
            rvd = peep._rvd_tab
            rvd_button = peep._tab_buttons[rvd]
            QTest.mouseClick(rvd_button, Qt.LeftButton)
            self.assertIs(peep._stack.currentWidget(), rvd)

            monitor = window._container.monitoring
            self.assertIs(peep._rvd_mode, RvdMode.REAL)
            self.assertEqual(rvd._metrics[0].text(), "—")
            result = RvdResult(
                (0.0, 0.5, 1.0), ((0.0, -0.5, 1.0),) * 4,
                (80.0,) * 4, 80.0, 0.0, np.full((2, 2), 80.0),
            )
            with patch.object(monitor, "read_view", wraps=monitor.read_view) as read_view:
                with patch.object(monitor, "read_rvd", return_value=(monitor.section_profile, result)):
                    peep._refresh_tick()
                read_view.assert_not_called()
            self.assertEqual(rvd._metrics[0].text(), "80%")
            self.assertEqual(rvd._metrics[2].text(), "40%")
            self.assertFalse(rvd._map._image.isNull())
            self.assertIs(rvd._curves.result, result)
            self.assertFalse(rvd._curves.grab().isNull())
            QTest.mouseClick(rvd._region_buttons[3], Qt.LeftButton)
            self.assertEqual(rvd._map.selected_region, 3)
            self.assertEqual(rvd._curves.selected_region, 3)
            self.assertTrue(rvd._region_buttons[3].isChecked())
            self.assertFalse(rvd._region_buttons[0].isChecked())

            engineering = window._screens["system"]
            checks = engineering._element_visibility_checks
            scroll = rvd.findChild(QScrollArea)
            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    self.app.processEvents()
                    self.assertEqual(rvd_button.text(), "RVD")
                    self.assertEqual(scroll.horizontalScrollBar().maximum(), 0)
                    for region_button in rvd._region_buttons:
                        self.assertEqual(
                            region_button.size().expandedTo(region_button.sizeHint()),
                            region_button.size(),
                        )
                    for key in rvd._blocks:
                        self.assertTrue(rvd._blocks[key].isVisible())
                        label_key = "sys_element_" + key.replace(".", "_")
                        self.assertEqual(checks[key].text(), STRINGS[label_key][language])

            checks["peep.rvd_map"].click()
            engineering._engineering_apply.click()
            self.assertTrue(rvd._blocks["peep.rvd_map"].isHidden())
            self.assertTrue(rvd._blocks["peep.rvd_curves"].isVisible())
            checks["peep.rvd_tab"].click()
            engineering._engineering_apply.click()
            self.assertTrue(rvd_button.isHidden())
            self.assertIs(peep._stack.currentWidget(), peep._tab)
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_peep_rvd_demo_mode_uses_fixed_delays(self):
        window = MainWindow()
        try:
            window.show()
            window._switch_screen("peep")
            peep = window._screens["peep"]
            rvd = peep._rvd_tab
            self.assertIs(peep._rvd_mode, RvdMode.DEMO)
            with patch.object(window._container.monitoring, "read_rvd") as read_rvd:
                peep._tab_buttons[rvd].click()
                peep._refresh_tick()
                read_rvd.assert_not_called()
            self.assertEqual(rvd._metrics[0].text(), "43%")
        finally:
            window.close()

    def test_global_aeration_sidebar_fits_without_scroll(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            window.resize(window.minimumSize())
            window.show()
            window._switch_screen("analysis")
            analysis = window._screens["analysis"]
            analysis._switch_tab(2)
            panel = analysis._global_tab._left
            self.assertFalse(panel.findChildren(QScrollArea))
            self.assertFalse(panel.findChildren(QComboBox))

            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    analysis._on_paint()
                    self.app.processEvents()
                    self.assertEqual(panel.btn_start.text(), t("btn_start"))
                    for widget in (panel.lung_viz, panel.bx_rr, panel.btn_start, panel.cnt_eit, panel.cnt_es):
                        bounds = QRect(widget.mapTo(panel, QPoint()), widget.size())
                        self.assertTrue(widget.isVisible())
                        self.assertTrue(panel.rect().contains(bounds))

            monitoring = window._container.monitoring
            with patch.object(monitoring, "read_view", wraps=monitoring.read_view) as read_view:
                analysis._on_paint()
                read_view.assert_called_once_with(30.0)
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_graph_display_period_applies_to_main_and_analysis_screens(self):
        window = MainWindow()
        try:
            service = window._container.engineering_settings
            service.save(replace(
                service.current,
                graph_display_period_seconds=90,
                trend_point_mode="breath_cycle",
                trend_downsampling_mode="manual_infant",
                trend_chart_mode="lines",
            ))
            self.app.processEvents()

            self.assertEqual(window._screens["main"]._display_window_sec, 90.0)
            self.assertEqual(window._screens["analysis"]._display_window_sec, 90.0)
            self.assertEqual(
                window._screens["trends"]._trend_point_mode, "breath_cycle"
            )
            self.assertEqual(
                window._screens["trends"]._trend_downsampling_mode,
                "manual_infant",
            )
            self.assertEqual(
                window._screens["trends"]._trend_chart_mode, "lines"
            )
            self.assertTrue(all(
                wave._chart_mode == "lines"
                for wave in window._screens["trends"]._trend_waves()
            ))
        finally:
            window.close()

    def test_engineering_aeration_parameters_are_hidden_everywhere(self):
        window = MainWindow()
        try:
            service = window._container.engineering_settings
            hidden_trends = (
                "tvi_au",
                "mvi_au_per_min",
                "roi_1_percent",
            )
            hidden_globally = (
                "total_percent",
                "eeli_au",
                "right_left_ratio",
            )
            engineering = window._screens["system"]
            for code in hidden_trends:
                engineering._trend_visibility_checks[code].setChecked(False)
            for code in hidden_globally:
                engineering._aeration_visibility_checks[code].setChecked(False)
            engineering._engineering_apply.click()
            self.app.processEvents()
            self.assertEqual(
                service.current.hidden_trend_metrics, hidden_trends
            )
            self.assertEqual(
                service.current.hidden_aeration_metrics, hidden_globally
            )

            main = window._screens["main"]
            self.assertTrue(main.left.box_t.isHidden())
            self.assertTrue(main.left.box_eeli.isHidden())
            self.assertFalse(main.left.box_tvi.isHidden())
            self.assertFalse(main.left.box_mvi.isHidden())
            self.assertTrue(main.left.box_lr.isHidden())
            self.assertTrue(main.waves.row_global.pct_box.isHidden())
            self.assertFalse(main.waves.rows_r[0].pct_box.isHidden())
            self.assertFalse(main.left.box_eili.isHidden())

            express = window._screens["express_monitoring"]
            self.assertFalse(express.metric_vd.isHidden())
            self.assertFalse(express.metric_lr.isHidden())
            self.assertFalse(express.metric_tvi.isHidden())
            self.assertFalse(express.metric_mvi.isHidden())
            self.assertTrue(express.metric_rl.isHidden())

            engineering._aeration_visibility_checks["ventral_dorsal_ratio"].setChecked(False)
            engineering._element_visibility_checks["express_monitoring.left_right_ratio"].setChecked(False)
            engineering._engineering_apply.click()
            self.app.processEvents()
            self.assertTrue(express.metric_vd.isHidden())
            self.assertTrue(express.metric_lr.isHidden())
            engineering._aeration_visibility_checks["ventral_dorsal_ratio"].setChecked(True)
            engineering._element_visibility_checks["express_monitoring.left_right_ratio"].setChecked(True)
            engineering._engineering_apply.click()
            self.app.processEvents()

            analysis = window._screens["analysis"]
            self.assertTrue(analysis._global_tab._left.bx_t.isHidden())
            self.assertTrue(analysis._global_tab._left.bx_lr.isHidden())
            self.assertTrue(analysis._reg_tab.bx_t.isHidden())
            self.assertTrue(analysis._reg_tab.bx_lr.isHidden())
            self.assertFalse(
                analysis._reg_tab._waves._col_r.rois[0].pct_box.isHidden()
            )

            trends = window._screens["trends"]
            for tab in trends._trend_tabs():
                codes = {code for _label, code, _unit in tab.metrics}
                self.assertTrue(
                    codes.isdisjoint(hidden_trends + hidden_globally)
                )
            self.assertEqual(trends.tab_global.table.rowCount(), 4)
            self.assertEqual(trends.tab_regional.table.rowCount(), 17)

            all_global_codes = tuple(
                code for _label, code, _unit in trends.tab_global.metrics
            )
            service.save(replace(
                service.current,
                hidden_trend_metrics=hidden_trends + all_global_codes,
            ))
            self.app.processEvents()
            self.assertEqual(trends.tab_global.metrics, ())
            self.assertFalse(trends.tab_global.empty_label.isHidden())

            service.save(replace(
                service.current,
                hidden_trend_metrics=(),
                hidden_aeration_metrics=(),
            ))
            self.app.processEvents()
            self.assertFalse(main.left.box_tvi.isHidden())
            self.assertFalse(express.metric_tvi.isHidden())
            self.assertFalse(analysis._global_tab._left.bx_lr.isHidden())
            self.assertFalse(main.waves.rows_r[0].pct_box.isHidden())
            self.assertIn(
                "tvi_au",
                {code for _label, code, _unit in trends.tab_global.metrics},
            )
        finally:
            window.close()

    def test_velocity_and_global_aeration_charts_are_vertically_aligned(self):
        waves = WaveformPanel(show_velocity=True, roi_count=8)
        try:
            waves.resize(1200, 760)
            waves.show()
            self.app.processEvents()
            global_canvas = waves.row_global.canvas.geometry()
            velocity_canvas = waves.row_velocity.canvas.geometry()

            self.assertEqual(global_canvas.x(), velocity_canvas.x())
            self.assertEqual(global_canvas.width(), velocity_canvas.width())
            self.assertLessEqual(
                waves.row_global.geometry().bottom(),
                waves.row_velocity.geometry().top(),
            )
        finally:
            waves.close()

    def test_existing_eit_defaults_stay_at_one_belt_and_16_electrodes(self):
        screen = EITSettingsScreen()
        try:
            unit = i18n.t("eit_unit_pcs")
            self.assertEqual(screen._row_belts.spin.text(), f"1 {unit}")
            self.assertEqual(screen._row_electrodes.spin.text(), f"16 {unit}")
        finally:
            screen.close()

    def test_unavailable_metrics_are_rendered_as_dash_without_obstructive_tooltip(self):
        panel = LeftPanel()
        try:
            panel.update_params(MonitoringSnapshot())
            for box in (
                panel.box_t, panel.box_r, panel.box_l, panel.box_lr,
                panel.box_vd, panel.box_tvi, panel.box_eeli, panel.box_eili,
                panel.box_mvi, panel.box_rr,
            ):
                self.assertEqual(box._lbl_val.text(), "—")
                self.assertEqual(box.toolTip(), "")
        finally:
            panel.close()

    def test_main_screen_uses_enlarged_lung_visualization(self):
        panel = LeftPanel()
        try:
            panel.resize(380, 700)
            panel.show()
            self.app.processEvents()
            self.assertGreaterEqual(panel.lung_viz.minimumHeight(), 300)
            self.assertLessEqual(
                panel.lung_viz.geometry().bottom(),
                panel.box_t.parentWidget().geometry().top(),
            )
            self.assertLessEqual(panel.minimumSizeHint().height(), 700)
        finally:
            panel.close()

    def test_main_left_panel_width_and_lung_visualization_are_balanced(self):
        panel = LeftPanel()
        window = None
        try:
            self.assertEqual(MAIN_LEFT_PANEL_WIDTH, 540)
            self.assertLess(MAIN_LEFT_PANEL_WIDTH, 570)
            self.assertEqual(panel.sizeHint().width(), MAIN_LEFT_PANEL_WIDTH)
            self.assertEqual(panel.minimumWidth(), MAIN_LEFT_PANEL_MIN_WIDTH)
            self.assertEqual(panel.maximumWidth(), MAIN_LEFT_PANEL_WIDTH)

            window = MainWindow()
            window.resize(1512, 982)
            window.show()
            self.app.processEvents()
            main = window._screens["main"]
            self.assertEqual(main.left.width(), MAIN_LEFT_PANEL_WIDTH)
            self.assertEqual(
                main.left.lung_viz.height(),
                MAIN_LUNG_VIZ_EXPANDED_HEIGHT,
            )
            self.assertFalse(main.left.geometry().intersects(main.waves.geometry()))

            window.resize(1280, 800)
            self.app.processEvents()
            self.assertGreaterEqual(main.left.width(), MAIN_LEFT_PANEL_MIN_WIDTH)
            self.assertLessEqual(main.left.width(), MAIN_LEFT_PANEL_WIDTH)
            self.assertEqual(main.left.lung_viz.height(), MAIN_LUNG_VIZ_MIN_HEIGHT)
            self.assertFalse(main.left.geometry().intersects(main.waves.geometry()))
        finally:
            panel.close()
            if window is not None:
                window.close()

    def test_main_screen_displays_impedance_minute_ventilation(self):
        panel = LeftPanel()
        try:
            panel.update_params(MonitoringSnapshot(
                rr=15.0,
                tvi=4.0,
                mvi=60.0,
            ))
            self.assertEqual(panel.box_mvi._lbl_val.text(), "60")
            labels = [label.text() for label in panel.box_mvi.findChildren(QLabel)]
            self.assertIn("MVi", labels)
            self.assertNotIn("AU", " ".join(labels))
        finally:
            panel.close()

    def test_main_screen_displays_respiratory_rate_with_numeric_parameters(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            main = window._screens["main"]
            analysis = window._screens["analysis"]._global_tab._left
            unavailable = MonitoringSnapshot(
                quality=DataQuality.VALID,
                quality_reason=None,
                metric_statuses=(
                    ("rr", MetricAvailability(DataQuality.UNAVAILABLE, "insufficient_complete_cycles")),
                ),
            )
            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    main.left.update_params(unavailable)
                    analysis.update_params(unavailable)
                    reason = STRINGS["monitor_reason_cycles"][language]
                    self.assertEqual(main.left.box_rr._lbl_val.text(), "—")
                    self.assertIn(reason, analysis._rate_status.text())

            available = MonitoringSnapshot(rr=15.0, quality=DataQuality.VALID, quality_reason=None)
            main.left.update_params(available)
            analysis.update_params(available)
            self.assertEqual(analysis._rate_status.text(), "")
            self.assertTrue(analysis._rate_status.isHidden())

            self.assertEqual(main.left.box_rr._lbl_val.text(), "15")
            self.assertFalse(main.left.box_rr.isHidden())
            self.assertTrue(main.waves.row_global.rr_box.isHidden())
            self.assertTrue(main.waves.row_velocity.rr_box.isHidden())
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_main_screen_start_button_keeps_explicit_green_style(self):
        panel = LeftPanel()
        try:
            panel.sync_start(False)
            self.assertIn("background-color: #2e7d32", panel.btn_start.styleSheet())
        finally:
            panel.close()

    def test_main_screen_stop_button_keeps_start_typography(self):
        panel = LeftPanel()
        try:
            panel.sync_start(False)
            start_style = panel.btn_start.styleSheet()
            panel.sync_start(True)
            stop_style = panel.btn_start.styleSheet()
            self.assertIn(f"font-size: {FONT_BTN_START}px", start_style)
            self.assertIn(f"font-size: {FONT_BTN_START}px", stop_style)
            self.assertIn("font-weight: bold", start_style)
            self.assertIn("font-weight: bold", stop_style)
        finally:
            panel.close()

    def test_main_timers_wrap_full_specification_labels_left_of_event_marker(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            window.resize(window.minimumSize())
            window.show()
            main = window._screens["main"]
            counters = main.left.counters
            bottom_layout = main.waves._bottom_layout
            analysis = window._screens["analysis"]
            debug = window._screens["debug"]
            peep = window._screens["peep"]
            monitor_labels = (
                counters.cnt_eit._lbl,
                analysis._global_tab._left.cnt_eit._lbl,
                peep._tab._bar.cnt_eit._lbl,
                debug._dur_bar._lbl_mon,
            )
            electrode_labels = (
                counters.cnt_es._lbl,
                analysis._global_tab._left.cnt_es._lbl,
                peep._tab._bar.cnt_es._lbl,
                debug._dur_bar._lbl_es,
            )

            self.assertIs(counters.parentWidget(), main.waves._bottom_bar)
            self.assertLess(
                bottom_layout.indexOf(counters),
                bottom_layout.indexOf(main.waves.btn_event),
            )
            self.assertIn(f"font-size:{FONT_LABEL + 2}px", counters.cnt_eit._lbl.styleSheet())
            self.assertIn(f"font-size:{FONT_VALUE + 8}px", counters.cnt_eit._val.styleSheet())
            i18n.set_language("ru")
            self.assertEqual(
                monitor_labels[0].text(), "Текущая длительность мониторинга",
            )
            self.assertEqual(
                electrode_labels[0].text(), "Счетчик длительности использования электродной системы",
            )
            for language in LANGUAGES:
                i18n.set_language(language)
                for label in monitor_labels:
                    self.assertEqual(label.text(), t("param_eit_duration"))
                for label in electrode_labels:
                    self.assertEqual(label.text(), t("param_es_time"))
                for screen in ("main", "analysis", "peep", "debug"):
                    window._switch_screen(screen)
                    self.app.processEvents()
                    if screen == "main":
                        with self.subTest(language=language, screen=screen):
                            for eit, es in (
                                (counters.cnt_eit._lbl, counters.cnt_es._lbl),
                                (counters.cnt_eit._val, counters.cnt_es._val),
                            ):
                                self.assertEqual(
                                    eit.mapTo(counters, QPoint()).y(),
                                    es.mapTo(counters, QPoint()).y(),
                                )
                    for label in (*monitor_labels, *electrode_labels):
                        if label.isVisible():
                            with self.subTest(language=language, screen=screen, label=label.text()):
                                self.assertTrue(label.wordWrap())
                                self.assertLessEqual(label.heightForWidth(label.width()), label.height())
        finally:
            window.close()
            i18n.set_language(previous_language)

    def test_engineering_visibility_can_hide_each_patient_card_section(self):
        window = MainWindow()
        try:
            patient = window._screens["patient"]
            settings = window._container.engineering_settings
            initial = settings.current
            sections = {
                "patient.personal": patient._box_personal,
                "patient.measurements": patient._box_measurements,
                "patient.identifiers": patient._box_identifiers,
            }
            legacy = initial.to_payload()
            legacy["interface_elements_version"] = 30
            legacy["visible_elements"] = [
                key for key in legacy["visible_elements"] if key not in sections
            ]
            self.assertTrue(sections.keys() <= set(EngineeringSettings.from_payload(legacy).visible_elements))
            for key, section in sections.items():
                with self.subTest(section=key):
                    settings.save(replace(initial, visible_elements=tuple(
                        element for element in initial.visible_elements if element != key
                    )))
                    self.assertTrue(section.isHidden())
                    self.assertTrue(all(
                        not other.isHidden() for name, other in sections.items() if name != key
                    ))
            settings.save(replace(initial, visible_elements=tuple(
                element for element in initial.visible_elements if element != "patient.card"
            )))
            self.assertTrue(patient._box_card.isHidden())
        finally:
            window.close()

    def test_system_requirements_tab_is_localized_and_configurable(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            window._switch_screen("system")
            window.show()
            system = window._screens["system"]
            index = system._tabs.indexOf(system._requirements_tab)
            self.assertTrue(system._tabs.isTabVisible(index))
            system._tabs.setCurrentIndex(index)
            self.assertEqual(len(system._requirement_labels), 3)
            for language in LANGUAGES:
                i18n.set_language(language)
                self.app.processEvents()
                self.assertEqual(system._tabs.tabText(index), t("sys_tab_requirements"))
                for key, label in system._requirement_labels.items():
                    self.assertEqual(label.text(), t(key))
                    self.assertTrue(label.isVisible())
                    self.assertLessEqual(label.heightForWidth(label.width()), label.height())

            service = window._container.engineering_settings
            settings = service.current
            payload = settings.to_payload()
            payload["interface_elements_version"] = 29
            payload["visible_elements"].remove("system.requirements")
            self.assertIn("system.requirements", EngineeringSettings.from_payload(payload).visible_elements)
            system._element_visibility_checks["system.requirements"].setChecked(False)
            system._engineering_apply.click()
            self.assertFalse(system._tabs.isTabVisible(index))
            self.assertNotIn("system.requirements", service.current.visible_elements)
            service.save(settings)
            self.assertTrue(system._tabs.isTabVisible(index))
        finally:
            window.close()
            i18n.set_language(previous_language)

    def test_key_medical_values_use_large_readable_typography(self):
        window = MainWindow()
        try:
            expected = f"font-size:{FONT_MEDICAL_VALUE}px"
            main = window._screens["main"]
            analysis = window._screens["analysis"]
            trends = window._screens["trends"]

            self.assertIn(expected, main.left.box_t._lbl_val.styleSheet())
            self.assertIn(expected, analysis._global_tab._left.bx_rr._v.styleSheet())
            self.assertIn(
                f"font-size: {FONT_MEDICAL_VALUE * 2}px",
                analysis._global_tab._waves.row_global.lbl_rr_val.styleSheet(),
            )
            self.assertEqual(trends.stack.count(), 3)
            global_codes = {code for _label, code, _unit in trends.tab_global.metrics}
            regional_codes = {code for _label, code, _unit in trends.tab_regional.metrics}
            self.assertEqual(len(trends.tab_all.metrics), 26)
            self.assertTrue({
                "eeli_au", "eili_au", "tvi_au", "mli_au",
                "mvi_au_per_min", "rr_bpm", "right_left_ratio",
                "ventral_dorsal_ratio",
            }.issubset(global_codes))
            self.assertTrue({
                "right_percent", "left_percent", "roi_1_tvi_au",
                "roi_8_tvi_au", "roi_1_percent", "roi_8_percent",
            }.issubset(regional_codes))
            self.assertTrue(all(
                "AU" not in unit
                for _label, _code, unit in trends.tab_all.metrics
            ))
            trends.tab_all.wave.grab()
            self.assertGreater(trends.tab_all.wave._plot_left_margin, 58)
            self.assertGreater(
                trends.tab_all.wave.minimumHeight(), trends.tab_all.height()
            )
        finally:
            window.close()

    def test_ui_domain_codes_are_localized_in_every_supported_language(self):
        previous_language = i18n.lang
        expected_reason = {
            "ru": "недостаточно данных",
            "en": "insufficient data",
            "zh": "数据不足",
            "vi": "không đủ dữ liệu",
        }
        try:
            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    self.assertEqual(
                        quality_reason_text("insufficient_data"),
                        expected_reason[language],
                    )
                    self.assertNotEqual(study_status_text("completed"), "completed")
                    self.assertNotEqual(
                        study_conclusion_text("application_closed"),
                        "application_closed",
                    )
        finally:
            i18n.set_language(previous_language)

    def test_every_interface_string_has_all_supported_languages(self):
        for key, translations in STRINGS.items():
            with self.subTest(key=key):
                self.assertEqual(set(translations), set(LANGUAGES))
                self.assertTrue(all(value.strip() for value in translations.values()))

    def test_approved_ratio_label_is_right_over_left(self):
        window = MainWindow()
        try:
            labels = {
                label.text()
                for label in window.findChildren(QLabel)
            }
            self.assertIn("R/L, %", labels)
            self.assertNotIn("L/R", labels)
        finally:
            window.close()

    def test_system_information_uses_existing_device_row_for_active_mode(self):
        window = MainWindow()
        try:
            labels = {label.text() for label in window.findChildren(QLabel)}
            self.assertIn("Симуляция", labels)
        finally:
            window.close()

    def test_approved_device_name_wraps_in_system_information(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            window._switch_screen("system")
            window.resize(1280, 800)
            window.show()
            name = dict(window._screens["system"]._val_lbls)["sys_val_sw_name"]
            approved = (
                "Прототип системы мониторинга состояния легких младенцев "
                "на основе электроимпедансной томографии"
            )
            self.assertEqual(t("app_title", language="ru"), approved)
            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    self.app.processEvents()
                    self.assertTrue(name.isVisible())
                    self.assertEqual(name.text(), window.windowTitle())
                    self.assertLessEqual(name.heightForWidth(name.width()), name.height())
        finally:
            window.close()
            i18n.set_language(previous_language)

    def test_all_start_buttons_follow_one_current_study(self):
        window = MainWindow()
        try:
            patient = Patient(external_id="P-UI-LIFECYCLE")
            window._container.repositories.patients.save(patient)
            lifecycle = window._container.study_lifecycle
            lifecycle.select_patient(patient.id)
            lifecycle.create_study()
            lifecycle.prepare()
            self.app.processEvents()
            self.assertTrue(all(button.isEnabled() for button in window._study_buttons))

            window._study_buttons[-1].click()
            self.app.processEvents()
            self.assertTrue(all(button.text() == "⏹  СТОП" for button in window._study_buttons))
            self.assertTrue(window._container.monitoring_controller.is_running)

            with patch(
                "app.main_window.QMessageBox.exec",
                return_value=QMessageBox.Yes,
            ):
                window._study_buttons[0].click()
            self.app.processEvents()
            self.assertTrue(all(button.isEnabled() for button in window._study_buttons))
            self.assertTrue(all(button.text() == "▶  СТАРТ" for button in window._study_buttons))
        finally:
            window.close()

    def test_main_start_automatically_links_placeholder_patient_and_study(self):
        window = MainWindow()
        try:
            lifecycle = window._container.study_lifecycle
            self.assertIsNone(lifecycle.selected_patient_id)
            self.assertIsNone(lifecycle.current_study)
            self.assertTrue(window._screens["main"].left.btn_start.isEnabled())

            window._screens["main"].left.btn_start.click()
            self.app.processEvents()

            patient = window._container.repositories.patients.get(
                lifecycle.selected_patient_id
            )
            self.assertEqual(patient.external_id, "AUTO-PATIENT")
            self.assertEqual(lifecycle.current_study.patient_id, patient.id)
            self.assertEqual(lifecycle.status.value, "running")
            self.assertTrue(window._container.monitoring_controller.is_running)

            with patch("app.main_window.QMessageBox.exec", return_value=QMessageBox.Yes):
                window._screens["main"].left.btn_start.click()
            self.app.processEvents()
            self.assertTrue(window._screens["main"].left.btn_start.isEnabled())

            window._screens["main"].left.btn_start.click()
            self.app.processEvents()
            self.assertEqual(lifecycle.status.value, "running")
            self.assertEqual(
                len(window._container.repositories.patients.search("AUTO-PATIENT")),
                1,
            )
        finally:
            window.close()

    def test_export_checks_selection_before_opening_directory_picker(self):
        window = MainWindow()
        try:
            patient = Patient(external_id="P-UI-EXPORT")
            window._container.repositories.patients.save(patient)
            lifecycle = window._container.study_lifecycle
            lifecycle.select_patient(patient.id)
            lifecycle.create_study()
            window._switch_screen("export")
            screen = window._screens["export"]

            with (
                TemporaryDirectory() as destination,
                patch("app.screens.export_data_screen.QFileDialog.getExistingDirectory",
                      return_value=destination) as picker,
                patch("app.screens.export_data_screen.QMessageBox.warning") as warning,
                patch("app.screens.export_data_screen.QMessageBox.information") as success,
            ):
                screen._btn_generate.click()
                picker.assert_not_called()
                self.assertEqual(warning.call_args.args[-1], t("exp_selection_error"))
                self.assertEqual(screen._estimate.text(), t("exp_selection_error"))

                screen._history_rows[0].checkbox.setChecked(True)
                for checkbox in screen._category_checks.values():
                    checkbox.setChecked(False)
                screen._btn_generate.click()
                picker.assert_not_called()
                self.assertEqual(warning.call_count, 2)
                self.assertEqual(screen._estimate.text(), t("exp_selection_error"))

                screen._category_checks["metadata"].setChecked(True)
                for fmt, filename in (("JSON", "data.json"), ("CSV", "metadata.csv"),
                                      ("EXCEL", "data.xlsx")):
                    with self.subTest(format=fmt):
                        screen._fmt_btns[fmt].click()
                        screen._btn_generate.click()
                        self.assertTrue(any(Path(destination).glob(f"eit_export_*/{filename}")))
                self.assertEqual(picker.call_count, 3)
                self.assertEqual(success.call_count, 3)
                self.assertEqual(warning.call_count, 2)
        finally:
            window.close()

    def test_patient_history_row_opens_completed_study_details(self):
        window = MainWindow()
        try:
            patient = Patient(external_id="P-UI-HISTORY")
            window._container.repositories.patients.save(patient)
            lifecycle = window._container.study_lifecycle
            lifecycle.select_patient(patient.id)
            study = lifecycle.create_study(author="ui-operator")
            lifecycle.prepare()
            lifecycle.start()
            lifecycle.stop(conclusion="Stable")
            screen = window._screens["patient"]
            screen.load_patient(patient)
            window.show()
            window._switch_screen("patient")
            self.assertEqual(len(screen._history_rows), 1)
            with patch("app.screens.patient_screen.QMessageBox.information") as info:
                screen._history_rows[0]._btn.click()
                info.assert_called_once()
            self.assertEqual(lifecycle.current_study.id, study.id)
            self.assertEqual(lifecycle.current_study.status.value, "completed")
        finally:
            window.close()

    def test_start_defers_history_reload_and_combines_study_status_changes(self):
        window = MainWindow()
        try:
            patient = Patient(external_id="P-UI-HISTORY-START")
            window._container.repositories.patients.save(patient)
            lifecycle = window._container.study_lifecycle
            screen = window._screens["patient"]
            window.show()

            with patch.object(screen, "_load_history", wraps=screen._load_history) as load:
                screen.load_patient(patient)
                window._screens["main"].left.btn_start.click()
                self.app.processEvents()
                self.assertEqual(lifecycle.status.value, "running")
                load.assert_not_called()

                window._switch_screen("patient")
                load.assert_called_once_with(patient.id)
                self.assertEqual(screen._history_rows[0]._status.value, "running")

                screen.set_history_visible(False)
                window._container.monitoring_controller.stop()
                self.app.processEvents()
                self.assertEqual(load.call_count, 1)

                screen.set_history_visible(True)
                self.assertEqual(load.call_count, 2)
                self.assertEqual(screen._history_rows[0]._status.value, "completed")

                screen._btn_start.click()
                self.assertEqual(lifecycle.status.value, "running")
                self.assertEqual(load.call_count, 2)
                self.app.processEvents()
                self.assertEqual(load.call_count, 3)
                self.assertEqual(screen._history_rows[0]._status.value, "running")
        finally:
            window.close()

    def test_patient_screen_imports_external_eit_json_as_read_only_playback(self):
        path = Path(
            "/Users/stas/my/eit/eit_project_6_air/measurments/sample_sitting.json"
        )
        if not path.is_file():
            self.skipTest("provided sibling JSON fixture is not installed")
        window = MainWindow()
        try:
            screen = window._screens["patient"]
            with patch(
                "app.screens.patient_screen.QFileDialog.getOpenFileName",
                return_value=(str(path), ""),
            ):
                screen._btn_import_json.click()
            self.assertTrue(window._container.playback_service.snapshot.active)
            self.assertTrue(window._container.playback_service.snapshot.read_only)
            self.assertEqual(window._container.monitoring.source.path, path.resolve())
        finally:
            window.close()

    def test_main_patient_banner_follows_selection_and_playback(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            container = window._container
            banner = window._screens["main"]._patient_banner
            self.assertEqual(banner.text(), t("main_patient_unidentified"))
            patient = Patient(
                family_name="Александров", given_name="Александр", middle_name="Александрович",
                date_of_birth=date(2026, 2, 14), sex="male", medical_record_number="12345",
            )
            container.repositories.patients.save(patient)
            container.study_lifecycle.select_patient(patient.id)
            window.resize(1280, 768)
            window.show()
            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    self.app.processEvents()
                    self.assertEqual(banner.text(), " · ".join((
                        t("main_patient_label"), "Александров Александр Александрович",
                        f"{t('pat_dob')} 14.02.2026", t("pat_gender_m"),
                        f"{t('pat_record_num')} 12345",
                    )))
                    self.assertGreaterEqual(banner.height(), banner.heightForWidth(banner.width()))
            archived_patient = Patient(family_name="Архивный", given_name="Пациент")
            container.repositories.patients.save(archived_patient)
            lifecycle = container.study_lifecycle
            lifecycle.select_patient(archived_patient.id)
            archived_study = lifecycle.create_study()
            lifecycle.select_patient(patient.id)
            playback = container.playback_service
            playback.open_file(Path("examples/fromfile/project6_400khz_6_frames.json"))
            self.assertEqual(banner.text(), t("main_patient_unidentified"))
            archived_state = replace(playback.snapshot, study_id=archived_study.id)
            with patch.object(type(playback), "snapshot", new=PropertyMock(return_value=archived_state)):
                window._on_playback_changed(None)
                self.assertIn("Архивный Пациент", banner.text())
            playback.close()
            self.assertIn("Александров Александр Александрович", banner.text())

            settings = container.engineering_settings.current
            container.engineering_settings.save(replace(
                settings, visible_elements=tuple(key for key in settings.visible_elements if key != "main.quality"),
            ))
            self.assertTrue(banner.isHidden())
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_patient_screen_imports_csv_as_read_only_playback(self):
        path = Path("example/f1/stats.csv")
        window = MainWindow()
        try:
            screen = window._screens["patient"]
            with patch(
                "app.screens.patient_screen.QFileDialog.getOpenFileName",
                return_value=(str(path), ""),
            ):
                screen._btn_import_json.click()
            self.assertTrue(window._container.playback_service.snapshot.active)
            self.assertTrue(window._container.playback_service.snapshot.read_only)
            self.assertEqual(window._container.monitoring.source.path, path.resolve())
            self.assertEqual(len(window._container.monitoring.source.recording.frames), 91)
        finally:
            window.close()

    def test_debug_screen_uses_section_constructor_and_two_contact_states(self):
        from app.screens.debug_screen import _sig_color

        window = MainWindow()
        try:
            screen = window._screens["debug"]
            self.assertNotIn(t("sq_btn_calibrate"), [
                button.text() for button in screen.findChildren(QPushButton)
            ])
            self.assertEqual(len(screen._legend_lbls), 2)
            window._container.data_source.electrode_contact_levels = (
                lambda: (0.9, 0.5, 0.49, None) * 4
            )
            engineering = window._container.engineering_settings
            profile = engineering.current.section_profile.with_lung_center("left", (0.4, 0.1))
            engineering.save(replace(engineering.current, section_profile=profile))
            self.assertEqual(screen._diagram._section_profile, profile)
            self.assertEqual(screen._chart._signals[:4], [0.9, 0.5, 0.49, 0.0])
            self.assertEqual(_sig_color(0.9), _sig_color(0.5))
            self.assertEqual(_sig_color(0.49), _sig_color(0.0))
            self.assertNotEqual(_sig_color(0.5), _sig_color(0.49))
            window._switch_screen("debug")
            window.show()
            self.assertFalse(screen._diagram.grab().isNull())
        finally:
            window.close()

    def test_alarm_dialog_acknowledges_active_occurrence_and_reopens_for_new_alarm(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            window.show()
            window._show_counter_alarms(True, False)
            first = window._alarm_dialog
            self.assertTrue(first.isModal())
            self.assertTrue(first.isVisible())
            self.app.processEvents()
            icon = first.icon.grab()
            scale = icon.devicePixelRatio()
            self.assertEqual(
                icon.toImage().pixelColor(round(20 * scale), round(44 * scale)),
                QColor(C["alarm"]),
            )
            for language in LANGUAGES:
                i18n.set_language(language)
                self.assertIn(t("hdr_eit_duration_alarm"), first.message.text())
                self.assertEqual(first.close_button.text(), t("rep_btn_close"))
            first.close_button.click()
            window._show_counter_alarms(True, False)
            self.assertFalse(window._alarm_dialog.isVisible())
            self.assertTrue(window.header._alarm_active)
            window._show_counter_alarms(True, True)
            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    self.app.processEvents()
                    self.assertIn(t("hdr_electrode_usage_alarm"), first.message.text())
                    self.assertIn(t("hdr_eit_duration_alarm"), first.message.text())
                    self.assertLessEqual(
                        abs(first.icon.geometry().center().y() - first.message.geometry().center().y()),
                        1,
                    )
                    self.assertGreaterEqual(
                        first.message.height(), first.message.heightForWidth(first.message.width()),
                    )
                    self.assertLess(
                        first.message.geometry().bottom(), first.close_button.geometry().top(),
                    )
            window._show_counter_alarms(False, False)
            self.assertFalse(window._alarm_dialog.isVisible())
            window._show_counter_alarms(True, False)
            self.assertTrue(window._alarm_dialog.isVisible())
            engineering = window._container.engineering_settings
            current = engineering.current
            engineering.save(replace(current, visible_elements=tuple(
                key for key in current.visible_elements if key != "main.alarm_dialog"
            )))
            self.assertFalse(window._alarm_dialog.isVisible())

            window._show_counter_alarms(False, False)
            engineering.save(current)
            now = datetime.now(timezone.utc)
            window._show_breathing_result(BreathingClassificationResult(
                BreathingClass.GASPING, 0.8, now, now, "test",
            ))
            self.assertEqual(window._alarm_dialog.message.text(), window.header.lbl_breath_type.text())
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_saved_breathing_selection_filters_automatic_result(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            service = window._container.breathing_classification
            screen = window._screens["eit_settings"]
            now = datetime.now(timezone.utc)
            result = BreathingClassificationResult(
                BreathingClass.GASPING, 0.8, now, now, "test",
            )
            service.set_classifier(SimpleNamespace(
                clinically_validated=True, classify=lambda *_: result,
            ))
            window._switch_screen("eit_settings")
            window.show()
            self.app.processEvents()
            dropdown = screen._breathing_types
            self.assertEqual(len(dropdown.value()), 11)
            combo = dropdown._combo
            palette = screen._color_map._combo
            for language in LANGUAGES:
                with self.subTest(language=language):
                    i18n.set_language(language)
                    self.app.processEvents()
                    self.assertEqual(combo.size(), palette.size())
                    self.assertEqual(combo.currentText(), t("eit_breathing_types_count").format(count=11))
            menu = combo.menu
            QTest.mouseClick(combo, Qt.LeftButton, pos=combo.rect().center())
            self.app.processEvents()
            self.assertTrue(menu.isVisible())
            gasping = dropdown._checks[BreathingClass.GASPING]
            dropdown._scroll.ensureWidgetVisible(gasping)
            QTest.mouseClick(gasping, Qt.LeftButton, pos=gasping.rect().center())
            self.assertTrue(menu.isVisible())
            self.assertFalse(gasping.isChecked())
            menu.hide()
            self.assertEqual(combo.currentText(), t("eit_breathing_types_count").format(count=10))
            self.assertEqual(service.classify([1], 1, now, now), result)
            screen._btn_save.click()
            self.assertNotIn(BreathingClass.GASPING, window._container.eit_settings.current.breathing_types)
            filtered = service.classify([1], 1, now, now)
            self.assertIs(filtered.breathing_class, BreathingClass.UNDETERMINED)
            self.assertEqual(filtered.confidence, 0.0)
            dropdown._checks[BreathingClass.GASPING].click()
            screen._btn_save.click()
            self.assertEqual(service.classify([1], 1, now, now), result)
        finally:
            window.close()
            i18n.set_language(previous_language)

    def test_event_marker_buttons_journal_and_timelines_share_persisted_marker(self):
        window = MainWindow()
        try:
            self.assertEqual(len(window._marker_buttons), 6)
            self.assertTrue(all(not button.isEnabled() for button in window._marker_buttons))
            patient = Patient(external_id="P-UI-MARKER")
            window._container.repositories.patients.save(patient)
            lifecycle = window._container.study_lifecycle
            lifecycle.select_patient(patient.id)
            lifecycle.create_study(author="ui-doctor")
            lifecycle.prepare()
            window._container.monitoring_controller.start()
            window._sync_study_controls()
            self.assertTrue(all(button.isEnabled() for button in window._marker_buttons))

            QTest.qWait(250)
            marker = window._container.marker_service.create(
                "cough", "Кашель во время мониторинга", "ui-doctor"
            )
            QTest.qWait(100)
            main = window._screens["main"]
            main._on_paint()
            self.assertTrue(main.waves.row_global.canvas._markers)

            trends = window._screens["trends"]
            trends._refresh()
            self.assertTrue(trends.tab_global.wave._markers)
            self.assertEqual(
                trends.tab_global.wave._axis_end
                - trends.tab_global.wave._axis_start,
                300.0,
            )

            journal = window._screens["service"]
            journal.refresh()
            self.assertEqual(journal._events[0]["event"], marker)
            self.assertIn("ui-doctor", journal._events[0]["desc"])

            window._container.monitoring_controller.stop()
            lifecycle.create_study(author="second-doctor")
            journal.refresh()
            self.assertEqual(journal._events, [])

            journal._combo_scope.setCurrentIndex(1)
            self.app.processEvents()
            self.assertEqual(journal._events[0]["event"], marker)
            self.assertIn("Исследование", journal._events[0]["desc"])
            self.assertFalse(journal._events[0]["can_correct"])
        finally:
            window.close()

    def test_event_marker_button_saves_immediately_and_type_button_closes_dialog(self):
        window = MainWindow()
        try:
            lifecycle = window._container.study_lifecycle
            patient = Patient(external_id="P-UI-MARKER-DIALOG")
            window._container.repositories.patients.save(patient)
            lifecycle.select_patient(patient.id)
            lifecycle.create_study(author="ui-doctor")
            lifecycle.prepare()
            window._container.monitoring_controller.start()
            window._sync_study_controls()

            marker_counts_while_open = []

            def submit_dialog():
                dialog = next(
                    widget for widget in QApplication.topLevelWidgets()
                    if isinstance(widget, EventMarkerDialog)
                )
                marker_counts_while_open.append(len(
                    window._container.marker_service.list_for_current_study()
                ))
                self.assertFalse(dialog.findChildren(QLineEdit))
                choices = {
                    button.property("event_type"): button
                    for button in dialog.findChildren(QPushButton)
                }
                self.assertEqual(
                    set(choices),
                    {"cough", "procedure", "position_change", "operator_note"},
                )
                self.assertTrue(all(button.minimumHeight() >= 100 for button in choices.values()))
                choices["cough"].click()

            QTimer.singleShot(0, submit_dialog)
            window._screens["main"].waves.btn_event.click()

            markers = window._container.marker_service.list_for_current_study()
            self.assertEqual(marker_counts_while_open, [1])
            self.assertEqual(len(markers), 2)
            self.assertEqual(markers[0].text, "")
            self.assertEqual(markers[0].author, "ui-doctor")
            self.assertEqual(markers[0].event_type, "operator_note")
            self.assertEqual(markers[1].event_type, "cough")
            self.assertEqual(markers[1].corrects_event_id, markers[0].id)
            self.assertEqual(markers[1].position_seconds, markers[0].position_seconds)
        finally:
            window.close()

    def test_event_journal_filters_use_two_non_overlapping_rows(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            i18n.set_language("ru")
            window.resize(1280, 800)
            window.show()
            window._switch_screen("service")
            self.app.processEvents()
            journal = window._screens["service"]

            self.assertLess(
                journal._combo_filter.geometry().right(),
                journal._edit_search.geometry().left(),
            )
            self.assertLess(
                journal._edit_search.geometry().right(),
                journal._btn_add.geometry().left(),
            )
            self.assertGreater(
                journal._date_from.geometry().top(),
                journal._combo_filter.geometry().bottom(),
            )
            self.assertLess(
                journal._date_from.geometry().right(),
                journal._date_to.geometry().left(),
            )
            self.assertGreaterEqual(
                journal._btn_add.width(), journal._btn_add.sizeHint().width()
            )
            combo = journal._combo_filter
            option = QStyleOptionComboBox()
            combo.initStyleOption(option)
            field = combo.style().subControlRect(
                QStyle.CC_ComboBox, option, QStyle.SC_ComboBoxEditField, combo,
            )
            self.assertGreaterEqual(field.width(), max(
                combo.fontMetrics().horizontalAdvance(combo.itemText(index))
                for index in range(combo.count())
            ))
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_regional_waveform_metrics_fit_when_showing_twenty_regions(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            i18n.set_language("ru")
            window.resize(1280, 768)
            window.show()
            waves = window._screens["main"].waves
            previous_rows = tuple(waves.rows_l)
            settings = window._container.engineering_settings
            settings.save(replace(settings.current, roi_count=20))
            self.assertTrue(all(row.isHidden() for row in previous_rows))
            self.app.processEvents()
            scroll = waves._regional_scroll
            self.assertGreater(scroll.verticalScrollBar().maximum(), 0)
            self.assertEqual(scroll.horizontalScrollBar().maximum(), 0)
            for row in (*waves.rows_l, *waves.rows_r):
                self.assertTrue(row.rect().contains(row.pct_box.geometry()))
                self.assertTrue(row.rect().contains(row.trend_box.geometry()))
            scroll.ensureWidgetVisible(waves.rows_l[-1])
            self.assertFalse(waves.rows_l[-1].visibleRegion().isEmpty())
        finally:
            i18n.set_language(previous_language)
            window.close()

    def test_report_study_selector_wraps_a_long_patient_name(self):
        window = MainWindow()
        previous_language = i18n.lang
        try:
            i18n.set_language("ru")
            repos = window._container.repositories
            patient = Patient(
                family_name="Александрова-Серебрякова",
                given_name="Александра",
                middle_name="Владимировна",
            )
            repos.patients.save(patient)
            lifecycle = window._container.study_lifecycle
            lifecycle.select_patient(patient.id)
            study = lifecycle.create_study()
            window.resize(1280, 768)
            window.show()
            window._switch_screen("reports")
            self.app.processEvents()
            screen = window._screens["reports"]
            combo = screen._combo_study
            self.assertEqual(combo.currentData(), study.id)
            self.assertIn(patient.family_name, combo.currentText())
            option = QStyleOptionComboBox()
            combo.initStyleOption(option)
            field = combo._text_rect(option)
            text = combo.fontMetrics().boundingRect(
                QRect(0, 0, field.width(), 0), Qt.TextWordWrap, combo.currentText(),
            )
            self.assertGreaterEqual(field.height(), text.height())
            self.assertEqual(screen.findChild(QScrollArea).horizontalScrollBar().maximum(), 0)
        finally:
            i18n.set_language(previous_language)
            window.close()


if __name__ == "__main__":
    unittest.main()
