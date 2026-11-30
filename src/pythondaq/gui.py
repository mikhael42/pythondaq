import csv
import sys

import numpy as np
import pyqtgraph as pg
from PySide6 import QtWidgets
from PySide6.QtCore import Slot

from pythondaq.arduino_device import (  # import of classes from arduino devise file
    ArduinoVISADevice,
    list_resources,
)

pg.setConfigOption("background", "w")
pg.setConfigOption("foreground", "k")

class UserInterface(QtWidgets.QMainWindow):
    def __init__(self):
        """makes our app lay-out with all the options we need to control our experiment 
        """
        # initialise the parent class 
        super().__init__()


        # create central widget
        # set central widget
        central_widget = QtWidgets.QWidget()
        self.setCentralWidget(central_widget)

        # create vertical layout
        # set layout of central widget as vertical layout
        vbox = QtWidgets.QVBoxLayout()
        central_widget.setLayout(vbox)
    
        # create textbox
        # add textbox to vertical layout
        self.plot_widget = pg.PlotWidget()
        vbox.addWidget(self.plot_widget)

        # create horizontal layout
        # add horizontal layout to vertical layout
        hbox = QtWidgets.QHBoxLayout()
        vbox.addLayout(hbox)

        list_ports = list_resources() 

        self.combo = QtWidgets.QComboBox()
        vbox.addWidget(self.combo)
        self.combo.addItems(list_ports)
        self.combo.currentTextChanged.connect(self.connect_device)
        #self.connect_device(self.combo.currentText())

        hbox = QtWidgets.QHBoxLayout()
        vbox.addLayout(hbox)

        self.line_edit = QtWidgets.QLineEdit("Enter under bound")
        hbox.addWidget(self.line_edit)
        self.line_edit_2 = QtWidgets.QLineEdit("Enter upper bound")
        hbox.addWidget(self.line_edit_2)

        hbox = QtWidgets.QHBoxLayout()
        vbox.addLayout(hbox)

        self.line_edit_3 = QtWidgets.QLineEdit("Enter number of iterations")
        hbox.addWidget(self.line_edit_3)

        self.line_edit_4 = QtWidgets.QLineEdit("Enter your step size")
        hbox.addWidget(self.line_edit_4)

        # create horizontal layout
        # add horizontal layout to vertical layout
        hbox = QtWidgets.QHBoxLayout()
        vbox.addLayout(hbox)

        clear= QtWidgets.QPushButton("CLEAR")
        hbox.addWidget(clear)
        clear.clicked.connect(self.clear)

        start= QtWidgets.QPushButton("START")
        hbox.addWidget(start)
        start.clicked.connect(self.scan)

        hbox = QtWidgets.QHBoxLayout()
        vbox.addLayout(hbox)
        
        save= QtWidgets.QPushButton("SAVE DATA")
        hbox.addWidget(save)
        save.clicked.connect(self.save_data)


    # decorate method with Slot function
    @Slot()
    def connect_device(self): 
            
            self.device = ArduinoVISADevice(self.combo.currentText())

    def scan(self):
        """
        summary: a function which determines the mean values of current and voltage at our LED lamp, and makes a nice graph with these results

        inputs: self (containing a list of mean U and I (LED_lamp) and device identification)
        output: makes a UI-graph with errors

        """
    

        range_start = float(self.line_edit.text())
        range_end = float(self.line_edit_2.text())
        #range_=3.3
        #steps=0.1
        steps = float(self.line_edit_4.text())
        #repeat=3
        repeat= int(self.line_edit_3.text())
        
        list_mean_U =[]
        list_mean_I =[]
        list_std_U = []
        list_std_I = []

        for j in np.arange(range_start, range_end, steps):
            self.device.set_output_voltage(j)  # we are setting a certan V
            list_U = []
            list_I = []

            for n in range(repeat):
                U_1 = self.device.get_input_voltage(channel=1)  # we determine U in channel 1
                U_2 = self.device.get_input_voltage(channel=2)  # we determine U in channel 2

                value_U = U_1 - U_2
                value_I = (
                 (U_2 / 220) * 1000
                )  # with resistance of 220 Ohm, and current is low, so multiply by 1000

                list_U.append(value_U)
                list_I.append(value_I)

            mean_U = np.mean(list_U)
            mean_I = np.mean(list_I)
            std_U = np.std(list_U)
            std_I = np.std(list_I)

            list_mean_U.append(mean_U)
            list_mean_I.append(mean_I)
            list_std_U.append(std_U)
            list_std_I.append(std_I)

        error_U = []
        error_I = []

        for std_U_rho, std_I_rho in zip(list_std_U, list_std_I):
            div_s_U = std_U_rho / (np.sqrt(repeat))
            div_s_I = std_I_rho / (np.sqrt(repeat))

            error_U.append(div_s_U)
            error_I.append(div_s_I)

        self.list_mean_U = np.array(list_mean_U)
        self.list_mean_I = np.array(list_mean_I)
        self.x_err= np.array(error_U)
        self.y_err= np.array(error_I)

        self.plot_widget.plot(self.list_mean_U, self.list_mean_I, symbol="o", symbolSize=5, pen=None)

        error_bars = pg.ErrorBarItem(x=self.list_mean_U, y=self.list_mean_I, width=self.x_err, height=self.y_err)
        self.plot_widget.addItem(error_bars)

        self.plot_widget.setLabel("left", "current I [mA]")
        self.plot_widget.setLabel("bottom", "voltage U [V]")

        self.device.set_output_voltage(voltage=0)

    def clear(self):
        """with this function we can celar our graph in order to make a new one
        """
        self.plot_widget.clear()

    def save_data(self):
        """
        this function makes a csv file and uploads all data into this file
        input: self(containing U and I values from scan)
        """
        results_file, _ = QtWidgets.QFileDialog.getSaveFileName(filter="CSV files (*.csv)")
        with open(results_file, "w", newline="") as csvfile:
                """this section of the code makes a csv file and adds all the mean values of current and voltage together with uncertainties in one csv file
                """
                writer = csv.writer(csvfile)
                writer.writerow(
                    ["voltage [V]", "error voltage [V]", "current [mA]", "error current [mA]"]
                )
                for U_mean_csv, I_mean_csv, err_U_csv, err_I_csv in zip(
                    self.list_mean_U, self.list_mean_I, self.x_err, self.y_err
                ):
                    writer.writerow([U_mean_csv, err_U_csv, I_mean_csv, err_I_csv])

def main():
    """makes application which we can use to control our experiment 
    """
    app = QtWidgets.QApplication(sys.argv)
    ui = UserInterface()
    ui.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()