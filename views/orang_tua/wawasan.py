import streamlit as st
from components.ui import header

header("Wawasan", "Tips mendampingi anak belajar")

tips = [
    ("Jadwal belajar rutin", "Tetapkan jam belajar yang sama setiap hari agar anak terbiasa."),
    ("Apresiasi usaha", "Puji proses belajarnya, bukan hanya nilai akhirnya."),
    ("Batasi gawai", "Atur waktu layar supaya fokus belajar tidak terganggu."),
]
for judul, isi in tips:
    with st.expander(judul, expanded=True):
        st.write(isi)