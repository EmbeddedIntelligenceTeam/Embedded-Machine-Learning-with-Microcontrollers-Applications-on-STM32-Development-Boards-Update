"""
CH14 EOC3 - GRU Temperature Prediction: PC vs MCU Comparison
MCU sends: 5 floats (sliding window) then 1 float (GRU prediction)
PC runs same TFLite GRU model and compares.
"""
import py_serial
import tensorflow as tf
import numpy as np
import time

np.set_printoptions(precision=4)
py_serial.SERIAL_Init("COM5")

# Wait a moment for MCU to stabilize
time.sleep(1)

# Normalization parameters (same as MCU)
train_mean = np.array([18.847, 18.847, 18.846, 18.846, 18.844], dtype=np.float32)
train_std  = np.array([2.791, 2.791, 2.790, 2.789, 2.788], dtype=np.float32)

# Load TFLite GRU model
interpreter = tf.lite.Interpreter(model_path="temperature_pred_gru.tflite")
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

print("=" * 60)
print("  GRU TEMPERATURE PREDICTION - PC vs MCU Comparison")
print("  Model: GRU(50) -> Dropout -> GRU(50) -> Dense(1)")
print("=" * 60)
print("  Waiting for MCU data...")
print()

count = 0
synced = False

while 1:
    rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        data = py_serial.SERIAL_Read()

        if not synced:
            # Wait until we get a 5-float window followed by 1-float prediction
            if len(data) == 5:
                # Might be a window, try to get prediction next
                window = data
                rqType2, dl2, dt2 = py_serial.SERIAL_PollForRequest()
                if rqType2 == py_serial.MCU_WRITES:
                    pred_data = py_serial.SERIAL_Read()
                    if len(pred_data) == 1:
                        synced = True
                        print("  [SYNCED] Protocol synchronized!\n")
                        # Process this first pair
                        normalized = ((window - train_mean) / train_std).reshape(1, 5, 1).astype(np.float32)
                        interpreter.set_tensor(input_details[0]['index'], normalized)
                        interpreter.invoke()
                        pc_pred = interpreter.get_tensor(output_details[0]['index'])[0][0]
                        mcu_pred = pred_data[0]
                        count += 1
                        diff = abs(pc_pred - mcu_pred)
                        status = "OK" if diff < 0.5 else "MISMATCH"
                        print(f"[{count:04d}] Window: [{window[0]:.2f}, {window[1]:.2f}, {window[2]:.2f}, {window[3]:.2f}, {window[4]:.2f}] C")
                        print(f"       PC  Prediction: {pc_pred:.4f} C")
                        print(f"       MCU Prediction: {mcu_pred:.4f} C")
                        print(f"       Diff: {diff:.4f} C  [{status}]")
                        print()
            continue

        # Normal synced operation
        if len(data) == 5:
            window = data
            # PC-side GRU prediction (3D input: [1, 5, 1])
            normalized = ((window - train_mean) / train_std).reshape(1, 5, 1).astype(np.float32)
            interpreter.set_tensor(input_details[0]['index'], normalized)
            interpreter.invoke()
            pc_pred = interpreter.get_tensor(output_details[0]['index'])[0][0]

            # Receive MCU prediction (1 float)
            rqType2, dl2, dt2 = py_serial.SERIAL_PollForRequest()
            if rqType2 == py_serial.MCU_WRITES:
                pred_data = py_serial.SERIAL_Read()
                if len(pred_data) == 1:
                    mcu_pred = pred_data[0]
                    count += 1
                    diff = abs(pc_pred - mcu_pred)
                    status = "OK" if diff < 0.5 else "MISMATCH"
                    print(f"[{count:04d}] Window: [{window[0]:.2f}, {window[1]:.2f}, {window[2]:.2f}, {window[3]:.2f}, {window[4]:.2f}] C")
                    print(f"       PC  Prediction: {pc_pred:.4f} C")
                    print(f"       MCU Prediction: {mcu_pred:.4f} C")
                    print(f"       Diff: {diff:.4f} C  [{status}]")
                    print()
                else:
                    print(f"  [RESYNC] Got {len(pred_data)} values instead of prediction, re-syncing...")
                    synced = False
