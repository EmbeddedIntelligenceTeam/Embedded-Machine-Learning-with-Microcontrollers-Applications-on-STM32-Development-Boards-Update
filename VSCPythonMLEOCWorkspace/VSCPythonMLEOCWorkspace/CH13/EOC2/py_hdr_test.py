import cv2
import py_moments
import py_serial
import py_serialimg
import calculate_moments as cm
import tensorflow as tf
import numpy as np

py_serial.SERIAL_Init("COM5")
py_serialimg.__serial = py_serial.__serial
interpreter = tf.lite.Interpreter(model_path = "hdr_cnn.tflite")
my_signature = interpreter.get_signature_runner()
while 1:
    print("MCU'dan istek bekleniyor...") # <-- EKLE
    rqType, height, width, format = py_serialimg.SERIAL_IMG_PollForRequest()
    
    print(f"İstek alındı! Tip: {rqType}, Boyut: {width}x{height}") # <-- EKLE
    
    if rqType == py_serial.MCU_WRITES:
        print("Görüntü okunuyor...")
        img = py_serialimg.SERIAL_IMG_Read()
        
        print("Model tahmini yapılıyor...")
        imgx = tf.image.resize(img, (32,32))
        imgx = tf.cast(imgx, tf.uint8) 
        output = my_signature(input_1 = tf.expand_dims(imgx, 0))['dense']
        
        print("MCU'dan çıkış bekleniyor...")
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcuOutputs = py_serial.SERIAL_Read()
            print()
            print("PC OUTPUT:")
            print(output)
            print("MCU OUTPUT:")
            print(mcuOutputs)
            print()

