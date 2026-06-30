import os
import numpy as np
import scipy.signal as sig
import py_serial
import py_mfcc
import tensorflow as tf
from scipy.io.wavfile import write
from sklearn2c import KNNClassifier

# Get the script's directory for correct file paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

py_serial.SERIAL_Init("COM5")
sampleRate = 8000
fftSize = 1024
numOfMelFilters = 20
numOfDctOutputs = 13
window = sig.get_window("hamming", fftSize)
py_mfcc.MFCC_Init(fftSize, sampleRate, numOfMelFilters, numOfDctOutputs, window)
knn = KNNClassifier.load(os.path.join(SCRIPT_DIR, "ch6_eoc2.joblib"))

while 1:
    rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        data = py_serial.SERIAL_Read()
        write('test.wav', sampleRate, data.astype(np.float32))
        mfccFeatures = np.array(py_mfcc.MFCC_Run(data))
        pcout = knn.predict(mfccFeatures.reshape((1,len(mfccFeatures))))
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuOutputs = py_serial.SERIAL_Read()
            print()
            print("PC OUTPUT:")
            print(pcout)
            print("MCU OUTPUT:")
            print(mcuOutputs)
            print()




    
        



