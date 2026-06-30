import py_serial
import py_serialimgble

py_serial.SERIAL_Init("COM5")
py_serialimgble.__serial = py_serial.__serial

while 1:
    rqType, height, width, format  = py_serialimgble.SERIAL_IMG_PollForRequest()
    if rqType == py_serialimgble.MCU_WRITES:
        img = py_serialimgble.SERIAL_IMG_Read()
        rqType, height, width, format  = py_serialimgble.SERIAL_IMG_PollForRequest()
        if rqType == py_serialimgble.MCU_WRITES:
            img_q = py_serialimgble.SERIAL_IMG_Read()
        

