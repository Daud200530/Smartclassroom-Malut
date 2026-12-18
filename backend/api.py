
import json
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo
import cv2
import numpy as np

from pathlib import Path
from flask import Flask, jsonify, request
from flask_cors import CORS
from ultralytics import YOLO
from deepface import DeepFace

from database import koneksi_database
import os
import threading

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "yolo11n-face-smartclassroom.pt"
EMBEDDING_PATH = BASE_DIR / "models" / "face_embeddings_sqlite.json"

MODEL_NAME = "Facenet512"
THRESHOLD = 0.40
DUPLICATE_THRESHOLD = 0.22

model = None
database_embedding = {}
model_error = None


def muat_model():
    global model
    model = YOLO(str(MODEL_PATH))
    print("Model YOLO11 wajah berhasil dimuat.")


def muat_embedding():
    global database_embedding

    with open(EMBEDDING_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    database_embedding = {}

    for nim, identitas in data.items():
        embedding = np.array(
            identitas["embedding"], dtype=np.float32
        )
        norm = np.linalg.norm(embedding)

        if norm > 0:
            embedding = embedding / norm

        database_embedding[nim] = {
            "nama": identitas["nama"],
            "embedding": embedding
        }

    print("Jumlah identitas:", len(database_embedding))


try:
    muat_model()
    muat_embedding()
except Exception as error:
    model_error = str(error)
    print("Kesalahan saat memuat sistem:", model_error)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "aplikasi": "Smart Classroom Face Attendance API",
        "status": "aktif",
        "pesan": "Backend berhasil dijalankan"
    })


@app.route("/api/health", methods=["GET"])
def health():
    database_status = "terhubung"

    try:
        conn = koneksi_database()
        conn.execute("SELECT 1 FROM mahasiswa LIMIT 1")
        conn.close()
    except Exception as error:
        database_status = "gagal: " + str(error)

    return jsonify({
        "backend": "aktif",
        "model_yolo11": "siap" if model is not None else "gagal",
        "pengenalan_identitas": (
            "siap" if len(database_embedding) > 0 else "belum siap"
        ),
        "jumlah_identitas": len(database_embedding),
        "database": database_status,
        "error": model_error
    })


@app.route("/api/recognize", methods=["POST"])
def recognize():
    if model is None or not database_embedding:
        return jsonify({
            "status": "error",
            "pesan": "Model atau embedding belum siap",
            "error": model_error
        }), 500

    if "image" not in request.files:
        return jsonify({
            "status": "error",
            "pesan": "File gambar tidak ditemukan"
        }), 400

    image_file = request.files["image"]
    image_bytes = image_file.read()

    image_array = np.frombuffer(image_bytes, np.uint8)
    frame = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

    if frame is None:
        return jsonify({
            "status": "error",
            "pesan": "Gambar tidak valid"
        }), 400

    try:
        results = model(frame, verbose=False)

        faces = []

        for result in results:
            if result.boxes is not None:
                for box in result.boxes:
                    x1, y1, x2, y2 = map(
                        int, box.xyxy[0].tolist()
                    )
                    faces.append((x1, y1, x2, y2))

        if not faces:
            return jsonify({
                "status": "tidak_dikenali",
                "pesan": "Wajah tidak terdeteksi"
            })

        x1, y1, x2, y2 = max(
            faces,
            key=lambda box: (box[2] - box[0]) *
                            (box[3] - box[1])
        )

        face = frame[
            max(0, y1):min(frame.shape[0], y2),
            max(0, x1):min(frame.shape[1], x2)
        ]

        if face.size == 0:
            return jsonify({
                "status": "error",
                "pesan": "Area wajah tidak valid"
            }), 400

        representations = DeepFace.represent(
            img_path=face,
            model_name=MODEL_NAME,
            detector_backend="skip",
            enforce_detection=False
        )

        input_embedding = np.array(
            representations[0]["embedding"],
            dtype=np.float32
        )

        input_norm = np.linalg.norm(input_embedding)

        if input_norm == 0:
            return jsonify({
                "status": "error",
                "pesan": "Embedding wajah tidak valid"
            }), 400

        input_embedding = input_embedding / input_norm

        best_match = None
        best_distance = float("inf")

        for nim, data in database_embedding.items():
            similarity = float(
                np.dot(input_embedding, data["embedding"])
            )

            similarity = np.clip(similarity, -1.0, 1.0)
            distance = 1.0 - similarity

            if distance < best_distance:
                best_distance = float(distance)
                best_match = {
                    "nim": nim,
                    "nama": data["nama"]
                }
        if best_match and best_distance <= THRESHOLD:
            conn = koneksi_database()

            try:
                mahasiswa = conn.execute(
                    "SELECT id FROM mahasiswa WHERE nim = ?",
                    (best_match["nim"],)
                ).fetchone()

                if mahasiswa is None:
                    return jsonify({
                        "status": "error",
                        "pesan": "NIM tidak ditemukan di database mahasiswa",
                        "nim": best_match["nim"]
                    }), 404

                sekarang = datetime.now(ZoneInfo("Asia/Jakarta"))
                tanggal = sekarang.strftime("%Y-%m-%d")
                waktu = sekarang.strftime("%H:%M:%S")

                cursor = conn.execute(
                    """
                    INSERT OR IGNORE INTO absensi
                    (nim, nama, tanggal, waktu, status)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        best_match["nim"],
                        best_match["nama"],
                        tanggal,
                        waktu,
                        "Hadir"
                    )
                )

                conn.commit()

                if cursor.rowcount == 1:
                    status_absensi = "tercatat"
                else:
                    status_absensi = "sudah_absen"

                data_absensi = conn.execute(
                    """
                    SELECT tanggal, waktu, status
                    FROM absensi
                    WHERE nim = ? AND tanggal = ?
                    """,
                    (best_match["nim"], tanggal)
                ).fetchone()

                return jsonify({
                    "status": "dikenali",
                    "absensi": status_absensi,
                    "nama": best_match["nama"],
                    "nim": best_match["nim"],
                    "tanggal": data_absensi[0],
                    "waktu": data_absensi[1],
                    "status_absensi": data_absensi[2],
                    "distance": best_distance
                })

            finally:
                conn.close()

        return jsonify({
            "status": "tidak_dikenali",
            "pesan": "Identitas tidak cocok",
            "distance": best_distance,
            "threshold": THRESHOLD
        })

    except Exception as error:
        return jsonify({
            "status": "error",
            "pesan": str(error)
        }), 500


# ============================================================
# REGISTRASI WAJAH BARU  (tambahan: POST /api/register)
# Form-data: nim, nama, images (beberapa file), perbarui ("1" untuk menimpa)
# Memakai pipeline yang sama dengan /api/recognize (YOLO11 + Facenet512),
# lalu menyimpan: tabel mahasiswa, tabel dataset_wajah, dan file embedding.
# Wajah baru langsung dikenali tanpa restart backend.
# ============================================================
MIN_FOTO_VALID = 3
MAKS_FOTO = 30
MAKS_UKURAN_FOTO = 5 * 1024 * 1024  # 5 MB per foto
lock_registrasi = threading.Lock()


def ekstrak_wajah_dan_embedding(frame):
    """Wajah terbesar -> embedding Facenet512 ternormalisasi.

    Mengembalikan (embedding, potongan_wajah, None) bila berhasil,
    atau (None, None, alasan) bila gagal."""
    faces = []
    for result in model(frame, verbose=False):
        if result.boxes is not None:
            for box in result.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
                faces.append((x1, y1, x2, y2))

    if not faces:
        return None, None, "wajah tidak terdeteksi"

    x1, y1, x2, y2 = max(faces, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
    face = frame[
        max(0, y1):min(frame.shape[0], y2),
        max(0, x1):min(frame.shape[1], x2)
    ]
    if face.size == 0:
        return None, None, "area wajah tidak valid"

    representations = DeepFace.represent(
        img_path=face,
        model_name=MODEL_NAME,
        detector_backend="skip",
        enforce_detection=False
    )
    embedding = np.array(representations[0]["embedding"], dtype=np.float32)
    norm = np.linalg.norm(embedding)
    if norm == 0:
        return None, None, "embedding tidak valid"

    return embedding / norm, face, None


@app.route("/api/register", methods=["POST"])
def register():
    global database_embedding

    if model is None:
        return jsonify({
            "status": "error",
            "pesan": "Model belum siap",
            "error": model_error
        }), 500

    nim = (request.form.get("nim") or "").strip()
    nama = " ".join((request.form.get("nama") or "").split())
    perbarui = request.form.get("perbarui") == "1"
    files = request.files.getlist("images")

    if not (nim.isdigit() and 5 <= len(nim) <= 20):
        return jsonify({"status": "error",
                        "pesan": "NIM harus berupa angka (5-20 digit)"}), 400
    if not nama or len(nama) > 100:
        return jsonify({"status": "error",
                        "pesan": "Nama wajib diisi (maksimal 100 karakter)"}), 400
    if len(files) < MIN_FOTO_VALID:
        return jsonify({"status": "error",
                        "pesan": f"Kirim minimal {MIN_FOTO_VALID} foto"}), 400
    if len(files) > MAKS_FOTO:
        return jsonify({"status": "error",
                        "pesan": f"Maksimal {MAKS_FOTO} foto"}), 400

    sementara = EMBEDDING_PATH.with_suffix(".json.tmp")

    try:
        embeddings, potongan, dilewati = [], [], []

        for urutan, file in enumerate(files, start=1):
            data = file.read()
            if not data or len(data) > MAKS_UKURAN_FOTO:
                dilewati.append({"urutan": urutan,
                                 "alasan": "file kosong atau lebih dari 5 MB"})
                continue

            frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
            if frame is None:
                dilewati.append({"urutan": urutan, "alasan": "gambar tidak valid"})
                continue

            embedding, face, alasan = ekstrak_wajah_dan_embedding(frame)
            if embedding is None:
                dilewati.append({"urutan": urutan, "alasan": alasan})
                continue

            ok, jpg = cv2.imencode(".jpg", face)
            if not ok:
                dilewati.append({"urutan": urutan,
                                 "alasan": "gagal menyimpan potongan wajah"})
                continue

            embeddings.append(embedding)
            potongan.append(jpg.tobytes())

        if len(embeddings) < MIN_FOTO_VALID:
            return jsonify({
                "status": "error",
                "pesan": (f"Hanya {len(embeddings)} foto yang wajahnya terdeteksi, "
                          f"minimal {MIN_FOTO_VALID}. Pastikan wajah terlihat jelas."),
                "foto_valid": len(embeddings),
                "foto_dilewati": dilewati
            }), 422

        rata = np.mean(np.stack(embeddings), axis=0)
        norm = np.linalg.norm(rata)
        if norm == 0:
            return jsonify({"status": "error",
                            "pesan": "Embedding wajah tidak valid"}), 422
        rata = (rata / norm).astype(np.float32)

        with lock_registrasi:
            conn = koneksi_database()
            try:
                baris = conn.execute(
                    "SELECT id, nama FROM mahasiswa WHERE nim = ?", (nim,)
                ).fetchone()
                terdaftar = baris is not None or nim in database_embedding

                if terdaftar and not perbarui:
                    nama_lama = baris[1] if baris else database_embedding[nim]["nama"]
                    return jsonify({
                        "status": "error",
                        "pesan": (f"NIM {nim} sudah terdaftar atas nama {nama_lama}. "
                                  "Pilih opsi perbarui untuk mengganti data wajahnya.")
                    }), 409

                # Jangan buat dua identitas untuk satu wajah (kecuali saat memperbarui data)
                if not perbarui:
                    for nim_lain, data_lain in database_embedding.items():
                        if nim_lain == nim:
                            continue
                        jarak = 1.0 - float(np.clip(np.dot(rata, data_lain["embedding"]), -1.0, 1.0))
                        if jarak <= DUPLICATE_THRESHOLD:
                            return jsonify({
                                "status": "error",
                                "pesan": (f"Wajah ini sangat mirip dengan {data_lain['nama']} "
                                          f"(NIM {nim_lain}). Registrasi dibatalkan."),
                                "nim_mirip": nim_lain,
                                "distance": jarak
                            }), 409

                if baris is None:
                    cursor = conn.execute(
                        "INSERT INTO mahasiswa (nim, nama) VALUES (?, ?)", (nim, nama))
                    mahasiswa_id = cursor.lastrowid
                else:
                    mahasiswa_id = baris[0]
                    conn.execute("UPDATE mahasiswa SET nama = ? WHERE id = ?",
                                 (nama, mahasiswa_id))
                    conn.execute("DELETE FROM dataset_wajah WHERE mahasiswa_id = ?",
                                 (mahasiswa_id,))

                for urutan, jpg in enumerate(potongan, start=1):
                    conn.execute(
                        "INSERT INTO dataset_wajah (mahasiswa_id, lokasi_foto, data_foto) "
                        "VALUES (?, ?, ?)",
                        (mahasiswa_id, f"registrasi/{nim}/{urutan:02d}.jpg", jpg))

                with open(EMBEDDING_PATH, "r", encoding="utf-8") as file:
                    data_json = json.load(file)
                data_json[nim] = {
                    "nama": nama,
                    "embedding": rata.tolist(),
                    "jumlah_foto": len(embeddings)
                }
                with open(sementara, "w", encoding="utf-8") as file:
                    json.dump(data_json, file, ensure_ascii=False)

                conn.commit()
                os.replace(sementara, EMBEDDING_PATH)
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()

            # Ganti dict sekaligus agar /api/recognize yang sedang berjalan aman
            baru = dict(database_embedding)
            baru[nim] = {"nama": nama, "embedding": rata}
            database_embedding = baru

        return jsonify({
            "status": "berhasil",
            "pesan": "Wajah berhasil didaftarkan",
            "nim": nim,
            "nama": nama,
            "foto_valid": len(embeddings),
            "foto_dilewati": dilewati,
            "diperbarui": terdaftar,
            "jumlah_identitas": len(database_embedding)
        })

    except Exception as error:
        if sementara.exists():
            sementara.unlink()
        return jsonify({"status": "error", "pesan": str(error)}), 500


if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
        debug=False
    )
