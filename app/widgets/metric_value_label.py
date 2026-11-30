"""Draw numeric values inside compact metric cards without clipping digits."""

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QFontMetrics, QPainter
from PySide6.QtWidgets import QFrame, QLabel, QSizePolicy


class MetricValueLabel(QLabel):
    def __init__(self, text: str = "—", parent=None):
        super().__init__(text, parent)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)

    def minimumSizeHint(self):
        return QSize(0, super().minimumSizeHint().height())

    def paintEvent(self, event):
        QFrame.paintEvent(self, event)
        painter = QPainter(self)
        font = painter.font()
        rect = self.contentsRect().adjusted(2, 0, -2, 0)
        width = rect.width()
        size = font.pixelSize()
        text = self.text()
        if size > 0 and width > 0:
            advance = QFontMetrics(font, self).horizontalAdvance(text)
            if advance > width:
                font.setPixelSize(max(1, size * width // advance))
                while font.pixelSize() > 1 and QFontMetrics(font, self).horizontalAdvance(text) > width:
                    font.setPixelSize(font.pixelSize() - 1)
        painter.setFont(font)
        painter.setPen(self.palette().color(self.foregroundRole()))
        painter.drawText(rect, self.alignment() | Qt.TextSingleLine, text)
