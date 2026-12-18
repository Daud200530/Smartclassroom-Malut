import pandas as pd
import streamlit as st
from components.ui import header, metric_row
from services.db import CLASSES, WEEK_LABELS, get_analytics
from services.kuis import STUDENT_ID as _DEFAULT_SID, list_quizzes, results_for_student

header("Progres", "Perkembangan belajarmu")

sid = (st.session_state.get("user") or {}).get("username") or _DEFAULT_SID
semua_kuis = list_quizzes()
active_ids = {q["id"] for q in semua_kuis}
hasil = [r for r in results_for_student(sid) if r["quiz_id"] in active_ids]

rata_nilai = round(sum(r["score"] for r in hasil) / len(hasil)) if hasil else 0
rata_progres = round(sum(c["progress"] for c in CLASSES) / len(CLASSES)) if CLASSES else 0

metric_row([
    ("Rata-rata Kuis", f"{rata_nilai}%" if hasil else "-"),
    ("Kuis Selesai", f"{len(hasil)} / {len(semua_kuis)}"),
])
st.progress(rata_progres / 100, text=f"Progres belajar seluruh kelas: {rata_progres}%")

weeks, _ = get_analytics("all")
df = pd.DataFrame({"Nilai": weeks}, index=WEEK_LABELS)
st.line_chart(df, alt="Grafik perkembangan nilai siswa per minggu")