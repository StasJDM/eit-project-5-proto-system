"""Vertical scrolling for panels that may outgrow their viewport."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QScrollArea, QScroller


def touch_scroll(content) -> QScrollArea:
    scroll = QScrollArea()
    scroll.setFrameShape(QFrame.NoFrame)
    scroll.setWidgetResizable(True)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    scroll.setStyleSheet("QScrollBar:vertical { width: 14px; }")
    scroll.setWidget(content)
    QScroller.grabGesture(scroll.viewport(), QScroller.TouchGesture)
    return scroll
