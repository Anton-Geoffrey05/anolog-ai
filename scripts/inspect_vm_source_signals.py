
from pathlib import Path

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

print("========== VM SOURCE SIGNAL INSPECTION ==========")

print("\n1. Dataset dimensions")
print("All records:", len(df))
print("VM-associated records:", len(vm_df))

print("\n2. Available source columns")
for column in df.columns:
    print("-", column)

# Inspect likely operational signal columns.
candidate_columns = [
    "severity",
    "log_level",
    "level",
    "http_method",
    "http_status",
    "response_time",
    "lifecycle_event",
    "component",
    "source_file",
    "dataset_class",
]

print("\n3. Signal availability")

for column in candidate_columns:
    if column not in df.columns:
        continue

    print(f"\n--- {column} ---")
    print("All records - non-null:", int(df[column].notna().sum()))
    print("VM records - non-null:", int(vm_df[column].notna().sum()))

    print("\nVM-associated value distribution:")
    print(
        vm_df[column]
        .value_counts(dropna=False)
        .head(15)
        .to_string()
    )

# Find columns related to HTTP, severity and response time.
print("\n4. Automatically detected signal columns")

keywords = [
    "severity",
    "level",
    "http",
    "status",
    "response",
    "latency",
    "lifecycle",
    "event",
]

detected_columns = [
    column
    for column in df.columns
    if any(keyword in column.lower() for keyword in keywords)
]

print("Detected columns:", detected_columns)

# Inspect numerical response-time values if available.
response_columns = [
    column
    for column in df.columns
    if "response" in column.lower() or "latency" in column.lower()
]

for column in response_columns:
    print(f"\n5. Numeric inspection: {column}")

    all_values = pd.to_numeric(df[column], errors="coerce")
    vm_values = pd.to_numeric(vm_df[column], errors="coerce")

    print("All records with numeric values:", int(all_values.notna().sum()))
    print("VM records with numeric values:", int(vm_values.notna().sum()))

    print("\nAll-record statistics:")
    print(all_values.describe().to_string())

    print("\nVM-record statistics:")
    print(vm_values.describe().to_string())

# Compare severity distributions if a matching column exists.
severity_columns = [
    column
    for column in df.columns
    if column.lower() in {"severity", "log_level", "level"}
]

for column in severity_columns:
    print(f"\n6. Severity comparison: {column}")

    print("All records:")
    print(df[column].value_counts(dropna=False).to_string())

    print("\nVM-associated records:")
    print(vm_df[column].value_counts(dropna=False).to_string())

# Inspect representative normalized messages.
if "normalized_content" in vm_df.columns:
    print("\n7. Sample VM-associated normalized messages")

    for message in vm_df["normalized_content"].dropna().head(15):
        print("-", message)

print("\n========== SOURCE INSPECTION COMPLETED ==========")
