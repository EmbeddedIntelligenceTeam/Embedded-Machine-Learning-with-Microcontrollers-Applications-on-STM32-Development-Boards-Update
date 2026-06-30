import py_serial
import numpy as np
from sklearn2c import LinearRegressor

py_serial.SERIAL_Init("COM5")
linear = LinearRegressor.load("ch7_eoc1.joblib")

while 1:
    # 1. Receive sliding window data from MCU (5 temperature values)
    rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        data = py_serial.SERIAL_Read()

        # 2. Run inference on PC with the same model
        pcout = linear.predict(np.reshape(data, (1, 5)))

        # 3. Receive MCU inference result
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuout = py_serial.SERIAL_Read()
            print()
            print("Input (last 5 temps) : " + str(data))
            print("PC Output            : " + str(pcout))
            print("MCU Output           : " + str(mcuout))
            print()
