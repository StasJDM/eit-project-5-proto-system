"""A wrapping label whose container reserves room for every line."""

from PySide6.QtWidgets import QLabel


class WrappedLabel(QLabel):
    def __init__(self, text=""):
        super().__init__(text)
        self.setWordWrap(True)

    def setText(self, text):
        super().setText(text)
        self._fit_height()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit_height()

    def _fit_height(self):
        if self.width() > 0:
            self.setMinimumHeight(self.heightForWidth(self.width()))
