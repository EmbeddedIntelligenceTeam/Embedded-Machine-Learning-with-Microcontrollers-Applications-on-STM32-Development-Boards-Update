import py_har_features
import py_serial
import tensorflow as tf
import numpy as np
from sklearn2c import BayesClassifier

py_serial.SERIAL_Init("COM5")
bayesian = BayesClassifier.load("ch6_eoc1.joblib")


while 1:
    rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        data = py_serial.SERIAL_Read()
        features = py_har_features.create_features(data, 64)
        pcout = bayesian.predict(np.reshape(features, (1,10)))
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuout = py_serial.SERIAL_Read()
            print()
            print("PC OUTPUT:")
            print(pcout)
            print("MCU OUTPUT:")
            print(mcuout)
            print()




    
        



