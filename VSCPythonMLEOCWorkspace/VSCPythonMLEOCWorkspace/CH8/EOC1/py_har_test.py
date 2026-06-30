import py_har_features
import py_serial
import numpy as np
from sklearn2c.clustering import Dbscan

np.set_printoptions(precision=4)
py_serial.SERIAL_Init("COM5")
dbscan = Dbscan.load("har_dbscan.joblib")

while 1:
    rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        data = py_serial.SERIAL_Read()

        # Skip if not 10 features (sync issue - got stale cluster result)
        if dataType != 7 or len(data) != 10:
            continue

        pcOut = dbscan.predict(data.reshape((1,10)))
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuOut = py_serial.SERIAL_Read()
            print()
            print("PC OUTPUT:")
            print(pcOut)
            print("MCU OUTPUT:")
            print(mcuOut)
            print()




    
        



