
from pathlib import Path
import re

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_preprocessed.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "openstack"

FEATURES_PATH = OUTPUT_DIR / "openstack_vm_operation_features.csv"
METADATA_PATH = OUTPUT_DIR / "openstack_vm_operation_metadata.csv"


print("Loading preprocessed OpenStack logs...")

df = pd.read_csv(
    INPUT_PATH,
    low_memory=False,
    dtype={"vm_id": "string"},
)

# Retain records associated with a VM.
vm_df = df[df["vm_id"].notna()].copy()

vm_df["is_known_anomaly_vm"] = (
    vm_df["is_known_anomaly_vm"]
    .fillna(False)
    .astype(bool)
)

content = vm_df["content"].fillna("").astype(str)

print("VM-associated records:", len(vm_df))
print("Unique VM identifiers:", vm_df["vm_id"].nunique())


# --------------------------------------------------
# 1. Extract operational duration measurements
# --------------------------------------------------

print("\nExtracting operation durations...")

duration_pattern = (
    r"took\s+(\d+(?:\.\d+)?)\s+seconds?\s+to\s+"
    r"(spawn|build|destroy|deallocate\s+network)\b"
)

duration_data = content.str.extract(
    duration_pattern,
    flags=re.IGNORECASE,
)

vm_df["operation_duration"] = pd.to_numeric(
    duration_data[0],
    errors="coerce",
)

vm_df["operation_type"] = (
    duration_data[1]
    .str.lower()
    .str.replace(r"\s+", "_", regex=True)
)

duration_records = vm_df[
    vm_df["operation_duration"].notna()
].copy()

print("Extracted duration records:", len(duration_records))
print("\nOperation distribution:")
print(duration_records["operation_type"].value_counts())


# --------------------------------------------------
# 2. Identify pending-task messages
# --------------------------------------------------

print("\nIdentifying pending-task messages...")

vm_df["pending_task"] = content.str.contains(
    "pending task",
    case=False,
    regex=False,
)


# --------------------------------------------------
# 3. Aggregate general VM-level features
# --------------------------------------------------

print("\nAggregating per-VM features...")

features = vm_df.groupby("vm_id").agg(
    total_logs=("vm_id", "size"),
    unique_components=("component", "nunique"),
    avg_content_length=("content_length", "mean"),
    avg_word_count=("word_count", "mean"),
    pending_task_count=("pending_task", "sum"),
)

# Lifecycle event counts.
lifecycle_events = [
    "VM Started",
    "VM Stopped",
    "VM Paused",
    "VM Resumed",
]

for event in lifecycle_events:
    column_name = (
        event.lower()
        .replace(" ", "_")
        + "_count"
    )

    counts = (
        vm_df.assign(
            event_match=vm_df["lifecycle_event"].eq(event).fillna(False)
        )
        .groupby("vm_id")["event_match"]
        .sum()
    )

    features[column_name] = counts


# --------------------------------------------------
# 4. Aggregate operation duration features
# --------------------------------------------------

print("\nCreating operation duration features...")

operations = [
    "spawn",
    "build",
    "destroy",
    "deallocate_network",
]

for operation in operations:

    operation_rows = duration_records[
        duration_records["operation_type"] == operation
    ]

    if operation_rows.empty:
        continue

    grouped = operation_rows.groupby("vm_id")[
        "operation_duration"
    ].agg(["mean", "max", "count"])

    features[f"{operation}_duration_mean"] = (
        grouped["mean"].reindex(features.index)
    )

    features[f"{operation}_duration_max"] = (
        grouped["max"].reindex(features.index)
    )

    features[f"{operation}_duration_count"] = (
        grouped["count"].reindex(features.index)
    )


# Missing duration measurements are represented as zero,
# with their corresponding duration_count features retained.
features = features.fillna(0)


# --------------------------------------------------
# 5. Create separate metadata
# --------------------------------------------------

print("\nCreating VM metadata...")

metadata = vm_df.groupby("vm_id").agg(
    dataset_class=("dataset_class", "first"),
    dataset_class_count=("dataset_class", "nunique"),
    is_known_anomaly_vm=("is_known_anomaly_vm", "max"),
    source_file_count=("source_file", "nunique"),
)

# Keep VM identifiers available for investigation,
# but do not use them as model input.
features = features.reset_index()
metadata = metadata.reset_index()


# --------------------------------------------------
# 6. Save outputs
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

features.to_csv(FEATURES_PATH, index=False)
metadata.to_csv(METADATA_PATH, index=False)


# --------------------------------------------------
# 7. Display results
# --------------------------------------------------

print("\n========== PER-VM FEATURE ENGINEERING RESULTS ==========")

print("VM observations:", len(features))
print("Feature columns:", len(features.columns))
print("Metadata columns:", len(metadata.columns))

print("\nKnown anomaly-associated VMs:")
print(int(metadata["is_known_anomaly_vm"].sum()))

print("\nDataset scenario distribution:")
print(metadata["dataset_class"].value_counts())

print("\nScenario consistency check:")
print(metadata["dataset_class_count"].value_counts())

print("\nOperation duration coverage:")

for operation in operations:
    count_column = f"{operation}_duration_count"

    if count_column in features.columns:
        print(
            operation,
            "- VMs with measurements:",
            int((features[count_column] > 0).sum()),
        )

print("\nSample feature records:")
print(features.head(5).to_string(index=False))

print("\nFeature output:", FEATURES_PATH)
print("Metadata output:", METADATA_PATH)

print("\nPer-VM operational feature engineering completed.")
