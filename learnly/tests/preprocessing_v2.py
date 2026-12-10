
import random
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder, StandardScaler


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
OUTPUT_DIR = ROOT / "data" / "processed_v2"

RANDOM_SEED = 42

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

NUMERICAL_FEATURES = ["student_prior_avg_score"]
TARGET = "label"


def split_by_student(df):
    rng = random.Random(RANDOM_SEED)

    train_parts = []
    validation_parts = []
    test_parts = []

    for _, group in df.groupby("student_id"):
        indices = list(group.index)
        rng.shuffle(indices)

        n = len(indices)
        n_test = max(1, round(n * 0.20))
        n_validation = max(1, round(n * 0.10))

        test_indices = indices[:n_test]
        validation_indices = indices[n_test:n_test + n_validation]
        train_indices = indices[n_test + n_validation:]

        train_parts.append(df.loc[train_indices])
        validation_parts.append(df.loc[validation_indices])
        test_parts.append(df.loc[test_indices])

    return (
        pd.concat(train_parts).sample(frac=1, random_state=RANDOM_SEED),
        pd.concat(validation_parts).sample(frac=1, random_state=RANDOM_SEED),
        pd.concat(test_parts).sample(frac=1, random_state=RANDOM_SEED),
    )


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    interactions = pd.read_csv(RAW_DIR / "interactions.csv")
    materials = pd.read_csv(RAW_DIR / "materials.csv")

    df = interactions.merge(
        materials,
        on="material_id",
        how="left",
        validate="many_to_one",
        suffixes=("", "_material"),
    )

    if df["grade_range"].isna().any():
        raise ValueError("Ada material yang tidak memiliki grade_range.")

    # Fitur model hanya menggunakan informasi yang tersedia sebelum rekomendasi.
    # completion_rate, attempts, study_time_minutes, quiz_score_after,
    # dan learning_gain tidak digunakan sebagai fitur model.
    train_raw, validation_raw, test_raw = split_by_student(df)

    global_prior_mean = train_raw["quiz_score_before"].mean()

    train_profile_means = train_raw.groupby("student_id")[
        "quiz_score_before"
    ].mean()

    def add_profile_feature(frame, is_training=False):
        frame = frame.copy()

        if is_training:
            # Leave-one-out: skor baris saat ini tidak ikut menghitung profilnya.
            sums = frame["student_id"].map(
                train_profile_means * train_raw.groupby("student_id")[
                    "quiz_score_before"
                ].count()
            )
            counts = frame["student_id"].map(
                train_raw.groupby("student_id")["quiz_score_before"].count()
            )

            frame["student_prior_avg_score"] = (
                (sums - frame["quiz_score_before"]) / (counts - 1).replace(0, np.nan)
            )
        else:
            frame["student_prior_avg_score"] = frame["student_id"].map(
                train_profile_means
            )

        frame["student_prior_avg_score"] = (
            frame["student_prior_avg_score"].fillna(global_prior_mean)
        )

        return frame

    train_raw = add_profile_feature(train_raw, is_training=True)
    validation_raw = add_profile_feature(validation_raw)
    test_raw = add_profile_feature(test_raw)

    encoders = {}

    for column in CATEGORICAL_FEATURES:
        encoder = LabelEncoder()
        encoder.fit(train_raw[column].astype(str))

        encoders[column] = encoder

        for frame in (train_raw, validation_raw, test_raw):
            values = frame[column].astype(str)
            known = set(encoder.classes_)

            frame[column] = values.map(
                lambda value: int(encoder.transform([value])[0]) + 1
                if value in known else 0
            )

    scaler = StandardScaler()
    train_raw[NUMERICAL_FEATURES] = scaler.fit_transform(
        train_raw[NUMERICAL_FEATURES]
    )
    validation_raw[NUMERICAL_FEATURES] = scaler.transform(
        validation_raw[NUMERICAL_FEATURES]
    )
    test_raw[NUMERICAL_FEATURES] = scaler.transform(
        test_raw[NUMERICAL_FEATURES]
    )

    keep_columns = (
        CATEGORICAL_FEATURES + NUMERICAL_FEATURES + [TARGET]
    )

    train = train_raw[keep_columns].copy()
    validation = validation_raw[keep_columns].copy()
    test = test_raw[keep_columns].copy()

    train.to_csv(OUTPUT_DIR / "train.csv", index=False)
    validation.to_csv(OUTPUT_DIR / "validation.csv", index=False)
    test.to_csv(OUTPUT_DIR / "test.csv", index=False)

    # Simpan riwayat mentah yang hanya berasal dari data training.
    history_columns = [
        "student_id",
        "grade",
        "material_id",
        "subject",
        "topic",
        "material_type",
        "difficulty",
        "grade_range",
        "quiz_score_before",
        "label",
    ]
    train_raw[history_columns].to_csv(
        OUTPUT_DIR / "train_history.csv", index=False
    )

    vocab_sizes = {
        column: len(encoders[column].classes_) + 1
        for column in CATEGORICAL_FEATURES
    }

    artifacts = {
        "categorical_features": CATEGORICAL_FEATURES,
        "numerical_features": NUMERICAL_FEATURES,
        "target": TARGET,
        "encoders": encoders,
        "scaler": scaler,
        "vocab_sizes": vocab_sizes,
        "global_prior_mean": global_prior_mean,
    }

    joblib.dump(
        artifacts,
        OUTPUT_DIR / "preprocessing_artifacts.joblib",
    )

    print("PREPROCESSING V2 BERHASIL")
    print("=" * 45)
    print(f"Train      : {len(train)}")
    print(f"Validation : {len(validation)}")
    print(f"Test       : {len(test)}")
    print(f"Fitur kategorikal : {len(CATEGORICAL_FEATURES)}")
    print(f"Fitur numerik     : {len(NUMERICAL_FEATURES)}")
    print(f"Target             : {TARGET}")
    print(f"Output             : {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
