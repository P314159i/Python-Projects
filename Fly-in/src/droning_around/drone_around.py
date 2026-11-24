from pathlib import Path
from src.simulation.drone_traffic import drone_trafficing
from src.Parsers.map_parser import MapParser
from .draw_map import MapCanvas

open_canvases = []

def drone_move(path: Path, parser: MapParser) -> None:
    canvas = MapCanvas(parser)
    open_canvases.append(canvas)
    canvas.show()


