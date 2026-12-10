
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from deepfm import build_deepfm

DATA_DIR = ROOT / "data" / "processed_v3"
MODEL_DIR = ROOT / "models"

MODEL_DIR.mkdir(parents=True, exist_ok=True)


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


def main():
    print("MEMULAI TRAINING DEEPFM V3")
    print("=" * 45)

    # Load dataset
    train = pd.read_csv(DATA_DIR / "train.csv")
    validation = pd.read_csv(DATA_DIR / "validation.csv")

    # Load preprocessing artifacts
    artifacts = joblib.load(
        DATA_DIR / "preprocessing_artifacts.joblib"
    )

    categorical_features = artifacts["categorical_features"]
    numerical_features = artifacts["numerical_features"]
    vocab_sizes = artifacts["vocab_sizes"]

    # Prepare input
    X_train = prepare_inputs(
        train, categorical_features, numerical_features
    )

    X_validation = prepare_inputs(
        validation, categorical_features, numerical_features
    )

    y_train = train["label"].to_numpy(dtype=np.float32)
    y_validation = validation["label"].to_numpy(
        dtype=np.float32
    )

    print(f"Training samples   : {len(train)}")
    print(f"Validation samples : {len(validation)}")
    print(f"Categorical features: {len(categorical_features)}")
    print(f"Numerical features : {len(numerical_features)}")

    # Build DeepFM model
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

    # Training
    history = model.fit(
        X_train,
        y_train,
        validation_data=(X_validation, y_validation),
        epochs=30,
        batch_size=32,
        callbacks=[early_stopping],
        verbose=1,
    )

    # Save model
    model_path = MODEL_DIR / "deepfm_v3.keras"
    model.save(model_path)

    # Save training history
    history_df = pd.DataFrame(history.history)
    history_path = DATA_DIR / "train_history.csv"
    history_df.to_csv(history_path, index=False)

    # Best metrics
    best_val_auc = max(history.history["val_auc"])
    best_val_loss = min(history.history["val_loss"])

    print("\nTRAINING V3 BERHASIL")
    print("=" * 45)
    print(f"Best Validation AUC  : {best_val_auc:.4f}")
    print(f"Best Validation Loss : {best_val_loss:.4f}")
    print(f"Model saved          : {model_path}")
    print(f"History saved        : {history_path}")


if __name__ == "__main__":
    main()
