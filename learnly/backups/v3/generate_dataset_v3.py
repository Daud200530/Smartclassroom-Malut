
import csv
import random
from pathlib import Path

rng = random.Random(20261210)

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data" / "raw_v3"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TOPICS = [
    ("Matematika", "Penjumlahan", "Kelas 1-2", "Mudah"),
    ("Matematika", "Pecahan", "Kelas 4-6", "Sedang"),
    ("Matematika", "Bangun Datar", "Kelas 3-5", "Sedang"),
    ("Bahasa Indonesia", "Ide Pokok", "Kelas 4-6", "Sedang"),
    ("Bahasa Indonesia", "Kosakata", "Kelas 1-6", "Mudah"),
    ("IPA", "Tata Surya", "Kelas 5-6", "Sulit"),
    ("IPA", "Rantai Makanan", "Kelas 4-6", "Sedang"),
    ("IPAS", "Lingkungan", "Kelas 3-6", "Mudah"),
]

MATERIAL_TYPES = ["Video", "Ringkasan", "Latihan"]
DIFFICULTY_MAP = {"Mudah": 1, "Sedang": 2, "Sulit": 3}


def grade_range_to_numbers(grade_range):
    numbers = grade_range.replace("Kelas ", "").split("-")
    return int(numbers[0]), int(numbers[1])


def generate_materials():
    materials = []
    number = 1

    for subject, topic, grade_range, difficulty in TOPICS:
        for material_type in MATERIAL_TYPES:
            materials.append({
                "material_id": f"M{number:03d}",
                "subject": subject,
                "topic": topic,
                "grade_range": grade_range,
                "material_type": material_type,
                "difficulty": difficulty,
            })
            number += 1

    return materials


def generate_students():
    students = []

    for number in range(1, 121):
        students.append({
            "student_id": f"S{number:04d}",
            "grade": rng.randint(1, 6),
            "general_ability": rng.uniform(35, 80),
            "preferred_type": rng.choice(MATERIAL_TYPES),
        })

    return students


def generate_interactions(students, materials):
    interactions = []
    topic_mastery = {}

    for student in students:
        for _, topic, _, _ in TOPICS:
            mastery = student["general_ability"] + rng.gauss(0, 12)
            topic_mastery[(student["student_id"], topic)] = max(
                0, min(100, mastery)
            )

    for student in students:
        for material in materials:
            min_grade, max_grade = grade_range_to_numbers(
                material["grade_range"]
            )

            if not min_grade <= student["grade"] <= max_grade:
                continue

            mastery = topic_mastery[
                (student["student_id"], material["topic"])
            ]

            quiz_score_before = round(
                max(0, min(100, mastery + rng.gauss(0, 5)))
            )

            difficulty_number = DIFFICULTY_MAP[material["difficulty"]]
            ideal_difficulty = 1 + (quiz_score_before / 100) * 2
            difficulty_gap = abs(difficulty_number - ideal_difficulty)

            type_preference = int(
                material["material_type"] == student["preferred_type"]
            )

            fit_score = 1 - (difficulty_gap / 2) + (type_preference * 0.12)
            label = int(fit_score >= 0.60)

            if rng.random() < 0.04:
                label = 1 - label

            interactions.append({
                "student_id": student["student_id"],
                "grade": student["grade"],
                "material_id": material["material_id"],
                "subject": material["subject"],
                "topic": material["topic"],
                "material_type": material["material_type"],
                "difficulty": material["difficulty"],
                "grade_range": material["grade_range"],
                "quiz_score_before": quiz_score_before,
                "material_type_preference": type_preference,
                "label": label,
            })

    return interactions


def save_csv(filename, rows):
    if not rows:
        raise ValueError(f"Tidak ada data: {filename}")

    path = OUTPUT_DIR / filename

    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"Berhasil menyimpan: {path}")


def main():
    materials = generate_materials()
    students = generate_students()
    interactions = generate_interactions(students, materials)

    save_csv("materials.csv", materials)
    save_csv("interactions.csv", interactions)

    positive = sum(row["label"] for row in interactions)
    negative = len(interactions) - positive

    print("\nDATASET V3 BERHASIL DIBUAT")
    print("=" * 40)
    print(f"Jumlah siswa        : {len(students)}")
    print(f"Jumlah materi       : {len(materials)}")
    print(f"Jumlah interaksi    : {len(interactions)}")
    print(f"Label cocok (1)     : {positive}")
    print(f"Label tidak cocok (0): {negative}")
    print(f"Persentase positif  : {positive / len(interactions):.2%}")


if __name__ == "__main__":
    main()
