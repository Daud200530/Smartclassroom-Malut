import streamlit as st
from html import escape
from components.ui import header, html, grid, stat_card, card, item, prog_row
from services.db import CLASSES, MATERIALS, class_name, fmt_date, get_analytics
from services.kuis import STUDENT_ID as _DEFAULT_SID, list_quizzes, results_for_student, rekomendasi_rule

user = st.session_state.get("user") or {}
nama = escape(str(user.get("nama", "Siswa")))
sid = user.get("username") or _DEFAULT_SID

header(f"Halo, {nama}!", "Lanjutkan belajarmu hari ini.")

classes = st.session_state.get("classes", CLASSES)
semua_kuis = list_quizzes()
active_quiz_ids = {q["id"] for q in semua_kuis}
hasil_kuis = [r for r in results_for_student(sid) if r["quiz_id"] in active_quiz_ids]
done_ids = {r["quiz_id"] for r in hasil_kuis}
kuis_mendatang = [q for q in semua_kuis if q["id"] not in done_ids]

rata_nilai = f"{round(sum(r['score'] for r in hasil_kuis) / len(hasil_kuis))}%" if hasil_kuis else "-"
note_nilai = f"Dari {len(hasil_kuis)} kuis selesai" if hasil_kuis else "Belum ada kuis selesai"
rata_progres = round(sum(c["progress"] for c in classes) / len(classes)) if classes else 0

html(grid(3,
    stat_card("Rata-rata nilai", rata_nilai, note_nilai, "trend"),
    stat_card("Progres belajar", f"{rata_progres}%", f"{len(classes)} kelas diikuti", "check"),
    stat_card("Kuis selesai", str(len(hasil_kuis)), f"{len(kuis_mendatang)} kuis mendatang", "clipboard"),
))

progres = [(escape(c["name"]), c["progress"]) for c in classes]
rekom_raw = rekomendasi_rule(sid)
if rekom_raw:
    rekom = [(escape(t), escape(s)) for t, s, _, _ in rekom_raw[:3]]
else:
    _, topics = get_analytics("all")
    rekom = [(f"Pelajari topik: {escape(t)}", f"Penguasaan rata-rata kelas {s}%") for t, s in topics[:3]]

html(grid(2,
    card("Progres belajar per kelas", "".join(prog_row(n, v) for n, v in progres), "Lihat semua ›"),
    card("Rekomendasi untuk kamu", "".join(item(t, s) for t, s in rekom), "Lihat semua ›"),
))

terbaru = sorted((m for m in MATERIALS if m.get("shared", True)), key=lambda m: m["updated"], reverse=True)[:3]
materi = [(escape(m["title"]), f"{escape(m['course'])} · {fmt_date(m['updated'])}") for m in terbaru]

if kuis_mendatang:
    kuis_html = "".join(
        item(escape(q["title"]), escape(class_name(q["class_id"])),
             f"<span class='s'>{fmt_date(q['due'])}</span>")
        for q in kuis_mendatang[:3]
    )
else:
    kuis_html = item("Semua kuis sudah selesai", "Tidak ada kuis mendatang")

html(grid(2,
    card("Materi terbaru", "".join(item(t, s, ic="file", flat=True) for t, s in materi), "Lihat semua ›"),
    card("Kuis mendatang", kuis_html),
))