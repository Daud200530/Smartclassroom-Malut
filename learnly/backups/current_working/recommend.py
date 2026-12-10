
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from deepfm import FMInteraction


def recommend_for_student(student_id):
    raw_dir = ROOT / "data" / "raw"
    processed_dir = ROOT / "data" / "processed"

    # 1. Membaca dataset dan preprocessing artifacts
    interactions = pd.read_csv(raw_dir / "interactions.csv")
    materials = pd.read_csv(raw_dir / "materials.csv")

    artifacts = joblib.load(
        processed_dir / "preprocessing_artifacts.joblib"
    )

    categorical = artifacts["categorical_features"]
    numerical = artifacts["numerical_features"]

    # 2. Mengambil riwayat siswa
    student_data = interactions[
        interactions["student_id"].astype(str) == str(student_id)
    ].copy()

    if student_data.empty:
        raise ValueError("Siswa tidak ditemukan.")

    grade = int(student_data["grade"].mode().iloc[0])
    average_score = student_data["quiz_score_after"].mean()

    # 3. Menentukan prioritas kesulitan
    if average_score < 60:
        allowed_difficulty = ["Mudah"]
        expanded_difficulty = ["Sedang"]

    elif average_score < 80:
        allowed_difficulty = ["Mudah", "Sedang"]
        expanded_difficulty = ["Sulit"]

    else:
        allowed_difficulty = ["Mudah", "Sedang", "Sulit"]
        expanded_difficulty = []

    # 4. Filter materi berdasarkan rentang kelas
    def grade_match(grade_range):
        low, high = map(
            int,
            grade_range.replace("Kelas ", "").split("-")
        )
        return low <= grade <= high

    grade_candidates = materials[
        materials["grade_range"].apply(grade_match)
    ].copy()

    if grade_candidates.empty:
        raise ValueError(
            "Tidak ada materi yang sesuai dengan kelas siswa."
        )

    # 5. Menghitung nilai sebelumnya untuk setiap materi
    mastery = student_data.groupby("material_id")[
        "quiz_score_after"
    ].mean()

    grade_candidates["previous_score"] = (
        grade_candidates["material_id"].map(mastery)
    )

    # Materi belum pernah dipelajari atau nilai sebelumnya < 75
    unmastered = grade_candidates[
        grade_candidates["previous_score"].isna()
        | (grade_candidates["previous_score"] < 75)
    ].copy()

    # 6. Tahap pertama: kandidat sesuai prioritas kesulitan
    candidates = unmastered[
        unmastered["difficulty"].isin(allowed_difficulty)
    ].copy()

    candidates["expanded"] = False

    # 7. Tahap kedua: perluasan jika kandidat kurang dari 5
    if len(candidates) < 5 and expanded_difficulty:
        additional = unmastered[
            unmastered["difficulty"].isin(expanded_difficulty)
        ].copy()

        additional = additional[
            ~additional["material_id"].isin(
                candidates["material_id"]
            )
        ].copy()

        additional["expanded"] = True

        if not additional.empty:
            print(
                "\nKandidat kurang dari 5. "
                "Sistem memperluas tingkat kesulitan."
            )
            candidates = pd.concat(
                [candidates, additional],
                ignore_index=True
            )

    # 8. Fallback jika tidak ada materi yang belum dikuasai
    if candidates.empty:
        print(
            "\nSemua materi yang sesuai sudah mencapai "
            "nilai 75 atau lebih."
        )
        print(
            "Sistem menampilkan materi sesuai kelas "
            "untuk pengulangan."
        )

        candidates = grade_candidates[
            grade_candidates["difficulty"].isin(
                allowed_difficulty + expanded_difficulty
            )
        ].copy()

        candidates["expanded"] = candidates[
            "difficulty"
        ].isin(expanded_difficulty)

    if candidates.empty:
        raise ValueError(
            "Tidak tersedia kandidat materi untuk siswa ini."
        )

    # 9. Menyiapkan fitur untuk DeepFM
    candidate_df = pd.DataFrame({
        "student_id": [student_id] * len(candidates),
        "grade": [grade] * len(candidates),
        "material_id": candidates["material_id"].values,
        "subject": candidates["subject"].values,
        "topic": candidates["topic"].values,
        "material_type": candidates["material_type"].values,
        "difficulty": candidates["difficulty"].values,
        "grade_range": candidates["grade_range"].values,
    })

    # Menggunakan rata-rata riwayat siswa sebagai konteks numerik
    for feature in numerical:
        candidate_df[feature] = student_data[feature].mean()

    # Encoding fitur kategorikal
    for feature in categorical:
        mapping = artifacts["encoders"][feature]

        candidate_df[feature] = (
            candidate_df[feature]
            .astype(str)
            .map(mapping)
            .fillna(0)
            .astype("int32")
        )

    # Normalisasi fitur numerik
    candidate_df[numerical] = artifacts["scaler"].transform(
        candidate_df[numerical]
    )

    model_inputs = {}

    for feature in categorical:
        model_inputs[feature] = candidate_df[
            feature
        ].to_numpy(dtype=np.int32).reshape(-1, 1)

    model_inputs["numerical_features"] = candidate_df[
        numerical
    ].to_numpy(dtype=np.float32)

    # 10. Memuat model DeepFM
    model = tf.keras.models.load_model(
        ROOT / "models" / "deepfm.keras",
        custom_objects={
            "FMInteraction": FMInteraction,
            "Learnly>FMInteraction": FMInteraction,
        },
    )

    # 11. Prediksi skor rekomendasi
    scores = model.predict(
        model_inputs,
        verbose=0
    ).flatten()

    candidates["recommendation_score"] = scores

    # 12. Membuat alasan rekomendasi
    def recommendation_reason(row):
        if row["expanded"]:
            return (
                "Pilihan tambahan karena kandidat utama terbatas."
            )

        if pd.isna(row["previous_score"]):
            return "Materi belum pernah dipelajari siswa."

        if row["previous_score"] < 60:
            return (
                "Perlu penguatan karena nilai sebelumnya masih rendah."
            )

        if row["previous_score"] < 75:
            return (
                "Perlu latihan lanjutan untuk meningkatkan penguasaan."
            )

        return "Materi untuk pengulangan dan penguatan."

    candidates["reason"] = candidates.apply(
        recommendation_reason,
        axis=1
    )

    # 13. Ranking Top-5 menggunakan DeepFM
    top5 = candidates.sort_values(
        "recommendation_score",
        ascending=False
    ).head(5)

    # 14. Menampilkan hasil
    print("\n" + "=" * 60)
    print(f"LEARNLY - REKOMENDASI UNTUK {student_id}")
    print("=" * 60)

    print("Kelas siswa:", grade)
    print("Rata-rata nilai:", round(average_score, 2))
    print(
        "Prioritas kesulitan:",
        ", ".join(allowed_difficulty)
    )

    if expanded_difficulty:
        print(
            "Kesulitan tambahan:",
            ", ".join(expanded_difficulty)
        )

    print("Jumlah kandidat:", len(candidates))
    print("Jumlah rekomendasi:", len(top5))

    for rank, (_, row) in enumerate(top5.iterrows(), start=1):
        print(f"\nPeringkat {rank}")
        print("-" * 40)

        print("Mata pelajaran :", row["subject"])
        print("Topik          :", row["topic"])
        print("Jenis materi   :", row["material_type"])
        print("Kesulitan      :", row["difficulty"])
        print("Rentang kelas  :", row["grade_range"])

        if pd.notna(row["previous_score"]):
            print(
                "Nilai sebelumnya:",
                round(row["previous_score"], 2)
            )
        else:
            print("Nilai sebelumnya: Belum pernah dipelajari")

        print(
            "Skor rekomendasi:",
            round(row["recommendation_score"], 4)
        )

        print("Alasan:", row["reason"])


if __name__ == "__main__":
    print("=" * 60)
    print("          LEARNLY - DEEPFM RECOMMENDER")
    print("=" * 60)

    student_id = input(
        "\nMasukkan ID siswa (contoh: S0001): "
    ).strip()

    if not student_id:
        print("ID siswa tidak boleh kosong.")
    else:
        try:
            recommend_for_student(student_id)
        except (ValueError, FileNotFoundError) as error:
            print("Error:", error)