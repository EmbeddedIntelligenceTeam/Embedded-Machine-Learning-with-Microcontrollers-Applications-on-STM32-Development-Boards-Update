"""
Fall Detection Safety Kit - SisFall Dataset Training Script
Uses Decision Tree classifier with 10 features (same as CH6 HAR MCU feature extraction)
"""
import os
import numpy as np
import pandas as pd
from sklearn2c import DTClassifier as DecisionTree
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix

# ─── Configuration ────────────────────────────────────────
SISFALL_PATH = r"c:\Users\fusuy\Desktop\Embedded ML Projects\Data\SisFall\content\gdrive\MyDrive\Datasets\SisFall_dataset"
VECTOR_LEN = 64          # Same as MCU (har_feature_extraction.h)
STEP_SIZE = 32            # 50% overlap
SAMPLING_RATE = 200       # SisFall: 200Hz
# ADXL345: ±16g, 13-bit → 0.0039 g/LSB → *9.81 for m/s²
ADXL345_SCALE = 0.0039 * 9.81  # raw to m/s²

MODEL_DIR = r"c:\Users\fusuy\Desktop\Embedded ML Projects\VSCPythonMLEOCWorkspace\VSCPythonMLEOCWorkspace\CH6\safetkit_accel"
EXPORT_DIR = MODEL_DIR

# ─── Load SisFall Data ───────────────────────────────────
def load_sisfall(path):
    """Load SisFall dataset. D*=ADL(0), F*=FALL(1). Uses ADXL345 (first 3 columns)."""
    all_x, all_y, all_z, all_labels = [], [], [], []
    
    for subject in sorted(os.listdir(path)):
        subject_path = os.path.join(path, subject)
        if not os.path.isdir(subject_path):
            continue
        for fname in sorted(os.listdir(subject_path)):
            if not fname.endswith('.txt'):
                continue
            fpath = os.path.join(subject_path, fname)
            # Label: F* = fall(1), D* = daily activity(0)
            label = 1 if fname.startswith('F') else 0
            try:
                data = np.genfromtxt(fpath, delimiter=',', usecols=(0,1,2))
                # Convert ADXL345 raw to m/s²
                data = data * ADXL345_SCALE
                all_x.append(data[:, 0])
                all_y.append(data[:, 1])
                all_z.append(data[:, 2])
                all_labels.append(label)
            except:
                continue
    
    print(f"Loaded {len(all_labels)} recordings ({sum(all_labels)} falls, {len(all_labels)-sum(all_labels)} ADL)")
    return all_x, all_y, all_z, all_labels

# ─── Feature Extraction (matches MCU har_feature_extraction.c) ───
def extract_features_window(x_win, y_win, z_win):
    """Extract 10 features from a single window - MUST match MCU code exactly."""
    n = len(x_win)
    
    # Mean (3 features)
    x_mean = np.mean(x_win)
    y_mean = np.mean(y_win)
    z_mean = np.mean(z_win)
    
    # Positive count (3 features)
    x_pos = np.sum(x_win > 0)
    y_pos = np.sum(y_win > 0)
    z_pos = np.sum(z_win > 0)
    
    # FFT (matches MCU: arm_rfft_fast_f32 + arm_cmplx_mag_f32)
    fft_x = np.abs(np.fft.rfft(x_win))[1:]  # skip DC component
    fft_y = np.abs(np.fft.rfft(y_win))[1:]
    fft_z = np.abs(np.fft.rfft(z_win))[1:]
    
    # FFT std dev (3 features)
    x_std_fft = np.std(fft_x)
    y_std_fft = np.std(fft_y)
    z_std_fft = np.std(fft_z)
    
    # Signal Magnitude Area of FFT (1 feature)
    sma_fft = (np.sum(np.abs(fft_x)) + np.sum(np.abs(fft_y)) + np.sum(np.abs(fft_z))) / (n // 2)
    
    return [x_mean, y_mean, z_mean, x_pos, y_pos, z_pos, 
            x_std_fft, y_std_fft, z_std_fft, sma_fft]

def create_dataset(all_x, all_y, all_z, all_labels):
    """Create windowed feature dataset from raw recordings."""
    features = []
    labels = []
    
    for i in range(len(all_labels)):
        x_data = all_x[i]
        y_data = all_y[i]
        z_data = all_z[i]
        label = all_labels[i]
        
        # Sliding window
        for start in range(0, len(x_data) - VECTOR_LEN, STEP_SIZE):
            end = start + VECTOR_LEN
            feat = extract_features_window(
                x_data[start:end], y_data[start:end], z_data[start:end]
            )
            features.append(feat)
            labels.append(label)
    
    X = np.array(features, dtype=np.float32)
    y = np.array(labels, dtype=np.int32)
    print(f"Dataset: {X.shape[0]} windows, {np.sum(y==1)} fall, {np.sum(y==0)} ADL")
    return X, y

# ─── Main ─────────────────────────────────────────────────
print("=" * 60)
print("  FALL DETECTION - SisFall Training")
print("=" * 60)

# 1. Load data
print("\n[1/4] Loading SisFall dataset...")
all_x, all_y, all_z, all_labels = load_sisfall(SISFALL_PATH)

# 2. Feature extraction
print("\n[2/4] Extracting features (10 features per window)...")
X, y = create_dataset(all_x, all_y, all_z, all_labels)

# 3. Train/test split
print("\n[3/4] Training Decision Tree...")
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
print(f"  Train: {len(X_train)} | Test: {len(X_test)}")

# Train
dt = DecisionTree(max_depth=10)
model_path = os.path.join(MODEL_DIR, "fall_dt.joblib")
dt.train(X_train, y_train, model_path)

# 4. Evaluate
print("\n[4/4] Evaluation Results:")
y_pred_raw = dt.predict(X_test)
y_pred = np.argmax(y_pred_raw, axis=1)
print(classification_report(y_test, y_pred, target_names=["ADL", "FALL"]))
print("Confusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# 5. Export to C
print("\nExporting to C...")
dt.export(os.path.join(EXPORT_DIR, "fall_dt"))
print(f"Exported to {EXPORT_DIR}")
print("\nDone!")
