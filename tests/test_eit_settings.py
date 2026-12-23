import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QColorDialog, QMessageBox, QSpinBox

from app.application import (
    EITSettingsService, EngineeringSettings, EngineeringSettingsService, EventBus, StudyLifecycleService,
)
from app.application.engineering_settings import ENGINEERING_SETTINGS_KEY, EIT_PRESENTATION_ELEMENTS
from app.color_maps import COLOR_MAPS, CUSTOM_COLOR_MAP_ID
from app.config import DataMode
from app.domain import AcquisitionSettings, Patient, serialize_model
from app.domain.models import BreathingClass
from app.i18n import LANGUAGES, i18n
from app.measurement_patterns import ADJACENT_PATTERN, DISJOINT_ADJACENT_PATTERN
from app.screens.eit_settings_screen import EITSettingsScreen
from app.screens.system_info_screen import SystemInfoScreen
from app.widgets.lung_viz import LungVizWidget
from app.storage import Database, RepositoryBundle


class EITSettingsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.path = Path(self.temp.name) / "settings.sqlite3"
        self.database = Database(self.path, DataMode.SIMULATION)
        self.repositories = RepositoryBundle.build(self.database)
        self.bus = EventBus()
        self.service = EITSettingsService(self.repositories.settings, self.bus)

    def tearDown(self):
        self.database.close()
        self.temp.cleanup()

    def test_validated_settings_persist_after_database_reopen(self):
        expected = AcquisitionSettings(
            injection_current_ma=2.5,
            injection_frequency_khz=150.0,
            electrode_count=16,
            belt_count=1,
            electrode_order="sternum_cw",
            measurement_sequence="adjacent_rotating",
            measurement_pattern=DISJOINT_ADJACENT_PATTERN,
            two_color_visualization=False,
            pathology_detection=False,
            eit_duration_limit_minutes=45,
            electrode_usage_limit_minutes=90,
            patient_tilt_degrees=-10,
            breathing_types=(BreathingClass.EUPNEA, BreathingClass.GASPING),
            breathing_model_algorithm="svm",
        )
        self.service.save(expected)
        self.database.close()

        self.database = Database(self.path, DataMode.SIMULATION)
        restored = EITSettingsService(
            RepositoryBundle.build(self.database).settings,
            EventBus(),
        )
        self.assertEqual(restored.current, expected)

    def test_model_rejects_values_outside_declared_limits(self):
        invalid = (
            {"injection_current_ma": 0.4},
            {"injection_frequency_khz": 501.0},
            {"electrode_count": 15},
            {"belt_count": 0},
            {"electrode_order": "unknown"},
            {"measurement_sequence": "unknown"},
            {"measurement_pattern": "unknown"},
            {"breathing_model_algorithm": "unknown"},
            {"eit_duration_limit_minutes": -1},
            {"eit_duration_limit_minutes": 10081},
            {"eit_duration_limit_minutes": True},
            {"eit_duration_limit_minutes": 1.5},
            {"electrode_usage_limit_minutes": -1},
            {"electrode_usage_limit_minutes": 10081},
            {"electrode_usage_limit_minutes": True},
            {"electrode_usage_limit_minutes": 1.5},
            {"patient_tilt_degrees": -91},
            {"patient_tilt_degrees": 91},
            {"patient_tilt_degrees": True},
            {"patient_tilt_degrees": 10.5},
        )
        for values in invalid:
            with self.subTest(values=values), self.assertRaises(ValueError):
                AcquisitionSettings(**values)

    def test_legacy_settings_use_zero_tilt_and_no_counter_limits(self):
        existing = AcquisitionSettings(injection_current_ma=2.5, eit_duration_limit_minutes=45)
        payload = serialize_model(existing)
        del payload["electrode_usage_limit_minutes"]
        del payload["patient_tilt_degrees"]
        del payload["breathing_types"]
        del payload["breathing_model_algorithm"]
        self.repositories.settings.save({"eit_acquisition_settings": payload})
        self.assertEqual(self.service.current, existing)

        del payload["eit_duration_limit_minutes"]
        self.repositories.settings.save({"eit_acquisition_settings": payload})
        self.assertEqual(self.service.current, AcquisitionSettings(injection_current_ma=2.5))

    def test_study_captures_saved_snapshot_and_applies_it_when_prepared(self):
        saved = self.service.save(AcquisitionSettings(
            injection_current_ma=3.0,
            injection_frequency_khz=250.0,
        ))
        patient = Patient(external_id="TASK-13")
        self.repositories.patients.save(patient)
        applied = []
        lifecycle = StudyLifecycleService(
            self.repositories.patients,
            self.repositories.studies,
            self.repositories.sessions,
            self.repositories.settings,
            self.bus,
            simulated=True,
            settings_provider=lambda: self.service.current,
            settings_applier=applied.append,
        )
        lifecycle.select_patient(patient.id)
        study = lifecycle.create_study()
        self.service.save(AcquisitionSettings(injection_current_ma=1.5))

        lifecycle.prepare()

        self.assertEqual(study.settings, saved)
        self.assertEqual(applied, [saved])
        self.assertEqual(self.repositories.studies.get(study.id).settings, saved)

    def test_screen_restores_persisted_values_and_confirmed_reset(self):
        self.service.save(AcquisitionSettings(
            injection_current_ma=4.0,
            injection_frequency_khz=300.0,
            electrode_order="sternum_ccw",
            measurement_sequence="adjacent_reciprocal",
            two_color_visualization=False,
            eit_duration_limit_minutes=45,
            electrode_usage_limit_minutes=90,
            patient_tilt_degrees=10,
        ))
        screen = EITSettingsScreen(settings_service=self.service)
        try:
            self.assertEqual(screen._settings_from_controls(), self.service.current)
            with patch.object(QMessageBox, "exec", return_value=QMessageBox.No):
                screen._reset()
            self.assertEqual(self.service.current.injection_current_ma, 4.0)
            with patch.object(QMessageBox, "exec", return_value=QMessageBox.Yes):
                screen._reset()
            self.assertEqual(self.service.current, AcquisitionSettings())
            self.assertEqual(screen._settings_from_controls(), AcquisitionSettings())
        finally:
            screen.close()

    def test_protocol_hypothesis_dropdowns_are_hidden_from_operator(self):
        screen = EITSettingsScreen(settings_service=self.service)
        try:
            self.assertTrue(screen._row_electrode_order.isHidden())
            self.assertTrue(screen._row_measurement_sequence.isHidden())
            self.assertEqual(screen._settings_from_controls(), self.service.current)
        finally:
            screen.close()

    def test_presentation_settings_reuse_legacy_values_and_persist_from_eit_screen(self):
        stored = EngineeringSettings(
            roi_count=4, application_background_color="#123456",
            trend_chart_mode="lines", waveform_fill_enabled=False,
        ).to_payload()
        stored["interface_elements_version"] = 33
        stored["visible_elements"] = [
            element for element in stored["visible_elements"] if element not in EIT_PRESENTATION_ELEMENTS
        ]
        self.repositories.settings.save({ENGINEERING_SETTINGS_KEY: stored})
        engineering = EngineeringSettingsService(self.repositories.settings, self.bus)
        screen = EITSettingsScreen(settings_service=self.service, engineering_settings=engineering)
        try:
            self.assertTrue(set(EIT_PRESENTATION_ELEMENTS).issubset(engineering.current.visible_elements))
            self.assertEqual(screen._background_color.value, "#123456")
            self.assertEqual(screen._trend_presentation.value(), "lines")
            self.assertEqual(screen._waveform_fill._state, "b")

            screen._background_color.reset.click()
            self.assertFalse(screen._background_color.reset.isEnabled())
            with patch.object(QColorDialog, "getColor", return_value=QColor("#345678")):
                screen._background_color.button.click()
            screen._trend_presentation.set_value("bars")
            screen._waveform_fill._btn_a.click()
            screen._btn_save.click()

            restored = EngineeringSettingsService(self.repositories.settings, EventBus()).current
            self.assertEqual(restored.application_background_color, "#345678")
            self.assertEqual(restored.trend_chart_mode, "bars")
            self.assertTrue(restored.waveform_fill_enabled)
            self.assertEqual(restored.roi_count, 4)

            with patch.object(QMessageBox, "exec", return_value=QMessageBox.Yes):
                screen._btn_reset.click()
            self.assertEqual(
                engineering.current.application_background_color,
                EngineeringSettings().application_background_color,
            )
            self.assertEqual(engineering.current.roi_count, 4)
        finally:
            screen.close()

    def test_numeric_settings_share_touch_stepper_and_keep_existing_limits(self):
        screen = EITSettingsScreen(settings_service=self.service)
        previous_language = i18n.lang
        try:
            screen.resize(1024, 600)
            screen.show()
            current = screen._row_current
            frequency = screen._row_freq
            QTest.mouseClick(current._increase, Qt.LeftButton)
            QTest.mouseClick(frequency._decrease, Qt.LeftButton)
            self.assertAlmostEqual(current.spin.value(), 1.1)
            self.assertEqual(frequency.spin.value(), 190.0)
            screen._btn_save.click()
            self.assertAlmostEqual(self.service.current.injection_current_ma, 1.1)
            self.assertEqual(self.service.current.injection_frequency_khz, 190.0)

            current.spin.setValue(current.spin.maximum())
            self.assertFalse(current._increase.isEnabled())
            self.assertTrue(current._decrease.isEnabled())
            frequency.spin.setValue(frequency.spin.minimum())
            self.assertFalse(frequency._decrease.isEnabled())
            self.assertTrue(frequency._increase.isEnabled())

            for row, value in ((screen._row_electrodes, 16), (screen._row_belts, 1)):
                self.assertEqual((row.spin.minimum(), row.spin.maximum()), (value, value))
                self.assertFalse(row._decrease.isEnabled())
                self.assertFalse(row._increase.isEnabled())

            for language in LANGUAGES:
                i18n.set_language(language)
                self.app.processEvents()
                for row in screen._parameter_rows:
                    with self.subTest(language=language, field=row._label_key):
                        self.assertEqual(row.spin.buttonSymbols(), QSpinBox.NoButtons)
                        self.assertEqual(row.spin.suffix().strip(), i18n.t(row._unit_key))
                        self.assertGreaterEqual(row.spin.width(), row.spin.sizeHint().width())
                        self.assertGreaterEqual(
                            row._label.height(), row._label.heightForWidth(row._label.width())
                        )
                        self.assertLess(row._decrease.geometry().right(), row.spin.geometry().left())
                        self.assertLess(row.spin.geometry().right(), row._increase.geometry().left())
                        for button in (row._decrease, row._increase):
                            self.assertGreaterEqual(button.width(), 56)
                            self.assertGreaterEqual(button.height(), 48)
                            self.assertIn(row._label.text(), button.accessibleName())
        finally:
            i18n.set_language(previous_language)
            screen.close()

    def test_engineering_can_switch_and_hide_measurement_pattern(self):
        engineering = EngineeringSettingsService(self.repositories.settings, self.bus)
        system = SystemInfoScreen(engineering_settings=engineering, eit_settings=self.service)
        operator = EITSettingsScreen(settings_service=self.service)
        try:
            combo = system._eit_measurement_pattern
            self.assertEqual(combo.currentData(), ADJACENT_PATTERN)
            combo.setCurrentIndex(combo.findData(DISJOINT_ADJACENT_PATTERN))
            system._engineering_apply.click()
            self.assertEqual(self.service.current.measurement_pattern, DISJOINT_ADJACENT_PATTERN)
            operator._save()
            self.assertEqual(self.service.current.measurement_pattern, DISJOINT_ADJACENT_PATTERN)

            combo.setCurrentIndex(combo.findData(ADJACENT_PATTERN))
            system._element_visibility_checks["system.eit_measurement_pattern"].setChecked(False)
            system._engineering_apply.click()
            self.assertEqual(self.service.current.measurement_pattern, ADJACENT_PATTERN)
            self.assertTrue(system._eit_measurement_group.isHidden())
        finally:
            operator.close()
            system.close()

    def test_color_mode_palette_and_custom_colors_are_persisted(self):
        expected = AcquisitionSettings(
            two_color_visualization=False,
            color_map_id=CUSTOM_COLOR_MAP_ID,
            custom_color_low="#123456",
            custom_color_high="#fedcba",
        )
        self.service.save(expected)
        self.database.close()
        self.database = Database(self.path, DataMode.SIMULATION)
        restored = EITSettingsService(
            RepositoryBundle.build(self.database).settings, EventBus()
        )
        self.assertEqual(restored.current, expected)

        screen = EITSettingsScreen(settings_service=restored)
        try:
            self.assertEqual(len(COLOR_MAPS), 15)
            self.assertEqual(screen._color_map._combo.count(), 16)
            self.assertEqual(screen._settings_from_controls(), expected)
            screen._grp_color._btn_a.click()
            self.assertTrue(screen._settings_from_controls().two_color_visualization)
            screen._grp_color._btn_b.click()
            self.assertFalse(screen._settings_from_controls().two_color_visualization)
        finally:
            screen.close()

    def test_lung_map_visibly_applies_one_and_two_color_modes(self):
        widget = LungVizWidget()
        try:
            widget._display_mode = "delta"
            widget._color_limit = 1.0
            widget.set_color_settings(
                two_color=True,
                color_map_id=CUSTOM_COLOR_MAP_ID,
                custom_low="#1122aa",
                custom_high="#ee3300",
            )
            self.assertEqual(widget._element_color(-1.0).name(), "#1122aa")
            self.assertEqual(widget._element_color(1.0).name(), "#ee3300")

            widget.set_color_settings(
                two_color=False,
                color_map_id=CUSTOM_COLOR_MAP_ID,
                custom_low="#1122aa",
                custom_high="#ee3300",
            )
            self.assertEqual(
                widget._element_color(-1.0).name(),
                widget._element_color(1.0).name(),
            )
            self.assertEqual(widget._element_color(1.0).name(), "#ee3300")
        finally:
            widget.close()


if __name__ == "__main__":
    unittest.main()
