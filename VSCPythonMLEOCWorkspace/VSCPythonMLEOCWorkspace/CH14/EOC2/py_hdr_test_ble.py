import cv2
import py_moments
import py_serial
import py_serialimgble
import calculate_moments as cm
import tensorflow as tf
import numpy as np

py_serial.SERIAL_Init("COM6")
py_serialimgble.__serial = py_serial.__serial
interpreter = tf.lite.Interpreter(model_path = "CH13/EOC2/hdr_cnn.tflite")
my_signature = interpreter.get_signature_runner()

#model = tf.keras.models.load_model("nn_classification_model_keras.h5")

while 1:
    rqType, height, width, format  = py_serialimgble.SERIAL_IMG_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        img = py_serialimgble.SERIAL_IMG_Read()
        #imgx = tf.image.resize(img, (32,32))
        #imgx = tf.expand_dims(imgx, 0)
        imgx = tf.expand_dims(img, axis=0)
        imgx = tf.repeat(imgx, 3, axis=-1)
        imgx = tf.image.resize(imgx, (32,32))
        imgx = imgx / 255.0
        output = my_signature(input_1 = imgx)
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuOutputs = py_serial.SERIAL_Read()
            print()
            print("PC OUTPUT:")
            print(output['dense'][0])
            print("MCU OUTPUT:")
            print(mcuOutputs)
            print()

