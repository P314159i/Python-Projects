from pathlib import Path
from src.simulation.drone_traffic import drone_trafficing
from src.Parsers.map_parser import MapParser
from .draw_map import MapCanvas
from PySide6.QtWidgets import QStackedWidget


open_canvases = []

def drone_move(parser: MapParser, stack: QStackedWidget) -> None:
    canvas = MapCanvas(parser)
    stack = QStackedWidget()
    stack.addWidget(canvas)         # Second scene: drone map
    stack.setCurrentWidget(canvas)  # Switch to drone map
