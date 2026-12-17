import streamlit as st
import pandas as pd
from components.ui import header
from services.db import (MATERIALS, MATERIAL_TYPES, COURSE_OPTIONS,
                         fmt_date, fmt_size)

header("Materi", "Kelola materi pembelajaran. Hanya PDF yang diproses AI.")

@st.dialog("Unggah materi")
def unggah():
    st.text_input("Judul materi")
    c1, c2 = st.columns(2)
    c1.selectbox("Jenis", MATERIAL_TYPES)
    c2.selectbox("Kelas", COURSE_OPTIONS)
    st.file_uploader("File", type=["pdf", "docx", "pptx", "mp4"])
    if st.button("Simpan", type="primary"):
        # TODO: simpan file dan data ke database
        st.rerun()

t1, t2, t3, t4 = st.columns([3, 2, 2, 1.5])
q = t1.text_input("Cari", placeholder="Cari materi", label_visibility="collapsed")
kelas = t2.selectbox("Kelas", COURSE_OPTIONS, label_visibility="collapsed")
jenis = t3.selectbox("Jenis", ["Semua jenis"] + MATERIAL_TYPES, label_visibility="collapsed")
if t4.button("+ Unggah", type="primary", width="stretch"):
    unggah()

rows = [
    m for m in MATERIALS
    if q.lower() in m["title"].lower()
    and (kelas == "Semua kelas" or m["course"] == kelas)
    and (jenis == "Semua jenis" or m["type"] == jenis)
]
df = pd.DataFrame([{
    "Judul": m["title"], "Info": m["meta"], "Jenis": m["type"], "Kelas": m["course"],
    "Diperbarui": fmt_date(m["updated"]), "Ukuran": fmt_size(m["sizeMB"]),
    "Dibagikan": m["shared"],
    "AI": "Siap" if m["ai"] == "siap" else "Tidak diproses",
    "Perlu ditinjau": m["needsReview"],
} for m in rows])
st.dataframe(df, width="stretch", hide_index=True, alt="Daftar materi pembelajaran")
st.caption(f"{len(rows)} materi")