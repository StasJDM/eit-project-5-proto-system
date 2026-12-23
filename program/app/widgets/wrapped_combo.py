"""A combo box that wraps long item labels."""

from PySide6.QtCore import QRect, QSize, Qt
from PySide6.QtWidgets import (
    QComboBox, QListView, QScroller, QStyle, QStyleOptionComboBox,
    QStyledItemDelegate, QStylePainter,
)

from ..styles import C


_TEXT_FLAGS = Qt.TextWordWrap


class _WrappedItems(QStyledItemDelegate):
    def sizeHint(self, option, index):
        size = super().sizeHint(option, index)
        view = self.parent()
        width = max(1, view.width() - view.verticalScrollBar().sizeHint().width() - 12)
        height = option.fontMetrics.boundingRect(
            QRect(0, 0, width, 0), _TEXT_FLAGS, index.data(Qt.DisplayRole) or "",
        ).height()
        return QSize(width, max(44, size.height(), height + 12))


class WrappedComboBox(QComboBox):
    def __init__(self):
        super().__init__()
        self.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
        view = QListView()
        view.setStyleSheet(f"""
            QListView {{
                background-color: {C['bg_card']};
                color: {C['text']};
                border: 1px solid {C['border']};
                selection-background-color: {C['blue']};
                selection-color: white;
            }}
            QListView::item:selected {{
                background-color: {C['blue']};
                color: white;
            }}
        """)
        view.setWordWrap(True)
        view.setTextElideMode(Qt.ElideNone)
        view.setResizeMode(QListView.Adjust)
        view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        view.setItemDelegate(_WrappedItems(view))
        QScroller.grabGesture(view.viewport(), QScroller.TouchGesture)
        self.setView(view)
        self.currentTextChanged.connect(self.update_text_height)

    def showPopup(self):
        screen_width = self.screen().availableGeometry().width()
        view = self.view()
        view.setFixedWidth(min(self.width(), max(1, screen_width - 8)))
        view.doItemsLayout()
        super().showPopup()
        if view.isVisible():
            popup = view.window()
            if popup.windowType() == Qt.Popup and popup.layout() is not None:
                margins = popup.layout().contentsMargins()
                popup.resize(view.width() + margins.left() + margins.right(), popup.height())

    def _text_rect(self, option):
        return self.style().subControlRect(
            QStyle.CC_ComboBox, option, QStyle.SC_ComboBoxEditField, self,
        ).adjusted(3, 0, -3, 0)

    def update_text_height(self):
        option = QStyleOptionComboBox()
        self.initStyleOption(option)
        rect = self._text_rect(option)
        text_height = self.fontMetrics().boundingRect(
            QRect(0, 0, max(1, rect.width()), 0), _TEXT_FLAGS, self.currentText(),
        ).height()
        self.setMinimumHeight(max(44, text_height + max(0, self.height() - rect.height()) + 4))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_text_height()

    def paintEvent(self, _event):
        option = QStyleOptionComboBox()
        self.initStyleOption(option)
        painter = QStylePainter(self)
        painter.drawComplexControl(QStyle.CC_ComboBox, option)
        painter.drawItemText(
            self._text_rect(option), Qt.AlignLeft | Qt.AlignVCenter | _TEXT_FLAGS,
            option.palette, self.isEnabled(), option.currentText, self.foregroundRole(),
        )
