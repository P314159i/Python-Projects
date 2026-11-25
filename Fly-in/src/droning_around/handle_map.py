from PySide6.QtWidgets import QApplication, QWidget, QComboBox, QVBoxLayout, QLabel, QStackedWidget
from PySide6.QtCore import Qt
from src.droning_around.map_utils import map_list, parse_map_selected
from pathlib import Path


def window() -> None:
    ''' main menue where you choose maps and difficulty '''

    folder_links:str = ""
    path:str = ""

    qapp = QApplication([]) # manages events and lets other modules respond to user interactions
    qDiffPick = QComboBox()
    qmapPick = QComboBox() # drop down menues
    qwidgt = QWidget() # main window
    layout = QVBoxLayout() # how widgets are arranged

    qwidgt.setLayout(layout)
    qwidgt.resize(650, 650)
    qDiffPick.setFixedWidth(240)
    qmapPick.setFixedWidth(240)
    qwidgt.setWindowOpacity(0.75)
    qmapPick.hide()
    folder_links = map_list()

    title = QLabel("Pick your battle")
    title.setStyleSheet("font-size: 35px; font-weight: bold; color: white;")

    layout.addStretch()
    layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignHCenter)
    layout.addSpacing(10)
    layout.addWidget(qDiffPick, alignment=Qt.AlignmentFlag.AlignHCenter)
    layout.addWidget(qmapPick, alignment=Qt.AlignmentFlag.AlignHCenter)
    layout.addStretch()

    qwidgt.setObjectName("mainWindow")
    qwidgt.setStyleSheet("""
        QWidget#mainWindow {
            border-image: url("background.jpg") 0 0 0 0 stretch stretch;}
    """)
    qwidgt.setWindowOpacity(0.75)

    qDiffPick.addItems(list(folder_links.keys())) #additem turns into dropdown
    qDiffPick.setCurrentIndex(-1)
    update_maps = lambda mp:(
    qmapPick.clear(),
    qmapPick.addItems([l.name for l in folder_links[mp]]),
    qmapPick.show()
    )
    qDiffPick.currentTextChanged.connect(update_maps) # trigger and update map (qdif->map)
    qmapPick.textActivated.connect( # only triggered by user action (qmappick->filename)
        lambda filename: parse_map_selected((Path("maps") / qDiffPick.currentText() / filename),
        stack)
    ) # lambda calling the funciton and whatever output it has will be the lambda output

    stack = QStackedWidget()
    stack.addWidget(qwidgt)
    stack.resize(650, 650)
    stack.setWindowOpacity(0.75)
    stack.show()


    qwidgt.show()
    qapp.exec()
