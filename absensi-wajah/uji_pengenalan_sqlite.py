
import json
import cv2
import numpy as np
from ultralytics import YOLO
from deepface import DeepFace

MODEL_PATH = "yolov11n-face.pt"
EMBEDDING_PATH = "models/face_embeddings_sqlite.json"

# Batas jarak cosine. Nilai lebih kecil berarti wajah lebih mirip.
THRESHOLD = 0.30

print("Memuat embedding mahasiswa...")

with open(EMBEDDING_PATH, "r", encoding="utf-8") as file:
    data_mahasiswa = json.load(file)

database_embedding = {}

for nim, data in data_mahasiswa.items():
    embedding = np.array(data["embedding"], dtype=np.float32)
    embedding = embedding / (np.linalg.norm(embedding) + 1e-10)

    database_embedding[nim] = {
        "nama": data["nama"],
        "embedding": embedding
    }

print("Jumlah mahasiswa:", len(database_embedding))

print("Memuat model YOLO11...")
model = YOLO(MODEL_PATH)

kamera = cv2.VideoCapture(0)

if not kamera.isOpened():
    print("Kamera tidak dapat dibuka!")
    exit()

print("Webcam aktif. Tekan Q untuk keluar.")

frame_count = 0
hasil_wajah = []

while True:
    berhasil, frame = kamera.read()

    if not berhasil:
        print("Gagal membaca kamera.")
        break

    frame_count += 1

    # Deteksi wajah setiap 5 frame
    if frame_count % 5 == 0:
        hasil_wajah = []

        prediksi = model.predict(
            source=frame,
            conf=0.25,
            imgsz=640,
            verbose=False
        )

        boxes = prediksi[0].boxes

        if boxes is not None:
            koordinat = boxes.xyxy.cpu().numpy().astype(int)

            for x1, y1, x2, y2 in koordinat:
                tinggi, lebar = frame.shape[:2]

                x1 = max(0, x1)
                y1 = max(0, y1)
                x2 = min(lebar, x2)
                y2 = min(tinggi, y2)

                wajah = frame[y1:y2, x1:x2]

                if wajah.size == 0:
                    continue

                nama = "Tidak dikenal"
                nim_terpilih = ""
                jarak_terbaik = float("inf")

                try:
                    hasil_embedding = DeepFace.represent(
                        img_path=wajah,
                        model_name="Facenet512",
                        detector_backend="skip",
                        enforce_detection=False
                    )

                    embedding = np.array(
                        hasil_embedding[0]["embedding"],
                        dtype=np.float32
                    )

                    embedding = embedding / (
                        np.linalg.norm(embedding) + 1e-10
                    )

                    for nim, data in database_embedding.items():
                        embedding_db = data["embedding"]

                        jarak = 1 - np.dot(
                            embedding,
                            embedding_db
                        )

                        if jarak < jarak_terbaik:
                            jarak_terbaik = float(jarak)
                            nama = data["nama"]
                            nim_terpilih = nim

                    if jarak_terbaik > THRESHOLD:
                        nama = "Tidak dikenal"
                        nim_terpilih = ""

                except Exception as error:
                    print("Gagal mengenali wajah:", error)

                hasil_wajah.append(
                    (x1, y1, x2, y2, nama, nim_terpilih,
                     jarak_terbaik)
                )

    # Tampilkan hasil deteksi dan pengenalan
    for x1, y1, x2, y2, nama, nim, jarak in hasil_wajah:
        warna = (0, 255, 0) if nama != "Tidak dikenal" else (0, 0, 255)

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            warna,
            2
        )

        label = nama

        if nim:
            label += f" | {nim}"

        cv2.putText(
            frame,
            label,
            (x1, max(y1 - 10, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            warna,
            2
        )

    cv2.imshow("Uji Pengenalan Wajah SQLite", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

kamera.release()
cv2.destroyAllWindows()
