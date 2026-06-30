import numpy as np
import serial
import msvcrt
import cv2
import time

# Request Type
rqType = {87: "MCU Sends Image", 82: "PC Sends Image"}

# Format
formatType = {
    1: "Grayscale",
    2: "RGB565",
    3: "RGB888",
}

MCU_WRITES = 87
MCU_READS  = 82

IMAGE_FORMAT_GRAYSCALE = 1
IMAGE_FORMAT_RGB565    = 2
IMAGE_FORMAT_RGB888    = 3

__serial = None
requestType = None
height = None
width = None
format = None
imgSize = None


def SERIAL_Init(port):
    global __serial
    # timeout küçük olsun ki takılmış gibi hissettirmesin
    __serial = serial.Serial(port, 2000000, timeout=0.1)
    __serial.flush()
    print(__serial.name, "Opened")
    print("")


def SERIAL_IMG_PollForRequest(debug: bool = False):
    """
    Header formatı (varsayım):
        0xAA
        0x55
        requestType (1 byte)
        height      (uint16, little-endian)
        width       (uint16, little-endian)
        format      (1 byte)
    """
    global requestType, height, width, format, imgSize

    while True:
        # ESC ile çıkış
        if msvcrt.kbhit() and msvcrt.getch() == chr(27).encode():
            print("Exit program!")
            exit(0)

        b = __serial.read(1)
        if not b:
            # hiç data yok -> timeout oldu, tekrar dene
            if debug:
                print("[DBG] timeout, hiç byte yok")
            continue

        val = b[0]
        if debug:
            print(f"[DBG] ilk byte: 0x{val:02X}")

        # Eğer MCU 'S' 'T' gönderiyorsa (83, 84), burayı ona göre değiştirmen gerekebilir.
        if val != 0xAA:
            # header değil, çöpe at
            continue

        # ikinci byte 0x55 olmalı
        b2 = __serial.read(1)
        if not b2:
            if debug:
                print("[DBG] ikinci byte gelmedi (timeout)")
            continue
        val2 = b2[0]
        if debug:
            print(f"[DBG] ikinci byte: 0x{val2:02X}")
        if val2 != 0x55:
            # header değil, tekrar başa dön
            continue

        # Buraya geldiysek header bulundu
        # requestType
        b3 = __serial.read(1)
        if not b3:
            if debug:
                print("[DBG] requestType byte gelmedi")
            continue
        requestType = int.from_bytes(b3, "little", signed=False)

        # height
        bh = __serial.read(2)
        if len(bh) < 2:
            if debug:
                print("[DBG] height byte'ları eksik")
            continue
        height = int.from_bytes(bh, "little", signed=False)

        # width
        bw = __serial.read(2)
        if len(bw) < 2:
            if debug:
                print("[DBG] width byte'ları eksik")
            continue
        width = int.from_bytes(bw, "little", signed=False)

        # format
        bf = __serial.read(1)
        if not bf:
            if debug:
                print("[DBG] format byte gelmedi")
            continue
        format = int.from_bytes(bf, "little", signed=False)

        # bytes per pixel
        if format == IMAGE_FORMAT_GRAYSCALE:
            bpp = 1
        elif format == IMAGE_FORMAT_RGB565:
            bpp = 2
        elif format == IMAGE_FORMAT_RGB888:
            bpp = 3
        else:
            bpp = 1  # bilinmeyene karşı en azından 1 diyelim

        imgSize = height * width * bpp

        print("Request Type : ", rqType.get(int(requestType), requestType))
        print("Height       : ", int(height))
        print("Width        : ", int(width))
        print("Format       : ", formatType.get(int(format), f"Unknown({format})"))
        print()

        return [int(requestType), int(height), int(width), int(format)]


def SERIAL_IMG_Read():
    global imgSize, height, width, format

    img_raw = __serial.read(imgSize)
    if len(img_raw) < imgSize:
        print("[UYARI] Beklenen kadar byte okunamadı! Okunan:", len(img_raw), "Beklenen:", imgSize)
    img = np.frombuffer(img_raw, dtype=np.uint8)

    if format == IMAGE_FORMAT_GRAYSCALE:
        img = np.reshape(img, (height, width, 1))
        cv2.imshow("img", img)

    elif format == IMAGE_FORMAT_RGB565:
        x = np.zeros(height * width * 2, dtype=np.uint8)
        x[1:np.size(img):2] = img[0:np.size(img):2].copy()
        x[0:np.size(img):2] = img[1:np.size(img):2].copy()
        x = np.reshape(x, (height, width, 2))
        x = cv2.cvtColor(x, cv2.COLOR_BGR5652BGR)
        cv2.imshow("img", x)
        img = x  # BGR döndürelim

    # RGB888 varsa burada handle edebilirsin

    cv2.waitKey(200)
    return img


def SERIAL_IMG_Write(path):
    global width, height, format

    img = cv2.imread(path)
    img = cv2.resize(img, (width, height))

    if format == IMAGE_FORMAT_GRAYSCALE:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    elif format == IMAGE_FORMAT_RGB565:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2BGR565)
        img = np.reshape(img, (height * width * 2))

        x = np.zeros(height * width * 2, dtype=np.uint8)
        x[1:np.size(img):2] = img[0:np.size(img):2].copy()
        x[0:np.size(img):2] = img[1:np.size(img):2].copy()
        img = x.copy()

    img_bytes = img.tobytes()
    __serial.write(img_bytes)
