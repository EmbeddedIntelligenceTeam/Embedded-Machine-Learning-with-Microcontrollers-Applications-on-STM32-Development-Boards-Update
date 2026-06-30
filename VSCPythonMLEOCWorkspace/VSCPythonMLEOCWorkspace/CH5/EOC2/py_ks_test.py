import numpy as np
import scipy.signal as sig
import py_serial
import py_mfcc
from scipy.io.wavfile import write

np.set_printoptions(precision=4)
py_serial.SERIAL_Init("COM5")
sampleRate = 8000
fftSize = 1024
numOfMelFilters = 20
numOfDctOutputs = 13
window = sig.get_window("hamming", fftSize)
py_mfcc.MFCC_Init(fftSize, sampleRate, numOfMelFilters, numOfDctOutputs, window)
while 1:
    rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        data = py_serial.SERIAL_Read()
        write('test.wav', sampleRate, data.astype(np.float32))
        mfccFeatures = np.array(py_mfcc.MFCC_Run(data))
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuOutputs = py_serial.SERIAL_Read()
            print()
            print("PC OUTPUT:")
            print(mfccFeatures)
            print("MCU OUTPUT:")
            print(mcuOutputs)
            print()




    
        



