
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed" / "openstack"

FEATURES_PATH = DATA_DIR / "openstack_vm_features.csv"
METADATA_PATH = DATA_DIR / "openstack_vm_metadata.csv"

features = pd.read_csv(FEATURES_PATH)
metadata = pd.read_csv(METADATA_PATH)

print("========== VM FEATURE VALIDATION ==========")

# 1. Dataset dimensions
print("\n1. Dataset dimensions")
print("Features:", features.shape)
print("Metadata:", metadata.shape)

# 2. Required columns
required_feature_columns = {
    "window_start",
    "vm_id",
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
}

required_metadata_columns = {
    "window_start",
    "vm_id",
    "dataset_class",
    "known_anomaly_vm_records",
    "source_file_count",
}

print("\n2. Required column checks")
print(
    "Missing feature columns:",
    required_feature_columns - set(features.columns),
)
print(
    "Missing metadata columns:",
    required_metadata_columns - set(metadata.columns),
)

# 3. Missing values
print("\n3. Missing-value checks")
print("Feature missing values:", int(features.isna().sum().sum()))
print("Metadata missing values:", int(metadata.isna().sum().sum()))

# 4. Duplicate VM-minute observations
print("\n4. Duplicate checks")
duplicate_count = features.duplicated(
    subset=["window_start", "vm_id"]
).sum()
print("Duplicate VM-minute observations:", int(duplicate_count))

# 5. Numerical feature validation
excluded_columns = {"window_start", "vm_id"}

model_columns = [
    column
    for column in features.columns
    if column not in excluded_columns
]

numeric_features = features[model_columns].select_dtypes(
    include=[np.number]
)

print("\n5. Model input checks")
print("Candidate numerical model features:", len(numeric_features.columns))
print("Non-numeric candidate columns:",
      set(model_columns) - set(numeric_features.columns))

infinite_count = int(
    np.isinf(numeric_features.to_numpy()).sum()
)
print("Infinite values:", infinite_count)

# 6. Metadata association checks
print("\n6. Metadata checks")
print(
    "Known anomaly VM associations:",
    int(metadata["known_anomaly_vm_records"].sum()),
)
print("\nScenario distribution:")
print(metadata["dataset_class"].value_counts())

print(
    "\nVM identifiers in feature data:",
    features["vm_id"].nunique(),
)
print(
    "VM identifiers in metadata:",
    metadata["vm_id"].nunique(),
)

# 7. Feature and metadata alignment
feature_keys = features[["window_start", "vm_id"]].copy()
metadata_keys = metadata[["window_start", "vm_id"]].copy()

print("\n7. Feature/metadata alignment")
print(
    "Feature rows:",
    len(feature_keys),
)
print(
    "Metadata rows:",
    len(metadata_keys),
)
print(
    "Matching VM-minute keys:",
    len(
        feature_keys.merge(
            metadata_keys,
            on=["window_start", "vm_id"],
            how="inner",
        )
    ),
)

# 8. Consistency checks
print("\n8. Consistency checks")
print(
    "Negative total log counts:",
    int((features["total_logs"] < 0).sum()),
)
print(
    "Negative response-time means:",
    int((features["response_time_mean"] < 0).sum()),
)
print(
    "Negative HTTP request counts:",
    int((features["http_request_count"] < 0).sum()),
)

print("\n========== VALIDATION COMPLETED ==========")
