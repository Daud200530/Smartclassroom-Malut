
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import joblib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from deepfm import build_deepfm


def run_validation():
    print("=" * 55)
    print("LEARNLY V5 - FINAL VALIDATION")
    print("=" * 55)

    # 1. Periksa file model dan preprocessing.
    model_path = ROOT / "models" / "deepfm_v3.keras"
    artifact_path = (
        ROOT / "data" / "processed_v3"
        / "preprocessing_artifacts.joblib"
    )

    assert model_path.exists(), "Model DeepFM tidak ditemukan."
    assert artifact_path.exists(), "Artifacts tidak ditemukan."
    print("[PASS] Model dan preprocessing tersedia")

    # 2. Muat data dan model.
    interactions = pd.read_csv(
        ROOT / "data" / "raw_v3" / "interactions.csv"
    )
    materials = pd.read_csv(
        ROOT / "data" / "raw_v3" / "materials.csv"
    )
    artifacts = joblib.load(artifact_path)

    import tensorflow as tf

    model = tf.keras.models.load_model(
        model_path,
        compile=False
    )
    print("[PASS] Model DeepFM berhasil dimuat")

    # 3. Profil siswa.
    student_id = "S0004"
    student = interactions[
        interactions["student_id"].astype(str) == student_id
    ]

    assert not student.empty, "Siswa tidak ditemukan."

    grade = int(student["grade"].iloc[0])
    average_score = float(
        student["quiz_score_before"].mean()
    )

    if average_score < 60:
        allowed = ["Mudah"]
        expanded = ["Sedang"]
    elif average_score < 80:
        allowed = ["Mudah", "Sedang"]
        expanded = ["Sulit"]
    else:
        allowed = ["Mudah", "Sedang", "Sulit"]
        expanded = []

    print("[PASS] Adaptive difficulty:", allowed)

    # 4. Kandidat sesuai kelas.
    def grade_match(value):
        import re
        match = re.search(r"Kelas (\d+)-(\d+)", str(value))
        if not match:
            return False
        low, high = map(int, match.groups())
        return low <= grade <= high

    candidates = materials[
        materials["grade_range"].apply(grade_match)
    ].copy()

    topic_scores = (
        student.groupby("topic")["quiz_score_before"]
        .mean()
        .to_dict()
    )

    default_score = float(np.mean(list(topic_scores.values())))

    candidates["quiz_score_before"] = (
        candidates["topic"].map(topic_scores).fillna(default_score)
    )

    preferred = student.loc[
        student["material_type_preference"] == 1,
        "material_type"
    ]

    assert not preferred.empty, "Preferensi siswa tidak tersedia."

    preferred_type = preferred.mode().iloc[0]

    candidates["material_type_preference"] = (
        candidates["material_type"] == preferred_type
    ).astype(int)

    primary = candidates[
        candidates["difficulty"].isin(allowed)
    ].copy()

    primary["expanded"] = False

    # 5. Simulasi candidate expansion secara terkontrol.
    if len(primary) >= 5 and expanded:
        test_primary = primary.head(4).copy()

        additional = candidates[
            candidates["difficulty"].isin(expanded)
        ].copy()

        additional = additional[
            ~additional["material_id"].isin(
                test_primary["material_id"]
            )
        ].copy()

        additional["expanded"] = True

        candidates = pd.concat(
            [test_primary, additional],
            ignore_index=True
        )
    else:
        candidates = primary

    assert not candidates.empty
    assert "expanded" in candidates.columns
    print("[PASS] Candidate selection dan expansion")

    # 6. Prediksi DeepFM.
    categorical = artifacts["categorical_features"]
    numerical = artifacts["numerical_features"]
    vocabularies = artifacts["vocabularies"]

    candidates["student_id"] = student_id
    candidates["grade"] = grade

    inputs = {}

    for column in categorical:
        encoded = (
            candidates[column].astype(str)
            .map(vocabularies[column])
            .fillna(0)
        )
        inputs[column] = encoded.to_numpy(
            dtype=np.int32
        ).reshape(-1, 1)

    inputs["numerical_features"] = (
        artifacts["scaler"]
        .transform(candidates[numerical])
        .astype(np.float32)
    )

    predictions = model.predict(inputs, verbose=0).ravel()

    candidates["recommendation_score"] = predictions

    assert np.isfinite(predictions).all()
    print("[PASS] Prediksi DeepFM berhasil")

    # 7. Ranking.
    recommendations = candidates.sort_values(
        "recommendation_score",
        ascending=False
    ).head(5)

    assert not recommendations.empty
    assert recommendations["recommendation_score"].is_monotonic_decreasing
    print("[PASS] Ranking rekomendasi berhasil")

    # 8. Explanation.
    def explain(row):
        reasons = []

        if row["quiz_score_before"] < 60:
            reasons.append("Perlu penguatan konsep.")
        elif row["quiz_score_before"] < 80:
            reasons.append("Membutuhkan latihan lanjutan.")
        else:
            reasons.append("Siap mendapat tantangan lebih tinggi.")

        reasons.append(
            f"Kesulitan materi: {row['difficulty']}."
        )

        if row["material_type_preference"] == 1:
            reasons.append("Sesuai preferensi materi.")

        if row["expanded"]:
            reasons.append("Berasal dari candidate expansion.")

        return " ".join(reasons)

    recommendations["reason"] = recommendations.apply(
        explain, axis=1
    )

    assert recommendations["reason"].notna().all()
    assert (recommendations["reason"].str.len() > 0).all()

    print("[PASS] Recommendation explanation berhasil")

    # 9. Ringkasan.
    print("\n" + "=" * 55)
    print("FINAL VALIDATION BERHASIL")
    print("=" * 55)
    print("Siswa              :", student_id)
    print("Kelas              :", grade)
    print("Nilai diagnostik   :", round(average_score, 2))
    print("Preferensi         :", preferred_type)
    print("Jumlah kandidat    :", len(candidates))
    print("Jumlah rekomendasi :", len(recommendations))
    print("\nTOP 5 RECOMMENDATIONS")

    print(
        recommendations[
            [
                "subject",
                "topic",
                "material_type",
                "difficulty",
                "recommendation_score",
                "expanded",
                "reason",
            ]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    run_validation()
