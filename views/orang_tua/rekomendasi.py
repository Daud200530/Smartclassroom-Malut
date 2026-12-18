import streamlit as st
from components.rekom import tampil
from services.absensi_db import db_tersedia, info_mahasiswa
from services.kuis import STUDENT_ID as _DEFAULT_SID, topic_scores

user = st.session_state.get("user") or {}
anak_nim = user.get("anak_nim")
mhs = info_mahasiswa(anak_nim) if (anak_nim and db_tersedia()) else None
nama_anak = mhs["nama"] if mhs else (f"NIM {anak_nim}" if anak_nim else "Emily")
sid = anak_nim if (anak_nim and topic_scores(anak_nim)) else _DEFAULT_SID

tampil(sid, nama_anak, "orang-tua")
