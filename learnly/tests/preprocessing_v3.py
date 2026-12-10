
import random
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = ROOT / "data" / "raw_v3"
PROCESSED_DIR = ROOT / "data" / "processed_v3"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_SEED = 20261210

CATEGORICAL_FEATURES = [
    "student_id",
    "grade",
    "material_id",
    "subject",
    "topic",
    "material_type",
    "difficulty",
    "grade_range",
]

NUMERICAL_FEATURES = [
    "quiz_score_before",
    "material_type_preference",
]


def split_by_student(data):
    rng = random.Random(RANDOM_SEED)

    train_indices = []
    validation_indices = []
    test_indices = []

    for _, group in data.groupby("student_id"):
        indices = list(group.index)
        rng.shuffle(indices)

        total = len(indices)
        train_end = int(total * 0.70)
        validation_end = int(total * 0.85)

        train_indices.extend(indices[:train_end])
        validation_indices.extend(
            indices[train_end:validation_end]
        )
        test_indices.extend(indices[validation_end:])

    train = data.loc[train_indices].copy()
    validation = data.loc[validation_indices].copy()
    test = data.loc[test_indices].copy()

    return train, validation, test


def main():
    print("MEMULAI PREPROCESSING V3")
    print("=" * 45)

    input_path = RAW_DIR / "interactions.csv"

    if not input_path.exists():
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {input_path}"
        )

    data = pd.read_csv(input_path)

    required_columns = (
        CATEGORICAL_FEATURES
        + NUMERICAL_FEATURES
        + ["label"]
    )

    missing = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing:
        raise ValueError(f"Kolom tidak ditemukan: {missing}")

    train, validation, test = split_by_student(data)

    # Membuat vocabulary hanya dari data training.
    vocabularies = {}

    for column in CATEGORICAL_FEATURES:
        categories = sorted(
            train[column].astype(str).unique()
        )

        vocabularies[column] = {
            value: index + 1
            for index, value in enumerate(categories)
        }

    # Encoding kategori. Nilai 0 untuk kategori tidak dikenal.
    for dataset in [train, validation, test]:
        for column in CATEGORICAL_FEATURES:
            dataset[column] = (
                dataset[column]
                .astype(str)
                .map(vocabularies[column])
                .fillna(0)
                .astype("int32")
            )

    # Normalisasi fitur numerik berdasarkan data training.
    scaler = StandardScaler()

    train[NUMERICAL_FEATURES] = scaler.fit_transform(
        train[NUMERICAL_FEATURES]
    )

    validation[NUMERICAL_FEATURES] = scaler.transform(
        validation[NUMERICAL_FEATURES]
    )

    test[NUMERICAL_FEATURES] = scaler.transform(
        test[NUMERICAL_FEATURES]
    )

    # Simpan dataset hasil preprocessing.
    train.to_csv(
        PROCESSED_DIR / "train.csv", index=False
    )

    validation.to_csv(
        PROCESSED_DIR / "validation.csv", index=False
    )

    test.to_csv(
        PROCESSED_DIR / "test.csv", index=False
    )

    vocab_sizes = {
        column: len(vocabularies[column]) + 1
        for column in CATEGORICAL_FEATURES
    }

    artifacts = {
        "categorical_features": CATEGORICAL_FEATURES,
        "numerical_features": NUMERICAL_FEATURES,
        "vocabularies": vocabularies,
        "vocab_sizes": vocab_sizes,
        "scaler": scaler,
    }

    joblib.dump(
        artifacts,
        PROCESSED_DIR / "preprocessing_artifacts.joblib"
    )

    print("\nPREPROCESSING V3 BERHASIL")
    print("=" * 45)
    print(f"Total data       : {len(data)}")
    print(f"Training         : {len(train)}")
    print(f"Validation       : {len(validation)}")
    print(f"Testing          : {len(test)}")

    print("\nDistribusi label:")
    for name, dataset in [
        ("Train", train),
        ("Validation", validation),
        ("Test", test),
    ]:
        print(
            f"{name:12}: "
            f"{dataset['label'].value_counts().to_dict()}"
        )

    print("\nVocabulary sizes:")
    for column, size in vocab_sizes.items():
        print(f"{column:20}: {size}")

    print(f"\nOutput: {PROCESSED_DIR}")


if __name__ == "__main__":
    main()
