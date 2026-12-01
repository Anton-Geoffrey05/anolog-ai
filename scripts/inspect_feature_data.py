
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_preprocessed.csv"
)

df = pd.read_csv(
    DATASET_PATH,
    dtype={
        "vm_id": "string",
        "lifecycle_event": "string",
    },
    low_memory=False,
)

df["timestamp"] = pd.to_datetime(df["timestamp"])

print("\n========== DATASET OVERVIEW ==========")
print("Total records:", len(df))
print("Total columns:", len(df.columns))

print("\n========== TIMESTAMP DISTRIBUTION ==========")
print("Start:", df["timestamp"].min())
print("End:", df["timestamp"].max())
print("Unique timestamps:", df["timestamp"].nunique())

print("\n========== RECORDS PER MINUTE ==========")
records_per_minute = (
    df.set_index("timestamp")
    .resample("1min")
    .size()
)

print(records_per_minute.describe())

print("\n========== RECORDS PER 5 MINUTES ==========")
records_per_5min = (
    df.set_index("timestamp")
    .resample("5min")
    .size()
)

print(records_per_5min.describe())

print("\n========== SEVERITY DISTRIBUTION ==========")
print(df["level"].value_counts(dropna=False))

print("\n========== HTTP STATUS DISTRIBUTION ==========")
print(df["http_status"].value_counts(dropna=False).head(15))

print("\n========== LIFECYCLE EVENTS ==========")
print(df["lifecycle_event"].value_counts(dropna=False))

print("\n========== COMPONENT DISTRIBUTION ==========")
print(df["component"].value_counts().head(10))

print("\n========== VM ID AVAILABILITY ==========")
print("Records with VM ID:", df["vm_id"].notna().sum())
print("Records without VM ID:", df["vm_id"].isna().sum())

print("\nInspection completed successfully.")
