import py_serial
import numpy as np
from datetime import datetime

ALARM_NAMES = {0: "NORMAL", 1: "WARNING", 2: "CRITICAL"}
ALARM_COLORS = {0: "\033[92m", 1: "\033[93m", 2: "\033[91m"}  # Green, Yellow, Red
RESET_COLOR = "\033[0m"

LOG_FILE = "safety_log.csv"

py_serial.SERIAL_Init("COM5")

# Create CSV log file with header
with open(LOG_FILE, "w") as f:
    f.write("Timestamp,Actual_Temp,Predicted_Temp,Error,Alarm_Level\n")

print("=" * 60)
print("  INDUSTRIAL TEMPERATURE SAFETY KIT - DASHBOARD")
print("=" * 60)
print(f"  Thresholds: Critical={40.0}C | Warning={35.0}C | Anomaly={2.0}C")
print("=" * 60)
print()

while 1:
    rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()

    if rqType == py_serial.MCU_WRITES:
        data = py_serial.SERIAL_Read()

        if len(data) == 4:
            actual_temp = data[0]
            predicted_temp = data[1]
            error = data[2]
            alarm_level = int(data[3])

            alarm_name = ALARM_NAMES.get(alarm_level, "UNKNOWN")
            color = ALARM_COLORS.get(alarm_level, "")
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            print(f"  {timestamp}")
            print(f"  Actual Temp    : {actual_temp:.2f} C")
            print(f"  Predicted Temp : {predicted_temp:.2f} C")
            print(f"  Prediction Error: {error:.4f} C")
            print(f"  Alarm Level    : {color}[{alarm_name}]{RESET_COLOR}")

            if alarm_level == 2:
                print(f"  {ALARM_COLORS[2]}*** CRITICAL: TEMPERATURE EXCEEDED {40.0}C! ***{RESET_COLOR}")
            elif alarm_level == 1:
                print(f"  {ALARM_COLORS[1]}! WARNING: Anomaly or approaching threshold !{RESET_COLOR}")

            print("-" * 60)

            # Log to CSV
            with open(LOG_FILE, "a") as f:
                f.write(f"{timestamp},{actual_temp:.4f},{predicted_temp:.4f},{error:.4f},{alarm_name}\n")
