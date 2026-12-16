# Cara Menjalankan Absensi Wajah

## 1. Ambil kode terbaru
Di VS Code klik **Sync / Pull**, atau di terminal:
```
git pull
```

## 2. Pasang library (cukup sekali)
Buka terminal di folder `absensi-wajah`:
```
cd absensi-wajah
pip install -r requirements.txt
```
Disarankan Python 3.11 / 3.12.

## 3. Siapkan data wajah (di laptop yang belum punya data)
Data wajah, database, dan file embedding **tidak ikut di GitHub** (data pribadi), jadi tiap laptop perlu membuatnya sendiri:
```
python ambil_dataset.py      # isi NIM & nama, lalu hadapkan wajah ke kamera
python buat_embedding.py     # membuat models/face_embeddings.json
```

## 4. Jalankan pengenalan wajah
```
python pengenalan_wajah.py   # tekan Q untuk keluar
```
Cek kamera saja (tanpa pengenalan): `python deteksi_wajah.py`

## Kalau kamera tidak bisa dibuka
Program sekarang otomatis mencoba beberapa cara membuka kamera (DirectShow / Media Foundation di Windows, AVFoundation di Mac) dan kamera nomor 0–3. Kalau masih gagal:
- Tutup aplikasi lain yang memakai kamera (Zoom, Meet, WhatsApp, Camera).
- **Windows:** Settings → Privacy & security → Camera → nyalakan *Camera access*, *Let apps access your camera*, dan *Let desktop apps access your camera*. Cek juga tombol/penutup kamera di laptop.
- **Mac:** System Settings → Privacy & Security → Camera → izinkan Terminal / VS Code, lalu buka ulang aplikasinya.
- Paksa nomor kamera tertentu:
  - Windows (PowerShell): `$env:KAMERA_INDEX=1; python pengenalan_wajah.py`
  - Mac/Linux: `KAMERA_INDEX=1 python pengenalan_wajah.py`
