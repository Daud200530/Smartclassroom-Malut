import base64
import json
import os
import threading
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import cv2
import numpy as np
from deepface import DeepFace
from deepface.modules import modeling
from flask import Flask, jsonify, request
from flask_cors import CORS

from database import buat_tabel, koneksi_database

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).resolve().parent
EMBEDDING_PATH = BASE_DIR / "models" / "face_embeddings_sqlite.json"

MODEL_NAME = "Facenet512"
DETECTOR_BACKEND = os.getenv("FACE_DETECTOR", "yunet")
FALLBACK_DETECTOR = os.getenv("FACE_DETECTOR_FALLBACK", "yolov11n")
os.environ.setdefault("yunet_score_threshold", os.getenv("YUNET_SCORE_THRESHOLD", "0.75"))
os.environ.setdefault("YOLO_MIN_DETECTION_CONFIDENCE", os.getenv("YOLO_MIN_CONF", "0.50"))

THRESHOLD = float(os.getenv("FACE_THRESHOLD", "0.30"))
DUPLICATE_THRESHOLD = float(os.getenv("FACE_DUPLICATE_THRESHOLD", "0.22"))
MIN_FACE_SIZE = 40
MIN_CONFIDENCE = 0.50

MIN_FOTO_VALID = 3
MAKS_FOTO = 30
MAKS_UKURAN_FOTO = 5 * 1024 * 1024  # 5 MB per foto

database_embedding = {}
model_ready = False
model_error = None
lock_registrasi = threading.Lock()


def muat_model():
    """Muat model deteksi wajah dan Facenet512 ke memori saat startup."""
    global model_ready
    modeling.build_model(task="face_detector", model_name=DETECTOR_BACKEND)
    if FALLBACK_DETECTOR and FALLBACK_DETECTOR != DETECTOR_BACKEND:
        try:
            modeling.build_model(task="face_detector", model_name=FALLBACK_DETECTOR)
        except Exception as err:
            print(f"Peringatan: detector fallback {FALLBACK_DETECTOR} belum dimuat: {err}")
    modeling.build_model(task="facial_recognition", model_name=MODEL_NAME)
    model_ready = True
    print(f"Model deteksi ({DETECTOR_BACKEND}) dan {MODEL_NAME} siap.")


def muat_embedding():
    """Muat embedding identitas terdaftar dari file JSON ke memori."""
    global database_embedding
    if not EMBEDDING_PATH.is_file():
        database_embedding = {}
        print("File embedding belum ada, mulai dengan 0 identitas.")
        return

    with open(EMBEDDING_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    loaded = {}
    for nim, identitas in data.items():
        embedding = np.array(identitas["embedding"], dtype=np.float32)
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = embedding / norm
            loaded[nim] = {
                "nama": identitas["nama"],
                "embedding": embedding,
            }

    database_embedding = loaded
    print("Jumlah identitas:", len(database_embedding))


try:
    buat_tabel()
    muat_model()
    muat_embedding()
except Exception as error:
    model_error = str(error)
    print("Kesalahan saat memuat sistem:", model_error)


def _extract_with_detector(frame, detector_name):
    """Jalankan DeepFace.represent dengan detektor tertentu dan pilih wajah valid paling jelas."""
    objs = DeepFace.represent(
        img_path=frame,
        model_name=MODEL_NAME,
        detector_backend=detector_name,
        align=True,
        enforce_detection=True,
    )
    if not objs:
        return None

    kandidat = []
    for obj in objs:
        area = obj.get("facial_area") or {}
        w, h = int(area.get("w", 0)), int(area.get("h", 0))
        conf = float(obj.get("face_confidence", 0.0) or 0.0)
        if w < MIN_FACE_SIZE or h < MIN_FACE_SIZE:
            continue
        rasio = w / max(h, 1)
        if not (0.45 <= rasio <= 1.8):
            continue
        if conf > 0 and conf < MIN_CONFIDENCE:
            continue
        kandidat.append((conf, w * h, obj))

    if not kandidat:
        return None

    # Prioritaskan confidence tinggi, lalu area wajah yang lebih besar
    kandidat.sort(key=lambda item: (round(item[0], 2), item[1]), reverse=True)
    return kandidat[0][2]


def _crop_face_with_margin(frame, facial_area, margin=0.18):
    """Potong area wajah dari frame dengan sedikit margin agar rapi untuk ditampilkan."""
    fh, fw = frame.shape[:2]
    x = int(facial_area.get("x", 0))
    y = int(facial_area.get("y", 0))
    w = int(facial_area.get("w", 0))
    h = int(facial_area.get("h", 0))

    mx = int(w * margin)
    my = int(h * margin)
    x1 = max(0, x - mx)
    y1 = max(0, y - my)
    x2 = min(fw, x + w + mx)
    y2 = min(fh, y + h + my)
    return frame[y1:y2, x1:x2]


def ekstrak_wajah_dan_embedding(frame):
    """Deteksi & align wajah paling jelas -> (embedding_L2, potongan_wajah_BGR, None) atau (None, None, alasan)."""
    best = None
    for det in (DETECTOR_BACKEND, FALLBACK_DETECTOR):
        if not det:
            continue
        try:
            best = _extract_with_detector(frame, det)
            if best is not None:
                break
        except ValueError:
            # DeepFace raises ValueError when no face is detected
            continue
        except Exception as err:
            print(f"Detektor {det} gagal memproses frame: {err}")
            continue

    if best is None:
        return None, None, "wajah tidak terdeteksi dengan jelas"

    embedding = np.array(best["embedding"], dtype=np.float32)
    norm = np.linalg.norm(embedding)
    if norm == 0:
        return None, None, "embedding tidak valid"

    face_crop = _crop_face_with_margin(frame, best.get("facial_area") or {})
    if face_crop.size == 0:
        return None, None, "area wajah tidak valid"

    return embedding / norm, face_crop, None


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "aplikasi": "Smart Classroom Face Attendance API",
        "status": "aktif",
        "detector": DETECTOR_BACKEND,
        "pesan": "Backend berhasil dijalankan",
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
        "model_yolo11": "siap" if model_ready else "gagal",
        "detector": DETECTOR_BACKEND,
        "pengenalan_identitas": "siap" if len(database_embedding) > 0 else "belum siap",
        "jumlah_identitas": len(database_embedding),
        "database": database_status,
        "error": model_error,
    })


@app.route("/api/recognize", methods=["POST"])
def recognize():
    if not model_ready or not database_embedding:
        return jsonify({
            "status": "error",
            "pesan": "Model atau embedding belum siap",
            "error": model_error,
        }), 500

    if "image" not in request.files:
        return jsonify({"status": "error", "pesan": "File gambar tidak ditemukan"}), 400

    image_bytes = request.files["image"].read()
    frame = cv2.imdecode(np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        return jsonify({"status": "error", "pesan": "Gambar tidak valid"}), 400

    try:
        input_embedding, _, alasan = ekstrak_wajah_dan_embedding(frame)
        if input_embedding is None:
            return jsonify({
                "status": "tidak_dikenali",
                "pesan": alasan or "Wajah tidak terdeteksi",
            })

        best_match = None
        best_distance = float("inf")

        for nim, data in database_embedding.items():
            similarity = float(np.clip(np.dot(input_embedding, data["embedding"]), -1.0, 1.0))
            distance = 1.0 - similarity
            if distance < best_distance:
                best_distance = float(distance)
                best_match = {"nim": nim, "nama": data["nama"]}

        if best_match and best_distance <= THRESHOLD:
            conn = koneksi_database()
            try:
                mahasiswa = conn.execute(
                    "SELECT id FROM mahasiswa WHERE nim = ?",
                    (best_match["nim"],),
                ).fetchone()

                if mahasiswa is None:
                    return jsonify({
                        "status": "error",
                        "pesan": "NIM tidak ditemukan di database mahasiswa",
                        "nim": best_match["nim"],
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
                    (best_match["nim"], best_match["nama"], tanggal, waktu, "Hadir"),
                )
                conn.commit()

                status_absensi = "tercatat" if cursor.rowcount == 1 else "sudah_absen"

                data_absensi = conn.execute(
                    """
                    SELECT tanggal, waktu, status
                    FROM absensi
                    WHERE nim = ? AND tanggal = ?
                    """,
                    (best_match["nim"], tanggal),
                ).fetchone()

                return jsonify({
                    "status": "dikenali",
                    "absensi": status_absensi,
                    "nama": best_match["nama"],
                    "nim": best_match["nim"],
                    "tanggal": data_absensi[0],
                    "waktu": data_absensi[1],
                    "status_absensi": data_absensi[2],
                    "distance": best_distance,
                })
            finally:
                conn.close()

        return jsonify({
            "status": "tidak_dikenali",
            "pesan": "Identitas tidak cocok",
            "distance": best_distance,
            "threshold": THRESHOLD,
        })

    except Exception as error:
        return jsonify({"status": "error", "pesan": str(error)}), 500


@app.route("/api/register", methods=["POST"])
def register():
    global database_embedding

    if not model_ready:
        return jsonify({
            "status": "error",
            "pesan": "Model belum siap",
            "error": model_error,
        }), 500

    nim = (request.form.get("nim") or "").strip()
    nama = " ".join((request.form.get("nama") or "").split())
    perbarui = request.form.get("perbarui") == "1"
    files = request.files.getlist("images")

    if not (nim.isdigit() and 5 <= len(nim) <= 20):
        return jsonify({"status": "error", "pesan": "NIM harus berupa angka (5-20 digit)"}), 400
    if not nama or len(nama) > 100:
        return jsonify({"status": "error", "pesan": "Nama wajib diisi (maksimal 100 karakter)"}), 400
    if len(files) < MIN_FOTO_VALID:
        return jsonify({"status": "error", "pesan": f"Kirim minimal {MIN_FOTO_VALID} foto"}), 400
    if len(files) > MAKS_FOTO:
        return jsonify({"status": "error", "pesan": f"Maksimal {MAKS_FOTO} foto"}), 400

    EMBEDDING_PATH.parent.mkdir(parents=True, exist_ok=True)
    sementara = EMBEDDING_PATH.with_suffix(".json.tmp")

    try:
        embeddings, potongan, dilewati = [], [], []

        for urutan, file in enumerate(files, start=1):
            data = file.read()
            if not data or len(data) > MAKS_UKURAN_FOTO:
                dilewati.append({"urutan": urutan, "alasan": "file kosong atau lebih dari 5 MB"})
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
                dilewati.append({"urutan": urutan, "alasan": "gagal menyimpan potongan wajah"})
                continue

            embeddings.append(embedding)
            potongan.append(jpg.tobytes())

        if len(embeddings) < MIN_FOTO_VALID:
            return jsonify({
                "status": "error",
                "pesan": (
                    f"Hanya {len(embeddings)} foto yang wajahnya terdeteksi jelas, "
                    f"minimal {MIN_FOTO_VALID}. Pastikan wajah terlihat jelas."
                ),
                "foto_valid": len(embeddings),
                "foto_dilewati": dilewati,
            }), 422

        # Saring outlier bila jumlah foto cukup agar template tidak tercemar foto glitch
        rata_awal = np.mean(np.stack(embeddings), axis=0)
        norm_awal = np.linalg.norm(rata_awal)
        if norm_awal > 0:
            rata_awal = rata_awal / norm_awal
            konsisten = [
                (e, p)
                for e, p in zip(embeddings, potongan)
                if (1.0 - float(np.clip(np.dot(e, rata_awal), -1.0, 1.0))) <= 0.45
            ]
            if len(konsisten) >= MIN_FOTO_VALID:
                embeddings = [x[0] for x in konsisten]
                potongan = [x[1] for x in konsisten]

        rata = np.mean(np.stack(embeddings), axis=0)
        norm = np.linalg.norm(rata)
        if norm == 0:
            return jsonify({"status": "error", "pesan": "Embedding wajah tidak valid"}), 422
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
                        "pesan": (
                            f"NIM {nim} sudah terdaftar atas nama {nama_lama}. "
                            "Pilih opsi perbarui untuk mengganti data wajahnya."
                        ),
                    }), 409

                if not perbarui:
                    for nim_lain, data_lain in database_embedding.items():
                        if nim_lain == nim:
                            continue
                        jarak = 1.0 - float(np.clip(np.dot(rata, data_lain["embedding"]), -1.0, 1.0))
                        if jarak <= DUPLICATE_THRESHOLD:
                            return jsonify({
                                "status": "error",
                                "pesan": (
                                    f"Wajah ini sangat mirip dengan {data_lain['nama']} "
                                    f"(NIM {nim_lain}). Registrasi dibatalkan."
                                ),
                                "nim_mirip": nim_lain,
                                "distance": jarak,
                            }), 409

                if baris is None:
                    cursor = conn.execute(
                        "INSERT INTO mahasiswa (nim, nama) VALUES (?, ?)", (nim, nama)
                    )
                    mahasiswa_id = cursor.lastrowid
                else:
                    mahasiswa_id = baris[0]
                    conn.execute("UPDATE mahasiswa SET nama = ? WHERE id = ?", (nama, mahasiswa_id))
                    conn.execute("DELETE FROM dataset_wajah WHERE mahasiswa_id = ?", (mahasiswa_id,))

                for urutan, jpg in enumerate(potongan, start=1):
                    conn.execute(
                        "INSERT INTO dataset_wajah (mahasiswa_id, lokasi_foto, data_foto) VALUES (?, ?, ?)",
                        (mahasiswa_id, f"registrasi/{nim}/{urutan:02d}.jpg", jpg),
                    )

                if EMBEDDING_PATH.is_file():
                    with open(EMBEDDING_PATH, "r", encoding="utf-8") as file:
                        data_json = json.load(file)
                else:
                    data_json = {}

                data_json[nim] = {
                    "nama": nama,
                    "embedding": rata.tolist(),
                    "jumlah_foto": len(embeddings),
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
            "jumlah_identitas": len(database_embedding),
        })

    except Exception as error:
        if sementara.exists():
            sementara.unlink()
        return jsonify({"status": "error", "pesan": str(error)}), 500


# ============================================================
# ENDPOINT BACA DATA UNTUK FRONTEND STREAMLIT TERDISTRIBUSI
# ============================================================

@app.route("/api/mahasiswa", methods=["GET"])
def api_daftar_mahasiswa():
    conn = koneksi_database()
    try:
        rows = conn.execute(
            """SELECT m.id, m.nim, m.nama, COUNT(d.id) AS jumlah_foto
               FROM mahasiswa m LEFT JOIN dataset_wajah d ON d.mahasiswa_id = m.id
               GROUP BY m.id ORDER BY m.nama COLLATE NOCASE"""
        ).fetchall()
        data = [
            {"id": r[0], "nim": r[1], "nama": r[2], "jumlah_foto": r[3]}
            for r in rows
        ]
        return jsonify({"status": "berhasil", "data": data})
    finally:
        conn.close()


@app.route("/api/mahasiswa/<nim>", methods=["GET"])
def api_info_mahasiswa(nim):
    conn = koneksi_database()
    try:
        row = conn.execute(
            "SELECT id, nim, nama FROM mahasiswa WHERE nim = ? LIMIT 1", (nim,)
        ).fetchone()
        if row is None:
            return jsonify({"status": "error", "pesan": "Mahasiswa tidak ditemukan"}), 404
        return jsonify({
            "status": "berhasil",
            "data": {"id": row[0], "nim": row[1], "nama": row[2]},
        })
    finally:
        conn.close()


@app.route("/api/mahasiswa/<nim>/foto", methods=["GET"])
def api_foto_mahasiswa(nim):
    maks = min(max(int(request.args.get("maks", "12")), 1), 30)
    conn = koneksi_database()
    try:
        rows = conn.execute(
            """SELECT d.lokasi_foto, d.tanggal_upload, d.data_foto
               FROM dataset_wajah d JOIN mahasiswa m ON m.id = d.mahasiswa_id
               WHERE m.nim = ? AND d.data_foto IS NOT NULL ORDER BY d.id""",
            (nim,),
        ).fetchall()
        n = len(rows)
        if n > maks and maks >= 2:
            idx = sorted({round(i * (n - 1) / (maks - 1)) for i in range(maks)})
            rows = [rows[i] for i in idx]
        else:
            rows = rows[:maks]

        data = [
            {
                "lokasi_foto": r[0],
                "tanggal_upload": r[1],
                "data_foto_b64": base64.b64encode(r[2]).decode("ascii"),
            }
            for r in rows
        ]
        return jsonify({"status": "berhasil", "data": data})
    finally:
        conn.close()


@app.route("/api/absensi/rekap", methods=["GET"])
def api_rekap_absensi():
    tanggal = (request.args.get("tanggal") or "").strip()
    if not tanggal:
        tanggal = datetime.now(ZoneInfo("Asia/Jakarta")).strftime("%Y-%m-%d")

    conn = koneksi_database()
    try:
        rows = conn.execute(
            """SELECT m.nim, m.nama, a.waktu AS waktu,
                      CASE WHEN a.id IS NULL THEN 'Belum absen'
                           ELSE COALESCE(a.status, 'Hadir') END AS status
               FROM mahasiswa m
               LEFT JOIN absensi a ON a.nim = m.nim AND a.tanggal = ?
               ORDER BY (a.id IS NULL), a.waktu, m.nama COLLATE NOCASE""",
            (tanggal,),
        ).fetchall()
        data = [
            {"nim": r[0], "nama": r[1], "waktu": r[2], "status": r[3]}
            for r in rows
        ]
        return jsonify({"status": "berhasil", "data": data})
    finally:
        conn.close()


@app.route("/api/absensi/riwayat", methods=["GET"])
def api_riwayat_absensi():
    nim = (request.args.get("nim") or "").strip() or None
    limit = min(max(int(request.args.get("limit", "500")), 1), 2000)

    conn = koneksi_database()
    try:
        if nim:
            rows = conn.execute(
                """SELECT tanggal, waktu, nim, nama, status FROM absensi
                   WHERE nim = ? ORDER BY tanggal DESC, waktu DESC LIMIT ?""",
                (nim, limit),
            ).fetchall()
        else:
            rows = conn.execute(
                """SELECT tanggal, waktu, nim, nama, status FROM absensi
                   ORDER BY tanggal DESC, waktu DESC LIMIT ?""",
                (limit,),
            ).fetchall()
        data = [
            {"tanggal": r[0], "waktu": r[1], "nim": r[2], "nama": r[3], "status": r[4]}
            for r in rows
        ]
        return jsonify({"status": "berhasil", "data": data})
    finally:
        conn.close()


if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
        debug=False,
    )
