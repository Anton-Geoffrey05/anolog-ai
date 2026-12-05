
from pathlib import Path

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

# Columns that must never enter the model.
excluded_columns = [
    "window_start",
    "dataset_class",
    "known_anomaly_vm_records",
]

# Select numerical model features only.
X = df.drop(columns=excluded_columns)

print("\n========== MODEL FEATURE INSPECTION ==========")

print("\n1. Dataset shape")
print("Records:", X.shape[0])
print("Features:", X.shape[1])

# Feature statistics
print("\n2. Feature statistics")
print(X.describe().T.to_string())

# Zero-variance features
print("\n3. Zero-variance features")

zero_variance = [
    column
    for column in X.columns
    if X[column].nunique() <= 1
]

print("Zero-variance features:", zero_variance)

# Highly correlated feature pairs
print("\n4. Highly correlated feature pairs")

correlation_matrix = X.corr().abs()

correlation_threshold = 0.95

correlated_pairs = []

for i in range(len(correlation_matrix.columns)):
    for j in range(i + 1, len(correlation_matrix.columns)):

        feature_1 = correlation_matrix.columns[i]
        feature_2 = correlation_matrix.columns[j]

        correlation = correlation_matrix.iloc[i, j]

        if correlation >= correlation_threshold:
            correlated_pairs.append(
                (feature_1, feature_2, correlation)
            )

if correlated_pairs:
    for feature_1, feature_2, correlation in correlated_pairs:
        print(
            f"{feature_1} <-> {feature_2}: "
            f"{correlation:.4f}"
        )
else:
    print("No highly correlated pairs found.")

# Feature value ranges
print("\n5. Feature ranges")

for column in X.columns:
    print(
        f"{column}: "
        f"min={X[column].min():.4f}, "
        f"max={X[column].max():.4f}"
    )

print("\nModel feature inspection completed.")
