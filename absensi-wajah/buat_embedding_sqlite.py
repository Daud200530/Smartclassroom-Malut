
import sqlite3
import json
import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO
from deepface import DeepFace
from database import koneksi_database

# Pengaturan
MODEL_PATH = "yolov11n-face.pt"
OUTPUT_PATH = Path("models/face_embeddings_sqlite.json")
MODEL_NAME = "Facenet512"

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

print("Memuat model YOLO11 wajah...")
model_yolo = YOLO(MODEL_PATH)

print("Memuat data foto dari SQLite...")
conn = koneksi_database()
cursor = conn.cursor()

cursor.execute("""
    SELECT
        m.nim,
        m.nama,
        d.data_foto
    FROM mahasiswa m
    JOIN dataset_wajah d
        ON m.id = d.mahasiswa_id
    WHERE d.data_foto IS NOT NULL
    ORDER BY m.nim
""")

data_foto = cursor.fetchall()
conn.close()

print("Total foto dari SQLite:", len(data_foto))

# Kumpulan embedding per mahasiswa
embedding_mahasiswa = {}
foto_berhasil = 0
foto_gagal = 0

for nomor, (nim, nama, blob) in enumerate(data_foto, start=1):
    try:
        # Baca foto langsung dari BLOB SQLite
        bytes_foto = np.frombuffer(blob, dtype=np.uint8)
        gambar = cv2.imdecode(bytes_foto, cv2.IMREAD_COLOR)

        if gambar is None:
            print(f"[{nomor}] Foto gagal dibaca: {nim}")
            foto_gagal += 1
            continue

        # Deteksi wajah menggunakan YOLO11
        hasil = model_yolo.predict(
            source=gambar,
            conf=0.25,
            imgsz=640,
            verbose=False
        )

        boxes = hasil[0].boxes

        if boxes is None or len(boxes) == 0:
            print(f"[{nomor}] Wajah tidak terdeteksi: {nim}")
            foto_gagal += 1
            continue

        # Ambil wajah dengan area terbesar
        koordinat = boxes.xyxy.cpu().numpy()
        area = [
            (x2 - x1) * (y2 - y1)
            for x1, y1, x2, y2 in koordinat
        ]

        index_wajah = int(np.argmax(area))
        x1, y1, x2, y2 = koordinat[index_wajah].astype(int)

        # Tambahkan sedikit area di sekitar wajah
        tinggi, lebar = gambar.shape[:2]
        padding = 10

        x1 = max(0, x1 - padding)
        y1 = max(0, y1 - padding)
        x2 = min(lebar, x2 + padding)
        y2 = min(tinggi, y2 + padding)

        wajah = gambar[y1:y2, x1:x2]

        if wajah.size == 0:
            foto_gagal += 1
            continue

        # Ubah wajah menjadi embedding Facenet512
        hasil_embedding = DeepFace.represent(
            img_path=wajah,
            model_name=MODEL_NAME,
            detector_backend="skip",
            enforce_detection=False
        )

        embedding = np.array(
            hasil_embedding[0]["embedding"],
            dtype=np.float32
        )

        if nim not in embedding_mahasiswa:
            embedding_mahasiswa[nim] = {
                "nama": nama,
                "embeddings": []
            }

        embedding_mahasiswa[nim]["embeddings"].append(
            embedding.tolist()
        )

        foto_berhasil += 1

        if nomor % 10 == 0:
            print(f"Proses foto: {nomor}/{len(data_foto)}")

    except Exception as error:
        print(f"[{nomor}] Gagal memproses {nim}: {error}")
        foto_gagal += 1

# Rata-rata embedding setiap mahasiswa
hasil_final = {}

for nim, data in embedding_mahasiswa.items():
    semua_embedding = np.array(
        data["embeddings"],
        dtype=np.float32
    )

    embedding_rata = np.mean(semua_embedding, axis=0)

    # Normalisasi embedding
    norma = np.linalg.norm(embedding_rata)

    if norma > 0:
        embedding_rata = embedding_rata / norma

    hasil_final[nim] = {
        "nama": data["nama"],
        "embedding": embedding_rata.tolist(),
        "jumlah_foto": len(data["embeddings"])
    }

# Simpan ke JSON
with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    json.dump(hasil_final, file, ensure_ascii=False, indent=4)

print("\n=== HASIL PEMBUATAN EMBEDDING ===")
print("Foto berhasil diproses:", foto_berhasil)
print("Foto gagal diproses:", foto_gagal)
print("Jumlah mahasiswa:", len(hasil_final))
print("File tersimpan:", OUTPUT_PATH)
