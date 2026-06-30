import cv2
import numpy as np
import py_serial
import py_serialimg
from sklearn2c import Kmeans

py_serial.SERIAL_Init("COM5")
py_serialimg.__serial = py_serial.__serial

# Load the trained KMeans model
kmeans = Kmeans.load(r"..\..\..\..\Models\clustering_models\rgb_quant_kmeans.joblib")

print("=" * 60)
print("  IMAGE QUANTIZATION - PC vs MCU Comparison")
print("=" * 60)
print()

while 1:
    # 1. Receive original image from MCU
    rqType, height, width, format = py_serialimg.SERIAL_IMG_PollForRequest()
    if rqType == py_serialimg.MCU_WRITES:
        img = py_serialimg.SERIAL_IMG_Read()

        # 2. Receive MCU-quantized image
        rqType, height, width, format = py_serialimg.SERIAL_IMG_PollForRequest()
        if rqType == py_serialimg.MCU_WRITES:
            img_q_mcu = py_serialimg.SERIAL_IMG_Read()

            # 3. PC-side quantization using same KMeans model
            img_flat = img.reshape(-1, 3).astype(np.float32)
            pc_labels = kmeans.predict(img_flat)
            pc_labels = np.argmax(pc_labels, axis=1)
            centroids = kmeans.clus.cluster_centers_
            img_q_pc = centroids[pc_labels].reshape(img.shape).astype(np.uint8)

            # 4. Compare PC vs MCU
            diff = cv2.absdiff(img_q_pc, img_q_mcu)
            total_pixels = height * width
            matching_pixels = np.sum(np.all(diff == 0, axis=2))
            match_pct = (matching_pixels / total_pixels) * 100

            print(f"\nPC vs MCU Comparison:")
            print(f"  Total pixels   : {total_pixels}")
            print(f"  Matching pixels: {matching_pixels}")
            print(f"  Match rate     : {match_pct:.2f}%")
            print(f"  Avg pixel diff : {diff.mean():.2f}")

            # 5. Show all 3 images side by side
            label_h = 30
            combined = np.hstack([img, img_q_pc, img_q_mcu])
            # Add labels
            canvas = np.zeros((combined.shape[0] + label_h, combined.shape[1], 3), dtype=np.uint8)
            canvas[label_h:, :, :] = combined
            cv2.putText(canvas, "Original", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)
            cv2.putText(canvas, "PC Quantized", (width + 10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)
            cv2.putText(canvas, "MCU Quantized", (width*2 + 10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)

            cv2.imshow("PC vs MCU Comparison", canvas)
            cv2.waitKey(3000)
            cv2.destroyAllWindows()
