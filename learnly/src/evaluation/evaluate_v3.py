
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from deepfm import build_deepfm

DATA_DIR = ROOT / "data" / "processed_v3"
MODEL_PATH = ROOT / "models" / "deepfm_v3.keras"


def prepare_inputs(data, categorical_features, numerical_features):
    inputs = {}

    for column in categorical_features:
        inputs[column] = data[column].to_numpy(
            dtype=np.int32
        ).reshape(-1, 1)

    inputs["numerical_features"] = data[
        numerical_features
    ].to_numpy(dtype=np.float32)

    return inputs


def calculate_ranking_metrics(data, k=5):
    precision_scores = []
    recall_scores = []
    ndcg_scores = []
    candidate_counts = []

    for _, group in data.groupby("student_id"):
        group = group.sort_values(
            "prediction",
            ascending=False
        )

        labels = group["label"].to_numpy()
        candidate_counts.append(len(group))

        top_k = labels[:k]
        relevant_total = labels.sum()

        # Precision menggunakan jumlah kandidat yang tersedia
        # jika kurang dari k.
        precision = top_k.sum() / min(k, len(labels))

        recall = (
            top_k.sum() / relevant_total
            if relevant_total > 0
            else 0.0
        )

        discounts = 1 / np.log2(
            np.arange(2, len(top_k) + 2)
        )

        dcg = np.sum(top_k * discounts)

        ideal_labels = np.sort(labels)[::-1][:k]
        ideal_discounts = 1 / np.log2(
            np.arange(2, len(ideal_labels) + 2)
        )

        idcg = np.sum(ideal_labels * ideal_discounts)

        ndcg = dcg / idcg if idcg > 0 else 0.0

        precision_scores.append(precision)
        recall_scores.append(recall)
        ndcg_scores.append(ndcg)

    return {
        "precision_at_5": np.mean(precision_scores),
        "recall_at_5": np.mean(recall_scores),
        "ndcg_at_5": np.mean(ndcg_scores),
        "average_candidates": np.mean(candidate_counts),
        "number_of_students": len(candidate_counts),
    }


def main():
    print("EVALUASI DEEPFM V3")
    print("=" * 45)

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model tidak ditemukan: {MODEL_PATH}"
        )

    test = pd.read_csv(DATA_DIR / "test.csv")

    artifacts = joblib.load(
        DATA_DIR / "preprocessing_artifacts.joblib"
    )

    categorical_features = artifacts["categorical_features"]
    numerical_features = artifacts["numerical_features"]

    X_test = prepare_inputs(
        test,
        categorical_features,
        numerical_features,
    )

    y_test = test["label"].to_numpy(dtype=np.int32)

    # Load model
    model = tf.keras.models.load_model(MODEL_PATH)

    # Predict
    predictions = model.predict(X_test, verbose=0).ravel()

    predicted_labels = (predictions >= 0.5).astype(int)

    # Classification metrics
    test_auc = roc_auc_score(y_test, predictions)
    accuracy = accuracy_score(y_test, predicted_labels)
    precision = precision_score(
        y_test, predicted_labels, zero_division=0
    )
    recall = recall_score(
        y_test, predicted_labels, zero_division=0
    )
    f1 = f1_score(
        y_test, predicted_labels, zero_division=0
    )

    # Ranking metrics
    ranking_data = test[
        ["student_id", "label"]
    ].copy()

    ranking_data["prediction"] = predictions

    ranking_metrics = calculate_ranking_metrics(
        ranking_data,
        k=5,
    )

    # Output
    print("\nCLASSIFICATION METRICS")
    print("=" * 45)
    print(f"Test AUC    : {test_auc:.4f}")
    print(f"Accuracy    : {accuracy:.4f}")
    print(f"Precision   : {precision:.4f}")
    print(f"Recall      : {recall:.4f}")
    print(f"F1-score    : {f1:.4f}")

    print("\nRANKING METRICS")
    print("=" * 45)
    print(
        f"Precision@5 : "
        f"{ranking_metrics['precision_at_5']:.4f}"
    )
    print(
        f"Recall@5    : "
        f"{ranking_metrics['recall_at_5']:.4f}"
    )
    print(
        f"NDCG@5      : "
        f"{ranking_metrics['ndcg_at_5']:.4f}"
    )

    print("\nEVALUATION DETAILS")
    print("=" * 45)
    print(f"Test interactions : {len(test)}")
    print(
        f"Jumlah siswa      : "
        f"{ranking_metrics['number_of_students']}"
    )
    print(
        f"Rata-rata kandidat per siswa: "
        f"{ranking_metrics['average_candidates']:.2f}"
    )

    print("\nEVALUASI V3 SELESAI")


if __name__ == "__main__":
    main()
