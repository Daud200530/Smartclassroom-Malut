
import os
import json

from deepface import DeepFace
from database import koneksi_database


# =====================================
# KONFIGURASI
# =====================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

OUTPUT_DIR = os.path.join(BASE_DIR, "models")
OUTPUT_FILE = os.path.join(
    OUTPUT_DIR,
    "face_embeddings.json"
)

MODEL_NAME = "Facenet512"

# =====================================
# AMBIL DATA FOTO DARI DATABASE
# =====================================

def ambil_data_dataset():

    conn = koneksi_database()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            m.nim,
            m.nama,
            d.lokasi_foto
        FROM mahasiswa m
        JOIN dataset_wajah d
            ON m.id = d.mahasiswa_id
        ORDER BY m.nim, d.id
    """)

    data = cursor.fetchall()

    conn.close()

    return data


# =====================================
# PROSES EKSTRAKSI EMBEDDING
# =====================================

def buat_embedding():

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    dataset = ambil_data_dataset()

    if not dataset:
        print("Dataset wajah belum tersedia!")
        return

    print("===================================")
    print("   EKSTRAKSI FITUR WAJAH DEEPFACE")
    print("===================================")

    print("Total foto ditemukan:", len(dataset))
    print("Model:", MODEL_NAME)

    hasil_embedding = []

    berhasil = 0
    gagal = 0

    for nomor, data in enumerate(dataset, start=1):

        nim, nama, lokasi_foto = data

        print(f"\nMemproses foto {nomor}/{len(dataset)}")
        print("Nama:", nama)
        print("NIM:", nim)

        if not os.path.exists(lokasi_foto):

            print("GAGAL: File foto tidak ditemukan!")
            gagal += 1
            continue

        try:

            hasil = DeepFace.represent(
                img_path=lokasi_foto,
                model_name=MODEL_NAME,
                detector_backend="skip"
            )

            embedding = hasil[0]["embedding"]

            hasil_embedding.append({
                "nim": nim,
                "nama": nama,
                "lokasi_foto": lokasi_foto,
                "embedding": [
                    float(nilai) for nilai in embedding
                ]
            })

            berhasil += 1

            print("Embedding berhasil dibuat!")

        except Exception as error:

            gagal += 1

            print("GAGAL mengekstraksi wajah:")
            print(error)

    # =================================
    # SIMPAN HASIL KE FILE JSON
    # =================================

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            hasil_embedding,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n===================================")
    print("       HASIL EKSTRAKSI WAJAH")
    print("===================================")

    print("Total foto :", len(dataset))
    print("Berhasil   :", berhasil)
    print("Gagal      :", gagal)

    print("\nFile embedding tersimpan di:")
    print(OUTPUT_FILE)

    print("===================================")


# =====================================
# PROGRAM UTAMA
# =====================================
 
if __name__ == "__main__":
    buat_embedding()

 