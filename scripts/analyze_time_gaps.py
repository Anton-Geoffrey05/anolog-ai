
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

print("\n========== SOURCE FILE DISTRIBUTION ==========")

print(
    df.groupby(["source_file", "dataset_class"], dropna=False)
    .size()
    .to_string()
)

print("\n========== TIME ACTIVITY BY SOURCE FILE ==========")

for source_file, group in df.groupby("source_file"):

    group = group.sort_values("timestamp")

    start = group["timestamp"].min()
    end = group["timestamp"].max()

    minute_counts = (
        group.set_index("timestamp")
        .resample("1min")
        .size()
    )

    active_minutes = minute_counts[minute_counts > 0]
    empty_minutes = (minute_counts == 0).sum()

    print(f"\nSource file: {source_file}")
    print("Records:", len(group))
    print("Start:", start)
    print("End:", end)
    print("Total minute windows:", len(minute_counts))
    print("Active minute windows:", len(active_minutes))
    print("Empty minute windows:", empty_minutes)

    if not active_minutes.empty:
        print("Average records per active minute:", round(active_minutes.mean(), 2))
        print("Median records per active minute:", active_minutes.median())
        print("Maximum records per minute:", active_minutes.max())

print("\n========== TIME GAP ANALYSIS ==========")

sorted_timestamps = df["timestamp"].sort_values()

time_gaps = sorted_timestamps.diff().dropna()

print("Largest gap between consecutive log records:")
print(time_gaps.max())

print("\nTop 10 largest time gaps:")

print(
    time_gaps.sort_values(ascending=False)
    .head(10)
    .to_string(index=False)
)

print("\nTime-gap investigation completed.")
