import hashlib
from html import escape
import pandas as pd
import streamlit as st
from components.ui import header, html, badge
from services.face_api import health, backend_siap, recognize
from services.absensi_db import db_tersedia, riwayat_absensi

header("Absensi", "Absen hari ini dengan pengenalan wajah")

# --- Status backend ---
info = health()
if not backend_siap(info):
    st.error(
        "Layanan pengenalan wajah belum aktif. "
        "Jalankan backend dari folder `backend` (`python api.py`), lalu muat ulang halaman."
    )
    if info and info.get("error"):
        st.caption(f"Detail: {info['error']}")
    st.stop()

# --- Ambil foto ---
foto = st.camera_input("Arahkan wajah ke kamera, lalu ambil foto")

if foto is None:
    st.info("Pastikan wajah terlihat jelas dan pencahayaan cukup.")
    st.stop()

# Cegah foto yang sama dikirim ulang setiap Streamlit rerun
data_foto = foto.getvalue()
kunci = hashlib.md5(data_foto).hexdigest()
if st.session_state.get("absen_kunci") != kunci:
    with st.spinner("Mengenali wajah..."):
        st.session_state["absen_hasil"] = recognize(data_foto)
    st.session_state["absen_kunci"] = kunci

hasil = st.session_state["absen_hasil"]
status = hasil.get("status")

# --- Tampilkan hasil ---
if status == "dikenali":
    sudah = hasil.get("absensi") == "sudah_absen"
    with st.container(border=True):
        html(
            f"<div class='t' style='font-size:18px'>{escape(str(hasil.get('nama', '-')))}</div>"
            f"<div class='s'>NIM {escape(str(hasil.get('nim', '-')))}</div>"
        )
        html(
            badge("Sudah absen hari ini" if sudah else "Absen tercatat",
                  "warning" if sudah else "success", dot=True)
        )
        st.write(f"{hasil.get('tanggal', '-')} · {hasil.get('waktu', '-')} · {hasil.get('status_absensi', '-')}")
    if sudah:
        st.info("Absen kamu hari ini sudah tercatat sebelumnya, tidak dicatat dua kali.")
    else:
        st.success("Absen berhasil dicatat.")

    # Riwayat absen untuk NIM yang dikenali (baca langsung dari database)
    if db_tersedia() and hasil.get("nim"):
        riwayat = riwayat_absensi(hasil["nim"], limit=30)
        if riwayat:
            with st.expander("Riwayat absensi"):
                st.dataframe(
                    pd.DataFrame(riwayat)[["tanggal", "waktu", "status"]]
                    .rename(columns={"tanggal": "Tanggal", "waktu": "Waktu", "status": "Status"}),
                    hide_index=True, width="stretch",
                    alt="Tabel riwayat absensi wajah siswa",
                )
elif status == "tidak_dikenali":
    pesan = str(hasil.get("pesan", "Wajah tidak dikenali")).rstrip(". ")
    st.warning(f"{pesan}. Coba ambil foto lagi dari posisi lebih terang, wajah menghadap lurus ke kamera.")
    jarak = hasil.get("distance")
    batas = hasil.get("threshold", 0.40)
    if isinstance(jarak, (int, float)):
        st.caption(f"Jarak ke wajah terdekat: {jarak:.3f} (dikenali jika {batas:.3f} atau lebih kecil).")
else:
    st.error(hasil.get("pesan", "Terjadi kesalahan saat memproses foto."))
    st.button("Kirim ulang foto ini", on_click=lambda: st.session_state.pop("absen_kunci", None))
