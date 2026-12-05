
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data" / "processed" / "openstack"

FEATURE_PATH = DATA_DIR / "openstack_model_features.csv"
METADATA_PATH = DATA_DIR / "openstack_model_metadata.csv"
PREDICTION_PATH = DATA_DIR / "openstack_anomaly_predictions.csv"
PREPROCESSED_PATH = DATA_DIR / "openstack_preprocessed.csv"


def main():

    print("Loading investigation datasets...")

    features = pd.read_csv(FEATURE_PATH)

    metadata = pd.read_csv(
        METADATA_PATH,
        parse_dates=["window_start"],
    )

    predictions = pd.read_csv(
        PREDICTION_PATH,
        parse_dates=["window_start"],
    )

    raw = pd.read_csv(
        PREPROCESSED_PATH,
        dtype={
            "vm_id": "string",
            "lifecycle_event": "string",
        },
        low_memory=False,
    )

    raw["timestamp"] = pd.to_datetime(raw["timestamp"])
    raw["window_start"] = raw["timestamp"].dt.floor("min")

    # Validate dataset alignment.
    if not (
        len(features) == len(metadata) == len(predictions)
    ):
        raise ValueError("Dataset row counts do not match.")

    if not metadata["window_start"].equals(
        predictions["window_start"]
    ):
        raise ValueError("Prediction and metadata timestamps differ.")

    results = pd.concat(
        [
            metadata.reset_index(drop=True),
            features.reset_index(drop=True),
            predictions[
                [
                    "anomaly_prediction",
                    "anomaly_score",
                    "anomaly_status",
                ]
            ].reset_index(drop=True),
        ],
        axis=1,
    )

    print("\n========== 1. KNOWN ANOMALY VM WINDOWS ==========")

    known_windows = results[
        results["known_anomaly_vm_records"] > 0
    ].copy()

    print(
        "Windows containing known anomaly VM records:",
        len(known_windows),
    )

    print(
        "Total known anomaly VM associations:",
        known_windows["known_anomaly_vm_records"].sum(),
    )

    print("\nPrediction distribution:")
    print(known_windows["anomaly_status"].value_counts())

    print("\nKnown anomaly VM window details:")

    print(
        known_windows[
            [
                "window_start",
                "dataset_class",
                "known_anomaly_vm_records",
                "anomaly_status",
                "anomaly_score",
                "total_logs",
                "error_count",
                "warning_count",
                "http_request_ratio",
                "response_time_mean",
                "unique_components",
            ]
        ].to_string(index=False)
    )

    print("\n========== 2. SOURCE FILE CONTRIBUTION ==========")

    suspicious_windows = results[
        results["anomaly_prediction"] == -1
    ].copy()

    source_activity = (
        raw.groupby(["window_start", "source_file"])
        .size()
        .reset_index(name="source_records")
    )

    # Normalize both merge keys.
    suspicious_windows["window_start"] = pd.to_datetime(
        suspicious_windows["window_start"]
    ).dt.floor("min")

    source_activity["window_start"] = pd.to_datetime(
        source_activity["window_start"]
    ).dt.floor("min")

    print(
        "Suspicious timestamp type:",
        suspicious_windows["window_start"].dtype,
    )

    print(
        "Source timestamp type:",
        source_activity["window_start"].dtype,
    )

    suspicious_sources = suspicious_windows[
        ["window_start", "anomaly_score", "total_logs"]
    ].merge(
        source_activity,
        on="window_start",
        how="left",
    )

    print("\nSource file contribution to top suspicious windows:")

    top_windows = suspicious_windows.nlargest(
        15, "anomaly_score"
    )["window_start"]

    print(
        suspicious_sources[
            suspicious_sources["window_start"].isin(top_windows)
        ]
        .sort_values(
            ["anomaly_score", "source_records"],
            ascending=[False, False],
        )
        .to_string(index=False)
    )

    print("\n========== 3. LOW-ACTIVITY ANOMALIES ==========")

    print(
        "Anomalous windows with fewer than 50 logs:",
        (suspicious_windows["total_logs"] < 50).sum(),
    )

    print(
        "Anomalous windows with 50 or more logs:",
        (suspicious_windows["total_logs"] >= 50).sum(),
    )

    print("\n========== 4. ERROR-RICH WINDOWS ==========")

    error_windows = results[
        results["error_count"] > 0
    ].copy()

    print("Windows containing ERROR records:", len(error_windows))

    print("\nPrediction distribution:")
    print(error_windows["anomaly_status"].value_counts())

    print("\nTop windows by ERROR count:")

    print(
        error_windows.nlargest(10, "error_count")[
            [
                "window_start",
                "dataset_class",
                "error_count",
                "anomaly_status",
                "anomaly_score",
                "total_logs",
                "response_time_max",
            ]
        ].to_string(index=False)
    )

    print("\nInvestigation completed.")


if __name__ == "__main__":
    main()
