import streamlit as st
from components.ui import header
from services.db import MATERIALS, fmt_date

header("Belajar", "Pilih materi yang ingin dipelajari")

materi = [m for m in MATERIALS if m.get("shared", True)]
pilihan = st.selectbox("Materi", [m["title"] for m in materi])
baris = next(m for m in materi if m["title"] == pilihan)

with st.container(border=True):
    st.subheader(baris["title"])
    st.caption(f"{baris['course']} | {baris['type']} | {baris['meta']} | {fmt_date(baris['updated'])}")
    st.write("Isi materi akan ditampilkan di sini (teks, video, atau PDF).")

if st.button("Tandai Selesai"):
    st.success("Materi ditandai selesai.")