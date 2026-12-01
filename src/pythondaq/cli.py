import csv

import click
import matplotlib.pyplot as plt

from pythondaq.arduino_device import (  # import of classes from arduino devise file
    ArduinoVISADevice,
    list_resources,
)
from pythondaq.diode_experiment_4 import DiodeExperiment

# subcommando scan with range in Volt and output CSV
# start scan with range
# print current and voltage
# if output:
# create csv


@click.group()
def cmd_group():
    """a click group of functions providing list devices and scan operation"""


@cmd_group.command()
# @click.option("-d", "--diode")
def list():
    """returns a list of devices

    Returns:
        _type_: identification string 
    """
    list_ind = list_resources()
    return list_ind


@cmd_group.command()
@click.argument("port_")
def info(port_):
    """identifies our device 

    Args:
        port: device name we are interested in 
    """

    print(ArduinoVISADevice())


@cmd_group.command()
@click.argument("port__")
@click.option("-o", "--output", default="experiment_results")
@click.option("-ra", "--range_", type=float, default=3.3)
@click.option("-re", "--repeat", type=int, default=1)
@click.option("-st", "--steps", type=float, default=0.1)
@click.option("--graph/--no-graph", default=False)
def scan(port__, output, range_, repeat, steps, graph):
    """_summary_

    Args:
        port__ (_type_): device name
        output (_type_): the name of csv and praph files, which we dowload
        range_ (_type_): between which values is our input voltage changing with 3.3 as default value 
        repeat (_type_): how much times you repeat your measurements (by determing uncertainty and errors)
        steps (_type_): how big are the steps by which we increse our input V
        graph (_type_): graph/no-graph, you can choose between getting a graph or not 
    """
    device = ArduinoVISADevice(port=port__)
    device_exp = DiodeExperiment(port=port__)
        

    list_mean_U, list_mean_I, error_U, error_I = device_exp.errors(0, range_, repeat, steps)

    with open(f"{output}.csv", "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(
            ["voltage [V]", "error voltage [V]", "current [mA]", "error cirrent [mA]"]
        )
        for U_mean, err_U, I_mean, err_I in zip(
            list_mean_U, error_U, list_mean_I, error_I
        ):
            writer.writerow([U_mean, err_U, I_mean, err_I])

    if graph:
        plt.errorbar(
            list_mean_U,
            list_mean_I,
            xerr=error_U,
            yerr=error_I,
            fmt="o",
            color="red",
            markersize=2,
        )

        plt.xlabel("avarage U (LED) [V]")
        plt.ylabel("avarage I (LED) [mA]")
        plt.savefig(f"{output}.png")

    device.set_output_voltage(voltage=0)


if __name__ == "__main__":
    cmd_group()
