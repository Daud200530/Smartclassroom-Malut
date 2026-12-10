
import os
import json
import cv2
import numpy as np

from ultralytics import YOLO
from deepface import DeepFace


# =========================================
# KONFIGURASI PROJECT
# =========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(BASE_DIR, "yolov11n-face.pt")

EMBEDDING_PATH = os.path.join(
    BASE_DIR,
    "models",
    "face_embeddings.json"
)

MODEL_NAME = "Facenet512"

# Ambang awal cosine distance.
# Nilai ini perlu diuji dan dikalibrasi dengan data nyata.
THRESHOLD = 0.30

# Ekstraksi fitur dilakukan setiap 5 frame
PROSES_SETIAP_FRAME = 5


# =========================================
# MEMUAT DATA EMBEDDING
# =========================================

if not os.path.exists(EMBEDDING_PATH):
    print("File embedding tidak ditemukan!")
    raise SystemExit

with open(EMBEDDING_PATH, "r", encoding="utf-8") as file:
    data_embedding = json.load(file)

if not data_embedding:
    print("Data embedding masih kosong!")
    raise SystemExit

print("Jumlah embedding:", len(data_embedding))
from collections import Counter

jumlah_per_mahasiswa = Counter(
    (data["nim"], data["nama"])
    for data in data_embedding
)

print("\nDATA EMBEDDING PER MAHASISWA:")

for (nim, nama), jumlah in jumlah_per_mahasiswa.items():
    print(f"{nama} ({nim}): {jumlah} foto")
    

# Mengubah embedding menjadi array NumPy
database_wajah = []

for data in data_embedding:

    vector = np.array(data["embedding"], dtype=np.float32)

    if vector.shape[0] != 512:
        print("Embedding tidak valid:", data["nama"])
        continue

    database_wajah.append({
        "nim": data["nim"],
        "nama": data["nama"],
        "embedding": vector
    })

if not database_wajah:
    print("Tidak ada embedding yang valid!")
    raise SystemExit


# =========================================
# FUNGSI COSINE DISTANCE
# =========================================

def cosine_distance(vector1, vector2):

    norm1 = np.linalg.norm(vector1)
    norm2 = np.linalg.norm(vector2)

    if norm1 == 0 or norm2 == 0:
        return 1.0

    similarity = np.dot(vector1, vector2) / (norm1 * norm2)

    similarity = np.clip(similarity, -1.0, 1.0)

    return float(1.0 - similarity)


# =========================================
# FUNGSI PENGENALAN WAJAH
# =========================================

def kenali_wajah(crop_wajah):

    try:

        hasil = DeepFace.represent(
            img_path=crop_wajah,
            model_name=MODEL_NAME,
            detector_backend="skip",
            enforce_detection=False
        )

        if not hasil:
            return None

        embedding_baru = np.array(
            hasil[0]["embedding"],
            dtype=np.float32
        )

        if embedding_baru.shape[0] != 512:
            return None

        # Bandingkan dengan seluruh embedding database
        daftar_jarak = []

        for mahasiswa in database_wajah:

            jarak = cosine_distance(
                embedding_baru,
                mahasiswa["embedding"]
            )

            daftar_jarak.append({
                "nim": mahasiswa["nim"],
                "nama": mahasiswa["nama"],
                "jarak": jarak
            })

        # Urutkan dari jarak terkecil
        daftar_jarak.sort(key=lambda x: x["jarak"])

        # Ambil rata-rata tiga kecocokan terbaik
        jumlah_pembanding = min(3, len(daftar_jarak))

        jarak_terbaik = np.mean([
            item["jarak"]
            for item in daftar_jarak[:jumlah_pembanding]
        ])

        kandidat = daftar_jarak[0]

        if jarak_terbaik <= THRESHOLD:

            return {
                "status": "DIKENALI",
                "nama": kandidat["nama"],
                "nim": kandidat["nim"],
                "jarak": float(jarak_terbaik)
            }

        return {
            "status": "TIDAK DIKENALI",
            "nama": "Wajah tidak dikenali",
            "nim": "-",
            "jarak": float(jarak_terbaik)
        }

    except Exception as error:

        print("Error pengenalan:", error)
        return None


# =========================================
# MEMUAT MODEL YOLO
# =========================================

print("\nMemuat model YOLO Face...")

model = YOLO(MODEL_PATH)

print("Model YOLO berhasil dimuat!")


# =========================================
# MEMBUKA KAMERA
# =========================================

kamera = cv2.VideoCapture(0)

if not kamera.isOpened():
    print("Kamera tidak dapat dibuka!")
    raise SystemExit

print("\n===================================")
print(" SMART CLASSROOM - FACE RECOGNITION")
print("===================================")
print("Model: YOLO Face + DeepFace Facenet512")
print("Tekan Q untuk keluar.")
print("===================================\n")


# Cache hasil pengenalan sementara
hasil_cache = {}

jumlah_frame = 0


# =========================================
# PROSES REAL-TIME
# =========================================

try:

    while True:

        berhasil, frame = kamera.read()

        if not berhasil:
            print("Gagal membaca kamera!")
            break

        jumlah_frame += 1

        hasil_yolo = model.predict(
            source=frame,
            conf=0.35,
            verbose=False
        )

        boxes = hasil_yolo[0].boxes

        if boxes is not None and len(boxes) > 0:

            koordinat = boxes.xyxy.cpu().numpy()

            for index, box in enumerate(koordinat):

                x1, y1, x2, y2 = map(int, box)

                # Pastikan koordinat berada dalam gambar
                tinggi, lebar = frame.shape[:2]

                x1 = max(0, min(x1, lebar))
                x2 = max(0, min(x2, lebar))
                y1 = max(0, min(y1, tinggi))
                y2 = max(0, min(y2, tinggi))

                crop_wajah = frame[y1:y2, x1:x2]

                if crop_wajah.size == 0:
                    continue

                # Ekstraksi fitur setiap beberapa frame
                if (
                    jumlah_frame % PROSES_SETIAP_FRAME == 0
                    or index not in hasil_cache
                ):

                    hasil_cache[index] = kenali_wajah(
                        crop_wajah
                    )

                hasil = hasil_cache.get(index)

                # Tampilan awal jika proses belum berhasil
                warna = (0, 255, 255)
                teks = "MEMPROSES WAJAH"

                if hasil is not None:

                    if hasil["status"] == "DIKENALI":

                        warna = (0, 255, 0)

                        teks = (
                            hasil["nama"]
                            + " | "
                            + hasil["nim"]
                        )

                    else:

                        warna = (0, 0, 255)

                        teks = "WAJAH TIDAK DIKENALI"

                # Menggambar kotak wajah
                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    warna,
                    2
                )

                # Menampilkan identitas
                cv2.putText(
                    frame,
                    teks,
                    (x1, max(y1 - 10, 25)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    warna,
                    2
                )

                # Menampilkan jarak pencocokan
                if hasil is not None:

                    teks_jarak = (
                        f"Distance: {hasil['jarak']:.4f}"
                    )

                    cv2.putText(
                        frame,
                        teks_jarak,
                        (x1, y2 + 22),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        warna,
                        1
                    )

        else:

            hasil_cache.clear()

        cv2.imshow(
            "Smart Classroom - Pengenalan Wajah",
            frame
        )

        tombol = cv2.waitKey(1) & 0xFF

        if tombol == ord("q") or tombol == ord("Q"):
            break

finally:

    kamera.release()
    cv2.destroyAllWindows()

    print("\nProgram pengenalan wajah selesai.")

