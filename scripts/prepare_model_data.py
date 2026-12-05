
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_minute_features.csv"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
)

FEATURE_OUTPUT = OUTPUT_DIR / "openstack_model_features.csv"
METADATA_OUTPUT = OUTPUT_DIR / "openstack_model_metadata.csv"


def main():
    print("Loading engineered features...")

    df = pd.read_csv(INPUT_PATH)

    # Preserve timestamps and evaluation labels separately.
    metadata = df[
        [
            "window_start",
            "dataset_class",
            "known_anomaly_vm_records",
        ]
    ].copy()

    print("Original records:", len(df))

    # Create derived ratio features.
    df["http_request_ratio"] = np.where(
        df["total_logs"] > 0,
        df["http_request_count"] / df["total_logs"],
        0,
    )

    df["http_4xx_ratio"] = np.where(
        df["http_request_count"] > 0,
        df["http_4xx_count"] / df["http_request_count"],
        0,
    )

    # Select the final model input features.
    selected_features = [
        "total_logs",
        "warning_count",
        "error_count",
        "critical_count",
        "http_request_ratio",
        "http_4xx_ratio",
        "response_time_mean",
        "response_time_max",
        "response_time_std",
        "vm_started_count",
        "vm_stopped_count",
        "vm_resumed_count",
        "unique_components",
        "unique_vm_ids",
        "avg_content_length",
        "avg_word_count",
    ]

    X = df[selected_features].copy()

    # Validate numerical model inputs.
    if X.isna().any().any():
        raise ValueError("Missing values detected in model features.")

    if not np.isfinite(X.to_numpy()).all():
        raise ValueError("Infinite or invalid values detected.")

    # Ensure metadata is not included in model inputs.
    forbidden_columns = [
        "window_start",
        "dataset_class",
        "known_anomaly_vm_records",
        "source_file",
        "raw_log",
        "vm_id",
        "request_id",
    ]

    leaked_columns = [
        column
        for column in X.columns
        if column in forbidden_columns
    ]

    if leaked_columns:
        raise ValueError(
            f"Metadata leakage detected: {leaked_columns}"
        )

    # Save model features and evaluation metadata separately.
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    X.to_csv(FEATURE_OUTPUT, index=False)
    metadata.to_csv(METADATA_OUTPUT, index=False)

    print("\n========== MODEL DATA PREPARATION ==========")

    print("Feature dataset shape:", X.shape)
    print("Metadata dataset shape:", metadata.shape)

    print("\nSelected model features:")
    print(X.columns.tolist())

    print("\nMissing values:", X.isna().sum().sum())

    print(
        "Infinite values:",
        np.isinf(X.to_numpy()).sum(),
    )

    print("\nFeature statistics:")
    print(X.describe().T.to_string())

    print("\nModel feature file:")
    print(FEATURE_OUTPUT)

    print("\nMetadata file:")
    print(METADATA_OUTPUT)

    print("\nModel data preparation completed successfully.")


if __name__ == "__main__":
    main()
