"""
CH12 EOC4 - Temperature Prediction: PC vs MCU Comparison
MCU sends: 5 floats (sliding window) + 1 float (prediction)
PC runs same TFLite model and compares.
"""
import py_serial
import tensorflow as tf
import numpy as np

np.set_printoptions(precision=4)
py_serial.SERIAL_Init("COM5")

# Normalization parameters (same as MCU)
train_mean = np.array([18.789, 18.804, 18.814, 18.820, 18.822], dtype=np.float32)
train_std  = np.array([2.834, 2.839, 2.846, 2.860, 2.870], dtype=np.float32)

# Load TFLite model
interpreter = tf.lite.Interpreter(model_path="temperature_pred_mlp.tflite")
my_signature = interpreter.get_signature_runner()

print("=" * 60)
print("  TEMPERATURE PREDICTION - PC vs MCU Comparison")
print("=" * 60)
print()

count = 0
while 1:
    # 1. Receive sliding window (5 floats)
    rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
    if rqType == py_serial.MCU_WRITES:
        data = py_serial.SERIAL_Read()  # 5 temperature values

        # 2. PC-side prediction
        normalized = ((data - train_mean) / train_std).reshape(1, 5).astype(np.float32)
        pc_result = my_signature(dense_input=normalized)
        pc_pred_key = list(pc_result.keys())[0]
        pc_pred = pc_result[pc_pred_key][0][0]

        # 3. Receive MCU prediction (1 float)
        rqType, datalength, dataType = py_serial.SERIAL_PollForRequest()
        if rqType == py_serial.MCU_WRITES:
            mcu_pred = py_serial.SERIAL_Read()[0]

            count += 1
            diff = abs(pc_pred - mcu_pred)
            status = "OK" if diff < 0.5 else "MISMATCH"

            print(f"[{count:04d}] Window: [{data[0]:.1f}, {data[1]:.1f}, {data[2]:.1f}, {data[3]:.1f}, {data[4]:.1f}]°C")
            print(f"       PC  Prediction: {pc_pred:.4f}°C")
            print(f"       MCU Prediction: {mcu_pred:.4f}°C")
            print(f"       Diff: {diff:.4f}°C  [{status}]")
            print()
