import streamlit as st
from html import escape
from components.ui import (header, html, grid, stat_card, card, item, badge,
                           line_chart_svg)
from services.absensi_db import db_tersedia, info_mahasiswa, riwayat_absensi
from services.db import CLASSES, MATERIALS, WEEK_LABELS, fmt_date, get_analytics
from services.kuis import STUDENT_ID as _DEFAULT_SID, list_quizzes, results_for_student, topic_scores

user = st.session_state.get("user") or {}
nama_ortu = escape(str(user.get("nama", "Orang Tua")))
anak_nim = user.get("anak_nim")
mhs = info_mahasiswa(anak_nim) if (anak_nim and db_tersedia()) else None
nama_anak = escape(mhs["nama"]) if mhs else (f"NIM {escape(str(anak_nim))}" if anak_nim else "Anak Anda")
riwayat = riwayat_absensi(anak_nim, limit=100) if (anak_nim and db_tersedia()) else []
hadir = sum(1 for r in riwayat if r["status"] == "Hadir")
persen_hadir = f"{round(hadir / len(riwayat) * 100)}%" if riwayat else "-"

sid = anak_nim if (anak_nim and results_for_student(anak_nim)) else _DEFAULT_SID
semua_kuis = list_quizzes()
active_ids = {q["id"] for q in semua_kuis}
hasil_kuis = [r for r in results_for_student(sid) if r["quiz_id"] in active_ids]
rata_nilai = f"{round(sum(r['score'] for r in hasil_kuis) / len(hasil_kuis))}%" if hasil_kuis else "-"
rata_progres = round(sum(c["progress"] for c in CLASSES) / len(CLASSES)) if CLASSES else 0

header(f"Halo, {nama_ortu}!", f"Memantau perkembangan belajar <b>{nama_anak}</b>")

html(grid(4,
    stat_card("Rata-rata nilai", rata_nilai, f"Dari {len(hasil_kuis)} kuis" if hasil_kuis else "Belum ada kuis", "trend"),
    stat_card("Progres belajar", f"{rata_progres}%", f"{len(CLASSES)} kelas aktif", "check"),
    stat_card("Kuis selesai", str(len(hasil_kuis)), f"Dari {len(semua_kuis)} kuis", "clipboard"),
    stat_card("Kehadiran", persen_hadir, "Dari absensi wajah", "calendar"),
))

weeks, all_topics = get_analytics("all")
chart = line_chart_svg(weeks, WEEK_LABELS)

scores = topic_scores(sid)
if scores:
    topik = []
    for t, s in sorted(scores.items(), key=lambda x: x[1])[:3]:
        if s < 60:
            topik.append((escape(t), f"Skor kuis {s}%", "Kesenjangan kritis", "danger"))
        elif s < 80:
            topik.append((escape(t), f"Skor kuis {s}%", "Perlu ditinjau", "warning"))
        else:
            topik.append((escape(t), f"Skor kuis {s}%", "Kuat", "success"))
else:
    topik = [
        (escape(t), f"Penguasaan rata-rata {s}%", "Perlu ditinjau" if s < 80 else "Kuat",
         "warning" if s < 80 else "success")
        for t, s in all_topics[:3]
    ]
topik_html = "".join(item(t, s, badge(b, k, dot=True)) for t, s, b, k in topik)

terbaru = sorted((m for m in MATERIALS if m.get("shared", True)), key=lambda m: m["updated"], reverse=True)
if terbaru:
    m0 = terbaru[0]
    aktivitas = item(f"Materi terbaru: “{escape(m0['title'])}”",
                     f"{escape(m0['course'])} · {fmt_date(m0['updated'])}", flat=True)
else:
    aktivitas = item("Belum ada aktivitas terbaru", "", flat=True)

html(grid(2,
    card("Perkembangan nilai", chart, "4 minggu terakhir", right_muted=True),
    card("Topik yang perlu diperhatikan", topik_html, "Lihat semua ›")
    + "<div style='height:20px'></div>"
    + card("Aktivitas terbaru", aktivitas, "Lihat semua ›"),
))