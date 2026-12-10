
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from deepfm import build_deepfm

RAW_DIR = ROOT / "data" / "raw_v3"
PROCESSED_DIR = ROOT / "data" / "processed_v3"
MODEL_PATH = ROOT / "models" / "deepfm_v3.keras"


def load_resources():
    interactions = pd.read_csv(RAW_DIR / "interactions.csv")
    materials = pd.read_csv(RAW_DIR / "materials.csv")
    artifacts = joblib.load(
        PROCESSED_DIR / "preprocessing_artifacts.joblib"
    )
    model = tf.keras.models.load_model(MODEL_PATH)

    return interactions, materials, artifacts, model


def grade_match(grade_range, grade):
    low, high = map(
        int,
        str(grade_range).replace("Kelas ", "").split("-")
    )
    return low <= grade <= high


def explain(row):
    """Menyusun alasan rekomendasi untuk satu materi."""
    score = row["quiz_score_before"]
    difficulty = row["difficulty"]

    # 1. Kemampuan awal.
    if score < 60:
        level = "perlunya penguatan konsep"
    elif score < 80:
        level = "siswa membutuhkan latihan lanjutan"
    else:
        level = "siswa siap mendapat tantangan lebih tinggi"

    reasons = [f"Nilai diagnostik {score:.2f} menunjukkan {level}."]

    # 2. Tingkat kesulitan.
    if difficulty == "Mudah":
        reasons.append(
            "Materi mudah diprioritaskan untuk membangun pemahaman dasar."
        )
    elif difficulty == "Sedang":
        reasons.append(
            "Materi sedang dipilih untuk mengembangkan pemahaman "
            "lebih lanjut."
        )
    else:
        reasons.append("Materi sulit dipilih sebagai tantangan lanjutan.")

    # 3. Preferensi jenis materi.
    if row["material_type_preference"] == 1:
        reasons.append(
            f"Jenis materi {row['material_type']} sesuai dengan "
            "preferensi siswa."
        )
    else:
        reasons.append("Jenis materi ini bukan preferensi utama siswa.")

    # 4. Perluasan kandidat.
    if row["expanded"]:
        reasons.append(
            "Kandidat berasal dari perluasan tingkat kesulitan "
            "karena pilihan utama terbatas."
        )

    return " ".join(reasons)


def recommend_for_student(student_id, top_k=5):
    interactions, materials, artifacts, model = load_resources()

    student_id = str(student_id).strip().upper()

    student_data = interactions[
        interactions["student_id"].astype(str).str.strip() == student_id
    ].copy()

    if student_data.empty:
        print(f"Siswa {student_id} tidak ditemukan.")
        return None

    grade = int(student_data["grade"].iloc[0])

    # Profil kemampuan berdasarkan nilai diagnostik per topik.
    topic_scores = (
        student_data.groupby("topic")["quiz_score_before"]
        .mean()
        .to_dict()
    )

    average_score = float(student_data["quiz_score_before"].mean())

    # Menentukan prioritas kesulitan.
    if average_score < 60:
        allowed_difficulty = ["Mudah"]
        expanded_difficulty = ["Sedang"]
    elif average_score < 80:
        allowed_difficulty = ["Mudah", "Sedang"]
        expanded_difficulty = ["Sulit"]
    else:
        allowed_difficulty = ["Mudah", "Sedang", "Sulit"]
        expanded_difficulty = []

    # Mengambil materi sesuai kelas siswa.
    candidates = materials[
        materials["grade_range"].apply(
            lambda value: grade_match(value, grade)
        )
    ].copy()

    if candidates.empty:
        print("Tidak ada materi sesuai kelas siswa.")
        return None

    # Nilai diagnostik untuk setiap topik.
    default_score = float(np.mean(list(topic_scores.values())))

    candidates["quiz_score_before"] = (
        candidates["topic"]
        .map(topic_scores)
        .fillna(default_score)
    )

    # Preferensi jenis materi siswa.
    preferred_types = student_data.loc[
        student_data["material_type_preference"] == 1,
        "material_type"
    ]

    if preferred_types.empty:
        print("Preferensi materi tidak ditemukan.")
        return None

    preferred_type = preferred_types.mode().iloc[0]

    candidates["material_type_preference"] = (
        candidates["material_type"] == preferred_type
    ).astype(int)

    # Tahap pertama: kesulitan prioritas.
    primary = candidates[
        candidates["difficulty"].isin(allowed_difficulty)
    ].copy()

    primary["expanded"] = False

    # Tahap kedua: perluasan kandidat jika kurang dari top_k.
    if len(primary) < top_k and expanded_difficulty:
        additional = candidates[
            candidates["difficulty"].isin(expanded_difficulty)
            & ~candidates["material_id"].isin(primary["material_id"])
        ].copy()

        additional["expanded"] = True

        if not additional.empty:
            print(
                "\nKandidat utama kurang dari "
                f"{top_k}. Kesulitan diperluas."
            )

            primary = pd.concat([primary, additional], ignore_index=True)

    candidates = primary

    if candidates.empty:
        print("Tidak tersedia kandidat rekomendasi.")
        return None

    # Menyiapkan fitur input DeepFM.
    categorical = artifacts["categorical_features"]
    numerical = artifacts["numerical_features"]
    vocabularies = artifacts["vocabularies"]

    candidates["student_id"] = student_id
    candidates["grade"] = grade

    inputs = {}

    for column in categorical:
        encoded = candidates[column].astype(str).map(
            vocabularies[column]
        ).fillna(0)

        inputs[column] = encoded.to_numpy(dtype=np.int32).reshape(-1, 1)

    inputs["numerical_features"] = artifacts["scaler"].transform(
        candidates[numerical]
    ).astype(np.float32)

    # Prediksi kecocokan oleh DeepFM V3.
    predictions = model.predict(inputs, verbose=0).ravel()
    candidates["recommendation_score"] = predictions
    candidates["reason"] = candidates.apply(explain, axis=1)

    # Ranking berdasarkan skor DeepFM.
    recommendations = (
        candidates.sort_values("recommendation_score", ascending=False)
        .head(top_k)
        .reset_index(drop=True)
    )

    print("\n" + "=" * 60)
    print("LEARNLY V5 - RECOMMENDATION EXPLANATION")
    print(f"REKOMENDASI UNTUK {student_id}")
    print("=" * 60)

    print(f"Kelas siswa          : {grade}")
    print(f"Rata-rata diagnostik : {average_score:.2f}")
    print(f"Prioritas kesulitan  : {', '.join(allowed_difficulty)}")
    print(f"Preferensi materi    : {preferred_type}")
    print(f"Jumlah kandidat      : {len(candidates)}")
    print(f"Jumlah rekomendasi   : {len(recommendations)}")

    for rank, (_, item) in enumerate(recommendations.iterrows(), start=1):
        print(f"\nPeringkat {rank}")
        print("-" * 45)
        print(f"Mata pelajaran   : {item['subject']}")
        print(f"Topik            : {item['topic']}")
        print(f"Jenis materi     : {item['material_type']}")
        print(f"Kesulitan        : {item['difficulty']}")
        print(f"Nilai diagnostik : {item['quiz_score_before']:.2f}")
        print(f"Skor DeepFM      : {item['recommendation_score']:.4f}")
        print(f"Alasan           : {item['reason']}")

    profile = {
        "student_id": student_id,
        "grade": grade,
        "average_score": average_score,
        "candidate_count": len(candidates),
        "allowed_difficulty": allowed_difficulty,
        "preferred_type": preferred_type,
    }

    return profile, recommendations


if __name__ == "__main__":
    recommend_for_student(
        input("Masukkan ID siswa (contoh: S0001): ")
    )
