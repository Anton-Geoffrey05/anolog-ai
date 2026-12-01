import re
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. Define project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_eda_records.csv"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
)

OUTPUT_PATH = OUTPUT_DIR / "openstack_preprocessed.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. Load the EDA dataset
# --------------------------------------------------

df = pd.read_csv(
    INPUT_PATH,
    dtype={"vm_id": "string"},
    low_memory=False
)

print("\n========== PREPROCESSING STARTED ==========")
print("Original records:", len(df))


# --------------------------------------------------
# 3. Handle missing message values
# --------------------------------------------------

df["content"] = df["content"].fillna("")

df["vm_id"] = df["vm_id"].replace("", pd.NA)

print("Empty messages preserved:", (df["content"] == "").sum())


# --------------------------------------------------
# 4. Normalize timestamps
# --------------------------------------------------

df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    errors="coerce"
)

# Extract useful time-based features

df["event_date"] = df["timestamp"].dt.date

df["event_hour"] = df["timestamp"].dt.hour

df["event_day_of_week"] = df["timestamp"].dt.day_of_week


# --------------------------------------------------
# 5. Normalize log messages
# --------------------------------------------------

df["normalized_content"] = (
    df["content"]
    .str.strip()
    .str.replace(r"\s+", " ", regex=True)
)


# --------------------------------------------------
# 6. Extract HTTP methods
# --------------------------------------------------

df["http_method"] = df["content"].str.extract(
    r'"(GET|POST|PUT|DELETE|PATCH|HEAD)\s',
    flags=re.IGNORECASE
)[0].str.upper()


# --------------------------------------------------
# 7. Extract HTTP status codes
# --------------------------------------------------

df["http_status"] = pd.to_numeric(
    df["content"].str.extract(
        r"status:\s*(\d{3})"
    )[0],
    errors="coerce"
).astype("Int64")


# --------------------------------------------------
# 8. Extract response times
# --------------------------------------------------

df["response_time"] = pd.to_numeric(
    df["content"].str.extract(
        r"time:\s*([0-9]+(?:\.[0-9]+)?)"
    )[0],
    errors="coerce"
)


# --------------------------------------------------
# 9. Extract request identifiers
# --------------------------------------------------

df["request_id"] = df["content"].str.extract(
    r"(req-[0-9a-fA-F-]{36})"
)[0]


# --------------------------------------------------
# 10. Extract VM lifecycle events
# --------------------------------------------------

lifecycle_pattern = (
    r"(VM Started|VM Paused|VM Stopped|VM Resumed)"
)

df["lifecycle_event"] = df["content"].str.extract(
    lifecycle_pattern,
    flags=re.IGNORECASE
)[0]


# --------------------------------------------------
# 11. Create basic message features
# --------------------------------------------------

df["content_length"] = (
    df["normalized_content"].str.len()
)

df["word_count"] = (
    df["normalized_content"]
    .str.split()
    .str.len()
)


# --------------------------------------------------
# 12. Select normalized dataset columns
# --------------------------------------------------

selected_columns = [
    "source_file",
    "timestamp",
    "pid",
    "level",
    "component",
    "content",
    "normalized_content",
    "vm_id",
    "dataset_class",
    "is_known_anomaly_vm",
    "http_method",
    "http_status",
    "response_time",
    "request_id",
    "lifecycle_event",
    "event_date",
    "event_hour",
    "event_day_of_week",
    "content_length",
    "word_count",
    "raw_log"
]

processed_df = df[selected_columns].copy()


# --------------------------------------------------
# 13. Validate processed dataset
# --------------------------------------------------

print("\n========== PREPROCESSING VALIDATION ==========")

print("Total records:", len(processed_df))

print("Total columns:", len(processed_df.columns))

print(
    "Missing timestamps:",
    processed_df["timestamp"].isna().sum()
)

print(
    "Empty messages:",
    (processed_df["content"] == "").sum()
)

print(
    "Records with VM IDs:",
    processed_df["vm_id"].notna().sum()
)

print(
    "Records with request IDs:",
    processed_df["request_id"].notna().sum()
)

print(
    "Records with HTTP methods:",
    processed_df["http_method"].notna().sum()
)

print(
    "Records with response times:",
    processed_df["response_time"].notna().sum()
)


# --------------------------------------------------
# 14. Save processed dataset
# --------------------------------------------------

processed_df.to_csv(
    OUTPUT_PATH,
    index=False
)

print("\nProcessed dataset saved to:")
print(OUTPUT_PATH)

print("\nPREPROCESSING COMPLETED SUCCESSFULLY")