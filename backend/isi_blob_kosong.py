
import sqlite3
from pathlib import Path
from database import koneksi_database

conn = koneksi_database()
cursor = conn.cursor()

cursor.execute("""
    SELECT id, lokasi_foto
    FROM dataset_wajah
    WHERE data_foto IS NULL
""")

data_kosong = cursor.fetchall()

berhasil = 0
gagal = 0

for id_dataset, lokasi_foto in data_kosong:
    file_foto = Path(lokasi_foto)

    if not file_foto.exists():
        print("Foto tidak ditemukan:", lokasi_foto)
        gagal += 1
        continue

    try:
        isi_foto = file_foto.read_bytes()

        cursor.execute("""
            UPDATE dataset_wajah
            SET data_foto = ?
            WHERE id = ?
        """, (sqlite3.Binary(isi_foto), id_dataset))

        berhasil += 1
        print("BLOB berhasil diisi:", file_foto.name)

    except Exception as error:
        print("Gagal:", file_foto.name, error)
        gagal += 1

conn.commit()
conn.close()

print("\n=== HASIL ===")
print("Berhasil diisi:", berhasil)
print("Gagal:", gagal)
