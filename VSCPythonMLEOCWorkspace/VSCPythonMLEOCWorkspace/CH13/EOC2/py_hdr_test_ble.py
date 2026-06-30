import cv2
import py_moments
import py_serial
import py_serialimgble
import calculate_moments as cm
import tensorflow as tf
import numpy as np

py_serial.SERIAL_Init("COM5")
py_serialimgble.__serial = py_serial.__serial
interpreter = tf.lite.Interpreter(model_path = "hdr_cnn.tflite")
my_signature = interpreter.get_signature_runner()

#model = tf.keras.models.load_model("nn_classification_model_keras.h5")

while 1:
    rqType, height, width, format  = py_serialimgble.SERIAL_IMG_PollForRequest()
    if rqType == py_serialimgble.MCU_WRITES:
        img = py_serialimgble.SERIAL_IMG_Read()
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        img = np.reshape(img, (1,32,32,3)).astype(np.uint8)
        output = my_signature(input_1 = img)
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuOutputs = py_serial.SERIAL_Read()
            print()
            print("PC OUTPUT:")
            print(output['dense'][0])
            print("MCU OUTPUT:")
            print(mcuOutputs)
            print()

