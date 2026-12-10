
import joblib
import pandas as pd

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = ROOT / "data" / "raw"
OUTPUT_DIR = ROOT / "data" / "processed"

INTERACTIONS_PATH = RAW_DIR / "interactions.csv"
MATERIALS_PATH = RAW_DIR / "materials.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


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
    "attempts",
    "study_time_minutes",
    "completion_rate",
]

TARGET = "label"


def preprocess_data():

    print("=" * 55)
    print("LEARNLY - DATA PREPROCESSING")
    print("=" * 55)

    # 1. Membaca kedua dataset
    print("\n[1] Membaca dataset...")

    interactions = pd.read_csv(INTERACTIONS_PATH)
    materials = pd.read_csv(MATERIALS_PATH)

    print("Jumlah interactions:", len(interactions))
    print("Jumlah materials:", len(materials))

    # 2. Memeriksa primary key materi
    if materials["material_id"].duplicated().any():
        raise ValueError("material_id duplikat ditemukan di materials.csv")

    # 3. Menggabungkan dataset
    print("\n[2] Menggabungkan dataset...")

    df = interactions.merge(
        materials[
            [
                "material_id",
                "difficulty",
                "grade_range",
            ]
        ],
        on="material_id",
        how="left",
        validate="many_to_one",
        indicator=True,
    )

    if (df["_merge"] != "both").any():
        raise ValueError(
            "Ada material_id pada interactions.csv "
            "yang tidak ditemukan di materials.csv"
        )

    df = df.drop(columns=["_merge"])

    print("Jumlah data setelah merge:", len(df))

    # 4. Memilih fitur
    required_columns = (
        CATEGORICAL_FEATURES
        + NUMERICAL_FEATURES
        + [TARGET]
    )

    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(
            f"Kolom tidak ditemukan: {sorted(missing)}"
        )

    df = df[required_columns].copy()

    # 5. Membersihkan data
    print("\n[3] Memeriksa data...")

    if df.isnull().any().any():
        raise ValueError(
            "Dataset memiliki missing values. "
            "Periksa dataset sumber."
        )

    if not set(df[TARGET].unique()).issubset({0, 1}):
        raise ValueError("Target label harus bernilai 0 atau 1.")

    # 6. Membagi dataset
    print("\n[4] Membagi dataset...")

    train_df, test_df = train_test_split(
        df,
        test_size=0.20,
        random_state=42,
        stratify=df[TARGET],
    )

    train_df, val_df = train_test_split(
        train_df,
        test_size=0.125,
        random_state=42,
        stratify=train_df[TARGET],
    )

    # 7. Encoding kategorikal
    print("\n[5] Encoding fitur kategorikal...")

    encoders = {}

    for col in CATEGORICAL_FEATURES:

        train_values = train_df[col].astype(str)

        categories = sorted(train_values.unique())

        # Index 0 disediakan untuk kategori tidak dikenal
        mapping = {
            value: index + 1
            for index, value in enumerate(categories)
        }

        encoders[col] = mapping

        for split_df in [train_df, val_df, test_df]:

            encoded = (
                split_df[col]
                .astype(str)
                .map(mapping)
                .fillna(0)
                .astype("int32")
            )

            split_df[col] = encoded

    vocab_sizes = {
        feature: len(encoders[feature]) + 1
        for feature in CATEGORICAL_FEATURES
    }

    # 8. Normalisasi fitur numerik
    print("\n[6] Normalisasi fitur numerik...")

    scaler = StandardScaler()

    train_df[NUMERICAL_FEATURES] = scaler.fit_transform(
        train_df[NUMERICAL_FEATURES]
    )

    val_df[NUMERICAL_FEATURES] = scaler.transform(
        val_df[NUMERICAL_FEATURES]
    )

    test_df[NUMERICAL_FEATURES] = scaler.transform(
        test_df[NUMERICAL_FEATURES]
    )

    # 9. Menyimpan dataset hasil preprocessing
    print("\n[7] Menyimpan hasil preprocessing...")

    train_df.to_csv(
        OUTPUT_DIR / "train.csv",
        index=False,
    )

    val_df.to_csv(
        OUTPUT_DIR / "validation.csv",
        index=False,
    )

    test_df.to_csv(
        OUTPUT_DIR / "test.csv",
        index=False,
    )

    # 10. Menyimpan artifacts
    artifacts = {
        "encoders": encoders,
        "scaler": scaler,
        "categorical_features": CATEGORICAL_FEATURES,
        "numerical_features": NUMERICAL_FEATURES,
        "vocab_sizes": vocab_sizes,
    }

    joblib.dump(
        artifacts,
        OUTPUT_DIR / "preprocessing_artifacts.joblib",
    )

    print("\n" + "=" * 55)
    print("PREPROCESSING BERHASIL!")
    print("=" * 55)

    print("Training   :", train_df.shape)
    print("Validation :", val_df.shape)
    print("Testing    :", test_df.shape)

    print("\nJumlah fitur kategorikal:", len(CATEGORICAL_FEATURES))
    print("Jumlah fitur numerik:", len(NUMERICAL_FEATURES))

    print("\nSemua file tersimpan di:", OUTPUT_DIR)


if __name__ == "__main__":
    preprocess_data()
