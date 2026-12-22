import json
import hashlib
import os
import unittest
from base64 import b64decode
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unicodedata import normalize
from unittest.mock import patch
from uuid import uuid4

from app.application.engineering_settings import EngineeringSettingsService
from app.application.events import EventBus
from app.application.reporting import (
    ADVERSE_EVENTS_REPORT, PDF_TEMPLATE_VERSION, STUDY_REPORT,
    MedicalReportService, REPORT_TEMPLATE_VERSION, ReportError,
)
from app.application.report_trends import report_intervals, trend_chart_png
from app.config import DataMode
from app.domain import (
    AcquisitionSettings, DataQuality, Event, EventCategory, MonitoringSession,
    Patient, Study, TrendAggregate,
)
from app.storage import Database, RepositoryBundle


NOW = datetime(2026, 10, 27, 9, 0, tzinfo=timezone.utc)


class ReportingTest(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.database = Database(Path(self.temp.name) / "db.sqlite3", DataMode.SIMULATION)
        self.repositories = RepositoryBundle.build(self.database)
        self.engineering = EngineeringSettingsService(self.repositories.settings, EventBus())
        self.service = MedicalReportService(
            self.repositories, Path(self.temp.name) / "reports", engineering_settings=self.engineering,
        )
        self.patient = Patient(external_id="P-900", family_name="Иванов", given_name="Иван",
                               created_at_utc=NOW, updated_at_utc=NOW)
        self.study = Study(patient_id=self.patient.id, settings=AcquisitionSettings(),
                           simulated=True, created_at_utc=NOW, updated_at_utc=NOW + timedelta(minutes=10))
        self.session = MonitoringSession(study_id=self.study.id, started_at_utc=NOW,
                                         ended_at_utc=NOW + timedelta(minutes=10), simulated=True)
        self.repositories.patients.save(self.patient)
        self.repositories.studies.save(self.study)
        self.repositories.sessions.save(self.session)
        self.repositories.trends.append(TrendAggregate(
            study_id=self.study.id, session_id=self.session.id,
            interval_start_utc=NOW + timedelta(minutes=1), interval_end_utc=NOW + timedelta(minutes=2),
            position_seconds=60, aggregation_kind="interval", sample_count=20,
            global_value=10, right_value=6, left_value=4, roi_values=(1,2,3,4,5,6,7,8),
            respiratory_rate_bpm=16, quality=DataQuality.VALID,
            algorithm_version="trend-v1", simulated=True,
            metric_values=(("right_left_ratio", 1.5), ("ventral_dorsal_ratio", 0.75),
                           ("eeli_au", 4.5), ("tvi_au", 3.2)),
        ))
        self.repositories.events.append(self.study.id, Event(
            study_id=self.study.id, session_id=self.session.id,
            occurred_at_utc=NOW + timedelta(minutes=3), category=EventCategory.ADVERSE_EVENT,
            text="Кашель", author="Оператор", created_at_utc=NOW + timedelta(minutes=3),
            simulated=True,
        ))

    def tearDown(self):
        self.database.close()
        self.temp.cleanup()

    def test_snapshot_uses_persisted_values_and_remains_reproducible(self):
        report = self.service.create(
            self.study.id, NOW, NOW + timedelta(minutes=5), title="Контрольный отчёт",
            created_at_utc=NOW + timedelta(minutes=6),
        )
        snapshot = json.loads(report.snapshot_json)
        self.assertEqual(report.template_version, REPORT_TEMPLATE_VERSION)
        self.assertEqual(snapshot["summary"]["respiratory_rate_bpm_mean"], 16)
        self.assertEqual(snapshot["summary"]["right_left_ratio"], 1.5)
        self.assertEqual(snapshot["summary"]["roi_means"], [1,2,3,4,5,6,7,8])
        self.assertEqual(snapshot["events"][0]["text"], "Кашель")
        self.assertEqual(snapshot["breathing"]["type"], "undetermined")
        original = report.snapshot_json
        self.repositories.events.append(self.study.id, Event(
            study_id=self.study.id, session_id=self.session.id,
            occurred_at_utc=NOW + timedelta(minutes=4), category=EventCategory.MARKER,
            text="Позднее событие", created_at_utc=NOW + timedelta(minutes=4), simulated=True,
        ))
        self.assertEqual(self.repositories.reports.get(report.id).snapshot_json, original)
        self.assertNotIn("Позднее событие", self.service.render_text(report.id))
        preview = self.service.render_text(report.id, format_number=lambda value: f"{value:.2f}")
        self.assertIn("ЧД: 16,00 вд/мин", preview)
        self.assertIn("Соотношение R/L: 150,00 %", preview)
        self.assertIn("Соотношение V/D: 75,00 %", preview)

    def test_screen_generates_distinct_study_and_adverse_events_reports(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication
        import pdfplumber

        from app.i18n import i18n, t
        from app.screens.reports_screen import ReportsScreen, _qt_utc

        app = QApplication.instance() or QApplication([])
        for minute, event_type, code, name, description in (
            (2, "adverse_event", "1002", "Отказ активации", "Аппарат не запустился"),
            (4, "adverse_phenomenon", "E171601", "Erythema", "Покраснение под электродом"),
            (8, "adverse_event", "1300", "Подключение или установка", "Запись за пределами периода"),
        ):
            occurred = NOW + timedelta(minutes=minute)
            self.repositories.events.append(self.study.id, Event(
                study_id=self.study.id, session_id=self.session.id,
                occurred_at_utc=occurred, created_at_utc=occurred, category=EventCategory.ADVERSE_EVENT,
                event_type=event_type, text=description, classification_code=code,
                classification_name=name, simulated=True,
            ))

        screen = ReportsScreen(self.service)
        try:
            screen._to.setDateTime(_qt_utc(NOW + timedelta(minutes=5)))
            with patch("app.screens.reports_screen.QMessageBox.warning") as warning:
                screen._btn_generate.click()
                screen._combo_kind.setCurrentIndex(screen._combo_kind.findData(ADVERSE_EVENTS_REPORT))
                screen._btn_generate.click()
                warning.assert_not_called()
            reports = {self.service.snapshot(report)["kind"]: report for report in self.service.list_reports()}
            self.assertEqual(set(reports), {STUDY_REPORT, ADVERSE_EVENTS_REPORT})
            study, adverse = reports[STUDY_REPORT], reports[ADVERSE_EVENTS_REPORT]
            self.assertEqual(study.title, t("rep_kind_study"))
            self.assertEqual(adverse.title, t("rep_kind_adverse"))
            self.assertEqual([event["text"] for event in self.service.snapshot(study)["events"]], ["Кашель"])
            snapshot = self.service.snapshot(adverse)
            self.assertEqual([event["classification_code"] for event in snapshot["events"]], ["1002", "E171601"])
            self.assertTrue({"trends", "breathing", "summary"}.isdisjoint(snapshot))

            with pdfplumber.open(adverse.file_name) as pdf:
                pdf_text = " ".join(
                    word for page in pdf.pages for word in (page.extract_text() or "").split()
                )
            for output in (self.service.render_text(adverse), self.service.render_html(adverse), pdf_text):
                for expected in ("1002", "E171601", "Аппарат не запустился", "Покраснение под электродом"):
                    self.assertIn(expected, output)
                for excluded in ("Кашель", "Запись за пределами периода", t("rep_metrics", language=i18n.lang)):
                    self.assertNotIn(excluded, output)
            screen.set_report_kind_selector_visible(False)
            self.assertEqual(screen._combo_kind.currentData(), STUDY_REPORT)
            self.assertTrue(screen._kind_row.isHidden())
        finally:
            screen.close()

    def test_period_is_validated_against_session(self):
        with self.assertRaises(ReportError):
            self.service.create(self.study.id, NOW + timedelta(minutes=5), NOW, title="x")
        with self.assertRaises(ReportError):
            self.service.create(
                self.study.id, NOW + timedelta(days=1), NOW + timedelta(days=1, minutes=1), title="x"
            )

    def test_pdf_is_searchable_and_file_reference_checksum_are_persisted(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance() or QApplication([])
        report = self.service.create(
            self.study.id, NOW, NOW + timedelta(minutes=5), title="Отчёт ЭИТ",
            language="ru", created_at_utc=NOW + timedelta(minutes=6),
        )
        target = Path(self.temp.name) / "report.pdf"
        updated = self.service.generate_pdf(report, target, software_version="test-1.2.3")
        self.assertTrue(target.read_bytes().startswith(b"%PDF"))
        self.assertEqual(updated.file_name, str(target))
        self.assertEqual(updated.checksum_sha256, hashlib.sha256(target.read_bytes()).hexdigest())
        import pdfplumber
        with pdfplumber.open(target) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
            self.assertTrue(any(page.images for page in pdf.pages))
            self.assertIn(f"1/{len(pdf.pages)}", text)
        self.assertIn("Отчёт ЭИТ", text)
        self.assertIn(str(self.study.id), text)

    def test_report_trend_summary_uses_complete_valid_intervals_and_reports_durations(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication

        app = QApplication.instance() or QApplication([])
        self.repositories.sessions.save(replace(self.session, accumulated_pause_seconds=45))
        existing, = self.repositories.trends.list_range(self.study.id, NOW, NOW + timedelta(minutes=5))
        self.repositories.trends.append(replace(
            existing, id=uuid4(), interval_start_utc=NOW + timedelta(minutes=2),
            interval_end_utc=NOW + timedelta(minutes=3), respiratory_rate_bpm=20,
        ))
        self.repositories.trends.append(replace(
            existing, id=uuid4(), interval_start_utc=NOW + timedelta(minutes=3),
            interval_end_utc=NOW + timedelta(minutes=4), respiratory_rate_bpm=90, quality=DataQuality.DEGRADED,
        ))
        self.repositories.trends.append(replace(
            existing, id=uuid4(), interval_start_utc=NOW + timedelta(minutes=4),
            interval_end_utc=NOW + timedelta(minutes=6), respiratory_rate_bpm=99,
        ))
        report = self.service.create(
            self.study.id, NOW, NOW + timedelta(minutes=5), title="Сводка",
            include_trend_charts=False,
        )
        self.assertEqual(self.service.snapshot(report)["summary"]["respiratory_rate_bpm_mean"], 18)
        html = self.service.render_html(report)
        for expected in ("00:10:00", "00:09:15", "00:05:00", "Таблица трендов", "1/1", "0/1"):
            self.assertIn(expected, html)
        self.assertNotIn("Графики трендов", html)
        preview = self.service.render_text(report)
        self.assertIn("ЧД: 18 вд/мин (Минимум: 16, Максимум: 20)", preview)
        self.assertIn("В норме: 2, Сниженное: 1", preview)

    def test_trend_chart_uses_data_span_and_preserves_internal_time_gaps(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtGui import QImage
        from PySide6.QtWidgets import QApplication

        app = QApplication.instance() or QApplication([])
        day = NOW + timedelta(days=8)
        self.repositories.sessions.save(replace(self.session, ended_at_utc=day + timedelta(minutes=10)))
        example, = self.repositories.trends.list_range(self.study.id, NOW, NOW + timedelta(minutes=5))
        for start, duration, quality in (
            (NOW + timedelta(minutes=4), 30, DataQuality.DEGRADED),
            (day, 20, DataQuality.VALID),
            (day + timedelta(seconds=400), 20, DataQuality.VALID),
            (day + timedelta(minutes=9), 30, DataQuality.DEGRADED),
        ):
            self.repositories.trends.append(replace(
                example, id=uuid4(), interval_start_utc=start,
                interval_end_utc=start + timedelta(seconds=duration), quality=quality,
                respiratory_rate_bpm=16 + 1e-14 if start > day else 16,
                global_value=-4 if start == day else 6,
            ))
        report_start = NOW + timedelta(minutes=3)
        report = self.service.create(
            self.study.id, report_start, day + timedelta(minutes=10),
            title="Отчёт за восемь суток",
        )
        snapshot = self.service.snapshot(report)
        intervals = report_intervals(snapshot)
        chart = trend_chart_png(intervals, "ru")
        self.assertIsNotNone(chart)
        self.assertEqual(chart.start, (day - report_start).total_seconds())
        self.assertEqual(chart.end - chart.start, 420)
        self.assertEqual(len(intervals), 4)
        html = self.service.render_html(report)
        self.assertIn("Данные на графиках с 04.11.2026 09:00:00 UTC по 04.11.2026 09:07:00 UTC.", html)
        self.assertEqual(report.period_start_utc, report_start)

        chart_image = QImage.fromData(b64decode(chart.image_base64))
        # Both intervals have visible width and leave the 380-second gap empty.
        blue = 0xff175f9c
        self.assertTrue(all(chart_image.pixel(x, 122) == blue for x in (128, 139, 578, 590)))
        self.assertFalse(any(chart_image.pixel(x, 122) == blue for x in range(149, 570)))
        # Negative and positive intervals are on opposite sides of the zero line.
        green = 0xff006758
        self.assertEqual(chart_image.pixel(780, 155), green)
        self.assertEqual(chart_image.pixel(1235, 110), green)
        self.assertNotEqual(chart_image.pixel(780, 110), green)
        self.assertNotEqual(chart_image.pixel(1235, 155), green)

    def test_report_precision_follows_engineering_settings_and_rebuilds_saved_pdf(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication
        import pdfplumber

        app = QApplication.instance() or QApplication([])
        report = self.service.create(self.study.id, NOW, NOW + timedelta(minutes=5), title="Округление")
        original_path = self.service.pdf_path(report)
        original = self.repositories.reports.get(report.id)
        self.assertEqual(original.pdf_decimal_places, 0)
        self.assertIn("ЧД: 16 вд/мин", self.service.render_text(report))
        original_bytes = original_path.read_bytes()

        self.engineering.save(replace(self.engineering.current, display_decimal_places=2))
        self.assertIn("ЧД: 16,00 вд/мин", self.service.render_text(report))
        html = self.service.render_html(report)
        self.assertIn("<td>16,00</td><td>10,00</td><td>4,50</td><td>3,20</td>", html)
        self.assertIn("<td>%</td><td>150,00</td><td>150,00</td><td>150,00</td>", html)
        self.assertIn("<td>%</td><td>75,00</td><td>75,00</td><td>75,00</td>", html)
        rebuilt = self.service.pdf_path(report)
        self.assertNotEqual(rebuilt, original_path)
        self.assertEqual(original_bytes, original_path.read_bytes())
        self.assertEqual(self.service.pdf_path(report), rebuilt)
        current = self.repositories.reports.get(report.id)
        self.assertEqual(current.pdf_decimal_places, 2)
        self.assertEqual(current.snapshot_json, original.snapshot_json)
        with pdfplumber.open(rebuilt) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        self.assertIn("16,00", text)
        self.assertIn("3,20", text)

    def test_report_screen_generates_pdf_for_short_session_with_exact_utc_bounds(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication
        from app.screens.reports_screen import ReportsScreen

        app = QApplication.instance() or QApplication([])
        start = NOW + timedelta(microseconds=100)
        end = NOW + timedelta(microseconds=200)
        self.repositories.sessions.save(replace(
            self.session, started_at_utc=start, ended_at_utc=end,
        ))
        service = MedicalReportService(self.repositories, Path(self.temp.name) / "reports")
        with patch("app.screens.reports_screen.QMessageBox.warning") as warning:
            screen = ReportsScreen(service)
            try:
                screen._btn_generate.click()
                warning.assert_not_called()
                report, = service.list_reports()
                self.assertEqual((report.period_start_utc, report.period_end_utc), (start, end))
                self.assertEqual(screen._preview_stack.currentWidget(), screen._preview)
                self.assertTrue(Path(report.file_name).read_bytes().startswith(b"%PDF"))
            finally:
                screen.close()

    def test_report_outputs_use_snapshot_language_for_labels_units_numbers_and_dates(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication
        import pdfplumber
        from app.i18n import t

        app = QApplication.instance() or QApplication([])
        self.engineering.save(replace(self.engineering.current, display_decimal_places=1))
        samples = {
            "ru": ("Пациент", "ЧД", "вд/мин", "а.е.", "150,0", "75,0", "27.10.2026", "Замечание оператора", "(Оператор)"),
            "en": ("Patient", "Respiratory rate", "br/min", "a.u.", "150.0", "75.0", "2026-10-27", "Operator note", "(Operator)"),
            "zh": ("患者", "呼吸频率", "次/分", "任意单位", "150.0", "75.0", "2026年10月27日", "操作员备注", "(操作员)"),
            "vi": ("Bệnh nhân", "Tần số thở", "lần/phút", "đ.v.q.ư.", "150,0", "75,0", "27/10/2026", "Ghi chú của thao tác viên", "(Thao tác viên)"),
        }
        for language, expected in samples.items():
            with self.subTest(language=language):
                report = self.service.create(
                    self.study.id, NOW, NOW + timedelta(minutes=5),
                    title=f"report-{language}", language=language,
                )
                target = Path(self.temp.name) / f"{language}.pdf"
                self.service.generate_pdf(report, target)
                with pdfplumber.open(target) as pdf:
                    pdf_text = "\n".join(page.extract_text() or "" for page in pdf.pages)
                    device_name = t("app_title", language=language)
                    self.assertEqual(pdf.metadata["Creator"], device_name)
                    for page in pdf.pages:
                        page_text = normalize("NFKC", page.extract_text() or "")
                        self.assertIn("".join(device_name.split()), "".join(page_text.split()))
                for output in (self.service.render_text(report), self.service.render_html(report), pdf_text):
                    for label in (*expected, "Кашель"):
                        self.assertIn(label, normalize("NFKC", output))
                    for code in ("operator_note", "undetermined"):
                        self.assertNotIn(code, output)

    def test_pdf_from_an_older_template_is_rebuilt_from_the_saved_snapshot(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication

        app = QApplication.instance() or QApplication([])
        root = Path(self.temp.name)
        service = MedicalReportService(self.repositories, root / "reports")
        report = service.create(self.study.id, NOW, NOW + timedelta(minutes=5), title="Stored report", language="vi")
        legacy_snapshot = service.snapshot(report)
        legacy_snapshot.pop("kind")
        report = replace(report, snapshot_json=json.dumps(legacy_snapshot, ensure_ascii=False))
        self.repositories.reports.save(report)
        previous = root / "previous.pdf"
        outdated = service.generate_pdf(report, previous)
        self.repositories.reports.save(replace(outdated, pdf_template_version=None))
        original_bytes = previous.read_bytes()

        current = service.pdf_path(outdated)
        saved = self.repositories.reports.get(report.id)
        self.assertEqual(saved.snapshot_json, report.snapshot_json)
        self.assertEqual(saved.pdf_template_version, PDF_TEMPLATE_VERSION)
        self.assertEqual(service.pdf_path(outdated), current)
        self.assertEqual(previous.read_bytes(), original_bytes)
        self.assertTrue(current.read_bytes().startswith(b"%PDF-"))

    def test_saved_report_opens_as_pdf_and_can_save_a_copy(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtPdfWidgets import QPdfView
        from PySide6.QtWidgets import QApplication, QDialog
        from app.screens.reports_screen import ReportsScreen

        app = QApplication.instance() or QApplication([])
        root = Path(self.temp.name)
        service = MedicalReportService(self.repositories, root / "reports")
        report = service.create(self.study.id, NOW, NOW + timedelta(minutes=5), title="PDF report")
        destination = root / "saved report.pdf"
        screen = ReportsScreen(service)

        def verify_preview(dialog):
            viewer = dialog.findChild(QPdfView)
            self.assertIsNotNone(viewer)
            self.assertGreater(viewer.document().pageCount(), 0)
            return QDialog.DialogCode.Accepted

        try:
            with (
                patch("app.screens.reports_screen.QDialog.exec", autospec=True,
                      side_effect=verify_preview) as preview,
                patch("app.screens.reports_screen.QMessageBox.warning") as warning,
            ):
                row = screen._rows[0]
                row._view.click()
                preview.assert_called_once()
                generated = self.repositories.reports.get(report.id)
                original = Path(generated.file_name)
                self.assertTrue(original.is_file())
                with (
                    patch("app.screens.reports_screen.QFileDialog.exec",
                          return_value=QDialog.DialogCode.Accepted),
                    patch("app.screens.reports_screen.QFileDialog.selectedFiles",
                          return_value=[str(destination)]),
                ):
                    row._download.click()
                self.assertEqual(destination.read_bytes(), original.read_bytes())
                self.assertEqual(self.repositories.reports.get(report.id).file_name, str(original))

                with patch("app.screens.reports_screen.QFileDialog.exec",
                           return_value=QDialog.DialogCode.Rejected):
                    with patch.object(service, "save_pdf_copy") as save:
                        row._download.click()
                        save.assert_not_called()
                screen.set_pdf_actions_visible(preview=False, download=False)
                screen.refresh()
                self.assertTrue(screen._rows[0]._view.isHidden())
                self.assertTrue(screen._rows[0]._download.isHidden())
                warning.assert_not_called()
        finally:
            screen.close()


if __name__ == "__main__":
    unittest.main()
