import streamlit as st
import pandas as pd
from datetime import date, timedelta
from components.ui import header
from services.db import CLASSES
from services.absensi import ROSTER
from services.kuis import list_quizzes, add_quiz, delete_quiz, results_for_quiz

header("Kuis", "Buat kuis untuk siswa dan pantau hasilnya.")

nama_kelas = {c["name"]: c["id"] for c in CLASSES}
pilih = st.selectbox("Kelas", list(nama_kelas))
kelas = nama_kelas[pilih]

tab_buat, tab_hasil = st.tabs(["Buat kuis", "Daftar & hasil"])

with tab_buat:
    n = st.number_input("Jumlah soal", 1, 10, 3, key="n_soal")
    with st.form("form_kuis"):
        judul = st.text_input("Judul kuis", placeholder="Contoh: Kuis Genetic Transcription")
        tenggat = st.date_input("Tenggat", date.today() + timedelta(days=7))
        soal = []
        for i in range(int(n)):
            with st.container(border=True):
                st.markdown(f"**Soal {i + 1}**")
                q = st.text_area("Pertanyaan", key=f"q{i}")
                topik = st.text_input("Topik", key=f"t{i}",
                                      placeholder="Contoh: Punnett Square Probability")
                a, b = st.columns(2)
                opsi = [a.text_input("A", key=f"a{i}"), b.text_input("B", key=f"b{i}"),
                        a.text_input("C", key=f"c{i}"), b.text_input("D", key=f"d{i}")]
                benar = st.radio("Jawaban benar", ["A", "B", "C", "D"], horizontal=True, key=f"k{i}")
                soal.append({"q": q, "options": opsi, "answer": "ABCD".index(benar),
                             "topic": topik.strip()})
        kirim = st.form_submit_button("Berikan ke siswa", type="primary")

    if kirim:
        lengkap = judul.strip() and all(s["q"].strip() and all(o.strip() for o in s["options"])
                                        and s["topic"] for s in soal)
        if not lengkap:
            st.error("Judul, semua pertanyaan, pilihan A-D, dan topik wajib diisi.")
        else:
            add_quiz(kelas, judul.strip(), tenggat.isoformat(), soal)
            st.success(f"Kuis diberikan ke kelas {pilih}. Siswa bisa langsung mengerjakannya.")

with tab_hasil:
    kuis = list_quizzes(kelas)
    roster = ROSTER.get(kelas, [])
    if not kuis:
        st.info("Belum ada kuis untuk kelas ini.")
    for q in kuis:
        hasil = {r["student_id"]: r for r in results_for_quiz(q["id"])}
        with st.expander(f"{q['title']} · tenggat {q['due']} · {len(hasil)}/{len(roster)} selesai"):
            if roster:
                baris = [{"Siswa": s["name"],
                          "Skor": hasil[s["id"]]["score"] if s["id"] in hasil else None,
                          "Status": "Selesai" if s["id"] in hasil else "Belum"} for s in roster]
                st.dataframe(pd.DataFrame(baris), hide_index=True, width="stretch",
                             column_config={"Skor": st.column_config.ProgressColumn(
                                 min_value=0, max_value=100, format="%d")},
                             alt=f"Daftar hasil kuis {q['title']}")
            if hasil:
                rata = sum(r["score"] for r in hasil.values()) / len(hasil)
                st.caption(f"Rata-rata kelas: {rata:.0f}")
            if st.button("Hapus kuis", key=f"del_{q['id']}"):
                delete_quiz(q["id"])
                st.rerun()