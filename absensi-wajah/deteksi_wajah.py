
import cv2
from kamera import buka_kamera
from ultralytics import YOLO

# Memuat model YOLO11 khusus wajah
import os
model = YOLO(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yolov11n-face.pt"))

# Membuka kamera laptop
kamera = buka_kamera()

print("YOLO11 Face berhasil dimuat!")
print("Deteksi wajah aktif. Tekan Q untuk keluar.")

try:
    while True:
        berhasil, frame = kamera.read()

        if not berhasil:
            print("Gagal membaca gambar dari kamera.")
            break

        # Proses deteksi wajah
        hasil = model.predict(
            source=frame,
            conf=0.50,
            verbose=False
        )

        # Menampilkan kotak deteksi
        tampilan = hasil[0].plot()

        cv2.imshow("Smart Classroom - Deteksi Wajah", tampilan)

        # Keluar saat tombol Q ditekan
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    kamera.release()
    cv2.destroyAllWindows()
