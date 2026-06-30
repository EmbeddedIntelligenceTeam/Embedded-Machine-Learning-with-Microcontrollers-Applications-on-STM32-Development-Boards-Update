"""
Line Crossing Detection - Serial Okuyucu
STM32'den gelen mesajları görüntüler.
"""
import serial
import sys

# === AYARLAR ===
COM_PORT = "COM5"       # STM32'nin bağlı olduğu port
BAUD_RATE = 2000000     # 2M baud
# ================

print(f"Serial port aciliyor: {COM_PORT} @ {BAUD_RATE} baud...")
try:
    ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=1)
    print("Baglandi! Ctrl+C ile cikis yapabilirsin.\n")
except Exception as e:
    print(f"HATA: {e}")
    print("COM port dogru mu? Baska program kullanıyor olabilir.")
    sys.exit(1)

try:
    while True:
        line = ser.readline().decode(errors='ignore').strip()
        if line:
            print(line)
except KeyboardInterrupt:
    print("\nCikis yapiliyor...")
    ser.close()
