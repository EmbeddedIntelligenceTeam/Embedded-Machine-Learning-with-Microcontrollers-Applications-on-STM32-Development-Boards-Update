import py_serialimg
import numpy as np
import cv2  # OpenCV kütüphanesini ekledik
import time # Dosya isimlendirme için zaman kütüphanesi

py_serialimg.SERIAL_Init("COM5")
mandrill = "mandrill.tif"

print("Sistem baslatildi, goruntu bekleniyor...")

while 1:
    # MCU'dan istek var mı diye kontrol et
    rqType, height, width, format = py_serialimg.SERIAL_IMG_PollForRequest()

    if rqType == py_serialimg.MCU_WRITES:
        # 1. Görüntüyü oku
        img = py_serialimg.SERIAL_IMG_Read()
        
        # 2. Görüntünün boş olup olmadığını kontrol et
        if img is not None:
            # 3. Benzersiz bir dosya ismi oluştur (örn: gelen_resim_1730005.png)
            # Böylece her gelen resim ayrı kaydedilir.
            dosya_adi = f"gelen_resim_{int(time.time())}.png"
            
            # 4. Görüntüyü diske kaydet
            cv2.imwrite(dosya_adi, img)
            print(f"Görüntü kaydedildi: {dosya_adi}")
            
            # (İsteğe bağlı) Görüntüyü ekranda da gösterip bir tuşa basılmasını bekleme (1ms)
            cv2.imshow("Gelen Goruntu", img)
            cv2.waitKey(1) 

    elif rqType == py_serialimg.MCU_READS:
        # MCU görüntü istiyorsa gönder
        print(f"MCU goruntu istiyor, {mandrill} gonderiliyor...")
        py_serialimg.SERIAL_IMG_Write(mandrill)