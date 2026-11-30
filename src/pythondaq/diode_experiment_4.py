import math

import numpy as np

from pythondaq.arduino_device import ArduinoVISADevice


class DiodeExperiment:
    def __init__(self):
        """_summary_ device identification,"""
        self.device = ArduinoVISADevice(port="ASRL/dev/cu.usbmodem14101::INSTR")

    def scan(self, i):
        """this function can be used to determine voltage and current by LED

        Args:
            i (float): a certain voltage we put on our arduino

        Returns:
            U(LED), U(LED) (float): voltage and current at our LED
        """

        self.device.set_output_voltage(i)  # we are setting a certan V

        U_1 = self.device.get_input_voltage(channel=1)  # we determine U in channel 1
        U_2 = self.device.get_input_voltage(channel=2)  # we determine U in channel 2

        U_LED = U_1 - U_2
        I_LED = (
            U_2 / 220
        ) *1000 # with resistance of 220 Ohm, and current is low, so multiply by 1000

        return U_LED, I_LED

    # Now lets find the mean values and errors

    def errors(self, rang_e, steps, N_repeat):
        """with function determines the mean values of current and voltage (of LED) and determines the uncertainty

        Args:
            N_repeat (int): the total amount of iteration we use to determine the mean value of U and I

        Returns:
            list: 1. list with all the mean values (voltage), 2. list with all mean values (current), 3. list uncertainties per mean voltage, 4. list uncertainties per current
        """
        list_mean_U =[]
        list_mean_I =[]
        list_std_U = []
        list_std_I = []

        for j in np.arange(0, rang_e, steps):
            self.device.set_output_voltage(j)  # we are setting a certan V
            list_U = []
            list_I = []

            for n in range(N_repeat):
                u, i = self.scan(j)
                list_U.append(u)
                list_I.append(i)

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
            div_s_U = std_U_rho / (np.sqrt(N_repeat))
            div_s_I = std_I_rho / (np.sqrt(N_repeat))
        
            error_U.append(div_s_U)
            error_I.append(div_s_I)


        return list_mean_U, list_mean_I, error_U, error_I



