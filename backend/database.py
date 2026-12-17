import sqlite3
import os

# Lokasi database
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_DIR = os.path.join(BASE_DIR, "database")
DATABASE_PATH = os.path.join(DATABASE_DIR, "smart_classroom.db")


def koneksi_database():
    os.makedirs(DATABASE_DIR, exist_ok=True)

    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def buat_tabel():
    conn = koneksi_database()
    cursor = conn.cursor()

    # Tabel mahasiswa
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mahasiswa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nim TEXT UNIQUE NOT NULL,
            nama TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Tabel dataset wajah
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dataset_wajah (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mahasiswa_id INTEGER NOT NULL,
            lokasi_foto TEXT NOT NULL,
            tanggal_upload TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            data_foto BLOB,

            FOREIGN KEY (mahasiswa_id)
            REFERENCES mahasiswa(id)
            ON DELETE CASCADE
        )
    """)

    # Pastikan kolom data_foto tersedia pada database lama
    kolom_dataset = {
        row[1] for row in cursor.execute("PRAGMA table_info(dataset_wajah)").fetchall()
    }
    if "data_foto" not in kolom_dataset:
        cursor.execute("ALTER TABLE dataset_wajah ADD COLUMN data_foto BLOB")

    # Tabel absensi
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS absensi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nim TEXT NOT NULL,
            nama TEXT NOT NULL,
            tanggal DATE NOT NULL,
            waktu TIME NOT NULL,
            status TEXT DEFAULT 'Hadir',

            UNIQUE(nim, tanggal)
        )
    """)

    conn.commit()
    conn.close()

    print("DATABASE BERHASIL DIBUAT!")
    print("TABEL MAHASISWA BERHASIL DIBUAT!")
    print("TABEL DATASET WAJAH BERHASIL DIBUAT!")
    print("TABEL ABSENSI BERHASIL DIBUAT!")


if __name__ == "__main__":
    buat_tabel()
    