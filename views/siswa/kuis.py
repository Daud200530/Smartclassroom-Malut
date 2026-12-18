import streamlit as st
from datetime import date
from components.ui import header, html, card, item, badge
from services.db import CLASSES, class_name
from services.kuis import STUDENT_ID as _DEFAULT_SID, list_quizzes, get_result, submit

STUDENT_ID = (st.session_state.get("user") or {}).get("username") or _DEFAULT_SID

header("Kuis", "Kerjakan kuis dari gurumu.")
kelas_pilihan = st.selectbox(
    "Pilih Mata Pelajaran",
    CLASSES,
    format_func=lambda c: c["name"],
    key="siswa_kuis_kelas",
)
KELAS = kelas_pilihan["id"]

kuis = list_quizzes(KELAS)
if not kuis:
    st.info(f"Belum ada kuis untuk {kelas_pilihan['name']}.")
    st.stop()

def label(q):
    r = get_result(q["id"], STUDENT_ID)
    return f"{q['title']} · " + (f"selesai ({r['score']})" if r else f"tenggat {q.get('due', '-')}")

q = st.selectbox("Pilih kuis", kuis, format_func=label)
hasil = get_result(q["id"], STUDENT_ID)

if hasil:
    st.success(f"Skor kamu: {hasil['score']}")
    for i, (s, a) in enumerate(zip(q["questions"], hasil["answers"]), 1):
        benar = a == s["answer"]
        with st.container(border=True):
            st.markdown(f"**{i}. {s['q']}**")
            st.write(f"Jawabanmu: {s['options'][a]}")
            if not benar:
                st.write(f"Jawaban benar: {s['options'][s['answer']]}")
            html(badge("Benar" if benar else "Salah", "success" if benar else "danger", dot=True))
    st.info("Lihat saran belajar di menu Rekomendasi.")
else:
    if q.get("due") and date.fromisoformat(q["due"]) < date.today():
        st.warning("Tenggat kuis ini sudah lewat, tapi kamu masih bisa mengerjakannya.")
    with st.form(f"kuis_{q['id']}"):
        jawab = []
        for i, s in enumerate(q["questions"], 1):
            jawab.append(st.radio(f"{i}. {s['q']}", range(4), index=None,
                                  format_func=lambda x, s=s: f"{'ABCD'[x]}. {s['options'][x]}",
                                  key=f"r_{q['id']}_{i}"))
        kirim = st.form_submit_button("Kumpulkan", type="primary")
    if kirim:
        if any(j is None for j in jawab):
            st.error("Jawab semua soal dulu.")
        else:
            submit(q, STUDENT_ID, jawab)
            st.rerun()