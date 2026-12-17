import streamlit as st
from components.ui import header, html, grid, stat_card, card, item, badge
from services.kuis import STUDENT_ID, list_quizzes, results_for_student, topic_scores

header("Hasil Kuis", "Hasil kuis Emily Stone · Kelas 11")

hasil = results_for_student(STUDENT_ID)
semua = {q["id"]: q for q in list_quizzes()}
rata = round(sum(r["score"] for r in hasil) / len(hasil)) if hasil else "-"
html(grid(3,
    stat_card("Kuis selesai", len(hasil), "&nbsp;", "clipboard"),
    stat_card("Rata-rata skor", rata, "&nbsp;", "trend"),
    stat_card("Kuis tersedia", len(semua), "dari guru", "file"),
))

if not hasil:
    st.info("Emily belum mengerjakan kuis.")
    st.stop()

def kind(s):
    return "success" if s >= 80 else "warning" if s >= 60 else "danger"

baris = "".join(
    item(semua[r["quiz_id"]]["title"] if r["quiz_id"] in semua else "Kuis dihapus",
         r["time"].replace("T", " "), badge(f"Skor {r['score']}", kind(r["score"]), dot=True))
    for r in hasil)
html(card("Riwayat kuis", baris))

st.subheader("Skor per topik")
for t, s in sorted(topic_scores(STUDENT_ID).items(), key=lambda x: x[1]):
    st.write(f"{t}")
    st.progress(s / 100, text=f"{s}%")