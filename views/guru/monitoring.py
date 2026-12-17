import streamlit as st
import pandas as pd
from components.ui import header, badge
from services.db import (CLASSES, STUDENTS, WEEK_LABELS, RISK_ORDER, RISK_LABEL,
                         get_analytics, class_name)

header("Monitoring", "Pantau perkembangan dan kesenjangan belajar siswa.")

opsi = ["all"] + [c["id"] for c in CLASSES]
awal = st.session_state.get("monitor_kelas", "all")
pilih = st.selectbox(
    "Kelas", opsi, index=opsi.index(awal) if awal in opsi else 0,
    format_func=lambda x: "Semua kelas" if x == "all" else class_name(x),
)
st.session_state.monitor_kelas = pilih

weeks, topics = get_analytics(pilih)

c1, c2 = st.columns(2)
with c1, st.container(border=True):
    st.subheader("Rata-rata nilai per minggu")
    st.line_chart(pd.DataFrame({"Nilai": weeks}, index=WEEK_LABELS), color="#4f46e5",
                  alt="Tren rata-rata nilai siswa per minggu")
with c2, st.container(border=True):
    st.subheader("Topik (terlemah di atas)")
    st.dataframe(
        pd.DataFrame(topics, columns=["Topik", "Skor"]),
        column_config={"Skor": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%d")},
        hide_index=True, width="stretch",
        alt="Daftar penguasaan topik siswa dari terlemah hingga tertinggi",
    )

st.subheader("Siswa yang perlu perhatian")
daftar = [s for s in STUDENTS if pilih == "all" or s["classId"] == pilih]
daftar.sort(key=lambda s: RISK_ORDER[s["risk"]])
if not daftar:
    st.info("Tidak ada siswa berisiko di kelas ini.")
for s in daftar:
    kind = {"high": "danger", "medium": "warning", "low": "success"}[s["risk"]]
    with st.container(border=True):
        a, b, c = st.columns([2, 3, 1])
        a.markdown(f"**{s['name']}**  \n<span class='muted'>{class_name(s['classId'])}</span>", unsafe_allow_html=True)
        b.write(s["gap"])
        c.markdown(badge(RISK_LABEL[s["risk"]], kind), unsafe_allow_html=True)