
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from deepfm import build_deepfm


def recommend_for_student(student_id):
    raw_dir = ROOT / "data" / "raw"
    processed_dir = ROOT / "data" / "processed"

    # 1. Membaca dataset
    interactions = pd.read_csv(raw_dir / "interactions.csv")
    materials = pd.read_csv(raw_dir / "materials.csv")

    artifacts = joblib.load(
        processed_dir / "preprocessing_artifacts.joblib"
    )

    categorical = artifacts["categorical_features"]
    numerical = artifacts["numerical_features"]

    # 2. Mengambil riwayat belajar siswa
    student_data = interactions[
        interactions["student_id"] == student_id
    ]

    if student_data.empty:
        raise ValueError("Siswa tidak ditemukan.")

    # Mengambil interaksi terakhir siswa
    student = student_data.iloc[-1]
    grade = int(student["grade"])

    # 3. Memilih materi sesuai kelas siswa
    def grade_match(grade_range):
        low, high = map(
            int,
            grade_range.replace("Kelas ", "").split("-")
        )
        return low <= grade <= high

    candidates = materials[
        materials["grade_range"].apply(grade_match)
    ].copy()

    # 4. Menghitung nilai akhir rata-rata setiap materi
    mastery = (
        student_data.groupby("material_id")["quiz_score_after"]
        .mean()
    )

    candidates["previous_score"] = (
        candidates["material_id"].map(mastery)
    )

    # Materi yang belum dipelajari atau nilai akhirnya di bawah 75
    candidates = candidates[
        candidates["previous_score"].isna()
        | (candidates["previous_score"] < 75)
    ].copy()

    # Jika tidak ada materi yang memenuhi kriteria,
    # gunakan seluruh materi yang sesuai dengan kelas siswa
    if candidates.empty:
        print(
            "Tidak ada materi di bawah nilai 75. "
            "Menggunakan seluruh materi sesuai kelas."
        )

        candidates = materials[
            materials["grade_range"].apply(grade_match)
        ].copy()

        candidates["previous_score"] = (
            candidates["material_id"].map(mastery)
        )

    # 5. Membentuk data input kandidat
    candidate_df = pd.DataFrame({
        "student_id": student_id,
        "grade": grade,
        "material_id": candidates["material_id"].values,
        "subject": candidates["subject"].values,
        "topic": candidates["topic"].values,
        "material_type": candidates["material_type"].values,
        "quiz_score_before": student["quiz_score_before"],
        "attempts": student["attempts"],
        "study_time_minutes": student["study_time_minutes"]
    })

    # 6. Encoding fitur kategorikal
    for feature in categorical:
        mapping = artifacts["encoders"][feature]

        candidate_df[feature] = (
            candidate_df[feature]
            .astype(str)
            .map(mapping)
        )

        if candidate_df[feature].isna().any():
            raise ValueError(
                f"Ada kategori baru pada fitur {feature}."
            )

        candidate_df[feature] = (
            candidate_df[feature].astype(int)
        )

    # 7. Normalisasi fitur numerik
    candidate_df[numerical] = artifacts["scaler"].transform(
        candidate_df[numerical]
    )

    # 8. Membentuk input untuk DeepFM
    model_inputs = {}

    for feature in categorical:
        model_inputs[feature] = (
            candidate_df[feature]
            .to_numpy(dtype=np.int32)
            .reshape(-1, 1)
        )

    model_inputs["numerical_features"] = (
        candidate_df[numerical].to_numpy(dtype=np.float32)
    )

    # 9. Memuat model DeepFM
    model = tf.keras.models.load_model(
        ROOT / "models" / "deepfm.keras"
    )

    # 10. Melakukan prediksi
    scores = model.predict(
        model_inputs,
        verbose=0
    ).flatten()

    candidates["recommendation_score"] = scores

    # 11. Mengurutkan rekomendasi berdasarkan skor tertinggi
    top5 = candidates.sort_values(
        "recommendation_score",
        ascending=False
    ).head(5)

    # 12. Menampilkan hasil rekomendasi
    print(f"\nRekomendasi materi untuk {student_id}")
    print("=" * 55)

    for rank, (_, row) in enumerate(top5.iterrows(), start=1):
        print(f"\nPeringkat {rank}")
        print("Mata pelajaran:", row["subject"])
        print("Topik:", row["topic"])
        print("Jenis materi:", row["material_type"])
        print("Nilai sebelumnya:", row["previous_score"])
        print(
            "Skor rekomendasi:",
            round(row["recommendation_score"], 4)
        )



if __name__ == "__main__":
    print("=" * 55)
    print("             LEARNLY - DEEPFM RECOMMENDER")
    print("=" * 55)

    student_id = input("\nMasukkan ID siswa (contoh: S0001): ").strip()

    if not student_id:
        print("ID siswa tidak boleh kosong.")
    else:
        try:
            recommend_for_student(student_id)
        except ValueError as error:
            print("Error:", error)
