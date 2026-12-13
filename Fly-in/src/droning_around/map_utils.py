from pathlib import Path
from src.Parsers.map_parser import MapParser
from PySide6.QtWidgets import QStackedWidget, QMessageBox


def map_list() -> dict[str, list[Path]]:
    """ Itterates through folders and finds all .txt maps """

    map_paths: dict[str, list[Path]] = {}
    path_links = [
        folder for folder in Path("maps").iterdir()
        if folder.is_dir()
    ]  # .name on path: return final part of the path(name)
    for folder in path_links:
        maps = list(folder.glob("*.txt"))
        if maps:
            map_paths[folder.name] = maps

    return map_paths


def parse_map_selected(path: Path, stack: QStackedWidget) -> MapParser | None:
    """ Parse selected map and display errors """

    try:
        return MapParser(path)

    except PermissionError:
        QMessageBox.critical(stack, "Access Error", str(path))
        return None
    except UnicodeDecodeError:
        QMessageBox.critical(stack, "Encoding Error", "Invalid file encoding")
        return None
    except OSError as e:
        QMessageBox.critical(stack, "File Error", str(e))
        return None
    except ValueError as e:
        QMessageBox.critical(stack, "Invalid Map", str(e))
        return None
