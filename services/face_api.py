"""Klien HTTP untuk backend pengenalan wajah (api.py milik tim backend).

Backend harus sudah jalan (python api.py). Alamatnya bisa diganti lewat
environment variable FACE_API_URL, default http://127.0.0.1:5000
"""
import os
import requests

API_URL = os.getenv("FACE_API_URL", "http://127.0.0.1:5000").rstrip("/")
# Foto pertama lama: backend baru memuat model DeepFace saat itu (bisa sambil mengunduh bobot).
TIMEOUT = int(os.getenv("FACE_API_TIMEOUT", "180"))


def health():
    """Mengembalikan dict status backend, atau None bila backend tidak bisa dihubungi."""
    try:
        r = requests.get(f"{API_URL}/api/health", timeout=3)
        return r.json()
    except (requests.RequestException, ValueError):
        return None


def backend_siap(info, butuh_identitas=True):
    """True bila backend aktif, model YOLO siap, database terhubung, dan identitas siap (jika diminta)."""
    if not info:
        return False
    identitas_ok = info.get("pengenalan_identitas") == "siap" if butuh_identitas else True
    return bool(
        info.get("model_yolo11") == "siap"
        and info.get("database") == "terhubung"
        and identitas_ok
    )


def _kirim(path, **kwargs):
    """POST ke backend; selalu mengembalikan dict dengan kunci 'status'."""
    try:
        r = requests.post(f"{API_URL}{path}", timeout=TIMEOUT, **kwargs)
    except requests.Timeout:
        return {"status": "error",
                "pesan": f"Backend belum merespons dalam {TIMEOUT} detik. Foto pertama memang lama "
                         "(model dimuat). Lihat terminal backend, lalu coba lagi."}
    except requests.RequestException:
        return {"status": "error",
                "pesan": "Backend wajah tidak dapat dihubungi. Pastikan api.py sedang berjalan."}

    try:
        data = r.json()
    except ValueError:
        return {"status": "error", "pesan": f"Respons backend tidak valid (HTTP {r.status_code})."}

    data.setdefault("status", "error")
    return data


def recognize(image_bytes, filename="wajah.jpg"):
    """Kirim satu foto ke /api/recognize.

    'status': 'dikenali' | 'tidak_dikenali' | 'error'.
    """
    return _kirim("/api/recognize", files={"image": (filename, image_bytes, "image/jpeg")})


def register(nim, nama, daftar_foto, perbarui=False):
    """Daftarkan wajah baru lewat /api/register.

    daftar_foto: list of bytes (JPEG/PNG). 'status': 'berhasil' | 'error'.
    """
    files = [("images", (f"foto{i}.jpg", b, "image/jpeg")) for i, b in enumerate(daftar_foto, start=1)]
    data = {"nim": nim, "nama": nama, "perbarui": "1" if perbarui else "0"}
    return _kirim("/api/register", data=data, files=files)
