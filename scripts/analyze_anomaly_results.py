
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
)

FEATURE_PATH = DATA_DIR / "openstack_model_features.csv"
METADATA_PATH = DATA_DIR / "openstack_model_metadata.csv"
PREDICTION_PATH = DATA_DIR / "openstack_anomaly_predictions.csv"


def main():

    print("Loading model results...")

    X = pd.read_csv(FEATURE_PATH)
    metadata = pd.read_csv(METADATA_PATH)
    predictions = pd.read_csv(PREDICTION_PATH)

    # Verify that the three datasets refer to the same windows.
    if not (
        X.shape[0] == metadata.shape[0] == predictions.shape[0]
    ):
        raise ValueError("Dataset row counts do not match.")

    if not (
        metadata["window_start"].astype(str).equals(
            predictions["window_start"].astype(str)
        )
    ):
        raise ValueError("Prediction and metadata timestamps differ.")

    results = pd.concat(
        [
            metadata.reset_index(drop=True),
            X.reset_index(drop=True),
            predictions[
                [
                    "anomaly_prediction",
                    "anomaly_score",
                    "decision_score",
                    "anomaly_status",
                ]
            ].reset_index(drop=True),
        ],
        axis=1,
    )

    # Ensure timestamps use the same data type before merging.
    results["window_start"] = pd.to_datetime(results["window_start"])

    print("\n========== 1. ANOMALY DISTRIBUTION ==========")

    print(
        pd.crosstab(
            results["dataset_class"],
            results["anomaly_status"],
            margins=True,
        )
    )

    print("\n========== 2. KNOWN ANOMALY VM ASSOCIATIONS ==========")

    print(
        results.groupby("anomaly_status")[
            "known_anomaly_vm_records"
        ].agg(["count", "sum", "mean"]).to_string()
    )

    print("\n========== 3. ANOMALY SCORE BY SCENARIO ==========")

    print(
        results.groupby("dataset_class")[
            "anomaly_score"
        ].describe().round(5).to_string()
    )

    print("\n========== 4. FEATURE MEDIAN COMPARISON ==========")

    feature_columns = X.columns.tolist()

    comparison = results.groupby("anomaly_status")[
        feature_columns
    ].median().T

    comparison["difference"] = (
        comparison["Anomaly"] - comparison["Normal"]
    )

    print(comparison.round(4).to_string())

    print("\n========== 5. TOP 15 SUSPICIOUS WINDOWS ==========")

    top_anomalies = results.sort_values(
        "anomaly_score",
        ascending=False,
    ).head(15)

    display_columns = [
        "window_start",
        "dataset_class",
        "anomaly_score",
        "known_anomaly_vm_records",
        "total_logs",
        "warning_count",
        "error_count",
        "http_request_ratio",
        "http_4xx_ratio",
        "response_time_mean",
        "response_time_max",
        "unique_components",
    ]

    print(
        top_anomalies[display_columns].to_string(index=False)
    )

    print("\n========== 6. KNOWN ANOMALY VM RECORDS ==========")

    print(
        "Total known anomaly VM associations:",
        results["known_anomaly_vm_records"].sum(),
    )

    print(
        "Associations in predicted anomaly windows:",
        results.loc[
            results["anomaly_prediction"] == -1,
            "known_anomaly_vm_records",
        ].sum(),
    )

    print(
        "Associations in predicted normal windows:",
        results.loc[
            results["anomaly_prediction"] == 1,
            "known_anomaly_vm_records",
        ].sum(),
    )

    print("\nAnomaly investigation completed.")


if __name__ == "__main__":
    main()
