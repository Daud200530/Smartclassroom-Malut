
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from deepfm import FMInteraction

def precision_at_k(relevant, recommended, k=5):
    recommended = recommended[:k]
    if len(recommended) == 0:
        return 0.0

    hits = sum(item in relevant for item in recommended)
    return hits / len(recommended)


def recall_at_k(relevant, recommended, k=5):
    if len(relevant) == 0:
        return 0.0

    recommended = recommended[:k]
    hits = sum(item in relevant for item in recommended)

    return hits / len(relevant)


def ndcg_at_k(relevant, recommended, k=5):
    recommended = recommended[:k]

    dcg = sum(
        1 / np.log2(i + 2)
        for i, item in enumerate(recommended)
        if item in relevant
    )

    ideal_hits = min(len(relevant), k)

    idcg = sum(
        1 / np.log2(i + 2)
        for i in range(ideal_hits)
    )

    return dcg / idcg if idcg > 0 else 0.0


def evaluate_model():
    processed_dir = ROOT / "data" / "processed"

    test_data = pd.read_csv(processed_dir / "test.csv")

    artifacts = joblib.load(
        processed_dir / "preprocessing_artifacts.joblib"
    )

    categorical = artifacts["categorical_features"]
    numerical = artifacts["numerical_features"]

    model = tf.keras.models.load_model(
    ROOT / "models" / "deepfm.keras",
    custom_objects={
        "FMInteraction": FMInteraction,
        "Learnly>FMInteraction": FMInteraction
    }
)

    # Membentuk input test
    model_inputs = {}

    for feature in categorical:
        model_inputs[feature] = (
            test_data[feature]
            .to_numpy(dtype=np.int32)
            .reshape(-1, 1)
        )

    model_inputs["numerical_features"] = (
        test_data[numerical].to_numpy(dtype=np.float32)
    )

    # Prediksi
    scores = model.predict(
        model_inputs,
        verbose=0
    ).flatten()

    test_data["prediction_score"] = scores

    # Menghitung metrik Top-5 per siswa
    precision_scores = []
    recall_scores = []
    ndcg_scores = []

    for student_id, group in test_data.groupby("student_id"):
        group = group.sort_values(
            "prediction_score",
            ascending=False
        )

        recommended = group["material_id"].tolist()

        relevant = group.loc[
            group["label"] == 1,
            "material_id"
        ].tolist()

        if not relevant:
            continue

        precision_scores.append(
            precision_at_k(relevant, recommended, k=5)
        )

        recall_scores.append(
            recall_at_k(relevant, recommended, k=5)
        )

        ndcg_scores.append(
            ndcg_at_k(relevant, recommended, k=5)
        )

    print("\nHASIL EVALUASI MODEL DEEPFM")
    print("=" * 45)

    if not precision_scores:
        print("Tidak ada data relevan untuk dievaluasi.")
        return

    print(
        "Precision@5:",
        round(np.mean(precision_scores), 4)
    )

    print(
        "Recall@5:",
        round(np.mean(recall_scores), 4)
    )

    print(
        "NDCG@5:",
        round(np.mean(ndcg_scores), 4)
    )


if __name__ == "__main__":
    evaluate_model()
