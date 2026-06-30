import numpy as np
from sklearn.preprocessing import MinMaxScaler
import matplotlib.pyplot as plt # Yeni eklenen kütüphane

np.random.seed(42) # For reproducibility

# Bu fonksiyon Listing 5.2'den alınmıştır
def Gaussian2D(mean, E, theta, data_size):
    c, s = np.cos(theta), np.sin(theta)
    R = np.array([[c, -s], [s, c]])
    cov = R @ E @ R.T
    return np.random.multivariate_normal(mean, cov, data_size)

DATA_SIZE=1000

mean = [-2, -2]
E = np.diag([1, 10])
theta = np.radians(45)
class1_samples = Gaussian2D(mean, E, theta, DATA_SIZE)

mean = [2, 2]
theta = np.radians(-45)
class2_samples = Gaussian2D(mean, E, theta, DATA_SIZE)

# İki sınıfı birleştir (Orijinal veri)
F = np.concatenate((class1_samples, class2_samples))

# --- Min-Max Normalizasyon Adımları ---
scaler = MinMaxScaler()
scaler = scaler.fit(F)
G = scaler.transform(F) # Normalleştirilmiş veri

# --- Grafik Çizimi ---
# 1. Orijinal Veri Grafiği
plt.figure(figsize=(12, 6)) # Grafik boyutunu ayarla
plt.subplot(1, 2, 1) # 1 satır, 2 sütunlu bir düzenin 1. grafiği
plt.scatter(F[:, 0], F[:, 1], c=np.concatenate((['black']*DATA_SIZE, ['gray']*DATA_SIZE)), marker='+')
plt.title('Orijinal Veri (Fig 5.1 benzeri)')
plt.xlabel('Öznitelik 1')
plt.ylabel('Öznitelik 2')
plt.grid(True)
plt.xlim(-10, 10) # Kitaptaki Fig 5.1 ile uyumlu sınırlar
plt.ylim(-10, 10)

# 2. Min-Max Normalleştirilmiş Veri Grafiği
plt.subplot(1, 2, 2) # 1 satır, 2 sütunlu bir düzenin 2. grafiği
plt.scatter(G[:, 0], G[:, 1], c=np.concatenate((['black']*DATA_SIZE, ['gray']*DATA_SIZE)), marker='+')
plt.title('Min-Max Normalleştirilmiş Veri (Fig 5.4)')
plt.xlabel('Öznitelik 1 (Normalleştirilmiş)')
plt.ylabel('Öznitelik 2 (Normalleştirilmiş)')
plt.grid(True)
plt.xlim(-0.1, 1.1) # Min-Max normalizasyonun tipik aralığı [0,1] olduğu için
plt.ylim(-0.1, 1.1)

plt.tight_layout() # Grafikler arasında boşluk bırak
plt.show() # Grafikleri göster