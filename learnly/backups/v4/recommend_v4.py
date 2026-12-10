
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


def recommend_for_student(student_id, top_k=5):
    interactions, materials, artifacts, model = load_resources()

    student_data = interactions[
        interactions["student_id"].astype(str) == str(student_id)
    ].copy()

    if student_data.empty:
        print(f"Siswa {student_id} tidak ditemukan.")
        return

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
        return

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
        return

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
        ].copy()

        additional = additional[
            ~additional["material_id"].isin(primary["material_id"])
        ].copy()

        additional["expanded"] = True

        if not additional.empty:
            print(
                "\nKandidat utama kurang dari "
                f"{top_k}. Kesulitan diperluas."
            )

            primary = pd.concat(
                [primary, additional],
                ignore_index=True
            )

    candidates = primary

    if candidates.empty:
        print("Tidak tersedia kandidat rekomendasi.")
        return

    # Menyiapkan fitur input DeepFM.
    categorical = artifacts["categorical_features"]
    numerical = artifacts["numerical_features"]
    vocabularies = artifacts["vocabularies"]

    candidates["student_id"] = str(student_id)
    candidates["grade"] = grade

    inputs = {}

    for column in categorical:
        vocabulary = vocabularies[column]

        encoded = candidates[column].astype(str).map(
            vocabulary
        ).fillna(0)

        inputs[column] = encoded.to_numpy(
            dtype=np.int32
        ).reshape(-1, 1)

    numerical_data = artifacts["scaler"].transform(
        candidates[numerical]
    ).astype(np.float32)

    inputs["numerical_features"] = numerical_data

    # Prediksi kecocokan oleh DeepFM V3.
    predictions = model.predict(inputs, verbose=0).ravel()

    candidates["recommendation_score"] = predictions

    # Alasan rekomendasi.
    def explain(row):
        reasons = []

        if row["expanded"]:
            reasons.append("Kandidat tambahan dari perluasan kesulitan")

        if row["quiz_score_before"] < 60:
            reasons.append("Penguatan topik dengan kemampuan awal rendah")
        elif row["quiz_score_before"] < 80:
            reasons.append("Latihan untuk meningkatkan penguasaan topik")
        else:
            reasons.append("Tantangan untuk mengembangkan kemampuan")

        if row["material_type_preference"] == 1:
            reasons.append("Sesuai preferensi jenis materi")

        return "; ".join(reasons)

    candidates["reason"] = candidates.apply(explain, axis=1)

    # Ranking berdasarkan skor DeepFM.
    recommendations = candidates.sort_values(
        "recommendation_score",
        ascending=False
    ).head(top_k)

    print("\n" + "=" * 60)
    print(f"LEARNLY V4 - ADAPTIVE DIFFICULTY")
    print(f"REKOMENDASI UNTUK {student_id}")
    print("=" * 60)

    print(f"Kelas siswa       : {grade}")
    print(f"Rata-rata diagnostik: {average_score:.2f}")
    print(f"Prioritas kesulitan: {', '.join(allowed_difficulty)}")
    print(f"Preferensi materi : {preferred_type}")
    print(f"Jumlah kandidat   : {len(candidates)}")
    print(f"Jumlah rekomendasi: {len(recommendations)}")

    for rank, (_, item) in enumerate(
        recommendations.iterrows(), start=1
    ):
        print(f"\nPeringkat {rank}")
        print("-" * 45)
        print(f"Mata pelajaran : {item['subject']}")
        print(f"Topik          : {item['topic']}")
        print(f"Jenis materi   : {item['material_type']}")
        print(f"Kesulitan      : {item['difficulty']}")
        print(f"Nilai diagnostik: {item['quiz_score_before']:.2f}")
        print(f"Skor DeepFM    : {item['recommendation_score']:.4f}")
        print(f"Alasan         : {item['reason']}")


if __name__ == "__main__":
    student_id = input(
        "Masukkan ID siswa (contoh: S0001): "
    ).strip()

    recommend_for_student(student_id)
