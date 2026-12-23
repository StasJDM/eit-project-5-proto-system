"""Creation and preview of reproducible reports from persisted studies."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import logging
from pathlib import Path

from PySide6.QtCore import QDateTime, QSize, QTimeZone, Qt
from PySide6.QtGui import QFont
from PySide6.QtPdf import QPdfDocument
from PySide6.QtPdfWidgets import QPdfView
from PySide6.QtWidgets import (
    QComboBox, QDateTimeEdit, QDialog, QFileDialog, QFrame, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QPushButton, QScrollArea, QScroller, QStackedWidget, QTextEdit,
    QStyledItemDelegate, QVBoxLayout, QWidget,
)
from PySide6.QtGui import QTextDocument
from PySide6.QtPrintSupport import QPrintDialog, QPrinter

from ..application.engineering_settings import DEFAULT_DISPLAY_DECIMAL_PLACES
from ..application.reporting import ADVERSE_EVENTS_REPORT, STUDY_REPORT, MedicalReportService, ReportError
from ..i18n import i18n, t
from ..styles import C, FONT_BASE, FONT_TITLE, configure_action_btn, yellow_btn_style
from ..technical_logging import get_logger, technical_event
from ..widgets.wrapped_combo import WrappedComboBox


_logger = get_logger("reports")
_UTC_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_MILLISECOND = timedelta(milliseconds=1)
_REPORT_KIND_LABELS = {
    STUDY_REPORT: "rep_kind_study",
    ADVERSE_EVENTS_REPORT: "rep_kind_adverse",
}
_REPORT_KIND_SELECTOR_LABEL = "sys_element_reports_kind_selector"


def _qt_utc(value: datetime) -> QDateTime:
    return QDateTime.fromMSecsSinceEpoch((value - _UTC_EPOCH) // _MILLISECOND, QTimeZone.utc())


def _read_period_bound(editor: QDateTimeEdit, default: datetime) -> datetime:
    milliseconds = editor.dateTime().toMSecsSinceEpoch()
    # Keep the stored microseconds when the operator uses the prefilled bound.
    if milliseconds == (default - _UTC_EPOCH) // _MILLISECOND:
        return default
    return _UTC_EPOCH + milliseconds * _MILLISECOND


class _SectionBox(QWidget):
    def __init__(self, title_key, parent=None):
        super().__init__(parent)
        self._title_key = title_key
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        header = QWidget()
        header.setFixedHeight(32)
        header.setStyleSheet(f"background:{C['blue_dark']};border:1px solid {C['border']};")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 0, 10, 0)
        self._title = QLabel(t(title_key))
        self._title.setStyleSheet(f"color:white;font-size:{FONT_TITLE}px;font-weight:bold;")
        header_layout.addWidget(self._title)
        root.addWidget(header)
        body = QWidget()
        body.setStyleSheet(f"background:{C['bg_panel']};border:1px solid {C['border']};")
        self.body_layout = QVBoxLayout(body)
        self.body_layout.setContentsMargins(10, 10, 10, 10)
        root.addWidget(body)

    def retranslate(self):
        self._title.setText(t(self._title_key))


class _ReportRow(QWidget):
    def __init__(self, report, patient_name, on_view, on_download, on_print, parent=None):
        super().__init__(parent)
        self.report = report
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 5, 8, 5)
        self._patient_name = patient_name
        self._text = QLabel()
        self._text.setTextFormat(Qt.TextFormat.PlainText)
        self._text.setWordWrap(True)
        self._text.setStyleSheet(f"color:{C['text']};font-size:{FONT_BASE}px;")
        layout.addWidget(self._text)
        actions = QHBoxLayout()
        layout.addLayout(actions)
        self._view = QPushButton(t("rep_btn_view"))
        self._view.clicked.connect(lambda: on_view(report))
        actions.addWidget(self._view)
        self._download = QPushButton(t("rep_btn_save_pdf"))
        self._download.clicked.connect(lambda: on_download(report))
        actions.addWidget(self._download)
        self._print = QPushButton(t("rep_btn_print"))
        self._print.clicked.connect(lambda: on_print(report))
        actions.addWidget(self._print)
        for button in (self._view, self._download, self._print):
            button.setMinimumHeight(44)
        self.setStyleSheet(f"background:{C['bg_card']};border:1px solid {C['border']};")
        self.retranslate()

    def retranslate(self):
        title = self.report.title or t("rep_default_title")
        created = self.report.created_at_utc.astimezone().strftime("%d.%m.%Y %H:%M")
        self._text.setText(f"{title}\n{self._patient_name} · {created}")
        self._view.setText(t("rep_btn_view"))
        self._download.setText(t("rep_btn_save_pdf"))
        self._print.setText(t("rep_btn_print"))


class ReportsScreen(QWidget):
    def __init__(self, report_service: MedicalReportService | None = None, parent=None):
        super().__init__(parent)
        self._service = report_service
        self._display_decimal_places = DEFAULT_DISPLAY_DECIMAL_PLACES
        self._selected_report = None
        self._default_period: tuple[datetime, datetime] | None = None
        self._preview_enabled = True
        self._pdf_download_enabled = True
        self._trend_charts_enabled = True
        self._trend_table_enabled = True
        self._rows: list[_ReportRow] = []
        self.setStyleSheet(f"background:{C['bg_main']};")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(10, 10, 10, 10)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        content = QWidget()
        scroll.setWidget(content)
        outer.addWidget(scroll, 1)
        columns = QHBoxLayout(content)

        left = QVBoxLayout()
        columns.addLayout(left, 38)
        self._box_list = _SectionBox("rep_saved_reports")
        self._list_layout = self._box_list.body_layout
        self._btn_new = QPushButton(t("rep_new_btn"))
        self._btn_new.setStyleSheet(yellow_btn_style())
        self._btn_new.clicked.connect(self._new_report)
        self._list_layout.addWidget(self._btn_new)
        left.addWidget(self._box_list)
        left.addStretch()

        right = QVBoxLayout()
        columns.addLayout(right, 62)
        self._box_form = _SectionBox("rep_create_new")
        form = self._box_form.body_layout
        self._kind_row = QWidget()
        kind_layout = QVBoxLayout(self._kind_row)
        kind_layout.setContentsMargins(0, 0, 0, 0)
        self._lbl_kind = QLabel(t(_REPORT_KIND_SELECTOR_LABEL))
        self._lbl_kind.setWordWrap(True)
        self._combo_kind = QComboBox()
        self._combo_kind.setMinimumHeight(48)
        self._combo_kind.setItemDelegate(QStyledItemDelegate(self._combo_kind))
        self._lbl_kind.setBuddy(self._combo_kind)
        for index, (kind, label) in enumerate(_REPORT_KIND_LABELS.items()):
            self._combo_kind.addItem(t(label), kind)
            self._combo_kind.setItemData(index, QSize(0, 48), Qt.SizeHintRole)
        kind_layout.addWidget(self._lbl_kind)
        kind_layout.addWidget(self._combo_kind)
        form.addWidget(self._kind_row)
        patient_row = QHBoxLayout()
        self._lbl_patient = QLabel(t("rep_patient") + ":")
        patient_row.addWidget(self._lbl_patient)
        self._combo_study = WrappedComboBox()
        self._combo_study.currentIndexChanged.connect(self._sync_period)
        patient_row.addWidget(self._combo_study, 1)
        form.addLayout(patient_row)

        period = QHBoxLayout()
        self._lbl_period = QLabel(t("rep_period") + ":")
        form.addWidget(self._lbl_period)
        self._from = QDateTimeEdit()
        self._from.setDisplayFormat("dd.MM.yyyy HH:mm:ss")
        self._from.setTimeZone(QTimeZone.utc())
        period.addWidget(self._from)
        self._to = QDateTimeEdit()
        self._to.setDisplayFormat("dd.MM.yyyy HH:mm:ss")
        self._to.setTimeZone(QTimeZone.utc())
        period.addWidget(self._to)
        form.addLayout(period)

        name_row = QHBoxLayout()
        self._lbl_name = QLabel(t("rep_report_name") + ":")
        name_row.addWidget(self._lbl_name)
        self._name = QLineEdit()
        self._combo_kind.currentIndexChanged.connect(self._sync_kind)
        self._sync_kind()
        name_row.addWidget(self._name, 1)
        form.addLayout(name_row)
        self._btn_generate = QPushButton(t("rep_btn_generate"))
        self._btn_generate.setStyleSheet(yellow_btn_style())
        self._btn_generate.clicked.connect(self._generate)
        form.addWidget(self._btn_generate)
        right.addWidget(self._box_form)

        self._box_preview = _SectionBox("rep_preview_title")
        self._preview_stack = QStackedWidget()
        self._empty = QLabel(t("rep_preview_empty"))
        self._empty.setAlignment(Qt.AlignCenter)
        self._preview_stack.addWidget(self._empty)
        self._preview = QTextEdit()
        self._preview.setReadOnly(True)
        self._preview.setFont(QFont("DejaVu Sans Mono", FONT_BASE))
        self._preview_stack.addWidget(self._preview)
        self._box_preview.body_layout.addWidget(self._preview_stack)
        right.addWidget(self._box_preview, 1)

        bottom = QHBoxLayout()
        outer.addLayout(bottom)
        self._btn_start = QPushButton(t("btn_start"))
        self._btn_start.setObjectName("btn_start")
        self._btn_start.setFixedHeight(52)
        bottom.addWidget(self._btn_start)
        bottom.addStretch()
        self._btn_reset = QPushButton(t("rep_btn_reset"))
        configure_action_btn(self._btn_reset, 180)
        self._btn_reset.clicked.connect(self._new_report)
        bottom.addWidget(self._btn_reset)
        self._btn_print_bottom = QPushButton(t("rep_btn_print"))
        configure_action_btn(self._btn_print_bottom, 140)
        self._btn_print_bottom.clicked.connect(lambda: self._print_report(self._selected_report))
        bottom.addWidget(self._btn_print_bottom)
        self.refresh()
        i18n.language_changed.connect(self.retranslate)

    def refresh(self):
        self._combo_study.blockSignals(True)
        self._combo_study.clear()
        if self._service is not None:
            for study in self._service.studies():
                patient = self._service._repositories.patients.get(study.patient_id)
                name = _patient_name(patient)
                self._combo_study.addItem(f"{name} · {str(study.id)[:8]}", study.id)
        self._combo_study.blockSignals(False)
        self._combo_study.update_text_height()
        self._refresh_rows()
        self._sync_period()

    def _refresh_rows(self):
        for row in self._rows:
            row.hide()
            self._list_layout.removeWidget(row)
            row.deleteLater()
        self._rows.clear()
        if self._service is None:
            return
        for report in self._service.list_reports():
            study = self._service._repositories.studies.get(report.study_id)
            patient = self._service._repositories.patients.get(study.patient_id) if study else None
            row = _ReportRow(
                report, _patient_name(patient), self._open_pdf, self._download_pdf, self._print_report,
            )
            row._view.setVisible(self._preview_enabled)
            row._download.setVisible(self._pdf_download_enabled)
            self._list_layout.addWidget(row)
            self._rows.append(row)

    def set_pdf_actions_visible(self, *, preview: bool, download: bool) -> None:
        self._preview_enabled = preview
        self._pdf_download_enabled = download
        self._box_preview.setVisible(preview)
        for row in self._rows:
            row._view.setVisible(preview)
            row._download.setVisible(download)

    def set_report_trend_sections(self, *, charts: bool, table: bool) -> None:
        self._trend_charts_enabled = charts
        self._trend_table_enabled = table

    def set_report_kind_selector_visible(self, visible: bool) -> None:
        if not visible:
            self._combo_kind.setCurrentIndex(self._combo_kind.findData(STUDY_REPORT))
        self._kind_row.setVisible(visible)

    def _sync_kind(self):
        self._name.setPlaceholderText(t(_REPORT_KIND_LABELS[self._combo_kind.currentData()]))

    def _sync_period(self):
        self._default_period = None
        if self._service is None or self._combo_study.currentData() is None:
            return
        study = self._service._repositories.studies.get(self._combo_study.currentData())
        session = self._service._repositories.sessions.get_for_study(study.id)
        start = session.started_at_utc if session and session.started_at_utc else study.created_at_utc
        end = session.ended_at_utc if session and session.ended_at_utc else study.updated_at_utc
        end = max(start, end)
        self._default_period = start, end
        self._from.setDateTime(_qt_utc(start))
        self._to.setDateTime(_qt_utc(end))

    def _new_report(self):
        self._selected_report = None
        self._name.clear()
        self._preview.clear()
        self._preview_stack.setCurrentIndex(0)

    def _generate(self):
        if self._service is None:
            return
        study_id = self._combo_study.currentData()
        if study_id is None or self._default_period is None:
            QMessageBox.warning(self, t("study_action_error_title"), t("exp_no_studies"))
            return
        start, end = self._default_period
        kind = self._combo_kind.currentData()
        title = self._name.text().strip() or t(_REPORT_KIND_LABELS[kind])
        operation = "create"
        try:
            report = self._service.create(
                study_id,
                _read_period_bound(self._from, start),
                _read_period_bound(self._to, end),
                title=title,
                language=i18n.lang,
                kind=kind,
                include_trend_charts=self._trend_charts_enabled,
                include_trend_table=self._trend_table_enabled,
            )
            operation = "generate_pdf"
            report = self._service.generate_pdf(report)
        except Exception as exc:
            technical_event(
                _logger, logging.ERROR, "report.failed",
                operation=operation, error_type=type(exc).__name__, result="failed",
            )
            QMessageBox.warning(
                self, t("study_action_error_title"), t("rep_generation_error")
            )
            return
        self._refresh_rows()
        self._view(report)

    def set_decimal_places(self, decimal_places: int) -> None:
        if decimal_places != self._display_decimal_places:
            self._display_decimal_places = decimal_places
            self._view(self._selected_report)

    def _view(self, report):
        if report is None or self._service is None:
            return
        self._selected_report = report
        try:
            self._preview.setPlainText(self._service.render_text(report))
        except ReportError:
            QMessageBox.warning(
                self, t("study_action_error_title"), t("rep_preview_error")
            )
            return
        self._preview_stack.setCurrentIndex(1)

    def _open_pdf(self, report):
        if self._service is None or not self._preview_enabled:
            return
        dialog = QDialog(self)
        dialog.setWindowTitle(t("rep_pdf_preview"))
        document = QPdfDocument(dialog)
        try:
            path = self._service.pdf_path(report)
            if document.load(str(path)) != QPdfDocument.Error.None_ or document.pageCount() == 0:
                raise ReportError("cannot load PDF")
        except (ReportError, OSError, ValueError, KeyError) as exc:
            self._show_pdf_error("preview_pdf", "rep_preview_error", exc)
            dialog.deleteLater()
            return

        if report.snapshot_json is not None:
            self._view(report)
        layout = QVBoxLayout(dialog)
        viewer = QPdfView(dialog)
        viewer.setDocument(document)
        viewer.setPageMode(QPdfView.PageMode.MultiPage)
        viewer.setZoomMode(QPdfView.ZoomMode.FitToWidth)
        QScroller.grabGesture(viewer.viewport(), QScroller.TouchGesture)
        layout.addWidget(viewer, 1)
        actions = QHBoxLayout()
        actions.addStretch()
        if self._pdf_download_enabled:
            download = QPushButton(t("rep_btn_save_pdf"), dialog)
            configure_action_btn(download)
            download.clicked.connect(lambda: self._download_pdf(report, parent=dialog))
            actions.addWidget(download)
        close = QPushButton(t("rep_btn_close"), dialog)
        configure_action_btn(close)
        close.clicked.connect(dialog.accept)
        actions.addWidget(close)
        layout.addLayout(actions)
        dialog.resize(self.size())
        dialog.exec()
        document.close()
        dialog.deleteLater()

    def _download_pdf(self, report, *, parent=None):
        if self._service is None or not self._pdf_download_enabled:
            return
        dialog = QFileDialog(parent or self, t("rep_btn_save_pdf"))
        dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        dialog.setNameFilter(t("rep_pdf_filter"))
        dialog.setDefaultSuffix("pdf")
        dialog.selectFile(f"report_{report.id}.pdf")
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        files = dialog.selectedFiles() if accepted else []
        dialog.deleteLater()
        if not files:
            return
        try:
            self._service.save_pdf_copy(report, Path(files[0]))
        except (ReportError, OSError, ValueError, KeyError) as exc:
            self._show_pdf_error("save_pdf", "rep_pdf_save_error", exc, parent=parent)

    def _show_pdf_error(self, operation, message, error, *, parent=None):
        technical_event(
            _logger, logging.ERROR, "report.failed",
            operation=operation, error_type=type(error).__name__, result="failed",
        )
        QMessageBox.warning(parent or self, t("study_action_error_title"), t(message))

    def _print_report(self, report):
        if report is None or self._service is None:
            return
        self._view(report)
        printer = QPrinter(QPrinter.HighResolution)
        dialog = QPrintDialog(printer, self)
        if dialog.exec() != QPrintDialog.Accepted:
            return
        try:
            document = QTextDocument()
            document.setHtml(self._service.render_html(report))
            document.print_(printer)
        except Exception:
            QMessageBox.warning(
                self, t("study_action_error_title"), t("rep_print_error")
            )

    def retranslate(self):
        self._box_list.retranslate()
        self._box_form.retranslate()
        self._box_preview.retranslate()
        self._btn_new.setText(t("rep_new_btn"))
        self._lbl_patient.setText(t("rep_patient") + ":")
        self._lbl_period.setText(t("rep_period") + ":")
        self._lbl_name.setText(t("rep_report_name") + ":")
        self._btn_generate.setText(t("rep_btn_generate"))
        self._empty.setText(t("rep_preview_empty"))
        self._btn_start.setText(t("btn_start"))
        self._btn_reset.setText(t("rep_btn_reset"))
        self._btn_print_bottom.setText(t("rep_btn_print"))
        self._lbl_kind.setText(t(_REPORT_KIND_SELECTOR_LABEL))
        for kind, label in _REPORT_KIND_LABELS.items():
            self._combo_kind.setItemText(self._combo_kind.findData(kind), t(label))
        self._sync_kind()
        for row in self._rows:
            row.retranslate()


def _patient_name(patient) -> str:
    if patient is None:
        return "—"
    return " ".join(filter(None, (patient.family_name, patient.given_name, patient.middle_name))) or patient.external_id or "—"


def _report_text(name: str, patient: str, date: str, events=()) -> str:
    """Compatibility formatter for callers that only have an event sequence."""
    lines = [name, f"Пациент: {patient}", f"Дата: {date}", "", "События:"]
    lines.extend(
        f"{event.occurred_at_utc.isoformat()} [{event.event_type}] {event.text} ({event.author})"
        for event in events
    )
    if not events:
        lines.append("Нет зарегистрированных событий")
    return "\n".join(lines)
