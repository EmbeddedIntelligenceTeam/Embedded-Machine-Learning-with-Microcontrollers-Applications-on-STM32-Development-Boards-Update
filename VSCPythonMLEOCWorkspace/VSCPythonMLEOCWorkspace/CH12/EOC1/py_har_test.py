import py_har_features
import py_serial
import tensorflow as tf
import numpy as np

np.set_printoptions(precision=4)
py_serial.SERIAL_Init("COM5")

interpreter = tf.lite.Interpreter(model_path = "mlp_har_model.tflite")
my_signature = interpreter.get_signature_runner()
while 1:
    rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        data = py_serial.SERIAL_Read()
        features = np.array(py_har_features.create_features(data, 64))
        pcOut = my_signature(dense_input=np.array(features).reshape((1,10)).astype(np.float32))['dense_2']
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuOut = py_serial.SERIAL_Read()
            print()
            print("PC OUTPUT:")
            print(pcOut)
            print("MCU OUTPUT:")
            print(mcuOut)
            print()




    
        



