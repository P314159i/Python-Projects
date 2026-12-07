from pathlib import Path
from src.Parsers.map_parser import MapParser
from .drone_around import drone_move
from PySide6.QtWidgets import QStackedWidget, QMessageBox


def map_list() -> dict[str, list[Path]]:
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
    try:
        parser = MapParser(path)
        parser.parse()

    except PermissionError:
        QMessageBox.critical(stack, "Access Error", str(path))
        return

    except UnicodeDecodeError:
        QMessageBox.critical(stack, "Encoding Error", "Invalid file encoding")
        return

    except OSError as e:
        QMessageBox.critical(stack, "File Error", str(e))
        return

    except ValueError as e:
        QMessageBox.critical(stack, "Invalid Map", str(e))
        return

    drone_move(parser, stack)
