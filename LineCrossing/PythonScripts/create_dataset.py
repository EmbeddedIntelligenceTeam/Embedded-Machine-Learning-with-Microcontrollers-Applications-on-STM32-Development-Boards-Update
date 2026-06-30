"""
Çizgi Geçiş Algılama - Veri Seti Oluşturma
Sentetik insan siluetlerinden Hu Moments özellik çıkarımı.

Sınıflar:
  0 = not_person (daire, kare, yatay dikdörtgen, rastgele blob)
  1 = person (dikey dikdörtgen + daire başlık)
"""
import os
import sys
import cv2
import numpy as np

# Root proje dizinini ekle
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT_DIR)

from Data.paths import CLASSIFICATION_DATA_DIR

np.random.seed(42)

IMG_SIZE = 128  # Sentetik siluet boyutu
NUM_PERSON = 500
NUM_NOT_PERSON = 500


def draw_person_silhouette():
    """Rastgele insan silueti çizer (baş + gövde)."""
    img = np.zeros((IMG_SIZE, IMG_SIZE), dtype=np.uint8)

    # Gövde (dikey dikdörtgen)
    body_w = np.random.randint(20, 40)
    body_h = np.random.randint(50, 90)
    cx = IMG_SIZE // 2 + np.random.randint(-15, 15)
    top_y = np.random.randint(10, 30)

    x1 = cx - body_w // 2
    y1 = top_y + 15  # baş boşluğu
    x2 = cx + body_w // 2
    y2 = y1 + body_h

    cv2.rectangle(img, (x1, y1), (x2, y2), 255, -1)

    # Baş (daire)
    head_r = np.random.randint(8, 15)
    cv2.circle(img, (cx, top_y + head_r), head_r, 255, -1)

    # Bacaklar (iki küçük dikdörtgen)
    leg_w = body_w // 3
    leg_h = np.random.randint(20, 40)
    gap = np.random.randint(2, 6)

    cv2.rectangle(img, (cx - leg_w - gap, y2), (cx - gap, y2 + leg_h), 255, -1)
    cv2.rectangle(img, (cx + gap, y2), (cx + leg_w + gap, y2 + leg_h), 255, -1)

    # Kollar (iki ince dikdörtgen)
    arm_w = np.random.randint(3, 7)
    arm_h = np.random.randint(25, 45)
    arm_angle = np.random.randint(-20, 20)

    cv2.rectangle(img, (x1 - arm_w, y1 + 5), (x1, y1 + 5 + arm_h), 255, -1)
    cv2.rectangle(img, (x2, y1 + 5), (x2 + arm_w, y1 + 5 + arm_h), 255, -1)

    return img


def draw_not_person():
    """Rastgele insan olmayan siluet çizer."""
    img = np.zeros((IMG_SIZE, IMG_SIZE), dtype=np.uint8)
    shape_type = np.random.choice(['circle', 'square', 'horizontal_rect', 'blob', 'triangle'])

    cx = IMG_SIZE // 2 + np.random.randint(-20, 20)
    cy = IMG_SIZE // 2 + np.random.randint(-20, 20)

    if shape_type == 'circle':
        r = np.random.randint(15, 45)
        cv2.circle(img, (cx, cy), r, 255, -1)

    elif shape_type == 'square':
        s = np.random.randint(20, 60)
        cv2.rectangle(img, (cx - s//2, cy - s//2), (cx + s//2, cy + s//2), 255, -1)

    elif shape_type == 'horizontal_rect':
        w = np.random.randint(40, 80)
        h = np.random.randint(15, 30)
        cv2.rectangle(img, (cx - w//2, cy - h//2), (cx + w//2, cy + h//2), 255, -1)

    elif shape_type == 'blob':
        # Rastgele noktalardan oluşan çokgen
        n_pts = np.random.randint(5, 10)
        pts = np.array([[
            cx + np.random.randint(-30, 30),
            cy + np.random.randint(-30, 30)
        ] for _ in range(n_pts)], dtype=np.int32)
        cv2.fillConvexPoly(img, pts, 255)

    elif shape_type == 'triangle':
        s = np.random.randint(25, 55)
        pts = np.array([
            [cx, cy - s],
            [cx - s, cy + s],
            [cx + s, cy + s]
        ], dtype=np.int32)
        cv2.fillConvexPoly(img, pts, 255)

    return img


def extract_hu_moments(img):
    """Görüntüden Hu Moments (7 özellik) çıkarır."""
    moments = cv2.moments(img, True)
    hu = cv2.HuMoments(moments).flatten()
    return hu


def main():
    print("=== Veri Seti Oluşturma ===")

    all_features = []
    all_labels = []

    # Person örnekleri
    print(f"Person siluetleri oluşturuluyor ({NUM_PERSON})...")
    for i in range(NUM_PERSON):
        img = draw_person_silhouette()
        hu = extract_hu_moments(img)
        all_features.append(hu)
        all_labels.append(1)

    # Not-person örnekleri
    print(f"Not-person siluetleri oluşturuluyor ({NUM_NOT_PERSON})...")
    for i in range(NUM_NOT_PERSON):
        img = draw_not_person()
        hu = extract_hu_moments(img)
        all_features.append(hu)
        all_labels.append(0)

    features = np.array(all_features, dtype=np.float32)
    labels = np.array(all_labels, dtype=np.int32)

    # Karıştır
    indices = np.random.permutation(len(features))
    features = features[indices]
    labels = labels[indices]

    # Train/Test bölme (%80 train, %20 test)
    split = int(0.8 * len(features))
    train_features = features[:split]
    train_labels = labels[:split]
    test_features = features[split:]
    test_labels = labels[split:]

    # Kaydet
    save_dir = CLASSIFICATION_DATA_DIR
    os.makedirs(save_dir, exist_ok=True)

    np.save(os.path.join(save_dir, "lc_train_samples.npy"), train_features)
    np.save(os.path.join(save_dir, "lc_train_labels.npy"), train_labels)
    np.save(os.path.join(save_dir, "lc_test_samples.npy"), test_features)
    np.save(os.path.join(save_dir, "lc_test_labels.npy"), test_labels)

    print(f"\nVeri seti kaydedildi: {save_dir}")
    print(f"Train: {len(train_features)} örnek")
    print(f"Test:  {len(test_features)} örnek")
    print(f"Özellik boyutu: {train_features.shape[1]} (Hu Moments)")
    print(f"Sınıflar: 0=not_person, 1=person")
    print(f"Train dağılım: person={sum(train_labels==1)}, not_person={sum(train_labels==0)}")
    print(f"Test dağılım:  person={sum(test_labels==1)}, not_person={sum(test_labels==0)}")


if __name__ == "__main__":
    main()
