import streamlit as st
from components.ui import header, html, card, item, badge
from services.kuis import (topic_scores, rekomendasi_rule, ai_rekomendasi,
                           ai_tersedia)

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
    if not ai_tersedia():
        st.caption("Saran AI aktif setelah ANTHROPIC_API_KEY dipasang. "
                   "Sementara, gunakan rekomendasi otomatis di atas.")
        return

    kunci = f"ai_{untuk}_{sid}"
    if st.button("Buat saran dengan AI", type="primary"):
        with st.spinner("AI sedang menyusun saran..."):
            st.session_state[kunci] = ai_rekomendasi(sid, nama, untuk)
    if st.session_state.get(kunci):
        with st.container(border=True):
            st.markdown(st.session_state[kunci])