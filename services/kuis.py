import json
import os
import uuid
from datetime import datetime
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "data" / "kuis.json"
STUDENT_ID = "s3"  # Emily Stone (akun siswa dan anak dari akun orang tua)

def _load():
    try:
        return json.loads(FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"quizzes": [], "results": []}

def _save(d):
    FILE.parent.mkdir(exist_ok=True)
    FILE.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")

# ===== Kuis =====
def list_quizzes(class_id=None):
    qs = _load()["quizzes"]
    if class_id:
        qs = [q for q in qs if q["class_id"] == class_id]
    return sorted(qs, key=lambda q: q["created"], reverse=True)

def add_quiz(class_id, title, due, questions):
    d = _load()
    d["quizzes"].append({
        "id": uuid.uuid4().hex[:8], "class_id": class_id, "title": title,
        "due": due, "questions": questions,
        "created": datetime.now().isoformat(timespec="seconds"),
    })
    _save(d)

def delete_quiz(quiz_id):
    d = _load()
    d["quizzes"] = [q for q in d["quizzes"] if q["id"] != quiz_id]
    d["results"] = [r for r in d["results"] if r["quiz_id"] != quiz_id]
    _save(d)

# ===== Hasil =====
def get_result(quiz_id, sid):
    return next((r for r in _load()["results"]
                 if r["quiz_id"] == quiz_id and r["student_id"] == sid), None)

def results_for_quiz(quiz_id):
    return [r for r in _load()["results"] if r["quiz_id"] == quiz_id]

def results_for_student(sid):
    return sorted((r for r in _load()["results"] if r["student_id"] == sid),
                  key=lambda r: r["time"], reverse=True)

def submit(quiz, sid, answers):
    topics, benar = {}, 0
    for q, a in zip(quiz["questions"], answers):
        t = q.get("topic") or quiz["title"]
        c, n = topics.get(t, [0, 0])
        ok = int(a == q["answer"])
        topics[t] = [c + ok, n + 1]
        benar += ok
    result = {
        "quiz_id": quiz["id"], "student_id": sid, "answers": answers,
        "score": round(benar / len(quiz["questions"]) * 100),
        "topics": topics, "time": datetime.now().isoformat(timespec="seconds"),
    }
    d = _load()
    d["results"] = [r for r in d["results"]
                    if not (r["quiz_id"] == quiz["id"] and r["student_id"] == sid)]
    d["results"].append(result)
    _save(d)
    return result

# ===== Analisis per topik =====
def topic_scores(sid):
    """{topik: persen benar} dari semua kuis yang dikerjakan siswa."""
    agg = {}
    for r in results_for_student(sid):
        for t, (c, n) in r["topics"].items():
            a = agg.setdefault(t, [0, 0])
            a[0] += c
            a[1] += n
    return {t: round(c / n * 100) for t, (c, n) in agg.items() if n}

def rekomendasi_rule(sid):
    """[(judul, keterangan, label, jenis)] diurutkan dari topik terlemah."""
    out = []
    for t, s in sorted(topic_scores(sid).items(), key=lambda x: x[1]):
        if s < 60:
            out.append((f"Latihan soal: {t}", f"Skor kuis {s}%", "Kesenjangan kritis", "danger"))
        elif s < 80:
            out.append((f"Tinjau ulang: {t}", f"Skor kuis {s}%", "Perlu ditinjau", "warning"))
        else:
            out.append((f"Pertahankan: {t}", f"Skor kuis {s}%", "Kuat", "success"))
    return out

# ===== Saran AI (opsional) =====
def ai_tersedia():
    return bool(os.getenv("ANTHROPIC_API_KEY"))

def _fallback_rekomendasi(nama, untuk, scores):
    urut = sorted(scores.items(), key=lambda x: x[1])
    lemah = [(t, s) for t, s in urut if s < 60]
    sedang = [(t, s) for t, s in urut if 60 <= s < 80]
    kuat = [(t, s) for t, s in urut if s >= 80]

    lines = []
    if untuk == "siswa":
        lines.append(f"Halo **{nama}**, berikut rencana belajar yang disusun dari hasil kuis kamu:")
    else:
        lines.append(f"Berikut panduan pendampingan belajar untuk **{nama}** berdasarkan hasil kuis:")

    if lemah:
        topik_lemah = ", ".join(f"**{t}** ({s}%)" for t, s in lemah)
        lines.append(f"1. **Prioritas utama:** Fokus dulu pada topik {topik_lemah}. Baca ulang ringkasan materi di *Pusat Belajar*, lalu kerjakan 5–10 soal latihan dasar.")
    if sedang:
        topik_sedang = ", ".join(f"**{t}** ({s}%)" for t, s in sedang)
        lines.append(f"2. **Penguatan konsep:** Untuk topik {topik_sedang}, catat poin yang masih sering keliru dan diskusikan dengan guru atau teman.")
    if kuat:
        topik_kuat = ", ".join(f"**{t}** ({s}%)" for t, s in kuat)
        lines.append(f"3. **Pertahankan:** Penguasaan kamu di {topik_kuat} sudah sangat baik—cukup tinjau singkat 10 menit sebelum ujian.")
    lines.append("4. **Jadwal singkat:** Luangkan 20–30 menit per hari untuk satu topik agar progres tetap konsisten.")
    return "\n\n".join(lines)


def ai_rekomendasi(sid, nama, untuk):
    scores = topic_scores(sid)
    if os.getenv("ANTHROPIC_API_KEY"):
        ringkas = "\n".join(f"- {t}: {s}%" for t, s in scores.items())
        sasaran = "siswa itu sendiri" if untuk == "siswa" else "orang tuanya"
        prompt = (
            f"Kamu asisten belajar sekolah. Berikut skor kuis {nama} per topik:\n{ringkas}\n\n"
            f"Tulis saran belajar singkat dalam bahasa Indonesia yang ditujukan untuk {sasaran}. "
            "Mulai dari topik terlemah. Beri 3-5 langkah konkret dan realistis, nada hangat dan "
            "menyemangati. Jangan mengarang data yang tidak ada di atas."
        )
        try:
            import anthropic
            client = anthropic.Anthropic()
            msg = client.messages.create(
                model="claude-3-5-haiku-latest", max_tokens=700,
                messages=[{"role": "user", "content": prompt}],
            )
            return msg.content[0].text
        except Exception:
            pass
    return _fallback_rekomendasi(nama, untuk, scores)


def summarize_materi(judul, teks):
    """Ringkas materi belajar multi-halaman menjadi poin-poin penting (opsional Claude API)."""
    teks_rapi = "\n".join(line.strip() for line in teks.splitlines() if line.strip())
    if not teks_rapi:
        return "Masukkan atau pilih materi terlebih dahulu untuk diringkas."

    if os.getenv("ANTHROPIC_API_KEY"):
        try:
            import anthropic
            client = anthropic.Anthropic()
            msg = client.messages.create(
                model="claude-3-5-haiku-latest", max_tokens=800,
                messages=[{"role": "user", "content": (
                    f"Ringkas seluruh isi materi berjudul '{judul}' berikut menjadi 5-7 poin inti "
                    f"dalam bahasa Indonesia yang jelas dan mudah dipahami siswa untuk belajar ulang:\n\n{teks_rapi[:12000]}"
                )}],
            )
            return msg.content[0].text
        except Exception:
            pass

    baris = [b.strip() for b in teks_rapi.splitlines() if len(b.strip()) > 15]
    if len(baris) >= 4:
        # Ambil sampel merata dari awal hingga akhir halaman agar seluruh materi terwakili
        step = max(1, len(baris) // 6)
        pilihan = baris[::step][:6]
        hasil = "\n".join(f"- {p}" for p in pilihan)
        return (
            f"**Ringkasan {judul} ({len(baris)} bagian/halaman):**\n\n{hasil}\n\n"
            "*Kesimpulan: Pelajari poin inti di atas secara berurutan sebelum mengerjakan ulang kuis.*"
        )

    teks_bersih = " ".join(teks_rapi.split())
    kalimat = [k.strip() for k in teks_bersih.replace("?", ".").replace("!", ".").split(".") if len(k.strip()) > 15]
    if not kalimat:
        return f"**Ringkasan {judul}:**\n\n- {teks_bersih}"
    poin = kalimat[:5]
    hasil = "\n".join(f"- {p}." for p in poin)
    return f"**Ringkasan {judul}:**\n\n{hasil}\n\n*Kesimpulan: Fokus pada {len(poin)} konsep utama di atas sebelum mengerjakan kuis.*"