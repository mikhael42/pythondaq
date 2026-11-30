import sys

import numpy as np
import pyqtgraph as pg
from functionplotter.ui_number_display_app import Ui_MainWindow
from numpy import pi
from PySide6 import QtWidgets
from PySide6.QtCore import Slot

pg.setConfigOption("background", "w")
pg.setConfigOption("foreground", "k")


class UserInterface(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.ui.add_value_button.clicked.connect(self.add_value_button_clicked)

    @Slot()
    def add_value_button_clicked(self):
        self.ui.textedit.append("You've clicked the 'Add value' button")


def main():
    app = QtWidgets.QApplication(sys.argv)
    ui = UserInterface()
    ui.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()