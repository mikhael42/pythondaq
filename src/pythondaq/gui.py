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
from pythondaq.diode_experiment_4 import DiodeExperiment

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
        layout_0 = QtWidgets.QFormLayout()
        label_0 = QtWidgets.QLabel("Choose your device")
        self.combo = QtWidgets.QComboBox()
        vbox.addWidget(self.combo)
        self.combo.addItems(list_ports)
        self.combo.currentTextChanged.connect(self.connect_device)
        layout_0.addRow(label_0, self.combo)
        hbox.addLayout(layout_0)

        hbox = QtWidgets.QHBoxLayout()
        vbox.addLayout(hbox)

        layout = QtWidgets.QFormLayout()
        label = QtWidgets.QLabel("Set start voltage value [V]")
    
        self.line_edit = QtWidgets.QDoubleSpinBox()
        self.line_edit.setMaximum(3.3)
        self.line_edit.setMinimum(0.0)
        self.line_edit.setSingleStep(0.1)
        self.line_edit.setValue(0.0)
        layout.addRow(label, self.line_edit)
        hbox.addLayout(layout)
        

        layout_2 = QtWidgets.QFormLayout()
        label_2 = QtWidgets.QLabel("Set end voltage value [V]")
    
        self.line_edit_2 = QtWidgets.QDoubleSpinBox()
        self.line_edit_2.setMaximum(3.3)
        self.line_edit_2.setMinimum(0.0)
        self.line_edit_2.setSingleStep(0.1)
        self.line_edit_2.setValue(3.3)
        layout_2.addRow(label_2, self.line_edit_2)
        hbox.addLayout(layout_2)

        hbox = QtWidgets.QHBoxLayout()
        vbox.addLayout(hbox)

        layout_3 = QtWidgets.QFormLayout()
        label_3 = QtWidgets.QLabel("Set here the number of iterations")
            
        self.line_edit_3 = QtWidgets.QDoubleSpinBox()
        self.line_edit_3.setMaximum(10)
        self.line_edit_3.setMinimum(1)
        self.line_edit_3.setSingleStep(1)
        self.line_edit_3.setValue(3)
        layout_3.addRow(label_3, self.line_edit_3)
        hbox.addLayout(layout_3)

        layout_4 = QtWidgets.QFormLayout()
        label_4 = QtWidgets.QLabel("Set your stepsize in voltage [V]")
            
        self.line_edit_4 = QtWidgets.QDoubleSpinBox()
        self.line_edit_4.setMaximum(3.3)
        self.line_edit_4.setMinimum(0.1)
        self.line_edit_4.setSingleStep(0.1)
        self.line_edit_4.setValue(0.1)
        layout_4.addRow(label_4, self.line_edit_4)
        hbox.addLayout(layout_4)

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

        hbox = QtWidgets.QHBoxLayout()
        vbox.addLayout(hbox)
                
        quit= QtWidgets.QPushButton("QUIT")
        hbox.addWidget(quit)
        quit.clicked.connect(self.close)


    # decorate method with Slot function
    @Slot()
    def connect_device(self): 
        """indentification of our device
        """
        self.device = ArduinoVISADevice(self.combo.currentText())
        self.experiment = DiodeExperiment(port = self.combo.currentText())

        
    def scan(self):
        """
        summary: a function which determines the mean values of current and voltage at our LED lamp, and makes a nice graph with these results

        inputs: self (containing a list of mean U and I (LED_lamp) and device identification)
        output: makes a UI-graph with errors

        """
    
        list_mean_U, list_mean_I, error_U, error_I = self.experiment.errors(
             float(self.line_edit.value()), #start value of our range
             float(self.line_edit_2.value()),  #end value of our range
             float(self.line_edit_4.value()),  #step size
             int(self.line_edit_3.value())#number of interations
             ) 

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
        """with this function we can clear our graph in order to be able to make a new one
        """
        self.plot_widget.clear()


    def save_data(self):
        """
        this function makes a csv file and uploads all data from experiment into this file
        input: self(containing U and I values from scan)
        output: csv file which will be automatically dowloaded 
        """

        if not hasattr(self, "list_mean_U"):
             QtWidgets.QMessageBox.warning(self, "NO DATA", "Please perform a measurement before saving")
             return 

        results_file, _ = QtWidgets.QFileDialog.getSaveFileName(filter="CSV files (*.csv)")

        if not results_file:
                    return
        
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