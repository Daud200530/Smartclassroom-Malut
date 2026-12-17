import streamlit as st
from components.ui import header

header("Umpan Balik", "Kirim masukan dan lihat komentar guru")

with st.form("form_umpan"):
    st.selectbox("Untuk", ["Guru Matematika", "Guru IPA", "Wali Kelas"])
    st.slider("Penilaian", 1, 5, 4)
    st.text_area("Pesan")
    if st.form_submit_button("Kirim"):
        # TODO: simpan ke database
        st.success("Umpan balik terkirim.")

st.subheader("Komentar dari Guru")
st.info("Bu Sari: Pertahankan semangat belajarmu, nilai Matematika naik terus.")
st.info("Pak Budi: Coba lebih aktif bertanya di kelas IPA.")