import streamlit as st
from components.ui import header
from services.db import get_materi

header("Belajar", "Pilih materi yang ingin dipelajari")

materi = get_materi()
pilihan = st.selectbox("Materi", materi["Judul"])
baris = materi[materi["Judul"] == pilihan].iloc[0]

with st.container(border=True):
    st.subheader(baris["Judul"])
    st.caption(f"{baris['Mapel']} | Kelas {baris['Kelas']} | {baris['Tanggal']}")
    st.write("Isi materi akan ditampilkan di sini (teks, video, atau PDF).")

if st.button("Tandai Selesai"):
    # TODO: simpan progres ke database
    st.success("Materi ditandai selesai.")