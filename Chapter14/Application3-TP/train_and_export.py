"""
CH14 EOC3 - Train GRU Temperature Model + Export to TFLite + Convert to C array
Based on: Chapter14/Application3-TP/main.py + model.py + convert_lite.py
"""
import os
import sys
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

sys.path.insert(0, r"c:\Users\fusuy\Desktop\Embedded ML Projects")

from Data.paths import TEMPERATURE_DATA_PATH
from Models.paths import KERAS_MODEL_DIR, TFLITE_MODEL_DIR, TFLITE_EXPORT_DIR
from Common.tflite2cc import convert_tflite2cc

# ============================================================
# 1. LOAD DATA (same as book: NO downsampling, NO random_state)
# ============================================================
df = pd.read_csv(TEMPERATURE_DATA_PATH)
y = df['Room_Temp']
prev_values_count = 5

X = pd.DataFrame()
for i in range(prev_values_count, 0, -1):
    X['t-' + str(i)] = y.shift(i)

X = X[prev_values_count:]
y = y[prev_values_count:]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)

# ============================================================
# 2. NORMALIZATION
# ============================================================
train_mean = X_train.mean()
train_std = X_train.std()

print("=" * 60)
print("  NORMALIZATION PARAMETERS (for MCU)")
print("=" * 60)
print(f"train_mean = {train_mean.values.tolist()}")
print(f"train_std  = {train_std.values.tolist()}")
print()

X_train_norm = (X_train - train_mean) / train_std
X_test_norm = (X_test - train_mean) / train_std

# ============================================================
# 3. BUILD GRU MODEL (exact book architecture)
# ============================================================
from keras.models import Sequential
from keras.layers import Dense, GRU, Dropout
from keras.optimizers import Adam
from keras.losses import MeanAbsoluteError

def gru_temperature_model(input_shape):
    model = Sequential([
        GRU(units=50, return_sequences=True, input_shape=(input_shape, 1), unroll=True),
        Dropout(0.2),
        GRU(units=50, unroll=True),
        Dense(units=1)
    ])
    model.compile(optimizer=Adam(learning_rate=5e-4),
                  loss=MeanAbsoluteError())
    return model

temperature_model = gru_temperature_model(prev_values_count)
temperature_model.summary()

# ============================================================
# 4. TRAIN (3D input for GRU: expand dims)
# ============================================================
X_train_3d = np.expand_dims(X_train_norm, 2)
print(f"\nTraining GRU model... Input shape: {X_train_3d.shape}")
temperature_model.fit(X_train_3d, y_train, epochs=250, batch_size=128, verbose=1)

X_test_3d = np.expand_dims(X_test_norm, 2)
y_test_predict = temperature_model.predict(X_test_3d, verbose=0)

mae_test = mean_absolute_error(y_test, y_test_predict)
print(f"\nTest MAE: {mae_test:.4f}")

# Save Keras model
h5_path = os.path.join(KERAS_MODEL_DIR, "temperature_pred_gru.h5")
temperature_model.save(h5_path)
print(f"Keras model saved: {h5_path}")

# ============================================================
# 5. CONVERT TO TFLITE (float32, no quantization for MCU arena efficiency)
# ============================================================
import tensorflow as tf

converter = tf.lite.TFLiteConverter.from_keras_model(temperature_model)
# No quantization - float32 model uses less tensor arena RAM
# (hybrid quant adds dequantize buffers per-op, which explodes with 163 unrolled ops)
tflite_model = converter.convert()

tflite_path = os.path.join(TFLITE_MODEL_DIR, "temperature_pred_gru.tflite")
with open(tflite_path, 'wb') as f:
    f.write(tflite_model)
print(f"TFLite model saved: {tflite_path} ({len(tflite_model)} bytes)")

# ============================================================
# 6. CONVERT TO C ARRAY
# ============================================================
convert_tflite2cc(tflite_model, "temperature_pred_gru")
print(f"\nC array files created: temperature_pred_gru.cpp + .h")

# ============================================================
# 7. VERIFY TFLITE ON PC
# ============================================================
interpreter = tf.lite.Interpreter(model_content=tflite_model)
interpreter.allocate_tensors()

input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()
print(f"\nInput shape:  {input_details[0]['shape']}")
print(f"Input dtype:  {input_details[0]['dtype']}")
print(f"Output shape: {output_details[0]['shape']}")

print("\n" + "=" * 60)
print("  TFLITE VERIFICATION (first 5 test samples)")
print("=" * 60)
for i in range(min(5, len(X_test_norm))):
    sample = X_test_norm.values[i].astype(np.float32).reshape(1, 5, 1)
    interpreter.set_tensor(input_details[0]['index'], sample)
    interpreter.invoke()
    pred = interpreter.get_tensor(output_details[0]['index'])[0][0]
    actual = y_test.values[i]
    print(f"  Sample {i}: Actual={actual:.2f}C, TFLite={pred:.2f}C, Diff={abs(actual-pred):.2f}C")

# Save normalization params for later use
np.savez("norm_params.npz", train_mean=train_mean.values, train_std=train_std.values)

print("\n" + "=" * 60)
print("  DONE! Copy temperature_pred_gru.cpp/.h to MCU project")
print("=" * 60)
