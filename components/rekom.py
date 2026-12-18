import streamlit as st
from components.ui import header, html, card, item, badge
from services.kuis import (topic_scores, rekomendasi_rule, ai_rekomendasi,
                           ai_tersedia, summarize_materi)
from services.db import MATERIALS

def tampil(sid, nama, untuk):
    sub = ("Saran belajar dari hasil kuis kamu" if untuk == "siswa"
           else f"Saran mendampingi {nama} berdasarkan hasil kuis")
    header("Rekomendasi", sub)

    if not topic_scores(sid):
        st.info("Belum ada hasil kuis. Rekomendasi muncul setelah kuis dikerjakan.")
        return

    isi = "".join(item(t, s, badge(lb, k, dot=True)) for t, s, lb, k in rekomendasi_rule(sid))
    html(card("Rekomendasi dari hasil kuis", isi))

    st.subheader("Saran AI")
    kunci = f"ai_{untuk}_{sid}"
    if st.button("Buat saran dengan AI", type="primary"):
        with st.spinner("AI sedang menyusun saran..."):
            st.session_state[kunci] = ai_rekomendasi(sid, nama, untuk)
    if st.session_state.get(kunci):
        with st.container(border=True):
            st.markdown(st.session_state[kunci])

    st.divider()
    st.subheader("Ringkasan Materi oleh AI")
    pilihan = st.selectbox(
        "Pilih materi yang ingin diringkas AI",
        [f"{m['title']} ({m['course']})" for m in MATERIALS],
        key=f"sum_pilih_{untuk}_{sid}",
    )
    m_obj = next((m for m in MATERIALS if f"{m['title']} ({m['course']})" == pilihan), None)
    teks_materi = ""
    if m_obj:
        teks_materi = (
            f"Materi {m_obj['title']} untuk mata pelajaran {m_obj['course']} ({m_obj['meta']}). "
            f"Tipe materi: {m_obj['type']}. Topik ini membahas konsep inti, contoh penerapan, "
            f"dan latihan soal untuk memperkuat pemahaman siswa pada {m_obj['course']}."
        )
    kunci_sum = f"sum_hasil_{untuk}_{sid}"
    if st.button("Ringkas dengan AI", type="primary", key=f"sum_btn_{untuk}_{sid}"):
        with st.spinner("AI sedang meringkas materi..."):
            st.session_state[kunci_sum] = summarize_materi(pilihan, teks_materi)
    if st.session_state.get(kunci_sum):
        with st.container(border=True):
            st.markdown(st.session_state[kunci_sum])