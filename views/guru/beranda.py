from datetime import datetime
from html import escape
import streamlit as st
from components.ui import (header, html, grid, stat_card, card, item, badge,
                           prog_row, line_chart_svg, tanggal_id)
from services.db import (CLASSES, STUDENTS, MATERIALS, WEEK_LABELS, RISK_ORDER,
                         RISK_LABEL, class_name, get_analytics, fmt_date)

nama = escape(str((st.session_state.get("user") or {}).get("nama", "Guru")))
header(f"Halo, {nama}!", tanggal_id())

classes = st.session_state.get("classes", CLASSES)
_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
hari_ini_nama = _HARI[datetime.now().weekday()]

weeks, topics = get_analytics("all")
hari_ini = sum(
    1 for c in classes
    if c["next"].startswith("Hari ini") or c["next"].startswith(hari_ini_nama)
)

html(grid(3,
    stat_card("Jumlah siswa", sum(c["students"] for c in classes), "Dari semua kelas aktif", "users"),
    stat_card("Total kelas", len(classes), f"{hari_ini} kelas mengajar hari ini", "cap"),
    stat_card("Rata-rata nilai siswa", f"{weeks[-1]}%", "+4% dari minggu lalu", "trend"),
))

terbaru = sorted(MATERIALS, key=lambda m: m["updated"], reverse=True)[:3]
materi_html = "".join(
    item(m["title"], f"{m['meta']} · {fmt_date(m['updated'])}",
         badge("Dibagikan", "success", dot=True) if m["shared"] else badge("Draf", "muted", dot=True),
         ic="file", flat=True)
    for m in terbaru)

kind = {"high": "danger", "medium": "warning", "low": "success"}
perhatian = sorted(STUDENTS, key=lambda s: RISK_ORDER[s["risk"]])[:4]
siswa_html = "".join(
    item(s["name"], f"{class_name(s['classId'])} · {s['gap']}",
         badge(f"Risiko {RISK_LABEL[s['risk']].lower()}", kind[s["risk"]], dot=True))
    for s in perhatian)

html(grid(2,
    card("Materi terbaru", materi_html, "Lihat semua ›"),
    card("Siswa perlu perhatian", siswa_html, "Lihat semua ›"),
))

penguasaan = "".join(prog_row(n, v) for n, v in topics[:5])
html(grid(2,
    card("Penguasaan topik", penguasaan, "Terlemah lebih dulu", right_muted=True),
    card("Rata-rata nilai kelas", line_chart_svg(weeks, WEEK_LABELS), "4 minggu terakhir", right_muted=True),
))