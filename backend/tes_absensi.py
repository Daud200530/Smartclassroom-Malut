import cv2
import requests
import os

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Kamera tidak bisa dibuka!")
    exit()

print("Tekan SPACE untuk mengambil foto.")
print("Tekan ESC untuk membatalkan.")

while True:
    ret, frame = cap.read()

    if not ret:
        print("Gagal membaca kamera.")
        break

    cv2.imshow("Tes Absensi Smart Classroom", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == 32:
        cv2.imwrite("tes_absensi.jpg", frame)
        print("Foto berhasil diambil.")
        break

    if key == 27:
        break

cap.release()
cv2.destroyAllWindows()

if os.path.exists("tes_absensi.jpg"):
    with open("tes_absensi.jpg", "rb") as foto:
        response = requests.post(
            "http://127.0.0.1:5000/api/recognize",
            files={"image": foto}
        )

    print("\nHASIL PENGENALAN:")
    print("HTTP Status:", response.status_code)
    print(response.json())
else:
    print("Tes dibatalkan.")
