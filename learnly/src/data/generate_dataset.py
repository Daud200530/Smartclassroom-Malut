"""
Generate a reproducible synthetic dataset for Learnly (elementary school).
Run from project root:
    python src/data/generate_dataset.py
Only Python standard library is required.
"""
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
rng = random.Random(20261207)

TOPICS = [
    ("Matematika", "Penjumlahan", "Kelas 1-2"),
    ("Matematika", "Pecahan", "Kelas 4-6"),
    ("Matematika", "Bangun Datar", "Kelas 3-5"),
    ("Bahasa Indonesia", "Ide Pokok", "Kelas 4-6"),
    ("Bahasa Indonesia", "Kosakata", "Kelas 1-6"),
    ("IPA", "Tata Surya", "Kelas 5-6"),
    ("IPA", "Rantai Makanan", "Kelas 4-6"),
    ("IPAS", "Lingkungan", "Kelas 3-6"),
]
MATERIAL_TYPES = ["Video", "Ringkasan", "Latihan"]

materials = []
number = 1
for subject, topic, grade_range in TOPICS:
    for material_type in MATERIAL_TYPES:
        materials.append({
            "material_id": f"M{number:03d}",
            "subject": subject,
            "topic": topic,
            "grade_range": grade_range,
            "material_type": material_type,
            "difficulty": rng.choice(["Mudah", "Sedang", "Sulit"]),
        })
        number += 1

with (RAW / "materials.csv").open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=materials[0].keys())
    writer.writeheader()
    writer.writerows(materials)

rows = []
for student_number in range(1, 121):
    student_id = f"S{student_number:04d}"
    grade = rng.randint(1, 6)
    mastery = {topic: rng.uniform(0.25, 0.85) for _, topic, _ in TOPICS}

    for material in materials:
        low_grade, high_grade = map(int, material["grade_range"].replace("Kelas ", "").split("-"))
        if not (low_grade <= grade <= high_grade):
            continue

        topic = material["topic"]
        before = max(0, min(100, round(rng.gauss(mastery[topic] * 100, 12))))
        attempts = rng.randint(1, 5)
        study_time = rng.randint(5, 35)
        completion = round(rng.uniform(0.45, 1.0), 2)

        type_effect = {"Video": 5, "Ringkasan": 3, "Latihan": 7}[material["material_type"]]
        engagement = (completion - 0.45) * 18 + min(attempts, 4) * 1.4 + study_time * 0.12
        gain = type_effect + engagement + (100 - before) * 0.10 + rng.gauss(0, 7)
        after = max(0, min(100, round(before + gain)))
        learning_gain = after - before
        label = int(learning_gain >= 8 and completion >= 0.70)

        rows.append({
            "student_id": student_id,
            "grade": grade,
            "material_id": material["material_id"],
            "subject": material["subject"],
            "topic": topic,
            "material_type": material["material_type"],
            "quiz_score_before": before,
            "attempts": attempts,
            "study_time_minutes": study_time,
            "completion_rate": completion,
            "quiz_score_after": after,
            "learning_gain": learning_gain,
            "label": label,
        })

with (RAW / "interactions.csv").open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"Generated {len(materials)} materials and {len(rows)} interactions.")
print(f"Output folder: {RAW}")
