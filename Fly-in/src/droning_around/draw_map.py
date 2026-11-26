# import graphviz
# from .src.Parsers.map_parser import MapParser
# from PySide6.QtWidgets import QApplication, QWidget


# class MapCAnvas(QWidget):
#     def __init__(self, parser: MapParser) -> None:
#         super().__init__()
#         self.parser = parser
#         self.qwidg = QWidget()
#         self.qapp = QApplication([])






































from pathlib import Path
from PySide6.QtWidgets import QApplication, QWidget
from PySide6.QtGui import QPainter, QPixmap, QPen, QColor
from PySide6.QtCore import Qt, QRect
from src.Parsers.map_parser import MapParser
import shlex
import graphviz


class MapCanvas(QWidget):
    def __init__(self, parser: MapParser) -> None:
        super().__init__()
        self.parser = parser
        self.setWindowTitle("Flyin Drone Map")
        self.resize(1000, 750)
        self.output = 0

        self.build_layout()

        # Output order: Graphviz follows a predefined format: graph first, then node lines, then edge lines, and finally stop
    def build_layout(self) -> None:
        graph = graphviz.Graph(engine="dot") # graph module for visualizatoin and node for arranging hubs n connecitons

        graph.attr(rankdir="LR")

        for name in self.parser.hubs:
            graph.node(name)

        for connection in self.parser.connections.values():
            graph.edge(connection.a, connection.b)

        graph.attr("node", shape="circle", fixedsize="true", width="1.2")
        graph.attr(rankdir="LR", nodesep="0.7", ranksep="1.0")
        self.output = graph.pipe(format="plain").decode("utf-8")

    def paintEvent(self, event):
        painter = QPainter(self)
        positions = {}

        painter.drawPixmap(self.rect(), QPixmap("background.jpg")) # cuz u draw over it, use this isntead of setStyleSheet

        for line in self.output.splitlines():
            parts = shlex.split(line)

            if parts[0] == "node":
                n = 80
                x = int(float(parts[2]) * 60)
                y = int(float(parts[3]) * 100)
                painter.drawEllipse(x, y, n, n)
                font = painter.font()
                font.setPointSize(n/12)
                font.setBold(True)
                painter.setFont(font)
                painter.setPen(QPen(QColor("white"), 4))
                painter.drawText(x + 15, y + 50, parts[1])
        
        painter.end()



if __name__ == "__main__":
    app = QApplication([])

    parser = MapParser(Path("maps/medium/02_circular_loop.txt"))
    parser.parse()

    canvas = MapCanvas(parser)
    canvas.show()

    app.exec()

    # window_test.py → window() → 
    # QStackedWidget (selection menu) → qDiffPick (difficulty) → 
    # update_maps() → qmapPick (map) → parse_map_selected(path, stack) → 
    # MapParser.parse() → drone_move(parser, stack) → MapCanvas(parser) → 
    # stack.addWidget(canvas) → stack.setCurrentWidget(canvas) → 
    # paintEvent() (draw map).