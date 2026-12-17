import json
import re
import shutil
from datetime import datetime
from pathlib import Path

import streamlit as st
from components.ui import header

TARGET = 30  # jumlah foto, ubah kalau mau lebih sedikit
BASE = Path(__file__).resolve().parent.parent / "data"
INDEX = BASE / "wajah.json"

PETUNJUK = [
    (10, "Hadap lurus ke kamera"),
    (20, "Tengok sedikit ke kiri dan kanan, naik dan turun"),
    (30, "Ganti ekspresi: senyum, netral"),
]

def muat():
    try:
        return json.loads(INDEX.read_text(encoding="utf-8"))
    except Exception:
        return {}

def _tulis(idx):
    INDEX.parent.mkdir(exist_ok=True)
    INDEX.write_text(json.dumps(idx, ensure_ascii=False, indent=2), encoding="utf-8")

def simpan(nim, nama, fotos):
    folder = BASE / "wajah" / nim
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for i, data in enumerate(fotos, 1):
        (folder / f"{i:02d}.jpg").write_bytes(data)
    idx = muat()
    idx[nim] = {"nama": nama, "foto": len(fotos), "status": "menunggu", "catatan": "",
                "waktu": datetime.now().isoformat(timespec="seconds")}
    _tulis(idx)

def set_status(nim, status, catatan=""):
    idx = muat()
    if nim in idx:
        idx[nim]["status"] = status
        idx[nim]["catatan"] = catatan
        idx[nim]["divalidasi"] = datetime.now().isoformat(timespec="seconds")
        _tulis(idx)

def daftar_foto(nim):
    return sorted((BASE / "wajah" / nim).glob("*.jpg"))

def sudah_disetujui(nim):
    return muat().get(nim, {}).get("status") == "disetujui"

def _petunjuk(n):
    for batas, teks in PETUNJUK:
        if n < batas:
            return teks
    return PETUNJUK[-1][1]

def halaman_siswa(prefix="siswa"):
    k_foto, k_cam = f"{prefix}_fotos", f"{prefix}_cam"
    st.session_state.setdefault(k_foto, [])
    st.session_state.setdefault(k_cam, 0)

    def ulangi():
        st.session_state[k_foto] = []
        st.session_state[k_cam] += 1

    header("Registrasi Wajah Siswa",
           "Lengkapi identitas dan lakukan perekaman wajah. Setelah itu menunggu validasi guru.")

    with st.container(border=True):
        nim = st.text_input("NIM Siswa", placeholder="Contoh: 2021010001",
                            key=f"{prefix}_nim").strip()
        nama = st.text_input("Nama Siswa", placeholder="Nama lengkap",
                             key=f"{prefix}_nama").strip()

    nim_aman = re.sub(r"[^A-Za-z0-9_-]", "", nim)
    siap = bool(nim_aman) and bool(nama)
    if nim and nim != nim_aman:
        st.warning("NIM hanya boleh berisi huruf, angka, atau tanda hubung.")
        siap = False

    lama = muat().get(nim_aman) if nim_aman else None
    if lama:
        s = lama["status"]
        if s == "menunggu":
            st.info("Registrasi wajah NIM ini sedang menunggu validasi guru.")
        elif s == "disetujui":
            st.success("Wajah sudah divalidasi guru. Absensi otomatis aktif.")
        else:
            st.error(f"Registrasi ditolak guru: {lama.get('catatan') or 'tanpa keterangan'}. "
                     "Silakan rekam ulang.")
        if s != "ditolak":
            st.caption("Merekam ulang akan mengganti foto lama dan memulai validasi dari awal.")

    with st.container(border=True):
        st.subheader("Perekaman wajah")
        jumlah = len(st.session_state[k_foto])

        if not siap:
            st.info("Isi NIM dan nama terlebih dahulu untuk membuka kamera.")
        elif jumlah < TARGET:
            st.info(_petunjuk(jumlah))
            foto = st.camera_input("Area kamera", key=f"{k_cam}_{st.session_state[k_cam]}",
                                   label_visibility="collapsed")
            if foto is not None:
                st.session_state[k_foto].append(foto.getvalue())
                st.session_state[k_cam] += 1
                st.rerun()
            st.caption("Posisikan wajah di tengah kamera, lalu klik Take Photo. "
                       "Foto langsung tersimpan dan kamera siap untuk foto berikutnya.")
        else:
            st.success("Semua foto sudah terekam. Klik Kirim untuk divalidasi.")

        st.progress(jumlah / TARGET, text=f"{jumlah} / {TARGET} foto")

        b1, b2 = st.columns(2)
        b1.button("Ulangi perekaman", on_click=ulangi, width="stretch",
                  disabled=jumlah == 0, key=f"{prefix}_ulang")
        if b2.button("Kirim untuk validasi", type="primary", width="stretch",
                     disabled=not (siap and jumlah >= TARGET), key=f"{prefix}_kirim"):
            simpan(nim_aman, nama, st.session_state[k_foto])
            st.session_state[k_foto] = []
            st.session_state[k_cam] += 1
            st.success(f"Registrasi {nama} ({nim_aman}) terkirim. Menunggu validasi guru.")