"""
Çizgi Geçiş Algılama - Model Eğitimi
sklearn2c DT sınıflandırıcı ile person/not_person eğitimi.
"""
import os
import sys
import numpy as np

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT_DIR)

from sklearn2c import DTClassifier
from Data.paths import CLASSIFICATION_DATA_DIR
from Models.paths import CLASSIFICATION_MODEL_DIR

# Veriyi yükle
train_samples = np.load(os.path.join(CLASSIFICATION_DATA_DIR, "lc_train_samples.npy"))
train_labels = np.load(os.path.join(CLASSIFICATION_DATA_DIR, "lc_train_labels.npy"))
test_samples = np.load(os.path.join(CLASSIFICATION_DATA_DIR, "lc_test_samples.npy"))
test_labels = np.load(os.path.join(CLASSIFICATION_DATA_DIR, "lc_test_labels.npy"))

print(f"Train: {train_samples.shape}, Test: {test_samples.shape}")

# Model eğit
dt = DTClassifier(max_depth=10)
model_save_path = os.path.join(CLASSIFICATION_MODEL_DIR, "lc_person_detector.joblib")
dt.train(train_samples, train_labels, save_path=model_save_path)

# Test doğruluğu
preds = dt.predict(test_samples)
pred_classes = np.argmax(preds, axis=1)
accuracy = np.mean(pred_classes == test_labels)

print(f"\nModel kaydedildi: {model_save_path}")
print(f"Test doğruluğu: {accuracy*100:.1f}%")
print(f"Sınıf dağılımı - Gerçek: person={sum(test_labels==1)}, not_person={sum(test_labels==0)}")
print(f"Sınıf dağılımı - Tahmin: person={sum(pred_classes==1)}, not_person={sum(pred_classes==0)}")
