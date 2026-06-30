"""
CH12 EOC4 - Train MLP Temperature Model + Export to TFLite + Convert to C array
"""
import os
import sys
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

# Add project root to path
sys.path.insert(0, r"c:\Users\fusuy\Desktop\Embedded ML Projects")

from Data.paths import TEMPERATURE_DATA_PATH
from Models.paths import KERAS_MODEL_DIR, TFLITE_EXPORT_DIR
from Common.tflite2cc import convert_tflite2cc

# ============================================================
# 1. LOAD DATA
# ============================================================
df = pd.read_csv(TEMPERATURE_DATA_PATH)
y = df['Room_Temp'][::4]
prev_values_count = 5

X = pd.DataFrame()
for i in range(prev_values_count, 0, -1):
    X['t-' + str(i)] = y.shift(i)

X = X[prev_values_count:]
y = y[prev_values_count:]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)

# ============================================================
# 2. NORMALIZATION (save for MCU)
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
# 3. TRAIN MLP MODEL
# ============================================================
import keras

model = keras.models.Sequential([
    keras.layers.Dense(100, input_shape=[5], activation="relu"),
    keras.layers.Dense(100, activation="relu"),
    keras.layers.Dense(1)
])

model.compile(optimizer=keras.optimizers.SGD(learning_rate=5e-4),
              loss=keras.losses.MeanAbsoluteError())

print("Training MLP model...")
model.fit(X_train_norm, y_train,
          batch_size=128, epochs=3000, verbose=0,
          workers=16, use_multiprocessing=True)

y_train_pred = model.predict(X_train_norm, verbose=0)
y_test_pred = model.predict(X_test_norm, verbose=0)

mae_train = mean_absolute_error(y_train, y_train_pred)
mae_test = mean_absolute_error(y_test, y_test_pred)
print(f"\nTraining MAE: {mae_train:.4f}")
print(f"Test MAE:     {mae_test:.4f}")

# Save Keras model
h5_path = os.path.join(KERAS_MODEL_DIR, "temperature_pred_mlp.h5")
model.save(h5_path)
print(f"\nKeras model saved: {h5_path}")

# ============================================================
# 4. CONVERT TO TFLITE
# ============================================================
import tensorflow as tf

converter = tf.lite.TFLiteConverter.from_keras_model(model)
tflite_model = converter.convert()

tflite_path = os.path.join(KERAS_MODEL_DIR, "temperature_pred_mlp.tflite")
with open(tflite_path, 'wb') as f:
    f.write(tflite_model)
print(f"TFLite model saved: {tflite_path} ({len(tflite_model)} bytes)")

# ============================================================
# 5. CONVERT TO C ARRAY
# ============================================================
convert_tflite2cc(tflite_model, "temperature_pred_mlp")
print(f"\nC array files created: temperature_pred_mlp.cpp + .h")

# ============================================================
# 6. VERIFY TFLITE ON PC
# ============================================================
interpreter = tf.lite.Interpreter(model_content=tflite_model)
interpreter.allocate_tensors()
sig = interpreter.get_signature_runner()

# Test with first few samples
test_samples = X_test_norm.values[:5].astype(np.float32)
print("\n" + "=" * 60)
print("  TFLITE VERIFICATION")
print("=" * 60)
for i, sample in enumerate(test_samples):
    result = sig(dense_input=sample.reshape(1, 5))
    pred_key = list(result.keys())[0]
    pred = result[pred_key][0][0]
    actual = y_test.values[i]
    print(f"  Sample {i}: Actual={actual:.2f}°C, TFLite={pred:.2f}°C, Diff={abs(actual-pred):.2f}°C")

print("\n" + "=" * 60)
print("  DONE! Copy temperature_pred_mlp.cpp/.h to MCU project")
print("=" * 60)
