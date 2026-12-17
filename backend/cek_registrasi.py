"""Cek isi data wajah backend. Jalankan dari folder backend:  python cek_registrasi.py"""
import json
import os
import sqlite3

DB = os.path.join("database", "smart_classroom.db")
JS = os.path.join("models", "face_embeddings_sqlite.json")

print("Folder kerja :", os.getcwd())
print("Database     :", os.path.abspath(DB), "| ada:", os.path.exists(DB))
print("File embedding:", os.path.abspath(JS), "| ada:", os.path.exists(JS))
if not (os.path.exists(DB) and os.path.exists(JS)):
    raise SystemExit("\nFile tidak ditemukan. Pastikan perintah dijalankan dari folder backend.")

c = sqlite3.connect(f"file:{os.path.abspath(DB).replace(os.sep, '/')}?mode=ro", uri=True)
rows = c.execute(
    "SELECT m.nim, m.nama, m.created_at, COUNT(d.id) FROM mahasiswa m "
    "LEFT JOIN dataset_wajah d ON d.mahasiswa_id = m.id GROUP BY m.id ORDER BY m.id"
).fetchall()
print(f"\nDATABASE: {len(rows)} mahasiswa")
for nim, nama, dibuat, n in rows:
    print(f"  {nim:<14} {nama:<22} foto: {n:<3} dibuat: {dibuat}")

data = json.load(open(JS, encoding="utf-8"))
print(f"\nEMBEDDING (JSON): {len(data)} identitas")
for nim, d in data.items():
    print(f"  {nim:<14} {d.get('nama', '?'):<22} foto: {d.get('jumlah_foto', '?')}  panjang: {len(d.get('embedding', []))}")

nim_db = {r[0] for r in rows}
nim_js = set(data)
print()
if nim_db - nim_js:
    print("Ada di database tapi TIDAK di embedding (tidak akan dikenali):", sorted(nim_db - nim_js))
if nim_js - nim_db:
    print("Ada di embedding tapi tidak di database:", sorted(nim_js - nim_db))
if nim_db == nim_js:
    print("Database dan embedding sinkron.")
