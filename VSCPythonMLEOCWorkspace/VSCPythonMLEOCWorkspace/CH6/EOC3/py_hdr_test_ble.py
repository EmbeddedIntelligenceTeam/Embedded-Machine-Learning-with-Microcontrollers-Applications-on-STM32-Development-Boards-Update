import cv2
import py_moments
import py_serial
import py_serialimgble
import numpy as np
from sklearn2c import DTClassifier

py_serial.SERIAL_Init("COM6")
py_serialimgble.__serial = py_serial.__serial
dt = DTClassifier.load("CH6/EOC3/hdr_dt.joblib")

while 1:
    rqType, height, width, format  = py_serialimgble.SERIAL_IMG_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        img = py_serialimgble.SERIAL_IMG_Read()
        moments, huMoments = py_moments.MOMENTS_Run(img)
        pcout = dt.predict(huMoments.reshape((1,7)))
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuOutputs = py_serial.SERIAL_Read()
            print()
            print("PC OUTPUT:")
            print(pcout)
            print("MCU OUTPUT:")
            print(mcuOutputs)
            print()
