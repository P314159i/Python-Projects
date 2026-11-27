from PySide6.QtWidgets import QWidget, QApplication, QComboBox, QVBoxLayout, QLabel
from pathlib import Path
from PySide6.QtCore import Qt
from .map_utils import map_list, parse_map_selected
import fontpkg
from PySide6.QtGui import QFontDatabase


def main_window() -> None:
    ''' main window, drop-down menus'''

    folder_link: dict[str, list[Path]] = map_list()

    qApp = QApplication([])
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

    map_selected = lambda map: (
        qmapPick.clear(),
        qmapPick.addItems([map_path.name for map_path in folder_link[map]]),
        qmapPick.show()
    )

    qdiffPick.currentTextChanged.connect(map_selected)
    qmapPick.textActivated.connect(
        lambda filename: parse_map_selected((Path("maps") / qdiffPick.currentText() / filename), 
            qwidg))


    qwidg.setLayout(layout)
    qwidg.setObjectName("mainWindow")
    qwidg.setStyleSheet("""
        QWidget#mainWindow {border-image: url("background.jpg") 0 0 0 0 stretch stretch;}
    """)
    qwidg.setWindowOpacity(0.75)
    qwidg.resize(1500, 1500)

    title = QLabel("Pick   Your  Battle!", qwidg)
    title.move(570, 400)
    title.setStyleSheet(
        "font-size: 38px; font-weight: bold; font-family: 'Orbitron'; color: #8de0bc;"
    )
    title.adjustSize()

    layout.addSpacing(470)
    # layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignHCenter)
    layout.addWidget(qdiffPick, alignment=Qt.AlignmentFlag.AlignHCenter)
    layout.addSpacing(10)
    layout.addWidget(qmapPick, alignment=Qt.AlignmentFlag.AlignHCenter)
    layout.addStretch()

    qwidg.show()
    qApp.exec()
