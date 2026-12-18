import streamlit as st
from components.ui import header, badge, progress_bar
from services.db import CLASSES, SUBJECTS

header("Kelas saya", "Daftar kelas yang kamu ikuti semester ini.")

ENROLLED_PROGRESS = {
    "mtk": 82,
    "ipa": 76,
    "bindo": 88,
    "ips": 74,
    "ppkn": 90,
    "bing": 79,
}

kelas_siswa = [
    {**c, "my_progress": ENROLLED_PROGRESS[c["id"]]}
    for c in CLASSES
    if c["id"] in ENROLLED_PROGRESS
]

t1, t2 = st.columns([3, 2])
q = t1.text_input("Cari kelas", placeholder="Cari nama atau kode kelas", label_visibility="collapsed")
mapel = t2.selectbox("Mata pelajaran", ["Semua mata pelajaran"] + SUBJECTS, label_visibility="collapsed")

items = [
    c for c in kelas_siswa
    if (mapel == "Semua mata pelajaran" or c["subject"] == mapel)
    and q.lower() in f"{c['name']} {c['code']}".lower()
]

if not items:
    with st.container(border=True):
        st.markdown("**Kelas tidak ditemukan**")
        st.caption("Ubah kata kunci pencarian atau pilih semua mata pelajaran.")
else:
    for i in range(0, len(items), 2):
        cols = st.columns(2)
        for col, c in zip(cols, items[i:i + 2]):
            with col, st.container(border=True):
                st.markdown(
                    f"""<div style="height:6px;background:#111845;border-radius:99px;margin-bottom:12px"></div>
                    <div style="font-size:18px;font-weight:600">{c['name']}</div>
                    <div class="muted">Kelas {c['grade']} · {c['code']}</div>
                    <div style="margin:10px 0">{badge(c['subject'])}</div>
                    <div class="muted">Jadwal berikutnya: {c['next']}</div>
                    <div style="display:flex;justify-content:space-between;font-size:12px;margin:14px 0 6px">
                      <span class="muted">Progres belajar</span><b>{c['my_progress']}%</b></div>
                    {progress_bar(c['my_progress'])}""",
                    unsafe_allow_html=True,
                )
                b1, b2 = st.columns(2)
                if b1.button("Buka materi", key=f"siswa_mt_{c['id']}", type="tertiary"):
                    st.switch_page("views/siswa/belajar.py")
                if b2.button("Lihat kuis", key=f"siswa_qz_{c['id']}", type="tertiary"):
                    st.switch_page("views/siswa/kuis.py")
