"""
Çizgi Geçiş Algılama - Model Export
Eğitilmiş DT modelini C koduna export eder.
"""
import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT_DIR)

from sklearn2c import DTClassifier
from Models.paths import CLASSIFICATION_MODEL_DIR, CLASSIFICATION_EXPORT_DIR

model_path = os.path.join(CLASSIFICATION_MODEL_DIR, "lc_person_detector.joblib")
export_path = os.path.join(CLASSIFICATION_EXPORT_DIR, "lc_person_dt_config")

dt = DTClassifier.load(model_path)
dt.export(export_path)

print(f"Model export edildi: {export_path}")
print("Oluşan dosyalar:")
print(f"  - {export_path}.h")
print(f"  - {export_path}.c")
