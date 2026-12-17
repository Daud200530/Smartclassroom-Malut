"""Autentikasi akun pengguna berbasis SQLite (hash PBKDF2-HMAC-SHA256)."""
from datetime import datetime
import hashlib
import os
from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "users.db"


def _conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            nama TEXT NOT NULL,
            role TEXT NOT NULL,
            anak_nim TEXT,
            created_at TEXT NOT NULL
        )
        """
    )
    cols = [r["name"] for r in conn.execute("PRAGMA table_info(users)").fetchall()]
    if "anak_nim" not in cols:
        conn.execute("ALTER TABLE users ADD COLUMN anak_nim TEXT")
    conn.commit()
    return conn


def _hash_password(password: str, salt: bytes | None = None) -> str:
    if salt is None:
        salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"{salt.hex()}:{dk.hex()}"


def _verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, dk_hex = stored.split(":", 1)
        salt = bytes.fromhex(salt_hex)
        expected = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000).hex()
        return hashlib.sha256(expected.encode()).hexdigest() == hashlib.sha256(dk_hex.encode()).hexdigest()
    except Exception:
        return False


def get_initials(nama: str) -> str:
    parts = [p for p in nama.strip().split() if p]
    if not parts:
        return "U"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def register_user(username: str, password: str, nama: str, role: str, anak_nim: str = ""):
    """Daftarkan akun baru. Mengembalikan (True, pesan) atau (False, pesan_error)."""
    uname = username.strip().lower()
    nama_clean = " ".join(nama.split())
    nim_clean = (anak_nim or "").strip()

    if not uname or len(uname) < 3 or " " in uname:
        return False, "Username minimal 3 karakter dan tanpa spasi."
    if not nama_clean:
        return False, "Nama lengkap wajib diisi."
    if len(password) < 6:
        return False, "Password minimal 6 karakter."
    if role not in ("guru", "siswa", "orang-tua"):
        return False, "Peran tidak valid."
    if role == "orang-tua" and not (nim_clean.isdigit() and 5 <= len(nim_clean) <= 20):
        return False, "Untuk Orang Tua, NIM Anak wajib diisi (angka 5-20 digit)."

    conn = _conn()
    try:
        existing = conn.execute("SELECT id FROM users WHERE username = ?", (uname,)).fetchone()
        if existing:
            return False, "Username sudah terdaftar. Silakan gunakan username lain."

        conn.execute(
            "INSERT INTO users (username, password_hash, nama, role, anak_nim, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (uname, _hash_password(password), nama_clean, role, nim_clean if role == "orang-tua" else None,
             datetime.now().isoformat(timespec="seconds")),
        )
        conn.commit()
        return True, "Pendaftaran berhasil, silakan masuk dengan akun Anda."
    finally:
        conn.close()


def authenticate_user(username: str, password: str, role: str):
    """Verifikasi login. Mengembalikan (True, dict_user) atau (False, pesan_error)."""
    uname = username.strip().lower()
    if not uname or not password:
        return False, "Username dan password wajib diisi."

    conn = _conn()
    try:
        row = conn.execute(
            "SELECT username, password_hash, nama, role, anak_nim FROM users WHERE username = ?",
            (uname,),
        ).fetchone()
    finally:
        conn.close()

    if row is None or not _verify_password(password, row["password_hash"]):
        return False, "Username atau password salah. Pastikan Anda sudah memiliki akun."

    if row["role"] != role:
        role_label = row["role"].replace("-", " ").title()
        return False, f"Akun ini terdaftar sebagai {role_label}, bukan {role.replace('-', ' ').title()}."

    return True, {
        "username": row["username"],
        "nama": row["nama"],
        "role": row["role"],
        "anak_nim": row["anak_nim"],
        "inisial": get_initials(row["nama"]),
    }
