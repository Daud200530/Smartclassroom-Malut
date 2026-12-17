import streamlit as st
from components.ui import header, metric_row
from services.db import get_nilai_trend

header("Perkembangan", "Perkembangan nilai anak")

df = get_nilai_trend()
metric_row([
    ("Nilai Terakhir", int(df["Nilai"].iloc[-1])),
    ("Rata-rata", f"{df['Nilai'].mean():.0f}"),
    ("Kenaikan", f"+{int(df['Nilai'].iloc[-1] - df['Nilai'].iloc[0])}"),
])
st.line_chart(df, alt="Grafik perkembangan nilai anak per minggu")