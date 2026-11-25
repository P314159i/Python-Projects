from pathlib import Path
from src.Parsers.map_parser import MapParser
from .drone_around import drone_move
from PySide6.QtWidgets import QVBoxLayout, QStackedWidget


def map_list() -> tuple[dict[str, list[Path]], Path]:
    ''' itterates through folders and finds all .txt maps '''

    folder_links: dict[str, list[Path]] = {}
    path_links = [
        folder for folder in Path("maps").iterdir()
        if folder.is_dir()
    ]
    for folder in path_links: # .name on path: return final part of the path(name)
        folder_links[folder.name] = list(folder.glob("*.txt"))

    return folder_links


def parse_map_selected(path: Path, stack: QStackedWidget) -> None:
    
    parser = MapParser(path)
    parser.parse()
    drone_move(parser, stack)
