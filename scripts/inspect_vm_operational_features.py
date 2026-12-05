
from pathlib import Path
import re

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_preprocessed.csv"
)

df = pd.read_csv(
    DATA_PATH,
    low_memory=False,
    dtype={"vm_id": "string"},
)

vm_df = df[df["vm_id"].notna()].copy()

vm_df["is_known_anomaly_vm"] = (
    vm_df["is_known_anomaly_vm"]
    .fillna(False)
    .astype(bool)
)

print("========== CORRECTED VM OPERATIONAL INSPECTION ==========")

# 1. Extract operation durations (case-insensitive).
duration_pattern = (
    r"took\s+(\d+(?:\.\d+)?)\s+seconds?\s+to\s+"
    r"(spawn|build|destroy|deallocate\s+network)\b"
)

duration_data = vm_df["content"].fillna("").str.extract(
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

print("\n1. Operation duration counts")
print(duration_records["operation_type"].value_counts().to_string())

print("\n2. Duration statistics by VM group")

if not duration_records.empty:
    print(
        duration_records.groupby(
            ["is_known_anomaly_vm", "operation_type"]
        )["operation_duration"]
        .agg(["count", "mean", "median", "min", "max"])
        .round(3)
        .to_string()
    )

# 2. Extract resource claims using case-insensitive patterns.
content = vm_df["content"].fillna("")

resource_patterns = {
    "memory_claim_mb": (
        r"attempting claim:\s*memory\s+([\d.]+)\s*mb"
    ),
    "disk_claim_gb": (
        r"attempting claim:.*?disk\s+([\d.]+)\s*gb"
    ),
    "vcpu_claim": (
        r"attempting claim:.*?vcpus\s+([\d.]+)\s*cpu"
    ),
    "total_memory_mb": (
        r"total memory:\s*([\d.]+)\s*mb"
    ),
    "used_memory_mb": (
        r"total memory:\s*[\d.]+\s*mb,\s*used:\s*([\d.]+)\s*mb"
    ),
    "total_disk_gb": (
        r"total disk:\s*([\d.]+)\s*gb"
    ),
    "used_disk_gb": (
        r"total disk:\s*[\d.]+\s*gb,\s*used:\s*([\d.]+)\s*gb"
    ),
    "total_vcpu": (
        r"total vcpu:\s*([\d.]+)\s*vcpu"
    ),
    "used_vcpu": (
        r"total vcpu:\s*[\d.]+\s*vcpu,\s*used:\s*([\d.]+)\s*vcpu"
    ),
}

print("\n3. Resource extraction")

for feature, pattern in resource_patterns.items():
    extracted = content.str.extract(
        pattern,
        flags=re.IGNORECASE,
    )

    vm_df[feature] = pd.to_numeric(
        extracted[0],
        errors="coerce",
    )

    print(
        feature,
        "- extracted values:",
        int(vm_df[feature].notna().sum()),
    )

# 3. Resource comparison.
resource_columns = list(resource_patterns.keys())

print("\n4. Resource statistics by VM group")

print(
    vm_df.groupby("is_known_anomaly_vm")[resource_columns]
    .agg(["count", "mean", "median", "max"])
    .round(3)
    .to_string()
)

# 4. Pending-task comparison.
print("\n5. Pending-task frequency")

vm_df["pending_task"] = content.str.contains(
    "pending task",
    case=False,
    regex=False,
)

print(
    vm_df.groupby("is_known_anomaly_vm")["pending_task"]
    .agg(["count", "sum", "mean"])
    .to_string()
)

# 5. Lifecycle comparison.
print("\n6. Lifecycle event distribution")

print(
    pd.crosstab(
        vm_df["lifecycle_event"],
        vm_df["is_known_anomaly_vm"],
        dropna=False,
    ).to_string()
)

# 6. Known anomaly-associated duration records.
print("\n7. Known-associated VM duration records")

known_duration = duration_records[
    duration_records["is_known_anomaly_vm"]
]

if known_duration.empty:
    print("No known-associated duration records found.")
else:
    print(
        known_duration[
            [
                "timestamp",
                "vm_id",
                "operation_type",
                "operation_duration",
                "content",
            ]
        ].to_string(index=False)
    )

print("\n========== INSPECTION COMPLETED ==========")
