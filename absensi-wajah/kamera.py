"""
Pembuka kamera yang lebih tahan error (Windows, macOS, Linux).

Masalah yang diatasi:
- Di Windows, cv2.VideoCapture(0) sering gagal atau lama sekali terbuka.
  Di sini dicoba beberapa backend (DirectShow, Media Foundation) dan
  beberapa nomor kamera (0-3) secara otomatis.
- Kamera kadang "terbuka" tapi tidak mengirim gambar; tiap kamera diuji
  dengan membaca satu frame dulu.

Pemakaian:
    from kamera import buka_kamera
    kamera = buka_kamera()

Nomor kamera bisa dipaksa lewat environment variable, mis.:
    Windows (PowerShell):  $env:KAMERA_INDEX=1; python pengenalan_wajah.py
    Mac/Linux:             KAMERA_INDEX=1 python pengenalan_wajah.py
"""
import os
import platform

import cv2


def _daftar_backend():
    sistem = platform.system()
    if sistem == "Windows":
        return [("DirectShow", cv2.CAP_DSHOW), ("Media Foundation", cv2.CAP_MSMF), ("Otomatis", cv2.CAP_ANY)]
    if sistem == "Darwin":
        return [("AVFoundation", cv2.CAP_AVFOUNDATION), ("Otomatis", cv2.CAP_ANY)]
    return [("V4L2", cv2.CAP_V4L2), ("Otomatis", cv2.CAP_ANY)]


def _daftar_index():
    dipaksa = os.environ.get("KAMERA_INDEX")
    if dipaksa is not None and dipaksa.strip().isdigit():
        return [int(dipaksa)]
    return [0, 1, 2, 3]


def _cetak_bantuan():
    sistem = platform.system()
    print("\nKamera tidak dapat dibuka! Coba langkah berikut:")
    print("1. Tutup aplikasi lain yang memakai kamera (Zoom, Meet, WhatsApp, Camera, browser).")
    if sistem == "Windows":
        print("2. Settings > Privacy & security > Camera:")
        print("   - nyalakan 'Camera access'")
        print("   - nyalakan 'Let apps access your camera'")
        print("   - nyalakan 'Let desktop apps access your camera'")
        print("3. Cek tombol/shortcut kamera di laptop (beberapa ASUS punya tombol F10/penutup kamera).")
        print("4. Device Manager > Cameras: pastikan kamera tidak 'disabled'.")
    elif sistem == "Darwin":
        print("2. System Settings > Privacy & Security > Camera: izinkan Terminal / VS Code,")
        print("   lalu tutup dan buka lagi Terminal / VS Code.")
    else:
        print("2. Pastikan user punya akses ke /dev/video0 (grup 'video').")
    print("5. Kalau punya lebih dari satu kamera, coba paksa nomornya: KAMERA_INDEX=1\n")


def buka_kamera():
    for index in _daftar_index():
        for nama_backend, backend in _daftar_backend():
            kamera = cv2.VideoCapture(index, backend)
            if not kamera.isOpened():
                kamera.release()
                continue

            # Uji baca beberapa frame (frame pertama kadang kosong)
            berhasil = False
            for _ in range(5):
                berhasil, frame = kamera.read()
                if berhasil and frame is not None:
                    break

            if berhasil:
                print(f"Kamera terbuka: nomor {index}, backend {nama_backend}")
                return kamera

            kamera.release()

    _cetak_bantuan()
    raise SystemExit(1)
