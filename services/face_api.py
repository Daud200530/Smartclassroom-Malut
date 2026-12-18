"""Klien HTTP untuk backend pengenalan wajah (backend/api.py).

Alamat backend dibaca dari environment variable FACE_API_URL atau Streamlit
Secrets (st.secrets["FACE_API_URL"]), default http://127.0.0.1:5000.
"""
import os
import requests


def get_api_url():
    """Ambil URL backend dari env atau st.secrets, default http://127.0.0.1:5000."""
    env_url = os.getenv("FACE_API_URL", "").strip()
    if env_url:
        return env_url.rstrip("/")
    try:
        import streamlit as st
        secret_url = str(st.secrets.get("FACE_API_URL", "")).strip()
        if secret_url:
            return secret_url.rstrip("/")
    except Exception:
        pass
    return "http://127.0.0.1:5000"


def is_remote_configured():
    """True jika FACE_API_URL diarahkan ke server terpisah (bukan localhost)."""
    url = get_api_url().lower()
    return not (
        url.startswith("http://127.0.0.1")
        or url.startswith("http://localhost")
        or url.startswith("https://127.0.0.1")
        or url.startswith("https://localhost")
    )


def _get_timeout():
    try:
        return int(os.getenv("FACE_API_TIMEOUT", "180"))
    except ValueError:
        return 180


def health_status(timeout=12):
    """Kembalikan (dict_info, pesan_error). Jika berhasil, pesan_error is None."""
    api_url = get_api_url()
    try:
        r = requests.get(f"{api_url}/api/health", timeout=timeout)
        r.raise_for_status()
        return r.json(), None
    except requests.Timeout:
        return None, f"Timeout menghubungi {api_url} setelah {timeout} detik (backend mungkin sedang bangun / cold start)."
    except requests.RequestException as err:
        return None, f"Tidak dapat terhubung ke {api_url}: {err}"
    except ValueError:
        return None, f"Respons /api/health dari {api_url} bukan JSON valid."


def health():
    """Mengembalikan dict status backend, atau None bila backend tidak bisa dihubungi."""
    info, _ = health_status()
    return info


def backend_siap(info, butuh_identitas=True):
    """True bila backend aktif, model deteksi siap, database terhubung, dan identitas siap (jika diminta)."""
    if not info:
        return False
    identitas_ok = info.get("pengenalan_identitas") == "siap" if butuh_identitas else True
    return bool(
        info.get("model_yolo11") == "siap"
        and info.get("database") == "terhubung"
        and identitas_ok
    )


def get_json(path, params=None, timeout=15):
    """GET ke backend dan kembalikan dict JSON, atau None jika gagal."""
    api_url = get_api_url()
    try:
        r = requests.get(f"{api_url}{path}", params=params, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except (requests.RequestException, ValueError):
        return None


def _kirim(path, **kwargs):
    """POST ke backend; selalu mengembalikan dict dengan kunci 'status'."""
    api_url = get_api_url()
    timeout = _get_timeout()
    try:
        r = requests.post(f"{api_url}{path}", timeout=timeout, **kwargs)
    except requests.Timeout:
        return {
            "status": "error",
            "pesan": (
                f"Backend belum merespons dalam {timeout} detik. "
                "Jika memakai Hugging Face Spaces, container mungkin sedang bangun; coba ulangi sebentar lagi."
            ),
        }
    except requests.RequestException:
        return {
            "status": "error",
            "pesan": f"Backend wajah di {api_url} tidak dapat dihubungi. Pastikan api.py sedang berjalan.",
        }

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
