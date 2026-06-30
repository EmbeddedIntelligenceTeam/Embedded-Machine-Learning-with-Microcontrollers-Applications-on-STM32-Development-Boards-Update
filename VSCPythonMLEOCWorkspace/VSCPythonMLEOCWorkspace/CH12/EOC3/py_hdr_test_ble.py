import cv2
import py_moments
import py_serial
import py_serialimgble
import calculate_moments as cm
import tensorflow as tf
import numpy as np

py_serial.SERIAL_Init("COM6")
py_serialimgble.__serial = py_serial.__serial
interpreter = tf.lite.Interpreter(model_path = "CH12/EOC3/hdr_mlp.tflite")
my_signature = interpreter.get_signature_runner()

#model = tf.keras.models.load_model("nn_classification_model_keras.h5")

while 1:
    rqType, height, width, format  = py_serialimgble.SERIAL_IMG_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        img = py_serialimgble.SERIAL_IMG_Read()
        moments, huMoments = py_moments.MOMENTS_Run(img)
        output = my_signature(dense_input = huMoments.astype(np.float32))['dense_2']
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuOutputs = py_serial.SERIAL_Read()
            print()
            print("PC OUTPUT:")
            print(output)
            print("MCU OUTPUT:")
            print(mcuOutputs)
            print()

