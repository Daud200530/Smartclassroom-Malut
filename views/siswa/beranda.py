import streamlit as st
from html import escape
from components.ui import header, html, grid, stat_card, card, item, prog_row

nama = escape(str((st.session_state.get("user") or {}).get("nama", "Siswa")))
header(f"Halo, {nama}!", "Lanjutkan belajarmu hari ini.")

html(grid(3,
    stat_card("Rata-rata nilai", "73%", "+2% dari minggu lalu", "trend"),
    stat_card("Progres belajar", "55%", "4 kelas diikuti", "check"),
    stat_card("Kuis selesai", "9", "2 kuis mendatang", "clipboard"),
))

progres = [("AP Biology", 62), ("Calculus II", 48), ("English Literature", 70), ("Chemistry 101", 41)]
rekom = [
    ("Latihan Punnett Square: peluang genotipe", "Skor kuis Punnett Square 50%"),
    ("Ringkasan: Persilangan Monohibrid", "Memperkuat dasar untuk topik Punnett Square"),
    ("Soal stoikiometri: mol ke gram", "Skor kuis Stoikiometri 60%"),
]
html(grid(2,
    card("Progres belajar per kelas", "".join(prog_row(n, v) for n, v in progres), "Lihat semua ›"),
    card("Rekomendasi untuk kamu", "".join(item(t, s) for t, s in rekom), "Lihat semua ›"),
))

materi = [
    ("Ecosystems field study guide", "AP Biology · 20 Okt 2026"),
    ("Cell structure lab slides", "AP Biology · 19 Okt 2026"),
    ("Cell division study notes", "AP Biology · 18 Okt 2026"),
]
kuis = item("Kuis Genetic Transcription", "AP Biology",
            "<span class='s'>Jumat, 20 Nov</span>")
html(grid(2,
    card("Materi terbaru", "".join(item(t, s, ic="file", flat=True) for t, s in materi), "Lihat semua ›"),
    card("Kuis mendatang", kuis),
))