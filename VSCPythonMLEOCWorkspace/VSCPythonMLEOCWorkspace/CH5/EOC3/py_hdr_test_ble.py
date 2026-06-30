import py_moments
import py_serial
import py_serialimgble
import numpy as np

np.set_printoptions(precision=4)
py_serial.SERIAL_Init("COM5")
py_serialimgble.__serial = py_serial.__serial

while 1:
    rqType, height, width, format  = py_serialimgble.SERIAL_IMG_PollForRequest()
    if rqType == py_serialimgble.MCU_WRITES:
        img = py_serialimgble.SERIAL_IMG_Read()
        moments, huMoments = py_moments.MOMENTS_Run(img)
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuOutputs = py_serial.SERIAL_Read()
            print()
            print("PC OUTPUT:")
            print(moments, huMoments)
            print("MCU OUTPUT:")
            print(mcuOutputs)
            print()

