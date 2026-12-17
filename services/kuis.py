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

def ai_rekomendasi(sid, nama, untuk):
    scores = topic_scores(sid)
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
            model="claude-sonnet-5-5", max_tokens=700,
            messages=[{"role": "user", "content": prompt}],
        )
        return msg.content[0].text
    except Exception as e:
        return f"Saran AI belum bisa dibuat: {e}"