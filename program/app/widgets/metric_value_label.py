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
        size = font.pixelSize()
        text = self.text()
        if size > 0 and rect.isValid():
            metrics = QFontMetrics(font, self)
            advance = metrics.horizontalAdvance(text)
            if advance > rect.width() or metrics.height() > rect.height():
                size = max(1, min(
                    size * rect.width() // max(1, advance),
                    size * rect.height() // metrics.height(),
                ))
                font.setPixelSize(size)
                metrics = QFontMetrics(font, self)
            while size > 1 and (
                metrics.horizontalAdvance(text) > rect.width() or metrics.height() > rect.height()
            ):
                size -= 1
                font.setPixelSize(size)
                metrics = QFontMetrics(font, self)
        painter.setFont(font)
        painter.setPen(self.palette().color(self.foregroundRole()))
        painter.drawText(rect, self.alignment() | Qt.TextSingleLine, text)
