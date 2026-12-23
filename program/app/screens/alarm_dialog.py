"""Modal display of the current alarm reasons."""

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from ..i18n import t
from ..styles import C, FONT_LABEL


def _alarm_icon() -> QPixmap:
    pixmap = QPixmap(120, 120)
    pixmap.setDevicePixelRatio(2)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    triangle = QPainterPath()
    triangle.moveTo(30, 7)
    triangle.lineTo(57, 53)
    triangle.lineTo(3, 53)
    triangle.closeSubpath()
    red = QColor(C["alarm"])
    painter.setPen(QPen(red, 3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    painter.setBrush(red)
    painter.drawPath(triangle)

    painter.setPen(Qt.NoPen)
    painter.setBrush(Qt.white)
    painter.drawRoundedRect(QRectF(27, 21, 6, 17), 3, 3)
    painter.drawEllipse(QRectF(27, 41, 6, 6))
    painter.end()
    return pixmap


class AlarmDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowModality(Qt.WindowModal)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 24)
        layout.setSpacing(16)

        content = QHBoxLayout()
        content.setSpacing(16)
        layout.addLayout(content, stretch=1)

        self.icon = QLabel()
        self.icon.setPixmap(_alarm_icon())
        content.addWidget(self.icon, alignment=Qt.AlignVCenter)

        self.message = QLabel()
        self.message.setTextFormat(Qt.PlainText)
        self.message.setWordWrap(True)
        self.message.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.message.setStyleSheet(f"font-size:{FONT_LABEL}px;font-weight:bold;")
        content.addWidget(self.message, stretch=1)

        self.close_button = QPushButton()
        self.close_button.setMinimumSize(120, 48)
        self.close_button.setDefault(True)
        self.close_button.clicked.connect(self.reject)
        layout.addWidget(self.close_button, alignment=Qt.AlignRight)

    def set_message(self, message: str) -> None:
        self.setWindowTitle(t("alarm_dialog_title"))
        self.message.setText(message)
        self.close_button.setText(t("rep_btn_close"))
        self.ensurePolished()
        layout = self.layout()
        layout.activate()
        width = max(420, layout.sizeHint().width())
        self.setFixedSize(width, layout.heightForWidth(width))
