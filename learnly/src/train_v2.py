
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf

import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from deepfm import build_deepfm


DATA_DIR = ROOT / "data" / "processed_v2"
MODEL_DIR = ROOT / "models"
MODEL_PATH = MODEL_DIR / "deepfm_v2.keras"


def prepare_inputs(df, categorical_features, numerical_features):
    inputs = {}

    for column in categorical_features:
        inputs[column] = df[column].to_numpy(
            dtype=np.int32
        ).reshape(-1, 1)

    inputs["numerical_features"] = df[
        numerical_features
    ].to_numpy(dtype=np.float32)

    return inputs


def main():
    print("LEARNLY - DEEPFM TRAINING V2")
    print("=" * 45)

    # Load dataset
    train_df = pd.read_csv(DATA_DIR / "train.csv")
    validation_df = pd.read_csv(DATA_DIR / "validation.csv")

    # Load preprocessing artifacts
    artifacts = joblib.load(
        DATA_DIR / "preprocessing_artifacts.joblib"
    )

    categorical_features = artifacts["categorical_features"]
    numerical_features = artifacts["numerical_features"]
    vocab_sizes = artifacts["vocab_sizes"]
    target = artifacts["target"]

    # Prepare input
    X_train = prepare_inputs(
        train_df,
        categorical_features,
        numerical_features,
    )

    X_validation = prepare_inputs(
        validation_df,
        categorical_features,
        numerical_features,
    )

    y_train = train_df[target].to_numpy(dtype=np.float32)
    y_validation = validation_df[target].to_numpy(dtype=np.float32)

    print(f"Train samples      : {len(train_df)}")
    print(f"Validation samples : {len(validation_df)}")
    print(f"Categorical inputs : {len(categorical_features)}")
    print(f"Numerical inputs   : {len(numerical_features)}")

    # Reproducibility
    tf.keras.utils.set_random_seed(42)

    # Build DeepFM
    model = build_deepfm(
        categorical_features=categorical_features,
        numerical_features=numerical_features,
        vocab_sizes=vocab_sizes,
        embedding_dim=8,
    )

    model.summary()

    # Early stopping
    early_stopping = tf.keras.callbacks.EarlyStopping(
        monitor="val_auc",
        mode="max",
        patience=5,
        restore_best_weights=True,
        verbose=1,
    )

    # Train
    history = model.fit(
        X_train,
        y_train,
        validation_data=(X_validation, y_validation),
        epochs=30,
        batch_size=32,
        callbacks=[early_stopping],
        verbose=1,
    )

    # Save model separately from V1
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    model.save(MODEL_PATH)

    best_val_auc = max(history.history["val_auc"])
    best_val_loss = min(history.history["val_loss"])

    print("\nTRAINING V2 BERHASIL")
    print("=" * 45)
    print(f"Best Validation AUC  : {best_val_auc:.4f}")
    print(f"Best Validation Loss : {best_val_loss:.4f}")
    print(f"Model saved          : {MODEL_PATH}")


if __name__ == "__main__":
    main()
