"""Akses BACA-SAJA ke database SQLite milik backend wajah (absensi-wajah).

Streamlit tidak pernah menulis ke database ini; penulisan absen dilakukan
backend lewat /api/recognize. Lokasi database bisa diganti lewat environment
variable SMART_DB_PATH. Default mengikuti susunan repositori:

    Smartclassroom-Malut/
        absensi-wajah/database/smart_classroom.db
        smart-classroom-st/services/absensi_db.py   <- file ini
"""
import os
import sqlite3
from contextlib import closing
from pathlib import Path

_DEFAULT = Path(__file__).resolve().parents[2] / "absensi-wajah" / "database" / "smart_classroom.db"
DB_PATH = Path(os.getenv("SMART_DB_PATH", str(_DEFAULT)))


def db_tersedia():
    return DB_PATH.is_file()


def _conn():
    # mode=ro: koneksi hanya-baca, aman dipakai saat backend sedang menulis
    c = sqlite3.connect(f"{DB_PATH.resolve().as_uri()}?mode=ro", uri=True, timeout=5)
    c.row_factory = sqlite3.Row
    return c


def _rows(sql, params=()):
    with closing(_conn()) as c:
        return [dict(r) for r in c.execute(sql, params).fetchall()]


def daftar_mahasiswa():
    """Semua mahasiswa beserta jumlah foto wajah terdaftar."""
    return _rows(
        """SELECT m.id, m.nim, m.nama, COUNT(d.id) AS jumlah_foto
           FROM mahasiswa m LEFT JOIN dataset_wajah d ON d.mahasiswa_id = m.id
           GROUP BY m.id ORDER BY m.nama COLLATE NOCASE"""
    )


def rekap_tanggal(tanggal):
    """Status kehadiran semua mahasiswa pada satu tanggal (format YYYY-MM-DD)."""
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
