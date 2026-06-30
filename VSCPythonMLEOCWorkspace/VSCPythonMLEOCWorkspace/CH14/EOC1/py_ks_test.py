import numpy as np
import scipy.signal as sig
import py_serial
import tensorflow as tf
from scipy.io.wavfile import write

py_serial.SERIAL_Init("COM3")
interpreter = tf.lite.Interpreter(model_path = "CH14/EOC1/kws_rnn.tflite")
my_signature = interpreter.get_signature_runner()

while 1:
    rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        data = py_serial.SERIAL_Read()
        #write('test.wav', sampleRate, data.astype(np.float32))
        x = np.reshape(data, (1,30, 80,1)).astype(np.int8)
        output = my_signature(input=x)
        #data = np.reshape(data, (1, 30, 257, 1))
        #output = my_signature(input=data)['dense'][0]
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuOutputs = py_serial.SERIAL_Read()
            print()
            print("PC OUTPUT:")
            print(output)
            print("MCU OUTPUT:")
            print(mcuOutputs)
            print()




    
        



