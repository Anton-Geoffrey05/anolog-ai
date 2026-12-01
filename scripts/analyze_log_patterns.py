import re
from pathlib import Path

import pandas as pd


# 1. Locate processed EDA dataset

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_eda_records.csv"
)


# 2. Load the dataset

df = pd.read_csv(
    DATASET_PATH,
    dtype={"vm_id": "string"},
    low_memory=False
)

content = df["content"].fillna("")


# 3. Identify API request patterns

http_methods = content.str.extract(
    r'"(GET|POST|PUT|DELETE|PATCH|HEAD)\s',
    flags=re.IGNORECASE
)[0]

print("\n========== HTTP METHODS ==========")
print(http_methods.value_counts())


# 4. Identify HTTP status codes

status_codes = content.str.extract(
    r"status:\s*(\d{3})"
)[0]

print("\n========== HTTP STATUS CODES ==========")
print(status_codes.value_counts())


# 5. Identify request IDs

request_ids = content.str.findall(
    r"req-[0-9a-fA-F-]{36}"
)

request_count = request_ids.str.len().sum()

print("\n========== REQUEST IDENTIFIERS ==========")
print("Records containing request IDs:", request_count)


# 6. Identify VM lifecycle events

lifecycle_pattern = (
    r"VM Started|VM Paused|VM Stopped|VM Resumed"
)

lifecycle_events = content.str.extract(
    f"({lifecycle_pattern})",
    flags=re.IGNORECASE
)[0]

print("\n========== VM LIFECYCLE EVENTS ==========")
print(lifecycle_events.value_counts())


# 7. Identify response times

response_times = content.str.extract(
    r"time:\s*([0-9]+(?:\.[0-9]+)?)"
)[0]

response_times = pd.to_numeric(
    response_times,
    errors="coerce"
)

print("\n========== RESPONSE TIME ANALYSIS ==========")

print("Records with response times:", response_times.count())

print(response_times.describe())


# 8. Identify log severity distribution by scenario

print("\n========== SEVERITY BY DATASET CLASS ==========")

print(
    pd.crosstab(
        df["dataset_class"],
        df["level"]
    )
)


# 9. Display representative log messages

print("\n========== SAMPLE API REQUESTS ==========")

print(
    content[http_methods.notna()]
    .head(5)
    .to_string(index=False)
)

print("\n========== SAMPLE LIFECYCLE EVENTS ==========")

print(
    content[lifecycle_events.notna()]
    .head(5)
    .to_string(index=False)
)


print("\nLOG PATTERN ANALYSIS COMPLETED")