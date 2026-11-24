from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPainter


class MapCanvas(QWidget):
    def __init__(self, parser) -> None:
        super().__init__()
        self.parser = parser

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.drawEllipse(50, 50, 30, 30)

        for i, hub_name in enumerate(self.parser.hubs):
            x = 50 + (i % 5) * 130
            y = 70 + (i // 5) * 100

            painter.drawEllipse(x, y, 30, 30)
            painter.drawText(x, y - 10, hub_name)

        painter.end()


    def paintEvent(self, event):

        