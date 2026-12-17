SMART CLASSROOM - FACE RECOGNITION BACKEND
==========================================

1. ISI PAKET
------------
- api.py
  Backend API untuk pengenalan wajah dan absensi.

- database.py
  Pengelolaan koneksi database SQLite.

- yolo11n-face-smartclassroom.pt
  Model YOLO11 hasil training untuk deteksi wajah.

- models/face_embeddings_sqlite.json
  Data embedding wajah untuk 8 identitas.

- database/smart_classroom.db
  Database mahasiswa dan absensi.

- tes_absensi.py
  Program pengujian API absensi.

- requirements.txt
  Daftar library Python yang diperlukan.


2. PERSIAPAN
------------
Gunakan Python 3.12.

Buka terminal pada folder paket ini, kemudian jalankan:

python -m venv venv

Aktifkan virtual environment:

Windows PowerShell:
.\venv\Scripts\Activate.ps1

Jika PowerShell memblokir aktivasi:

Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

Kemudian jalankan:

pip install -r requirements.txt


3. MENJALANKAN BACKEND
----------------------
Pastikan struktur folder tidak diubah.

Jalankan:

python api.py

Backend berjalan pada:

http://127.0.0.1:5000


4. MEMERIKSA BACKEND
--------------------
Buka terminal baru, kemudian jalankan:

Invoke-RestMethod http://127.0.0.1:5000/api/health

Pastikan backend aktif, model YOLO11 siap,
database terhubung, dan pengenalan identitas siap.


5. PENGUJIAN ABSENSI
--------------------
Pastikan backend sedang berjalan.

Pada terminal kedua, jalankan:

python tes_absensi.py


6. CATATAN
----------
- File .pt merupakan model deteksi wajah YOLO11.
- Pengenalan identitas menggunakan DeepFace Facenet512
  dan data embedding yang sudah disediakan.
- Dataset foto asli tidak disertakan.
- Database dan embedding yang disertakan berisi
  data pengujian kelompok.
- Jangan mengubah nama atau lokasi file model,
  embedding, dan database tanpa menyesuaikan kode.

Paket ini disiapkan untuk integrasi backend
Smart Classroom dengan aplikasi Streamlit.
