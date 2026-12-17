import streamlit as st
from components.ui import header, badge, progress_bar
from services.db import CLASSES, SUBJECTS

header("Kelas saya", "Kelola kelas aktif dan pantau progres silabus setiap kelas.")

if "classes" not in st.session_state:
    st.session_state.classes = list(CLASSES)

@st.dialog("Buat kelas baru")
def buat_kelas():
    name = st.text_input("Nama kelas", placeholder="Contoh: Biologi XI-A")
    code = st.text_input("Kode kelas", placeholder="Contoh: BIO-11A")
    c1, c2 = st.columns(2)
    grade = c1.selectbox("Tingkat", [10, 11, 12])
    subject = c2.selectbox("Mata pelajaran", SUBJECTS)
    b1, b2 = st.columns(2)
    if b1.button("Batal", use_container_width=True):
        st.rerun()
    if b2.button("Simpan kelas", type="primary", use_container_width=True):
        if name and code:
            st.session_state.classes.insert(0, {
                "id": f"c{len(st.session_state.classes) + 1}", "name": name,
                "code": code.upper(), "grade": grade, "subject": subject,
                "students": 0, "next": "Belum dijadwalkan", "progress": 0, "lastActive": -1,
            })
            st.rerun()
        else:
            st.warning("Nama dan kode kelas wajib diisi.")

# Toolbar: cari, filter, urutkan, tombol buat
t1, t2, t3, t4 = st.columns([3, 2, 2, 1.5])
q = t1.text_input("Cari", placeholder="Cari nama atau kode kelas", label_visibility="collapsed")
subject = t2.selectbox("Mapel", ["Semua mata pelajaran"] + SUBJECTS, label_visibility="collapsed")
sort = t3.selectbox("Urutkan", ["Terakhir aktif", "Nama A–Z", "Progres tertinggi"], label_visibility="collapsed")
if t4.button("+ Buat kelas", type="primary", use_container_width=True):
    buat_kelas()

items = [
    c for c in st.session_state.classes
    if (subject == "Semua mata pelajaran" or c["subject"] == subject)
    and q.lower() in f"{c['name']} {c['code']}".lower()
]
if sort == "Nama A–Z":
    items.sort(key=lambda c: c["name"])
elif sort == "Progres tertinggi":
    items.sort(key=lambda c: -c["progress"])
else:
    items.sort(key=lambda c: c["lastActive"])

if not items:
    with st.container(border=True):
        st.markdown("**Kelas tidak ditemukan**")
        st.caption("Ubah kata kunci atau filter, atau buat kelas baru.")
else:
    for i in range(0, len(items), 3):
        cols = st.columns(3)
        for col, c in zip(cols, items[i:i + 3]):
            with col, st.container(border=True):
                st.markdown(
                    f"""<div style="height:6px;background:#111845;border-radius:99px;margin-bottom:12px"></div>
                    <div style="font-size:18px;font-weight:600">{c['name']}</div>
                    <div class="muted">Kelas {c['grade']} · {c['code']}</div>
                    <div style="margin:10px 0">{badge(c['subject'])}</div>
                    <div class="muted">{c['students']} siswa</div>
                    <div class="muted">Berikutnya: {c['next']}</div>
                    <div style="display:flex;justify-content:space-between;font-size:12px;margin:14px 0 6px">
                      <span class="muted">Progres silabus</span><b>{c['progress']}%</b></div>
                    {progress_bar(c['progress'])}""",
                    unsafe_allow_html=True,
                )
                b1, b2 = st.columns(2)
                if b1.button("Lihat analitik", key=f"an_{c['id']}", type="tertiary"):
                    st.session_state.monitor_kelas = c["id"]
                    st.switch_page("views/guru/monitoring.py")
                if b2.button("Materi", key=f"mt_{c['id']}", type="tertiary"):
                    st.switch_page("views/guru/materi.py")