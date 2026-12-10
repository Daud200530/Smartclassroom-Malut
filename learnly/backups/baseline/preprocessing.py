
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


# Lokasi project
ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "interactions.csv"
OUTPUT_DIR = ROOT / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def preprocess_data():
    print("Membaca dataset...")

    df = pd.read_csv(RAW_PATH)

    # Kolom yang akan digunakan sebagai input model
    categorical_features = [
        "student_id",
        "material_id",
        "subject",
        "topic",
        "material_type",
        "grade"
    ]

    numerical_features = [
        "quiz_score_before",
        "attempts",
        "study_time_minutes"
    ]

    target = "label"

    # Validasi kolom
    required_columns = (
        categorical_features + numerical_features + [target]
    )

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(f"Kolom tidak ditemukan: {missing}")

    # Buang fitur yang menyebabkan data leakage
    df = df[required_columns].copy()

    # Pisahkan data training, validation, dan testing
    train_df, test_df = train_test_split(
        df,
        test_size=0.20,
        random_state=42,
        stratify=df[target]
    )

    train_df, val_df = train_test_split(
        train_df,
        test_size=0.125,
        random_state=42,
        stratify=train_df[target]
    )

    # Encoding fitur kategorikal
    encoders = {}

    for col in categorical_features:
        df_values = df[col].astype(str)
        categories = sorted(df_values.unique())

        mapping = {
            value: index
            for index, value in enumerate(categories)
        }

        encoders[col] = mapping

        for split_df in [train_df, val_df, test_df]:
            split_df[col] = (
                split_df[col].astype(str).map(mapping)
            )

    # Normalisasi fitur numerik
    scaler = StandardScaler()

    train_df[numerical_features] = scaler.fit_transform(
        train_df[numerical_features]
    )

    val_df[numerical_features] = scaler.transform(
        val_df[numerical_features]
    )

    test_df[numerical_features] = scaler.transform(
        test_df[numerical_features]
    )

    # Simpan dataset hasil preprocessing
    train_df.to_csv(OUTPUT_DIR / "train.csv", index=False)
    val_df.to_csv(OUTPUT_DIR / "validation.csv", index=False)
    test_df.to_csv(OUTPUT_DIR / "test.csv", index=False)

    # Simpan encoder dan scaler untuk penggunaan berikutnya
    joblib.dump(
        {
            "encoders": encoders,
            "scaler": scaler,
            "categorical_features": categorical_features,
            "numerical_features": numerical_features
        },
        OUTPUT_DIR / "preprocessing_artifacts.joblib"
    )

    print("\nPreprocessing berhasil!")

    print("Training:", train_df.shape)
    print("Validation:", val_df.shape)
    print("Testing:", test_df.shape)

    print("\nFile berhasil disimpan di:", OUTPUT_DIR)


if __name__ == "__main__":
    preprocess_data()
