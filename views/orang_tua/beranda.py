import streamlit as st
from html import escape
from components.ui import (header, html, grid, stat_card, card, item, badge,
                           line_chart_svg)
from services.absensi_db import db_tersedia, info_mahasiswa, riwayat_absensi

user = st.session_state.get("user") or {}
nama_ortu = escape(str(user.get("nama", "Orang Tua")))
anak_nim = user.get("anak_nim")
mhs = info_mahasiswa(anak_nim) if (anak_nim and db_tersedia()) else None
nama_anak = escape(mhs["nama"]) if mhs else (f"NIM {escape(str(anak_nim))}" if anak_nim else "Anak Anda")
riwayat = riwayat_absensi(anak_nim, limit=100) if (anak_nim and db_tersedia()) else []
hadir = sum(1 for r in riwayat if r["status"] == "Hadir")
persen_hadir = f"{round(hadir / len(riwayat) * 100)}%" if riwayat else "-"

header(f"Halo, {nama_ortu}!", f"Memantau perkembangan belajar <b>{nama_anak}</b>")

html(grid(4,
    stat_card("Rata-rata nilai", "73%", "+2% dari minggu lalu", "trend"),
    stat_card("Progres belajar", "55%", "Rata-rata seluruh kelas", "check"),
    stat_card("Kuis selesai", "9", "&nbsp;", "clipboard"),
    stat_card("Kehadiran", persen_hadir, "Dari absensi wajah", "calendar"),
))

chart = line_chart_svg([62, 69, 71, 72], ["Minggu 1", "Minggu 2", "Minggu 3", "Minggu 4"])
topik = [
    ("Punnett Square Probability", "AP Biology · skor 50", "Kesenjangan kritis", "danger"),
    ("Stoichiometry", "Chemistry 101 · skor 60", "Perlu ditinjau", "warning"),
    ("Series Convergence", "Calculus II · skor 60", "Perlu ditinjau", "warning"),
]
topik_html = "".join(item(t, s, badge(b, k, dot=True)) for t, s, b, k in topik)

aktivitas = item("Membuka materi “Persilangan Monohibrid &amp; Punnett Square”",
                 "17 Nov 2026", flat=True)

html(grid(2,
    card("Perkembangan nilai", chart, "4 minggu terakhir", right_muted=True),
    card("Topik yang perlu diperhatikan", topik_html, "Lihat semua ›")
    + "<div style='height:20px'></div>"
    + card("Aktivitas terbaru", aktivitas, "Lihat semua ›"),
))