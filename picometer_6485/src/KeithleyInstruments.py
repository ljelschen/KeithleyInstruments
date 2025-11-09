#!/usr/bin/python
import serial
import re
import numpy as np


class PM6485():
    def __init__(self, port='COM1', baudrate=56700):
        self.port = port
        self.ser = serial.Serial(self.port, timeout=1, baudrate=baudrate)

        # check whether we are actually connecting to a 6485
        response = self.idn()
        print(response)
        if not self.isPM6485():
            self.close()
            raise RuntimeError(
                u'This does not seem to be a Keithley 6485!'
            )

        self.connected = True

    # ------------------------- Serial Functions -------------------------
    def read(self):
        """
        Read all available data from the serial port
        and return it as a string.

        Parameters:
            None

        Returns:
            str: The data read from the serial port.
        """
        timeout_reatings = 50
        for t in range(timeout_reatings):
            readings = self.ser.readall().decode()
            if readings != '':
                return readings
        raise TimeoutError("No message after 50 readings")

    def write(self, cmd: str):
        """
        Write a command to the serial port. The command should be a string.

        Parameters:
            cmd (str): The command to write to the serial port.

        Returns:
            None
        """
        converted_cmd = str.encode(f"{cmd}\r\n")
        self.ser.write(converted_cmd)

    def query(self, cmd: str):
        """
        Query a command to the serial port. The command should be a string.

        Parameters:
            cmd (str): The command to write to the serial port.

        Returns:
            str: The data read from the serial port.
        """
        self.write(cmd)
        return self.read()

    def queryOnes(self, cmd: str):
        """
        Query a command  from the serial port but only one reading.
        The command should be a string.

        Parameters:
            cmd (str): The command to write to the serial port.

        Returns:
            str: The data read from the serial port.
        """

        self.write(cmd)
        return self.ser.readall().decode()

    # ------------------------- Device Functions -------------------------

    def idn(self):
        """
        Query the device for its identification string.

        Parameters:
            None

        Returns:
            str: The identification string of the device
        """
        return self.query("*IDN?")

    def reset(self):
        """
        Reset the device settings to their default values.

        Parameters:
            None

        Returns:
            None
        """

        self.write("*RST")

    def init(self):
        """
        Initialize the device.

        Parameters:
            None

        Returns:
            None
        """
        self.write('INIT')

    def readValue(self):
        """
        Read the current value from the device.

        Parameters:
            None

        Returns:
            str: The current value of the device.
        """
        return self.query("READ?")

    def setRange(self, range):
        """
        Set the range of the device.

        Parameters:
            range (str): The range to set the device to. Must be one of
            ["20m", "2m", "200u", "20u", "2u", "200n", "20n", "2n"]

        Returns:
            None
        """

        ranges = [
            "20m",
            "2m",
            "200u",
            "20u",
            "2u",
            "200n",
            "20n",
            "2n"]
        rangesValues = [
            "20e-3",
            "2e-3",
            "200e-6",
            "20e-6",
            "2e-6",
            "200e-9",
            "20e-9",
            "2e-9"]

        # check if range is in ranges
        if range not in ranges:
            raise ValueError(f"Range must be {ranges}")

        # return if range is set
        if self.readRange() == rangesValues[ranges.index(range)]:
            return
        # set range
        self.write(f"SENS:CURR:RANG {rangesValues[ranges.index(range)]}")

    def readRange(self):
        """
        Read the current range of the device.

        Parameters:
            None

        Returns:
            str: The current range of the device.
        """

        return self.query("SENS:CURR:RANG?")

    def getErrors(self):
        """
        Get the errors from the device.

        Parameters:
            None

        Returns:
            list: A list of tuples, where each tuple contains an
            error code and an error message.
        """
        errors = self.query("SYSTem:ERRor:ALL?")
        if "No error" in errors:
            return False
        return re.findall(r'(-?\d+),"([^"]+)"', errors)

    # ------ trace and Buffer functions (Buffer) -------

    def clearBuffer(self):
        """
        Clear the buffer of the device.

        Parameters:
            None

        Returns:
            None
        """

        self.write("TRAC:CLE")

    def readBufferBytes(self):
        """
        Read the number of bytes in the buffer of the device.

        TODO: convert the return value to an integer.
        Parameters:
            None

        Returns:
            str: The number of bytes in the buffer of the device.
        """
        bufferBytes = self.query("TRAC:FREE?")
        return bufferBytes

    def setBufferTimeMode(self, mode="DELTA"):
        """
        Set the time mode of the buffer.

        Parameters:
            mode (str): The time mode to set the buffer to.
            Must be one of ["DELTA", "ABSOLUTE"]

        Returns:
            None
        """

        time_mode = ""
        if mode == "DELTA":
            time_mode = "DELTa"
        else:
            time_mode = "ABSolute"

        self.write(f"TRAC:TSTamp:FORMat {time_mode}")

    def selectBufferReadings(self):
        """
        Select the readings to be read from the buffer.

        TODO: Implement more options for the readings to be selected.
        Parameters:
            None

        Returns:
            None
        """
        self.write("FORM:ELEM READ,TIME")

    def setBufferDelay(self, delay=0.01):
        """
        Set the delay of the buffer.

        Parameters:
            delay (float): The delay to set the buffer
            to from 0 to 999.9998sec.

        Returns:
            None
        """
        self.write(f"TRIG:DEL {delay}")

    def setBufferIntegrationTime(self, itime=0.01):
        """
        Specify integration rate; 0.01 (PLCs) to 6.0 (60Hz) or 5.0 (50Hz).

        Parameters:
            itime (float): The integration time to set the buffer
            to from 0.01 to 10.24sec.

        Returns:
            None
        """
        self.write(f"SENS:CURR:NPLC {itime}")

    def setBufferCount(self, count=100):
        """
        Set the count of the buffer.

        Parameters:
            count (int): The count to set the buffer to from 1 to 2500.

        Returns:
            None
        """

        if count > 2500 or count < 1:
            raise ValueError("Count range is 1 to 2500")
        self.write(f"TRIG:COUN {count}")
        self.write(f"TRAC:POIN {count}")

    def startBufferMeasurement(self):
        """
        Start the Buffer Measurement.

        Parameters:
            None

        Returns:
            None
        """

        self.write("TRAC:FEED SENS")
        self.write("TRAC:FEED:CONT NEXT")

    def readFromBuffer(self):
        """
        Read the buffer of the device.

        Parameters:
            None

        Returns:
            tuple (time as np.array, values as np.array):
            The time and values of the buffer of the device.
        """

        buffer = self.query("TRAC:DATA?")
        # print(buffer)
        buffer_items = buffer.split(",")
        striped_buffer_items = [s.strip().rstrip('A') for s in buffer_items]
        buffer_floats = [float(s) for s in striped_buffer_items]
        arr = np.array(buffer_floats).reshape(-1, 3)
        # time, values
        return arr[:, 1], arr[:, 0]

    # ------------------------- gerneral Functions -------------------------

    def isPM6485(self):
        """
        Check if the device is a Keithley 6485.

        Parameters:
            None

        Returns:
            bool: True if the device is a Keithley 6485, False otherwise.
        """
        ret = self.idn()
        if 'KEITHLEY INSTRUMENTS INC.,MODEL 6485' in ret:
            return True
        return False

    def initZCH(self):
        """
        Initialize the Zero Check Handler.

        Parameters:
            None

        Returns:
            None
        """

        self.reset()
        self.write('SYST:KEY 8')
        self.setRange('200u')
        self.init()

    def zeroCorrect(self, state=False):
        """
        Enable or disable the zero correction.

        Parameters:
            state (bool): True to enable the zero correction,
            False to disable it.

        Returns:
            None
        """
        if state:
            self.write('SYST:ZCH ON')
            self.write('SYST:AZER:STAT ON')
        else:
            self.write('SYST:ZCH OFF')
            self.write('SYST:AZER:STAT OFF')

    def buffer(self, count=10, buffer_delay=0, buffer_itime=0.02):
        """
        Perform a buffer measurement.

        Parameters:
            count (int): The number of readings to take.
            buffer_delay (float): The delay of the buffer.
            buffer_itime (float): The integration time of the buffer.

        Returns:
            tuple (time as np.array, values as np.array):
            The time and values of the buffer of the device.
        """
        self.initZCH()
        self.clearBuffer()
        self.zeroCorrect(False)
        self.setBufferTimeMode("ABSOLUT")
        self.setBufferDelay(buffer_delay)
        self.setBufferIntegrationTime(buffer_itime)
        self.setBufferCount(count=count)

        self.startBufferMeasurement()
        self.init()
        return self.readFromBuffer()

    def getMeanValue(self, count=5, buffer_delay=0, buffer_itime=0.02):
        """
        Get the mean value of the buffer.

        TODO: convert the return value to a float.

        Parameters:
            count (int): The number of readings to take.
            buffer_delay (float): The delay of the buffer.
            buffer_itime (float): The integration time of the buffer.

        Returns:
            str: The mean value of the buffer.
        """

        self.initZCH()
        self.clearBuffer()
        self.zeroCorrect(False)
        self.setBufferTimeMode("ABSOLUT")
        self.setBufferDelay(buffer_delay)
        self.setBufferIntegrationTime(buffer_itime)
        self.setBufferCount(count=count)

        self.startBufferMeasurement()
        self.init()
        self.write("CALC3:FORM MEAN")
        return self.query('CALC3:DATA?')

    def close(self):
        """
        Close the serial connection to the device.

        Parameters:
            None

        Returns:
            None
        """
        if self.connected:
            self.ser.close()
