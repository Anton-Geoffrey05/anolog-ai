import re
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. Project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "openstack"
    / "openstack_eda_records.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "openstack"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. Load dataset
# --------------------------------------------------

df = pd.read_csv(
    DATASET_PATH,
    dtype={"vm_id": "string"},
    low_memory=False
)

print("\n========== DATASET INFORMATION ==========")

print("Total records:", len(df))
print("Total columns:", len(df.columns))

print("\nColumn data types:")
print(df.dtypes)


# --------------------------------------------------
# 3. Check class distribution
# --------------------------------------------------

print("\n========== CLASS DISTRIBUTION ==========")

class_counts = df["dataset_class"].value_counts()

class_percentages = (
    df["dataset_class"]
    .value_counts(normalize=True)
    .mul(100)
)

class_distribution = pd.DataFrame({
    "record_count": class_counts,
    "percentage": class_percentages.round(2)
})

print(class_distribution)


# --------------------------------------------------
# 4. Check missing values
# --------------------------------------------------

print("\n========== MISSING VALUE ANALYSIS ==========")

missing_values = df.isnull().sum()

missing_percentage = (
    df.isnull().mean() * 100
).round(2)

missing_report = pd.DataFrame({
    "missing_count": missing_values,
    "missing_percentage": missing_percentage
})

print(missing_report)


# --------------------------------------------------
# 5. Check VM identifier distribution
# --------------------------------------------------

print("\n========== VM IDENTIFIER ANALYSIS ==========")

print(
    "Records with VM IDs:",
    df["vm_id"].notna().sum()
)

print(
    "Records without VM IDs:",
    df["vm_id"].isna().sum()
)

print(
    "Unique VM IDs:",
    df["vm_id"].nunique()
)

print("\nVM records by dataset class:")

print(
    df.groupby("dataset_class")["vm_id"]
    .agg(
        total_records="count",
        unique_vms="nunique"
    )
)


# --------------------------------------------------
# 6. Check known anomaly VM associations
# --------------------------------------------------

print("\n========== KNOWN ANOMALY VM VALIDATION ==========")

anomaly_labels_path = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "loghub"
    / "openstack"
    / "extracted"
    / "anomaly_labels.txt"
)

anomaly_vm_ids = set(
    re.findall(
        r"[0-9a-fA-F-]{36}",
        anomaly_labels_path.read_text(encoding="utf-8")
    )
)

print("Known anomaly VM IDs:", len(anomaly_vm_ids))

df["is_known_anomaly_vm"] = (
    df["vm_id"].isin(anomaly_vm_ids)
)

print(
    "\nRecords associated with known anomaly VMs:",
    df["is_known_anomaly_vm"].sum()
)

print("\nKnown anomaly VM associations by dataset class:")

print(
    pd.crosstab(
        df["dataset_class"],
        df["is_known_anomaly_vm"]
    )
)


# --------------------------------------------------
# 7. Check HTTP response status codes
# --------------------------------------------------

print("\n========== HTTP STATUS QUALITY ==========")

status_codes = df["content"].str.extract(
    r"status:\s*(\d{3})"
)[0]

print("Records containing HTTP status:", status_codes.count())

print("\nHTTP status distribution:")
print(status_codes.value_counts(dropna=False))


# --------------------------------------------------
# 8. Check response time quality
# --------------------------------------------------

print("\n========== RESPONSE TIME QUALITY ==========")

response_times = pd.to_numeric(
    df["content"].str.extract(
        r"time:\s*([0-9]+(?:\.[0-9]+)?)"
    )[0],
    errors="coerce"
)

print("Valid response times:", response_times.count())

print("\nResponse time statistics:")
print(response_times.describe())

print(
    "\nZero or negative response times:",
    (response_times <= 0).sum()
)

print(
    "\nMissing response times:",
    response_times.isna().sum()
)


# --------------------------------------------------
# 9. Check duplicate records
# --------------------------------------------------

print("\n========== DUPLICATE ANALYSIS ==========")

print(
    "Duplicate raw logs:",
    df["raw_log"].duplicated().sum()
)

print(
    "Duplicate complete records:",
    df.duplicated().sum()
)


# --------------------------------------------------
# 10. Save quality reports
# --------------------------------------------------

missing_report.to_csv(
    OUTPUT_DIR / "missing_values_report.csv"
)

class_distribution.to_csv(
    OUTPUT_DIR / "class_distribution_report.csv"
)

print("\nQuality reports saved successfully.")

print("\nDATA QUALITY ASSESSMENT COMPLETED")