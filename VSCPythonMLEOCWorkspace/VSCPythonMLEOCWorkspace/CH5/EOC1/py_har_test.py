import py_har_features
import py_serial
import numpy as np

np.set_printoptions(precision=4)
py_serial.SERIAL_Init("COM5")

while 1:
    rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        data = py_serial.SERIAL_Read()
        features = np.array(py_har_features.create_features(data, 64))
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuFeatures = py_serial.SERIAL_Read()
            print()
            print("PC OUTPUT:")
            print(features)
            print("MCU OUTPUT:")
            print(mcuFeatures)
            print()




    
        



