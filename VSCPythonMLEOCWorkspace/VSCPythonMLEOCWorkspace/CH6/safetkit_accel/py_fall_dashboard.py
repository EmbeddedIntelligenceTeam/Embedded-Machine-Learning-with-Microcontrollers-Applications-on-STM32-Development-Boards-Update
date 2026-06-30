"""
Fall Detection Safety Kit - PC Dashboard
Receives features + classification from MCU, verifies with PC-side model, logs events.
"""
import py_serial
import numpy as np
from sklearn2c import DTClassifier
from datetime import datetime

CLASSES = {0: "ADL (Normal)", 1: "FALL!"}
COLORS = {0: "\033[92m", 1: "\033[91m"}  # Green, Red
RESET = "\033[0m"
LOG_FILE = "fall_log.csv"

py_serial.SERIAL_Init("COM5")
dt = DTClassifier.load("fall_dt.joblib")

# Create log file
with open(LOG_FILE, "w") as f:
    f.write("Timestamp,PC_Class,MCU_Class,Match\n")

print("=" * 60)
print("  FALL DETECTION SAFETY KIT - DASHBOARD")
print("=" * 60)
print()

while 1:
    rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        data = py_serial.SERIAL_Read()

        # Skip if not 10 features
        if dataType != 7 or len(data) != 10:
            continue

        # PC-side prediction
        pc_pred_raw = dt.predict(data.reshape((1, 10)))
        pc_class = int(np.argmax(pc_pred_raw))

        # Get MCU classification result
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcu_data = py_serial.SERIAL_Read()
            mcu_class = int(mcu_data[0])

            match = "OK" if pc_class == mcu_class else "MISMATCH"
            timestamp = datetime.now().strftime("%H:%M:%S")
            color = COLORS.get(mcu_class, "")

            print(f"  [{timestamp}] {color}{CLASSES.get(mcu_class, '?')}{RESET}  "
                  f"PC={pc_class} MCU={mcu_class} [{match}]")

            if mcu_class == 1:
                print(f"  {COLORS[1]}*** FALL DETECTED! ***{RESET}")

            # Log
            with open(LOG_FILE, "a") as f:
                f.write(f"{timestamp},{pc_class},{mcu_class},{match}\n")
