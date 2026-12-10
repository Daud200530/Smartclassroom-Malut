
import cv2
from ultralytics import YOLO

# Memuat model YOLO11 khusus wajah
model = YOLO("yolov11n-face.pt")

# Membuka kamera laptop
kamera = cv2.VideoCapture(0)

if not kamera.isOpened():
    print("Kamera tidak dapat dibuka.")
    raise SystemExit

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
