"""Akses data absensi dan dataset wajah.

Mendukung dua mode secara otomatis:
1. Mode terdistribusi (Streamlit Cloud + backend terpisah): jika FACE_API_URL
   diatur ke server backend (mis. Hugging Face Spaces), data dibaca langsung
   dari API backend agar sinkron real-time dengan pendaftaran & absensi baru.
2. Mode lokal: membaca SQLite milik backend secara read-only
   (backend/database/smart_classroom.db atau SMART_DB_PATH).
"""
import base64
import os
import sqlite3
from contextlib import closing
from pathlib import Path

from services.face_api import get_json, health, is_remote_configured

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
_BACKEND_DB = _PROJECT_ROOT / "backend" / "database" / "smart_classroom.db"
_LEGACY_DB = _PROJECT_ROOT.parent / "absensi-wajah" / "database" / "smart_classroom.db"
_DEFAULT = _BACKEND_DB if _BACKEND_DB.is_file() or not _LEGACY_DB.is_file() else _LEGACY_DB
DB_PATH = Path(os.getenv("SMART_DB_PATH", str(_DEFAULT)))


def _pakai_api():
    """Gunakan API HTTP jika FACE_API_URL remote diatur, atau DB lokal tidak tersedia."""
    if is_remote_configured():
        return True
    return not DB_PATH.is_file()


def db_tersedia():
    if _pakai_api():
        info = health()
        return bool(info and info.get("database") == "terhubung")
    return DB_PATH.is_file()


def _conn():
    c = sqlite3.connect(f"{DB_PATH.resolve().as_uri()}?mode=ro", uri=True, timeout=5)
    c.row_factory = sqlite3.Row
    return c


def _rows(sql, params=()):
    with closing(_conn()) as c:
        return [dict(r) for r in c.execute(sql, params).fetchall()]


def info_mahasiswa(nim):
    """Data singkat satu mahasiswa berdasarkan NIM, atau None jika tidak ada."""
    if _pakai_api():
        res = get_json(f"/api/mahasiswa/{nim}")
        if res and res.get("status") == "berhasil":
            return res.get("data")
        if not DB_PATH.is_file():
            return None
    rows = _rows("SELECT id, nim, nama FROM mahasiswa WHERE nim = ? LIMIT 1", (nim,))
    return rows[0] if rows else None


def daftar_mahasiswa():
    """Semua mahasiswa beserta jumlah foto wajah terdaftar."""
    if _pakai_api():
        res = get_json("/api/mahasiswa")
        if res and res.get("status") == "berhasil":
            return res.get("data", [])
        if not DB_PATH.is_file():
            return []
    return _rows(
        """SELECT m.id, m.nim, m.nama, COUNT(d.id) AS jumlah_foto
           FROM mahasiswa m LEFT JOIN dataset_wajah d ON d.mahasiswa_id = m.id
           GROUP BY m.id ORDER BY m.nama COLLATE NOCASE"""
    )


def rekap_tanggal(tanggal):
    """Status kehadiran semua mahasiswa pada satu tanggal (format YYYY-MM-DD)."""
    if _pakai_api():
        res = get_json("/api/absensi/rekap", params={"tanggal": tanggal})
        if res and res.get("status") == "berhasil":
            return res.get("data", [])
        if not DB_PATH.is_file():
            return []
    return _rows(
        """SELECT m.nim, m.nama, a.waktu AS waktu,
                  CASE WHEN a.id IS NULL THEN 'Belum absen'
                       ELSE COALESCE(a.status, 'Hadir') END AS status
           FROM mahasiswa m
           LEFT JOIN absensi a ON a.nim = m.nim AND a.tanggal = ?
           ORDER BY (a.id IS NULL), a.waktu, m.nama COLLATE NOCASE""",
        (tanggal,),
    )


def riwayat_absensi(nim=None, limit=500):
    """Riwayat absen terbaru; bila nim diberikan, hanya milik nim itu."""
    if _pakai_api():
        params = {"limit": limit}
        if nim:
            params["nim"] = nim
        res = get_json("/api/absensi/riwayat", params=params)
        if res and res.get("status") == "berhasil":
            return res.get("data", [])
        if not DB_PATH.is_file():
            return []
    if nim:
        return _rows(
            """SELECT tanggal, waktu, nim, nama, status FROM absensi
               WHERE nim = ? ORDER BY tanggal DESC, waktu DESC LIMIT ?""",
            (nim, limit),
        )
    return _rows(
        """SELECT tanggal, waktu, nim, nama, status FROM absensi
           ORDER BY tanggal DESC, waktu DESC LIMIT ?""",
        (limit,),
    )


def foto_mahasiswa(nim, maks=12):
    """Foto wajah terdaftar (bytes JPEG), diambil merata dari seluruh dataset."""
    if _pakai_api():
        res = get_json(f"/api/mahasiswa/{nim}/foto", params={"maks": maks})
        if res and res.get("status") == "berhasil":
            out = []
            for item in res.get("data", []):
                b64 = item.get("data_foto_b64")
                if not b64:
                    continue
                out.append({
                    "lokasi_foto": item.get("lokasi_foto"),
                    "tanggal_upload": item.get("tanggal_upload"),
                    "data_foto": base64.b64decode(b64),
                })
            return out
        if not DB_PATH.is_file():
            return []

    rows = _rows(
        """SELECT d.lokasi_foto, d.tanggal_upload, d.data_foto
           FROM dataset_wajah d JOIN mahasiswa m ON m.id = d.mahasiswa_id
           WHERE m.nim = ? AND d.data_foto IS NOT NULL ORDER BY d.id""",
        (nim,),
    )
    n = len(rows)
    if n <= maks or maks < 2:
        return rows[:maks]
    idx = sorted({round(i * (n - 1) / (maks - 1)) for i in range(maks)})
    return [rows[i] for i in idx]
