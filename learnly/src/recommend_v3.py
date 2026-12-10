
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
    interactions = pd.read_csv(
        RAW_DIR / "interactions.csv"
    )

    materials = pd.read_csv(
        RAW_DIR / "materials.csv"
    )

    artifacts = joblib.load(
        PROCESSED_DIR / "preprocessing_artifacts.joblib"
    )

    model = tf.keras.models.load_model(MODEL_PATH)

    return interactions, materials, artifacts, model


def recommend_for_student(student_id, top_k=5):
    interactions, materials, artifacts, model = load_resources()

    student_data = interactions[
        interactions["student_id"] == student_id
    ]

    if student_data.empty:
        print(f"Siswa {student_id} tidak ditemukan.")
        return

    grade = int(student_data["grade"].iloc[0])

    # Ambil nilai diagnostik per topik.
    topic_scores = (
        student_data.groupby("topic")["quiz_score_before"]
        .mean()
        .to_dict()
    )

    # Ambil jenis materi yang menjadi preferensi siswa.
    preferred_types = student_data.loc[
        student_data["material_type_preference"] == 1,
        "material_type"
    ]

    if preferred_types.empty:
        print("Preferensi jenis materi tidak ditemukan.")
        return

    preferred_type = preferred_types.mode().iloc[0]

    # Pilih materi yang sesuai dengan kelas siswa.
    candidates = materials[
        materials["grade_range"].apply(
            lambda value: (
                int(value.replace("Kelas ", "").split("-")[0])
                <= grade
                <= int(value.split("-")[1])
            )
        )
    ].copy()

    
    if candidates.empty:
        print("Tidak ada materi baru untuk direkomendasikan.")
        return

    # Buat input kandidat.
    candidates["student_id"] = student_id
    candidates["grade"] = grade

    candidates["quiz_score_before"] = (
        candidates["topic"]
        .map(topic_scores)
        .fillna(np.mean(list(topic_scores.values())))
    )

    candidates["material_type_preference"] = (
        candidates["material_type"] == preferred_type
    ).astype(int)

    categorical_features = artifacts["categorical_features"]
    numerical_features = artifacts["numerical_features"]

    # Encoding kategori menggunakan vocabulary training.
    inputs = {}

    for column in categorical_features:
        vocabulary = artifacts["vocabularies"][column]

        encoded = candidates[column].map(
            vocabulary
        ).fillna(0)

        inputs[column] = encoded.to_numpy(
            dtype=np.int32
        ).reshape(-1, 1)

    # Scaling fitur numerik.
    scaler = artifacts["scaler"]

    numerical_data = scaler.transform(
        candidates[numerical_features]
    ).astype(np.float32)

    inputs["numerical_features"] = numerical_data

    # Prediksi skor kecocokan.
    predictions = model.predict(
        inputs,
        verbose=0
    ).ravel()

    candidates["prediction_score"] = predictions

    recommendations = candidates.sort_values(
        "prediction_score",
        ascending=False
    ).head(top_k)

    print("\n" + "=" * 55)
    print(f"LEARNLY - REKOMENDASI UNTUK {student_id}")
    print("=" * 55)

    print(f"Kelas siswa       : {grade}")
    print(f"Preferensi materi : {preferred_type}")
    print(f"Jumlah kandidat   : {len(candidates)}")

    for rank, (_, item) in enumerate(
        recommendations.iterrows(), start=1
    ):
        print(f"\nPeringkat {rank}")
        print("-" * 40)
        print(f"Mata pelajaran : {item['subject']}")
        print(f"Topik          : {item['topic']}")
        print(f"Jenis materi   : {item['material_type']}")
        print(f"Kesulitan      : {item['difficulty']}")
        print(
            f"Skor kecocokan : "
            f"{item['prediction_score']:.4f}"
        )


if __name__ == "__main__":
    student_id = input(
        "Masukkan ID siswa (contoh: S0001): "
    ).strip()

    recommend_for_student(student_id)
