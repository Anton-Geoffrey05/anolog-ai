
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

FEATURE_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_minute_features.csv"
)

df = pd.read_csv(FEATURE_PATH)

print("\n========== FEATURE DATASET VALIDATION ==========")

# 1. Dataset dimensions
print("\n1. Dataset dimensions")
print("Rows:", len(df))
print("Columns:", len(df.columns))

# 2. Duplicate time windows
print("\n2. Duplicate time windows")
duplicate_windows = df["window_start"].duplicated().sum()
print("Duplicate windows:", duplicate_windows)

# 3. Missing values
print("\n3. Missing values")
missing_values = df.isna().sum()
print(missing_values[missing_values > 0])

if missing_values.sum() == 0:
    print("No missing values found.")

# 4. Infinite numerical values
print("\n4. Infinite numerical values")
numeric_df = df.select_dtypes(include="number")

infinite_count = np.isinf(numeric_df).sum().sum()
print("Infinite values:", infinite_count)

# 5. Log count consistency
print("\n5. Severity count consistency")

severity_total = (
    df["info_count"]
    + df["warning_count"]
    + df["error_count"]
    + df["critical_count"]
)

severity_mismatches = (
    severity_total != df["total_logs"]
).sum()

print("Severity mismatches:", severity_mismatches)

# 6. Activity count validation
print("\n6. Activity count validation")

print(
    "Windows with zero logs:",
    (df["total_logs"] <= 0).sum()
)

print(
    "Windows with negative response times:",
    (df["response_time_mean"] < 0).sum()
)

print(
    "Windows with HTTP errors greater than requests:",
    (
        df["http_4xx_count"] + df["http_5xx_count"]
        > df["http_request_count"]
    ).sum()
)

# 7. Dataset labels
print("\n7. Dataset class distribution")
print(df["dataset_class"].value_counts(dropna=False))

print(
    "Known anomaly VM associations:",
    df["known_anomaly_vm_records"].sum()
)

# 8. Feature and metadata separation
print("\n8. Model feature candidates")

excluded_columns = [
    "window_start",
    "dataset_class",
    "known_anomaly_vm_records",
]

model_features = [
    column
    for column in numeric_df.columns
    if column not in excluded_columns
]

print("Number of numerical model features:", len(model_features))
print(model_features)

# 9. Timestamp ordering
print("\n9. Timestamp ordering")

timestamps = pd.to_datetime(df["window_start"])

print(
    "Chronologically sorted:",
    timestamps.is_monotonic_increasing
)

# 10. Final validation summary
checks = {
    "No duplicate windows": duplicate_windows == 0,
    "No missing values": missing_values.sum() == 0,
    "No infinite values": infinite_count == 0,
    "Severity counts match total logs": severity_mismatches == 0,
    "All windows contain logs": (df["total_logs"] > 0).all(),
    "No negative mean response times": (
        df["response_time_mean"] >= 0
    ).all(),
    "HTTP error counts are valid": (
        df["http_4xx_count"] + df["http_5xx_count"]
        <= df["http_request_count"]
    ).all(),
    "Timestamps are sorted": timestamps.is_monotonic_increasing,
}

print("\n========== FINAL VALIDATION SUMMARY ==========")

for check, passed in checks.items():
    print(f"{check}: {'PASS' if passed else 'FAIL'}")

print(
    "\nOverall result:",
    "PASS" if all(checks.values()) else "REVIEW REQUIRED",
)
