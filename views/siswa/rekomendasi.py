import streamlit as st
from components.rekom import tampil
from services.kuis import STUDENT_ID as _DEFAULT_SID

user = st.session_state.get("user") or {}
sid = user.get("username") or _DEFAULT_SID
nama = user.get("nama") or "Siswa"
tampil(sid, nama, "siswa")