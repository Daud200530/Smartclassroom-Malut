import streamlit as st
from components.ui import header, html, card, item, badge
from services.kuis import (topic_scores, rekomendasi_rule, ai_rekomendasi,
                           summarize_materi)
from services.db import MATERIALS, find_material_for_topic, get_material_text

def tampil(sid, nama, untuk):
    sub = ("Saran belajar dari hasil kuis kamu" if untuk == "siswa"
           else f"Saran mendampingi {nama} berdasarkan hasil kuis")
    header("Rekomendasi", sub)

    scores = topic_scores(sid)
    if not scores:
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

    topik_terlemah, skor_terlemah = min(scores.items(), key=lambda x: x[1])
    materi_disarankan = find_material_for_topic(topik_terlemah)
    opsi_materi = [f"{m['title']} ({m['course']})" for m in MATERIALS]
    default_idx = 0
    if materi_disarankan:
        label_saran = f"{materi_disarankan['title']} ({materi_disarankan['course']})"
        if label_saran in opsi_materi:
            default_idx = opsi_materi.index(label_saran)
        st.info(
            f"Karena skor topik **{topik_terlemah}** masih **{skor_terlemah}%**, "
            f"materi yang disarankan untuk dipelajari ulang adalah **{materi_disarankan['title']}** ({materi_disarankan['meta']})."
        )

    pilihan = st.selectbox(
        "Pilih materi yang ingin diringkas AI",
        opsi_materi,
        index=default_idx,
        key=f"sum_pilih_{untuk}_{sid}",
    )
    m_obj = next((m for m in MATERIALS if f"{m['title']} ({m['course']})" == pilihan), None)
    teks_materi = get_material_text(m_obj) if m_obj else ""

    if teks_materi:
        with st.expander("Lihat isi materi lengkap", expanded=False):
            st.text(teks_materi)

    kunci_sum = f"sum_hasil_{untuk}_{sid}"
    if st.button("Ringkas dengan AI", type="primary", key=f"sum_btn_{untuk}_{sid}"):
        with st.spinner("AI sedang meringkas materi..."):
            st.session_state[kunci_sum] = summarize_materi(pilihan, teks_materi)
    if st.session_state.get(kunci_sum):
        with st.container(border=True):
            st.markdown(st.session_state[kunci_sum])