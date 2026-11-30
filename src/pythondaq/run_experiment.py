import csv

import matplotlib.pyplot as plt

from pythondaq.arduino_device import (  # import of classes from arduino devise file
    ArduinoVISADevice,
    list_resources,
)
from pythondaq.diode_experiment_4 import (
    DiodeExperiment,  # import needed class from diode_experiment
)


def main():
    """
    the main function which combines two classes: device identification and experimantal steps

    Returns:
    this function makes a graph with U_mean and I_mean over each over
    """
    # diode_experiment_4 is a version of the original diode_experiment, but updated to fit this assighment
    device = ArduinoVISADevice(port="ASRL/dev/cu.usbmodem14101::INSTR")
    experiment = DiodeExperiment(port="ASRL/dev/cu.usbmodem14101::INSTR")

    list_mean_U, list_mean_I, err_U, err_I = experiment.errors(0, 3.3, 0.1, 3)

    with open("final_U_I_LED_with_errors.csv", "w", newline="") as csvfile:
        """this section of the code makes a csv file and adds all the mean values of current and voltage together with uncertainties in one csv file
        """

        writer = csv.writer(csvfile)
        writer.writerow(
            ["voltage [V]", "error voltage [V]", "current [mA]", "error current [mA]"]
        )
        for U_mean_csv, I_mean_csv, err_U_csv, err_I_csv in zip(
            list_mean_U, list_mean_I, err_U, err_I
        ):
            writer.writerow([U_mean_csv, err_U_csv, I_mean_csv, err_I_csv])

    # print identification string
    print(list_resources())
    identification = device.get_identification()
    print(identification)

    # after that it's time to plot our data
    plt.errorbar(
        list_mean_U,
        list_mean_I,
        xerr=err_U,
        yerr=err_I,
        fmt="o",
        color="red",
        markersize=2,
    )

    print(list_mean_U, list_mean_I)

    plt.xlabel("avarage U (LED) [V]")
    plt.ylabel("avarage I (LED) [mA]")
    plt.show()
    #plt.savefig("final_IU_LED.png")
    # turn off the LED

    device.set_output_voltage(voltage=0)


if __name__ == "__main__":
    main()
