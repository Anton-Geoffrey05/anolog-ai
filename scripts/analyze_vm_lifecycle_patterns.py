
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

# Use known anomaly associations only for exploratory comparison.
vm_df["known_group"] = vm_df["is_known_anomaly_vm"].fillna(False).astype(bool)

vm_df["content_lower"] = (
    vm_df["content"]
    .fillna("")
    .astype(str)
    .str.lower()
)

print("========== VM LIFECYCLE PATTERN ANALYSIS ==========")

# 1. Compare known-associated and other VM records.
print("\n1. VM record group sizes")

print(
    vm_df["known_group"]
    .value_counts()
    .rename(index={
        True: "Known anomaly-associated VM",
        False: "Other VMs",
    })
    .to_string()
)

# 2. Search for meaningful operational message patterns.
patterns = {
    "vm_started": r"\bvm started\b",
    "vm_stopped": r"\bvm stopped\b",
    "vm_paused": r"\bvm paused\b",
    "vm_resumed": r"\bvm resumed\b",
    "creating_image": r"creating image",
    "pending_task": r"pending task",
    "spawn_success": r"spawned successfully",
    "destroy_success": r"destroyed successfully",
    "terminating_instance": r"terminating instance",
    "deleting_instance": r"deleting instance",
    "spawn_duration": r"took\s+\d+(?:\.\d+)?\s+seconds?\s+to spawn",
    "build_duration": r"took\s+\d+(?:\.\d+)?\s+seconds?\s+to build",
    "failure": r"\bfail(?:ed|ure)?\b",
    "exception": r"\bexception\b",
    "timeout": r"\btimeout\b",
}

print("\n2. Operational message pattern counts")

for name, pattern in patterns.items():
    vm_df[name] = vm_df["content_lower"].str.contains(
        pattern,
        regex=True,
        na=False,
    )

    print(f"\n{name}")

    print(
        vm_df.groupby("known_group")[name]
        .sum()
        .rename(index={
            True: "Known anomaly-associated VM",
            False: "Other VMs",
        })
        .to_string()
    )

# 3. Extract duration values from VM messages.
print("\n3. VM operation duration analysis")

duration_pattern = (
    r"took\s+(\d+(?:\.\d+)?)\s+seconds?\s+to\s+"
    r"(spawn|build)\b"
)

extracted = vm_df["content"].fillna("").str.extract(
    duration_pattern,
    flags=re.IGNORECASE,
)

vm_df["operation_duration_seconds"] = pd.to_numeric(
    extracted[0],
    errors="coerce",
)

vm_df["duration_operation"] = extracted[1].str.lower()

duration_records = vm_df[
    vm_df["operation_duration_seconds"].notna()
]

print("Duration records:", len(duration_records))

if not duration_records.empty:
    print("\nDuration statistics by operation:")
    print(
        duration_records.groupby("duration_operation")[
            "operation_duration_seconds"
        ].describe().round(3).to_string()
    )

    print("\nDuration statistics by VM group:")
    print(
        duration_records.groupby("known_group")[
            "operation_duration_seconds"
        ].describe().round(3).to_string()
    )

# 4. Compare message patterns by dataset scenario.
print("\n4. Scenario-level operational patterns")

scenario_patterns = [
    "vm_started",
    "vm_stopped",
    "vm_paused",
    "vm_resumed",
    "creating_image",
    "pending_task",
    "spawn_success",
    "destroy_success",
    "terminating_instance",
    "deleting_instance",
    "spawn_duration",
    "build_duration",
    "failure",
    "exception",
    "timeout",
]

print(
    vm_df.groupby("dataset_class")[scenario_patterns]
    .sum()
    .T.to_string()
)

# 5. Show known anomaly-associated VM messages.
print("\n5. Known anomaly-associated VM messages")

known_records = vm_df[vm_df["known_group"]]

for message in known_records["content"].dropna().head(25):
    print("-", message)

# 6. Show messages that may indicate unusual operations.
print("\n6. Potentially important operational messages")

important_mask = (
    vm_df["pending_task"]
    | vm_df["failure"]
    | vm_df["exception"]
    | vm_df["timeout"]
)

important_records = vm_df[important_mask]

print("Potentially important records:", len(important_records))

for message in important_records["content"].dropna().head(30):
    print("-", message)

print("\n========== LIFECYCLE ANALYSIS COMPLETED ==========")
