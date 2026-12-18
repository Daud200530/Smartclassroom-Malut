import pandas as pd

# ===== Data dari data.ts =====
SUBJECTS = ["Matematika", "IPA", "Bahasa Indonesia", "IPS", "PPKn", "Bahasa Inggris"]

CLASSES = [
    {"id": "mtk", "name": "Matematika SD", "grade": 5, "code": "SD5-MTK", "subject": "Matematika", "students": 28, "next": "Senin, 08.00", "progress": 82, "lastActive": 0},
    {"id": "ipa", "name": "IPA SD", "grade": 5, "code": "SD5-IPA", "subject": "IPA", "students": 28, "next": "Selasa, 09.30", "progress": 76, "lastActive": 1},
    {"id": "bindo", "name": "Bahasa Indonesia SD", "grade": 5, "code": "SD5-IND", "subject": "Bahasa Indonesia", "students": 28, "next": "Rabu, 08.00", "progress": 88, "lastActive": 2},
    {"id": "ips", "name": "IPS SD", "grade": 5, "code": "SD5-IPS", "subject": "IPS", "students": 28, "next": "Kamis, 10.00", "progress": 74, "lastActive": 3},
    {"id": "ppkn", "name": "PPKn SD", "grade": 5, "code": "SD5-PKN", "subject": "PPKn", "students": 28, "next": "Jumat, 08.00", "progress": 90, "lastActive": 4},
    {"id": "bing", "name": "Bahasa Inggris SD", "grade": 5, "code": "SD5-ING", "subject": "Bahasa Inggris", "students": 28, "next": "Jumat, 10.00", "progress": 79, "lastActive": 5},
]

ANALYTICS = {
    "mtk": {"weeks": [68, 74, 79, 84], "topics": [("Pecahan & Desimal", 88), ("Bangun Ruang", 76), ("Kecepatan & Debit", 62)]},
    "ipa": {"weeks": [70, 72, 77, 81], "topics": [("Organ Pernapasan", 85), ("Ekosistem", 79), ("Perpindahan Kalor", 64)]},
    "bindo": {"weeks": [75, 80, 84, 88], "topics": [("Ide Pokok Paragraf", 91), ("Teks Eksplanasi", 82), ("Kalimat Efektif", 74)]},
    "ips": {"weeks": [66, 71, 75, 78], "topics": [("Keragaman Budaya", 84), ("Kegiatan Ekonomi", 72), ("Sejarah Kemerdekaan", 65)]},
    "ppkn": {"weeks": [80, 83, 87, 91], "topics": [("Nilai Pancasila", 93), ("Hak & Kewajiban", 86), ("Musyawarah", 84)]},
    "bing": {"weeks": [69, 73, 77, 80], "topics": [("Daily Activities", 85), ("Simple Present Tense", 74), ("Vocabulary", 78)]},
}
WEEK_LABELS = ["Minggu 1", "Minggu 2", "Minggu 3", "Minggu 4"]

def get_analytics(class_id):
    if class_id != "all" and class_id in ANALYTICS:
        a = ANALYTICS[class_id]
        return a["weeks"], sorted(a["topics"], key=lambda t: t[1])
    allv = list(ANALYTICS.values())
    weeks = [round(sum(a["weeks"][i] for a in allv) / len(allv)) for i in range(4)]
    topics = sorted([t for a in allv for t in a["topics"]], key=lambda t: t[1])
    return weeks, topics

STUDENTS = [
    {"id": "s1", "name": "John Davis", "classId": "mtk", "gap": "Kecepatan & Debit", "risk": "high"},
    {"id": "s2", "name": "Maya Putri", "classId": "ipa", "gap": "Perpindahan Kalor", "risk": "high"},
    {"id": "s3", "name": "Emily Stone", "classId": "mtk", "gap": "Bangun Ruang", "risk": "medium"},
    {"id": "s4", "name": "Rafi Pratama", "classId": "ips", "gap": "Sejarah Kemerdekaan", "risk": "medium"},
    {"id": "s5", "name": "Carlos Vance", "classId": "bindo", "gap": "Kalimat Efektif", "risk": "low"},
    {"id": "s6", "name": "Nadia Salsabila", "classId": "bing", "gap": "Simple Present Tense", "risk": "low"},
]
RISK_ORDER = {"high": 0, "medium": 1, "low": 2}
RISK_LABEL = {"high": "Tinggi", "medium": "Sedang", "low": "Rendah"}

def class_name(cid):
    return next((c["name"] for c in CLASSES if c["id"] == cid), "-")

MATERIAL_TYPES = ["Lembar kerja", "Presentasi", "Bacaan", "Video", "Panduan belajar", "Rubrik"]
AI_FORMATS = ["PDF"]  # hanya PDF yang diproses AI

def _m(id, title, meta, fmt, tipe, course, updated, size, shared, review=False):
    return {"id": id, "title": title, "meta": meta, "format": fmt, "type": tipe,
            "course": course, "updated": updated, "sizeMB": size, "shared": shared,
            "needsReview": review, "ai": "siap" if fmt in AI_FORMATS else "tidak"}

MATERIALS = [
    _m("m1", "Modul Pecahan & Desimal", "PDF · 12 halaman", "PDF", "Lembar kerja", "Matematika SD", "2026-10-20", 4.8, True),
    _m("m2", "Slide Bangun Ruang Kubus & Balok", "Slide · 24 slide", "PPTX", "Presentasi", "Matematika SD", "2026-10-19", 8.1, True),
    _m("m3", "Ringkasan Organ Pernapasan Manusia", "PDF · 10 halaman", "PDF", "Panduan belajar", "IPA SD", "2026-10-18", 2.4, True),
    _m("m4", "Video Rantai Makanan Ekosistem", "Video · 08:42", "MP4", "Video", "IPA SD", "2026-09-25", 126, True),
    _m("m5", "Panduan Menentukan Ide Pokok", "PDF · 8 halaman", "PDF", "Bacaan", "Bahasa Indonesia SD", "2026-09-28", 1.8, True),
    _m("m6", "Lembar Kerja Teks Eksplanasi", "PDF · 6 halaman", "PDF", "Lembar kerja", "Bahasa Indonesia SD", "2026-09-22", 0.9, False),
    _m("m7", "Peta Keragaman Budaya Indonesia", "Slide · 20 slide", "PPTX", "Presentasi", "IPS SD", "2026-08-30", 6.4, True, True),
    _m("m8", "Ringkasan Nilai-Nilai Pancasila", "PDF · 5 halaman", "PDF", "Panduan belajar", "PPKn SD", "2026-09-18", 0.7, True),
    _m("m9", "Latihan Daily Activities & Tenses", "PDF · 7 halaman", "PDF", "Lembar kerja", "Bahasa Inggris SD", "2026-09-10", 1.5, True),
]
COURSE_OPTIONS = ["Semua kelas"] + [c["name"] for c in CLASSES]

_BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]

def fmt_date(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {_BULAN[int(m) - 1]} {y}"

def fmt_size(mb):
    if mb >= 1000:
        return f"{mb / 1024:.1f} GB"
    if mb < 1:
        return f"{round(mb * 1024)} KB"
    return f"{round(mb, 1):g} MB"

# ===== Legacy (dipakai halaman siswa & orang tua sementara) =====
def get_siswa():
    return pd.DataFrame({
        "Nama": ["Ahmad", "Bella", "Citra", "Dimas", "Eka"],
        "Kelas": ["7A", "7A", "7A", "7B", "7B"],
        "Progres (%)": [85, 72, 90, 60, 78],
    })

def get_materi():
    return pd.DataFrame({
        "Judul": ["Bilangan Bulat", "Ekosistem", "Teks Narasi", "Peta Indonesia"],
        "Mapel": ["Matematika", "IPA", "B. Indonesia", "IPS"],
        "Kelas": ["7A", "7A", "7B", "7B"],
        "Tanggal": ["2026-12-01", "2026-12-05", "2026-12-08", "2026-12-12"],
    })

def get_nilai_trend():
    return pd.DataFrame({
        "Minggu": ["M1", "M2", "M3", "M4", "M5", "M6"],
        "Nilai": [68, 72, 75, 74, 80, 85],
    }).set_index("Minggu")

def get_absensi():
    return pd.DataFrame({
        "Tanggal": ["2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11", "2026-12-12"],
        "Status": ["Hadir", "Hadir", "Sakit", "Hadir", "Izin"],
    })

def get_kuis():
    return pd.DataFrame({
        "Kuis": ["Kuis 1", "Kuis 2", "Kuis 3", "Kuis 4"],
        "Mapel": ["Matematika", "IPA", "IPS", "B. Indonesia"],
        "Skor": [80, 90, 70, 85],
    })

def get_rekomendasi():
    return [
        ("Perbanyak latihan soal pecahan", "Matematika"),
        ("Ulangi materi ekosistem dengan video", "IPA"),
        ("Baca teks narasi 15 menit per hari", "B. Indonesia"),
    ]