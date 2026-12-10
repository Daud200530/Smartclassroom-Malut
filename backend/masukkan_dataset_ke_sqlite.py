
import sqlite3
from pathlib import Path
from database import koneksi_database

BASE_DIR = Path(__file__).resolve().parent
FOLDER_DATASET = BASE_DIR / "dataset"

EXTENSI_FOTO = {".jpg", ".jpeg", ".png"}

conn = koneksi_database()
cur = conn.cursor()

jumlah_update = 0
jumlah_baru = 0
jumlah_sudah_ada = 0
jumlah_dilewati = 0

try:
    for folder_mahasiswa in FOLDER_DATASET.iterdir():

        if not folder_mahasiswa.is_dir():
            continue

        nama_folder = folder_mahasiswa.name.strip()

        # 1. Cari mahasiswa berdasarkan NIM terlebih dahulu
        cur.execute("""
            SELECT id, nim, nama
            FROM mahasiswa
            WHERE nim = ?
        """, (nama_folder,))

        mahasiswa = cur.fetchall()

        # 2. Jika NIM tidak ditemukan, cari berdasarkan nama
        if not mahasiswa:
            cur.execute("""
                SELECT id, nim, nama
                FROM mahasiswa
                WHERE LOWER(TRIM(nama)) = LOWER(TRIM(?))
            """, (nama_folder,))

            mahasiswa = cur.fetchall()

        if len(mahasiswa) == 0:
            print("Mahasiswa tidak ditemukan:", nama_folder)
            jumlah_dilewati += 1
            continue

        if len(mahasiswa) > 1:
            print("Data mahasiswa masih ambigu:", nama_folder)
            print("Data yang cocok:", mahasiswa)
            jumlah_dilewati += 1
            continue

        mahasiswa_id, nim, nama = mahasiswa[0]

        print(f"\nMemproses: {nama} ({nim})")

        # Ambil foto yang sudah tersimpan di SQLite
        cur.execute("""
            SELECT id, lokasi_foto, data_foto
            FROM dataset_wajah
            WHERE mahasiswa_id = ?
        """, (mahasiswa_id,))

        data_database = cur.fetchall()

        for file_foto in folder_mahasiswa.rglob("*"):

            if not file_foto.is_file():
                continue

            if file_foto.suffix.lower() not in EXTENSI_FOTO:
                continue

            lokasi_foto = str(file_foto.resolve())
            nama_file = file_foto.name.lower()
            isi_foto = file_foto.read_bytes()

            # Cocokkan berdasarkan path lengkap
            data_lama = next(
                (
                    row for row in data_database
                    if str(Path(row[1]).resolve()).lower()
                    == lokasi_foto.lower()
                ),
                None
            )

            # Jika path berbeda, cocokkan berdasarkan nama file
            if data_lama is None:
                data_lama = next(
                    (
                        row for row in data_database
                        if Path(row[1]).name.lower() == nama_file
                    ),
                    None
                )

            if data_lama is not None:

                id_dataset = data_lama[0]
                foto_lama = data_lama[2]

                if foto_lama is None or len(foto_lama) == 0:

                    cur.execute("""
                        UPDATE dataset_wajah
                        SET lokasi_foto = ?,
                            data_foto = ?
                        WHERE id = ?
                    """, (
                        lokasi_foto,
                        sqlite3.Binary(isi_foto),
                        id_dataset
                    ))

                    jumlah_update += 1
                    print("BLOB diperbaiki:", nama_file)

                else:

                    if str(data_lama[1]).lower() != lokasi_foto.lower():
                        cur.execute("""
                            UPDATE dataset_wajah
                            SET lokasi_foto = ?
                            WHERE id = ?
                        """, (lokasi_foto, id_dataset))

                    jumlah_sudah_ada += 1

            else:

                cur.execute("""
                    INSERT INTO dataset_wajah
                    (mahasiswa_id, lokasi_foto, data_foto)
                    VALUES (?, ?, ?)
                """, (
                    mahasiswa_id,
                    lokasi_foto,
                    sqlite3.Binary(isi_foto)
                ))

                jumlah_baru += 1
                print("Foto baru:", nama_file)

    conn.commit()

except Exception as error:
    conn.rollback()
    print("\nTerjadi kesalahan. Perubahan dibatalkan.")
    print(error)

finally:
    conn.close()

print("\n=== HASIL PEMASUKAN DATASET ===")
print("BLOB/path diperbarui:", jumlah_update)
print("Foto baru:", jumlah_baru)
print("Foto sudah lengkap:", jumlah_sudah_ada)
print("Data dilewati:", jumlah_dilewati)
