import pandas as pd

# ===== Data dari data.ts =====
SUBJECTS = ["Sains", "Matematika", "Ilmu Sosial", "Bahasa"]

CLASSES = [
    {"id": "bio", "name": "AP Biology", "grade": 11, "code": "AP-BIOL", "subject": "Sains", "students": 28, "next": "Besok, 09.00", "progress": 68, "lastActive": 0},
    {"id": "calc", "name": "Calculus II", "grade": 12, "code": "MATH-CALC", "subject": "Matematika", "students": 24, "next": "Hari ini, 13.30", "progress": 45, "lastActive": 1},
    {"id": "hist", "name": "World History", "grade": 10, "code": "HIST-WLD", "subject": "Ilmu Sosial", "students": 31, "next": "Kamis, 10.00", "progress": 80, "lastActive": 3},
    {"id": "lit", "name": "English Literature", "grade": 11, "code": "ENGL-LIT", "subject": "Bahasa", "students": 25, "next": "Jumat, 11.00", "progress": 55, "lastActive": 4},
    {"id": "chem", "name": "Chemistry 101", "grade": 10, "code": "CHEM-FND", "subject": "Sains", "students": 20, "next": "Rabu, 11.30", "progress": 40, "lastActive": 2},
    {"id": "phys", "name": "Physics", "grade": 12, "code": "PHYS-ADV", "subject": "Sains", "students": 18, "next": "Hari ini, 14.00", "progress": 92, "lastActive": 5},
]

ANALYTICS = {
    "bio": {"weeks": [62, 78, 70, 84], "topics": [("Cell Division (Mitosis)", 92), ("Mendelian Crossing", 74), ("Genetic Transcription", 45)]},
    "calc": {"weeks": [70, 72, 76, 79], "topics": [("Integration by Parts", 81), ("Series Convergence", 58)]},
    "hist": {"weeks": [75, 77, 80, 83], "topics": [("Cold War Origins", 88), ("Industrial Revolution", 69)]},
    "lit": {"weeks": [68, 71, 73, 74], "topics": [("Poetry Analysis", 77), ("Narrative Voice", 64)]},
    "chem": {"weeks": [60, 66, 69, 72], "topics": [("Periodic Trends", 83), ("Stoichiometry", 52)]},
    "phys": {"weeks": [80, 84, 87, 90], "topics": [("Kinematics", 94), ("Rotational Motion", 78)]},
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
    {"id": "s1", "name": "John Davis", "classId": "bio", "gap": "Meiosis Phase II Steps", "risk": "high"},
    {"id": "s2", "name": "Maya Putri", "classId": "chem", "gap": "Stoichiometry", "risk": "high"},
    {"id": "s3", "name": "Emily Stone", "classId": "bio", "gap": "Punnett Square Probability", "risk": "medium"},
    {"id": "s4", "name": "Rafi Pratama", "classId": "calc", "gap": "Series Convergence", "risk": "medium"},
    {"id": "s5", "name": "Carlos Vance", "classId": "bio", "gap": "Transcription Enzymes", "risk": "low"},
    {"id": "s6", "name": "Nadia Salsabila", "classId": "lit", "gap": "Narrative Voice", "risk": "low"},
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
    _m("m1", "Ecosystems field study guide", "PDF · 12 halaman", "PDF", "Lembar kerja", "AP Biology", "2026-10-20", 4.8, True),
    _m("m2", "Cell structure lab slides", "Slide · 28 slide", "PPTX", "Presentasi", "AP Biology", "2026-10-19", 8.1, True),
    _m("m13", "Cell division study notes", "PDF · 14 halaman", "PDF", "Panduan belajar", "AP Biology", "2026-10-18", 2.4, True),
    _m("m3", "Week 4 reading pack", "PDF · 34 halaman", "PDF", "Bacaan", "English Literature", "2026-09-28", 12.3, False),
    _m("m4", "Carbon cycle explainer", "Video · 08:42", "MP4", "Video", "Chemistry 101", "2026-09-25", 126, True),
    _m("m5", "Genetics vocabulary set", "PDF · 6 halaman", "PDF", "Panduan belajar", "AP Biology", "2026-09-22", 0.7, False),
    _m("m6", "Lab report rubric", "PDF · 2 halaman", "PDF", "Rubrik", "Semua kelas", "2026-09-18", 0.3, True),
    _m("m7", "Integration practice set", "PDF · 8 halaman", "PDF", "Lembar kerja", "Calculus II", "2026-09-10", 2.1, False, True),
    _m("m8", "Cold War timeline slides", "Slide · 22 slide", "PPTX", "Presentasi", "World History", "2026-08-30", 6.4, True, True),
    _m("m9", "Newton's laws demo", "Video · 12:10", "MP4", "Video", "Physics", "2026-08-14", 98, False, True),
    _m("m10", "Poetry analysis guide", "PDF · 10 halaman", "PDF", "Panduan belajar", "English Literature", "2026-07-21", 1.9, False, True),
    _m("m11", "Periodic table quick reference", "PDF · 1 halaman", "PDF", "Bacaan", "Chemistry 101", "2026-06-02", 0.5, True, True),
    _m("m12", "Kinematics worksheet", "PDF · 5 halaman", "PDF", "Lembar kerja", "Physics", "2026-05-18", 1.2, False, True),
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