
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from deepfm import build_deepfm


def load_data():
    processed_dir = ROOT / "data" / "processed"

    train_df = pd.read_csv(processed_dir / "train.csv")
    val_df = pd.read_csv(processed_dir / "validation.csv")

    artifacts = joblib.load(
        processed_dir / "preprocessing_artifacts.joblib"
    )

    categorical_features = artifacts["categorical_features"]
    numerical_features = artifacts["numerical_features"]
    vocab_sizes = artifacts["vocab_sizes"]

    return (
        train_df,
        val_df,
        artifacts,
        categorical_features,
        numerical_features,
        vocab_sizes,
    )


def prepare_inputs(df, categorical_features, numerical_features):
    inputs = {}

    for feature in categorical_features:
        inputs[feature] = (
            df[feature]
            .to_numpy(dtype=np.int32)
            .reshape(-1, 1)
        )

    inputs["numerical_features"] = (
        df[numerical_features].to_numpy(dtype=np.float32)
    )

    return inputs


def main():
    tf.keras.utils.set_random_seed(42)

    print("=" * 55)
    print("LEARNLY - DEEPFM TRAINING")
    print("=" * 55)

    # 1. Memuat dataset
    print("\n[1] Memuat dataset...")

    (
        train_df,
        val_df,
        artifacts,
        categorical_features,
        numerical_features,
        vocab_sizes,
    ) = load_data()

    print("Training data:", train_df.shape)
    print("Validation data:", val_df.shape)

    # 2. Menyiapkan input
    print("\n[2] Menyiapkan fitur...")

    X_train = prepare_inputs(
        train_df,
        categorical_features,
        numerical_features,
    )

    X_val = prepare_inputs(
        val_df,
        categorical_features,
        numerical_features,
    )

    y_train = train_df["label"].to_numpy(dtype=np.float32)
    y_val = val_df["label"].to_numpy(dtype=np.float32)

    print("Fitur kategorikal:", len(categorical_features))
    print("Fitur numerik:", len(numerical_features))

    # 3. Membangun model
    print("\n[3] Membangun model DeepFM...")

    model = build_deepfm(
        categorical_features=categorical_features,
        numerical_features=numerical_features,
        vocab_sizes=vocab_sizes,
        embedding_dim=8,
    )

    model.summary()

    # 4. Callback
    early_stopping = tf.keras.callbacks.EarlyStopping(
        monitor="val_auc",
        mode="max",
        patience=5,
        restore_best_weights=True,
    )

    # 5. Training
    print("\n[4] Memulai training...")

    history = model.fit(
        X_train,
        y_train,
        validation_data=(X_val, y_val),
        epochs=30,
        batch_size=32,
        callbacks=[early_stopping],
        verbose=1,
    )

    # 6. Menyimpan model
    model_dir = ROOT / "models"
    model_dir.mkdir(parents=True, exist_ok=True)

    model_path = model_dir / "deepfm.keras"
    model.save(model_path)

    # 7. Hasil training
    best_val_auc = max(history.history["val_auc"])

    print("\n" + "=" * 55)
    print("TRAINING BERHASIL!")
    print("=" * 55)

    print("Model tersimpan:", model_path)
    print("Epoch dijalankan:", len(history.history["loss"]))
    print("Validation AUC terbaik:", round(best_val_auc, 4))


if __name__ == "__main__":
    main()
