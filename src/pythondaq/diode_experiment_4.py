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

    def errors(self, N_repeat):
        """with function determines the mean values of current and voltage (of LED) and determines the uncertainty

        Args:
            N_repeat (int): the total amount of iteration we use to determine the mean value of U and I

        Returns:
            list: 1. list with all the mean values (voltage), 2. list with all mean values (current), 3. list uncertainties per mean voltage, 4. list uncertainties per current
        """


        list_all_U_1 = []
        list_all_I_1 = []

        for j in np.arange(
            0, 3.3, 0.1
        ):  # voltage changes from 0.0 to maximum value (3.3)
            results_U = []
            results_I = []

            for m in range(N_repeat):
                U_LED_1, I_LED_1 = self.scan(j)
                results_U.append(
                    U_LED_1
                )  # list with different U LED, vary between different interations
                results_I.append(
                    I_LED_1
                )  # list with different I LED, vary between different interations

            list_all_U_1.append(
                results_U
            )  # list containing lists of different U (LED) per U we try
            list_all_I_1.append(
                results_I
            )  # list containing lists of different I (LED) per U we try

        f_U = []
        f_I = []

        list_mean_U = []
        list_mean_I = []

        for n in range(
            0, 33, 1
        ):  # for each voltage we try. We try 33 different voltages (between 0.0 and 3.3)
            # we determine mean U (LED) and st.var. per U we used
            U_mean = np.mean(list_all_U_1[n])
            U_f = np.std(list_all_U_1[n])

            list_mean_U.append(U_mean)
            f_U.append(U_f)

            # we determine mean I (LED) and st.var. per U we used
            I_mean = np.mean(list_all_I_1[n])
            I_f = np.std(list_all_I_1[n])

            list_mean_I.append(I_mean)
            f_I.append(I_f)

        error_U = []
        error_I = []

        for std_af_U, std_af_I in zip(f_U, f_I):
            div_s_U = std_af_U / (math.sqrt(N_repeat))
            div_s_I = std_af_I / (math.sqrt(N_repeat))

            error_U.append(div_s_U)
            error_I.append(div_s_I)

        return list_mean_U, list_mean_I, error_U, error_I



