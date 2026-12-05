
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
known = df[df["known_anomaly_vm_records"] > 0].copy()

features = [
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

print("========== VM FEATURE DISTRIBUTION ANALYSIS ==========")

# 1. Compare mean feature values.
print("\n1. Mean feature comparison")

mean_comparison = pd.DataFrame({
    "Anomaly": anomalies[features].mean(),
    "Normal": normal[features].mean(),
    "Known_Association": known[features].mean(),
})

print(mean_comparison.round(4).to_string())

# 2. Compare median feature values.
print("\n2. Median feature comparison")

median_comparison = pd.DataFrame({
    "Anomaly": anomalies[features].median(),
    "Normal": normal[features].median(),
    "Known_Association": known[features].median(),
})

print(median_comparison.round(4).to_string())

# 3. Percentage of zero values in each group.
print("\n3. Percentage of zero values")

zero_comparison = pd.DataFrame({
    "Anomaly": (anomalies[features] == 0).mean() * 100,
    "Normal": (normal[features] == 0).mean() * 100,
    "Known_Association": (known[features] == 0).mean() * 100,
})

print(zero_comparison.round(2).to_string())

# 4. Count observations containing operational signals.
print("\n4. Operational signal counts")

groups = {
    "Anomaly": anomalies,
    "Normal": normal,
    "Known_Association": known,
}

for group_name, group in groups.items():
    print(f"\n{group_name}:")

    print("Observations:", len(group))
    print(
        "With warnings:",
        int((group["warning_count"] > 0).sum()),
    )
    print(
        "With errors:",
        int((group["error_count"] > 0).sum()),
    )
    print(
        "With critical events:",
        int((group["critical_count"] > 0).sum()),
    )
    print(
        "With HTTP requests:",
        int((group["http_request_count"] > 0).sum()),
    )
    print(
        "With response-time measurements:",
        int((group["response_time_mean"] > 0).sum()),
    )

# 5. Examine anomaly score ranges.
print("\n5. Anomaly score comparison")

for group_name, group in groups.items():
    print(f"\n{group_name}:")
    print(group["anomaly_score"].describe().round(5).to_string())

# 6. Investigate flagged observations with operational signals.
print("\n6. Flagged observations with operational signals")

signal_anomalies = anomalies[
    (anomalies["warning_count"] > 0)
    | (anomalies["error_count"] > 0)
    | (anomalies["critical_count"] > 0)
    | (anomalies["http_request_count"] > 0)
    | (anomalies["response_time_mean"] > 0)
]

print("Flagged observations with at least one signal:",
      len(signal_anomalies))

display_columns = [
    "window_start",
    "vm_id",
    "total_logs",
    "warning_count",
    "error_count",
    "critical_count",
    "http_request_count",
    "response_time_mean",
    "vm_started_count",
    "vm_stopped_count",
    "vm_paused_count",
    "vm_resumed_count",
    "anomaly_score",
]

print(
    signal_anomalies[display_columns]
    .sort_values("anomaly_score", ascending=False)
    .head(20)
    .to_string(index=False)
)

# 7. Scenario-wise feature comparison.
print("\n7. Dataset scenario feature comparison")

scenario_means = df.groupby("dataset_class")[features].mean()

print(scenario_means.round(4).T.to_string())

# 8. Final counts.
print("\n8. Summary")
print("Total observations:", len(df))
print("Flagged anomalies:", len(anomalies))
print("Known-association observations:", len(known))
print(
    "Flagged known-association observations:",
    int((known["prediction"] == -1).sum()),
)

print("\n========== FEATURE ANALYSIS COMPLETED ==========")
