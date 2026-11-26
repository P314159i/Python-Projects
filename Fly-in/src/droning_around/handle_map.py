from PySide6.QtWidgets import QWidget, QApplication, QComboBox, QVBoxLayout,QLable
from pathlib import Path
from PySide6.QtCore import Qt
from .map_utils import map_list, parse_map_selected


def main_window() -> None:
    ''' main window, drop-down menus'''

    folder_link: dict[str, list[Path]] = map_list()
    path: str = ""

    qdiffPick = QComboBox()
    qmapPick = QComboBox()

    qwidg = QWidget()
    qApp = QApplication([])
    layout = QVBoxLayout()

    qdiffPick.setSizeAdjustPolicy(QComboBox.sizeAdjustPolicy.AdjustToContents)
    qdiffPick.addItems(list(folder_link.kys()))
    qdiffPick.setCurrentIndex(-1)

    qmapPick.setSizeAdjustPolicy(QComboBox.sizeAdjustPolicy.AdjustToContent)
    qmapPick.hide()

    map_selected = lambda map : (
        qmapPick.clear(),
        qmapPick.addItems(map_path.name for map_path in folder_link[map]),
        qmapPick.show())

    qdiffPick.CurrentTextChanged.connect(map_selected)
    qmapPick.TextActivated.connect(
        lambda filename: parse_map_selected((Path("maps") / qdiffPick.currentText() / filename), 
            qwidg))

    qwidg.setLayout(layout)
    qwidg.setObjectName("mainWindow")
    qwidg.setStyleSheet("""
        QWidget#mainWindow {border-image: url("background.jpg") 0 0 0 0 stretch stretch;}
    """)
    qwidg.setWindowOpacity(0.75)
    qwidg.resize(1500, 1500)

    title = QLable("Pick Your Battle!")
    title.setStyleSheet(
        "font-size: 35px; font-weight: bold; font-family: Orbitron, color: #067244;"
        )

    layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignHCenter)
    layout.addSpacing(10)
    layout.addWidget(qdiffPick, alignment=Qt.AlignmentFlag.AlignHCenter)
    layout.addWidget(qmapPick, alignment=Qt.AlignmentFlag.AlignHCenter)


    qApp.exec()
