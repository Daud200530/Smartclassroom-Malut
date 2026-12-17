import streamlit as st
from components.ui import header, metric_row
from services.db import get_nilai_trend

header("Progres", "Perkembangan belajarmu")

df = get_nilai_trend()
metric_row([
    ("Nilai Terakhir", int(df["Nilai"].iloc[-1])),
    ("Materi Selesai", "12 / 15"),
])
st.progress(0.8, text="Target semester: 80%")
st.line_chart(df, alt="Grafik perkembangan nilai siswa per minggu")