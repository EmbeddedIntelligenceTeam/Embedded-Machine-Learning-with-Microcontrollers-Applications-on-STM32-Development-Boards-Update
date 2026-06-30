import cv2
import py_moments
import py_serial
import py_serialimg
import calculate_moments as cm
import numpy as np

np.set_printoptions(precision=4)
py_serial.SERIAL_Init("COM5")
py_serialimg.__serial = py_serial.__serial

while 1:
    rqType, height, width, format  = py_serialimg.SERIAL_IMG_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        img = py_serialimg.SERIAL_IMG_Read()
        moments, huMoments = py_moments.MOMENTS_Run(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuOutputs = py_serial.SERIAL_Read()
            print()
            print("PC OUTPUT:")
            print(list(moments.values()), huMoments)
            print("MCU OUTPUT:")
            print(mcuOutputs)
            print()

