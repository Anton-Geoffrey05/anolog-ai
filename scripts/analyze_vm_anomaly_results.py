
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_vm_anomaly_predictions.csv"
)

df = pd.read_csv(DATA_PATH)

anomalies = df[df["prediction"] == -1].copy()
normal = df[df["prediction"] == 1].copy()

print("========== VM ANOMALY INVESTIGATION ==========")

# 1. Overall prediction statistics
print("\n1. Prediction statistics")
print("Total observations:", len(df))
print("Anomalies:", len(anomalies))
print("Normal:", len(normal))
print(
    "Anomaly percentage:",
    round(len(anomalies) / len(df) * 100, 2),
)

# 2. Investigate low-activity observations
print("\n2. Low-activity investigation")

for threshold in [1, 2, 5, 10]:
    anomaly_count = (anomalies["total_logs"] <= threshold).sum()
    normal_count = (normal["total_logs"] <= threshold).sum()

    print(f"\nVM-minute windows with <= {threshold} logs:")
    print("Flagged anomalies:", int(anomaly_count))
    print("Normal predictions:", int(normal_count))
    print(
        "Percentage of all flagged anomalies:",
        round(anomaly_count / len(anomalies) * 100, 2),
        "%",
    )

print("\nTotal logs distribution among predictions:")
print(
    df.groupby("prediction_label")["total_logs"].describe()
)

# 3. Compare feature medians
comparison_columns = [
    "total_logs",
    "info_count",
    "warning_count",
    "error_count",
    "critical_count",
    "http_request_count",
    "http_4xx_count",
    "http_5xx_count",
    "response_time_mean",
    "response_time_max",
    "response_time_std",
    "vm_started_count",
    "vm_stopped_count",
    "vm_paused_count",
    "vm_resumed_count",
    "unique_components",
    "unique_request_ids",
    "avg_content_length",
    "avg_word_count",
    "http_request_ratio",
    "http_4xx_ratio",
]

print("\n3. Feature median comparison")
print(
    df.groupby("prediction_label")[comparison_columns]
    .median()
    .T.to_string()
)

# 4. Investigate known anomaly associations
print("\n4. Known anomaly association investigation")

known_rows = df[df["known_anomaly_vm_records"] > 0]

print("Observations containing known associations:", len(known_rows))
print(
    "Total known anomaly VM records:",
    int(known_rows["known_anomaly_vm_records"].sum()),
)

print("\nPrediction distribution:")
print(known_rows["prediction_label"].value_counts())

print("\nKnown association observations:")
print(
    known_rows[
        [
            "window_start",
            "vm_id",
            "total_logs",
            "warning_count",
            "error_count",
            "http_request_count",
            "response_time_mean",
            "known_anomaly_vm_records",
            "prediction_label",
            "anomaly_score",
        ]
    ].sort_values("window_start").to_string(index=False)
)

# 5. Scenario-wise anomaly percentages
print("\n5. Scenario-wise anomaly percentages")

scenario_summary = (
    df.groupby("dataset_class")
    .agg(
        total_observations=("prediction", "size"),
        detected_anomalies=("prediction", lambda x: (x == -1).sum()),
    )
)

scenario_summary["anomaly_percentage"] = (
    scenario_summary["detected_anomalies"]
    / scenario_summary["total_observations"]
    * 100
)

print(scenario_summary.to_string())

# 6. Inspect anomaly score and activity distributions
print("\n6. Anomaly score statistics")
print(
    df.groupby("prediction_label")["anomaly_score"]
    .describe()
    .to_string()
)

# 7. Top anomalies with more than two log records
print("\n7. Flagged observations with more than two logs")

higher_activity = anomalies[
    anomalies["total_logs"] > 2
].sort_values("anomaly_score", ascending=False)

print("Count:", len(higher_activity))

print(
    higher_activity[
        [
            "window_start",
            "vm_id",
            "total_logs",
            "warning_count",
            "error_count",
            "critical_count",
            "response_time_mean",
            "response_time_max",
            "anomaly_score",
        ]
    ].head(15).to_string(index=False)
)

print("\n========== INVESTIGATION COMPLETED ==========")
