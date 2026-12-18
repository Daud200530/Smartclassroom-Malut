import streamlit as st
from components.ui import header, html, grid, stat_card
from services.absensi_db import DB_PATH, db_tersedia, daftar_mahasiswa, foto_mahasiswa

header("Validasi Wajah", "Tinjau foto wajah yang terdaftar untuk setiap mahasiswa")

if not db_tersedia():
    st.error("Database tidak tersedia. Pastikan backend aktif (`FACE_API_URL`) atau `SMART_DB_PATH` sesuai.")
    st.caption(f"Lokasi DB lokal: {DB_PATH}")
    st.stop()

mhs = daftar_mahasiswa()
if not mhs:
    st.info("Belum ada mahasiswa terdaftar.")
    st.stop()

total_foto = sum(m["jumlah_foto"] for m in mhs)
html(grid(
    3,
    stat_card("Mahasiswa terdaftar", len(mhs), "Memiliki data wajah", "users"),
    stat_card("Total foto", total_foto, "Dataset wajah", "file"),
    stat_card("Rata-rata foto", round(total_foto / len(mhs)), "Per mahasiswa", "cap"),
))

pilihan = st.selectbox(
    "Mahasiswa", mhs,
    format_func=lambda m: f"{m['nama']} ({m['nim']}) - {m['jumlah_foto']} foto",
)
maks = st.slider("Jumlah foto ditampilkan", 6, 30, 12, step=6)

foto = foto_mahasiswa(pilihan["nim"], maks)
if not foto:
    st.warning("Mahasiswa ini belum memiliki foto wajah.")
else:
    st.caption(f"Menampilkan {len(foto)} dari {pilihan['jumlah_foto']} foto, diambil merata dari seluruh dataset.")
    kolom = st.columns(6)
    for i, f in enumerate(foto):
        kolom[i % 6].image(
            f["data_foto"],
            alt=f"Foto wajah terdaftar ke-{i + 1} milik {pilihan['nama']}",
        )

st.caption("Halaman ini hanya menampilkan data. Menambah, menghapus, atau mengubah foto "
           "membutuhkan endpoint dari backend.")
