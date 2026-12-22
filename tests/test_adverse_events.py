from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from PySide6.QtWidgets import QApplication

import app.application
from app.application import AdverseEventError, AdverseEventService, EventBus, StudyLifecycleService
from app.application.exporting import StudyExportService
from app.application.reporting import ADVERSE_EVENTS_REPORT, MedicalReportService
from app.config import DataMode
from app.domain import EventCategory, Patient
from app.i18n import i18n, LANGUAGES
from app.storage import AcquisitionRecordingStore, Database, RepositoryBundle
from app.screens.reports_screen import _report_text
from app.screens.service_info_screen import AddEventDialog, ServiceInfoScreen


class _Clock:
    def __init__(self, value):
        self.value = value

    def __call__(self):
        return self.value


class AdverseEventServiceTest(unittest.TestCase):
    def test_fromfile_mode_persists_live_and_retrospective_journal_entries(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "fromfile.sqlite3"
            db = Database(path, DataMode.FROMFILE)
            repos = RepositoryBundle.build(db)
            patient = Patient(external_id="FROMFILE-JOURNAL")
            repos.patients.save(patient)
            clock = _Clock(datetime(2026, 11, 9, 19, 0, tzinfo=timezone.utc))
            lifecycle = StudyLifecycleService(
                repos.patients, repos.studies, repos.sessions, repos.settings,
                EventBus(), simulated=True, clock=clock,
            )
            lifecycle.select_patient(patient.id)
            study = lifecycle.create_study()
            lifecycle.prepare()
            lifecycle.start()
            service = AdverseEventService(
                repos.events, lifecycle, EventBus(), clock=clock
            )

            live = service.create(
                "operator_note", "Fromfile live note", service.default_author
            )
            clock.value += timedelta(seconds=5)
            lifecycle.stop()
            retrospective = service.create(
                "adverse_event", "Fromfile retrospective note",
                service.default_author,
                occurred_at_utc=service.default_occurred_at_utc,
                classification_code="1300",
            )
            updated = service.correct(retrospective.id, "Cable reconnected", service.default_author)
            self.assertEqual(updated.classification_code, "1300")
            self.assertEqual(updated.classification_name, "Подключение или установка")
            root = Path(directory)
            reports = MedicalReportService(repos, root / "reports")
            report = reports.create(
                study.id, live.occurred_at_utc, clock.value, title="Journal", kind=ADVERSE_EVENTS_REPORT,
            )
            self.assertIn("1300 — Подключение или установка", reports.render_text(report))
            export = StudyExportService(repos, AcquisitionRecordingStore(root / "raw", simulated=True))
            result = export.export(root / "export", "json", [study.id], ["events"])
            exported = json.loads(result.files[0].read_text(encoding="utf-8"))["studies"][0]["events"]
            original = next(row for row in exported if row["id"] == str(retrospective.id))
            self.assertEqual(original["classification_code"], "1300")
            self.assertEqual(original["classification_name"], "Подключение или установка")
            self.assertEqual(original["text"], "Fromfile retrospective note")
            db.close()

            reopened = Database(path, DataMode.FROMFILE)
            try:
                repository = RepositoryBundle.build(reopened).events
                events = repository.list_all()
                self.assertCountEqual(events, (live, retrospective, updated))
                self.assertCountEqual(repository.search(study.id, query="1300"), (retrospective, updated))
                self.assertTrue(all(event.study_id == study.id for event in events))
                self.assertTrue(all(event.author == "Оператор" for event in events))
            finally:
                reopened.close()

    def test_event_and_correction_are_append_only_and_survive_restart(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "simulation.sqlite3"
            db = Database(path, DataMode.SIMULATION)
            repos = RepositoryBundle.build(db)
            patient = Patient()
            repos.patients.save(patient)
            clock = _Clock(datetime(2026, 1, 1, 10, 0, tzinfo=timezone.utc))
            bus = EventBus()
            lifecycle = StudyLifecycleService(
                repos.patients, repos.studies, repos.sessions, repos.settings, bus,
                simulated=True, clock=clock,
            )
            lifecycle.select_patient(patient.id)
            lifecycle.create_study(author="operator-1")
            lifecycle.prepare()
            lifecycle.start()
            service = AdverseEventService(repos.events, lifecycle, bus, clock=clock)

            original = service.create(
                "adverse_event", "Desaturation", "operator-1",
                occurred_at_utc=clock.value,
            )
            clock.value += timedelta(seconds=10)
            correction = service.correct(
                original.id, "Desaturation confirmed", "operator-2"
            )
            self.assertEqual(correction.corrects_event_id, original.id)
            self.assertEqual(len(service.list_current(include_markers=False)), 2)
            self.assertIn(
                "Desaturation confirmed",
                _report_text("Report", "Patient", "01.01.2026", service.list_current()),
            )
            lifecycle.stop()
            ended_at = lifecycle.current_session.ended_at_utc
            self.assertEqual(service.default_occurred_at_utc, ended_at)
            retrospective = service.create(
                "operator_note", "Retrospective note", "Оператор",
                occurred_at_utc=ended_at,
            )
            self.assertEqual(retrospective.position_seconds, 10.0)
            with self.assertRaises(AdverseEventError):
                service.create(
                    "operator_note", "Outside session", "Оператор",
                    occurred_at_utc=ended_at + timedelta(seconds=1),
                )
            with self.assertRaises(AdverseEventError):
                service.create("unknown", "text", "operator-1")
            with self.assertRaises(AdverseEventError):
                service.create("adverse_phenomenon", "text", "operator-1", classification_code="1300")
            study_id = lifecycle.current_study.id
            db.close()

            reopened = Database(path, DataMode.SIMULATION)
            persisted = RepositoryBundle.build(reopened).events.search(
                study_id, category=EventCategory.ADVERSE_EVENT.value,
                query="confirmed",
            )
            self.assertEqual([event.id for event in persisted], [correction.id])
            reopened.close()

    def test_adverse_tab_saves_both_catalogs_and_filters_general_entries(self):
        app = QApplication.instance() or QApplication([])
        previous_language = i18n.lang
        self.addCleanup(i18n.set_language, previous_language)
        i18n.set_language("ru")
        with TemporaryDirectory() as directory:
            db = Database(Path(directory) / "journal.sqlite3", DataMode.SIMULATION)
            try:
                repos = RepositoryBundle.build(db)
                patient = Patient()
                repos.patients.save(patient)
                now = datetime.now(timezone.utc)
                clock = _Clock(now)
                bus = EventBus()
                lifecycle = StudyLifecycleService(
                    repos.patients, repos.studies, repos.sessions, repos.settings,
                    bus, simulated=True, clock=clock,
                )
                lifecycle.select_patient(patient.id)
                lifecycle.create_study()
                lifecycle.prepare()
                lifecycle.start()
                service = AdverseEventService(repos.events, lifecycle, bus, clock=clock)
                service.create("operator_note", "General log entry", "Operator")
                screen = ServiceInfoScreen(adverse_event_service=service)
                screen.resize(1280, 800)
                screen.show()
                screen._tabs.setCurrentIndex(screen._adverse_tab)

                def submit(dialog, event_type, code, description):
                    dialog._combo_type.setCurrentIndex(dialog._combo_type.findData(event_type))
                    self.assertFalse(dialog._btn_save.isEnabled())
                    dialog._combo_classification.setCurrentIndex(dialog._combo_classification.findData(code))
                    dialog._edit_desc.setPlainText(description)
                    dialog._btn_save.click()
                    return dialog.result()

                for event_type, code, description in (
                    ("svc_type_adverse_event", "1002", "Monitoring did not start"),
                    ("svc_type_adverse_phenom", "E171601", "Redness under an electrode"),
                ):
                    with patch.object(AddEventDialog, "exec",
                                      lambda dialog: submit(dialog, event_type, code, description)):
                        screen._btn_add.click()

                events = {event.classification_code: event for event in service.list_current()}
                self.assertEqual(events["1002"].classification_name, "Отказ активации")
                self.assertEqual(events["E171601"].classification_name, "Erythema")
                self.assertEqual(events["E171601"].text, "Redness under an electrode")
                self.assertEqual(screen._list_layout.count(), 3)  # Two rows and the stretch.
                for language in LANGUAGES:
                    i18n.set_language(language)
                    app.processEvents()
                    self.assertFalse(screen._tabs.tabText(screen._adverse_tab).startswith("["))
                screen.set_adverse_tab_visible(False)
                self.assertEqual(screen._tabs.currentIndex(), 0)
                self.assertFalse(screen._tabs.isTabVisible(screen._adverse_tab))
                self.assertEqual(screen._list_layout.count(), 4)
                screen.close()
            finally:
                db.close()


if __name__ == "__main__":
    unittest.main()
