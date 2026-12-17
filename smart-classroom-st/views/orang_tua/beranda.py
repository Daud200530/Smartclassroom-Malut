from components.ui import (header, html, grid, stat_card, card, item, badge,
                           line_chart_svg)

header("Halo, Ibu Dewi!", "Memantau perkembangan belajar <b>Emily Stone</b> · Kelas 11")

html(grid(4,
    stat_card("Rata-rata nilai", "73%", "+2% dari minggu lalu", "trend"),
    stat_card("Progres belajar", "55%", "Rata-rata seluruh kelas", "check"),
    stat_card("Kuis selesai", "9", "&nbsp;", "clipboard"),
    stat_card("Kehadiran", "71%", "Dari absensi wajah &amp; manual", "calendar"),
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