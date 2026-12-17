import streamlit as st
from datetime import date
from components.ui import header, html, grid, stat_card, card, item, badge, tanggal_id
from services.db import class_name
from services.absensi import ROSTER, CHILD_ID, get_day, child_records

header("Absensi", "Kehadiran Emily Stone · Kelas 11")

KIND = {"Hadir": "success", "Izin": "warning", "Sakit": "warning", "Alpha": "danger"}

@st.fragment(run_every=10)
def status_hari_ini():
    today = date.today()
    rows = ""
    for kelas, roster in ROSTER.items():
        if not any(s["id"] == CHILD_ID for s in roster):
            continue
        rec = get_day(kelas, today.isoformat()).get(CHILD_ID)
        if rec is None:
            judul, sub, b = "Belum dicatat", "Guru belum mencatat kehadiran hari ini", badge("Belum dicatat", "muted", dot=True)
        elif rec["s"] == "Hadir":
            judul, sub, b = "Emily masuk hari ini", f"Tercatat hadir pukul {rec['t']}", badge("Masuk", "success", dot=True)
        elif rec["s"] == "Alpha":
            judul, sub, b = "Emily tidak masuk", f"Alpha, tanpa keterangan · dicatat {rec['t']}", badge("Tidak masuk", "danger", dot=True)
        else:
            judul, sub, b = "Emily tidak masuk", f"{rec['s']} · dicatat {rec['t']}", badge(rec["s"], "warning", dot=True)
        rows += item(judul, f"{class_name(kelas)} · {sub}", b)
    html(card("Status hari ini", f"<div class='muted sm' style='margin-top:-6px'>{tanggal_id(today)}</div>{rows}",
              "Diperbarui otomatis", right_muted=True))

status_hari_ini()

riwayat = child_records()
hadir = sum(1 for r in riwayat if r[2] == "Hadir")
izin = sum(1 for r in riwayat if r[2] in ("Izin", "Sakit"))
alpha = sum(1 for r in riwayat if r[2] == "Alpha")
persen = f"{round(hadir / len(riwayat) * 100)}%" if riwayat else "-"

html("<div style='height:20px'></div>")
html(grid(4,
    stat_card("Kehadiran", persen, f"dari {len(riwayat)} hari tercatat", "calendar"),
    stat_card("Hadir", hadir, "&nbsp;", "check"),
    stat_card("Izin / sakit", izin, "&nbsp;", "file"),
    stat_card("Alpha", alpha, "&nbsp;", "clock"),
))

if riwayat:
    isi = "".join(
        item(tanggal_id(date.fromisoformat(t)), f"{class_name(k)} · pukul {jam}",
             badge(s, KIND[s], dot=True), flat=True)
        for t, k, s, jam in riwayat[:30])
else:
    isi = "<div class='muted'>Belum ada riwayat absensi.</div>"
html(card("Riwayat absensi", isi, "30 catatan terakhir", right_muted=True))