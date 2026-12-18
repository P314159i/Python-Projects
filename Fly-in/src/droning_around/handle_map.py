from PySide6.QtWidgets import (
    QWidget, QApplication, QComboBox, QPushButton,
    QVBoxLayout, QLabel, QStackedWidget, QMessageBox
)
from pathlib import Path
from PySide6.QtCore import Qt
from .map_utils import map_list, parse_map_selected
import fontpkg
from PySide6.QtGui import QFontDatabase
from src.Parsers.map_parser import MapParser
from .draw_map import MapGraph


def main_window() -> None:
    """`handle_map.py` manages the GUI window, background, difficulty and map
    selection, switching between screens, and the Back button.
    """

    qApp = QApplication([])

    try:
        folder_link: dict[str, list[Path]] = map_list()
    except OSError as e:
        QMessageBox.critical(None, "Map Error! Where are the maps?", str(e))
        return
    if not any(folder_link.values()):
        QMessageBox.warning(None, "Map Error!", "No maps found.")
        return

    qwidg = QWidget()
    layout = QVBoxLayout()
    QFontDatabase.addApplicationFont(str(fontpkg.path("orbitron")))
    qdiffPick = QComboBox()
    qmapPick = QComboBox()

    qdiffPick.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
    qdiffPick.addItems(list(folder_link.keys()))
    qdiffPick.setCurrentIndex(-1)

    qmapPick.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
    qmapPick.hide()

    def diff_selection(difficulty: str) -> None:
        """ difficulty map folder selection"""

        qmapPick.clear()
        qmapPick.addItems(
            [map_path.name for map_path in folder_link[difficulty]]
        )
        qmapPick.show()

    qdiffPick.currentTextChanged.connect(diff_selection)

    def map_selection(filename: str) -> None:
        """selecting actual txt map files"""

        path = Path("maps") / qdiffPick.currentText() / filename
        parser = parse_map_selected(path, stack)
        if parser is not None:
            switch_to_map_page(parser, stack)

    qmapPick.textActivated.connect(map_selection)

    qwidg.setLayout(layout)
    # qwidg.setObjectName("mainWindow")
    # qwidg.setStyleSheet("""
    #     QWidget#mainWindow {
    #         border-image: url("background.jpg") 0 0 0 0 stretch stretch;
    #     }
    # """)

    title = QLabel("Pick   Your  Battle!", qwidg)
    title.setStyleSheet(
        "font-size: 38px; font-weight: bold; "
        "font-family: 'Orbitron'; color: #8de0bc;"
    )

    layout.addSpacing(470)
    layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignHCenter)
    layout.addWidget(qdiffPick, alignment=Qt.AlignmentFlag.AlignHCenter)
    layout.addSpacing(10)
    layout.addWidget(qmapPick, alignment=Qt.AlignmentFlag.AlignHCenter)
    layout.addStretch()

    stack = QStackedWidget()
    stack.setObjectName("mainWindow")
    stack.setStyleSheet("""
        QStackedWidget#mainWindow {
            border-image: url("background.jpg") 0 0 0 0 stretch stretch;
        }
    """)
    stack.addWidget(qwidg)

    def switch_to_map_page(parser: MapParser, stack: QStackedWidget) -> None:
        """Switch from the menu page to the selected map page."""

        canvas = MapGraph(parser)

        def go_back() -> None:
            """Return to the menu and remove the current map."""
            stack.setCurrentWidget(qwidg)
            stack.removeWidget(canvas)
            canvas.deleteLater()

        back = QPushButton("← Back", canvas)
        back.setStyleSheet("""
            QPushButton {
                background-color: #103442;
                color: #8de0bc;
                border: 1px solid #8de0bc;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 16px;
            }
            QPushButton:hover { background-color: #205366; }
        """)
        back.adjustSize()
        back.move(20, 20)
        back.clicked.connect(go_back)

        stack.addWidget(canvas)
        stack.setCurrentWidget(canvas)

    stack.setWindowOpacity(0.75)
    stack.resize(2900, 2700)
    stack.show()
    qApp.exec()
