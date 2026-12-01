import re
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. Define project paths
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATASET_DIR = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "loghub"
    / "openstack"
    / "extracted"
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "openstack"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. Define dataset files
# --------------------------------------------------

LOG_FILES = {
    "openstack_abnormal.log": "abnormal_scenario",
    "openstack_normal1.log": "normal",
    "openstack_normal2.log": "normal",
}


# --------------------------------------------------
# 3. Read anomaly VM identifiers
# --------------------------------------------------

labels_path = DATASET_DIR / "anomaly_labels.txt"

anomaly_vm_ids = set(
    re.findall(
        r"[0-9a-fA-F-]{36}",
        labels_path.read_text(encoding="utf-8")
    )
)

print("Anomaly VM identifiers:", len(anomaly_vm_ids))


# --------------------------------------------------
# 4. Define log parsing pattern
# --------------------------------------------------

log_pattern = re.compile(
    r"^(?P<source_file>\S+)\s+"
    r"(?P<timestamp>\d{4}-\d{2}-\d{2} "
    r"\d{2}:\d{2}:\d{2}\.\d+)\s+"
    r"(?P<pid>\d+)\s*"
    r"(?P<level>DEBUG|INFO|WARNING|ERROR|CRITICAL|"
    r"FATAL|AUDIT|TRACE)\s+"
    r"(?P<component>\S+)"
    r"(?:\s+(?P<content>.*))?$",
    re.IGNORECASE
)

vm_pattern = re.compile(
    r"\[instance:\s*([0-9a-fA-F-]{36})\]"
)


# --------------------------------------------------
# 5. Read and parse all log files
# --------------------------------------------------

records = []

for filename, dataset_class in LOG_FILES.items():

    file_path = DATASET_DIR / filename

    print(f"\nProcessing: {filename}")

    with file_path.open("r", encoding="utf-8", errors="replace") as file:

        for line_number, line in enumerate(file, start=1):

            raw_log = line.rstrip("\r\n")

            match = log_pattern.match(raw_log)

            if match:

                record = match.groupdict()
                record["content"] = record["content"] or ""

                vm_match = vm_pattern.search(record["content"])

                vm_id = vm_match.group(1) if vm_match else None

                record["pid"] = int(record["pid"])
                record["dataset_class"] = dataset_class
                record["vm_id"] = vm_id

                record["is_known_anomaly_vm"] = (
                    vm_id in anomaly_vm_ids
                    if vm_id
                    else False
                )

                record["raw_log"] = raw_log

                records.append(record)

            else:

                records.append({
                    "source_file": filename,
                    "dataset_class": dataset_class,
                    "raw_log": raw_log,
                    "parse_failed": True
                })


# --------------------------------------------------
# 6. Create DataFrame
# --------------------------------------------------

df = pd.DataFrame(records)

# Ensure the parsing status column always exists
if "parse_failed" not in df.columns:
    df["parse_failed"] = False

df["parse_failed"] = (
    df["parse_failed"]
    .fillna(False)
    .astype(bool)
)

# Convert timestamps into datetime objects
df["timestamp"] = pd.to_datetime(
    df["timestamp"],
    errors="coerce"
)


# --------------------------------------------------
# 7. Display dataset statistics
# --------------------------------------------------

print("\n========== DATASET OVERVIEW ==========")

print("Total records:", len(df))

print("\nRecords by source file:")
print(df["source_file"].value_counts())

print("\nRecords by dataset class:")
print(df["dataset_class"].value_counts())


# --------------------------------------------------
# 8. Analyze log levels
# --------------------------------------------------

print("\n========== LOG LEVEL DISTRIBUTION ==========")

print(
    df["level"]
    .value_counts(dropna=False)
)


# --------------------------------------------------
# 9. Analyze OpenStack components
# --------------------------------------------------

print("\n========== TOP 10 COMPONENTS ==========")

print(
    df["component"]
    .value_counts()
    .head(10)
)


# --------------------------------------------------
# 10. Analyze timestamps
# --------------------------------------------------

print("\n========== TIMESTAMP ANALYSIS ==========")

print("Earliest timestamp:", df["timestamp"].min())

print("Latest timestamp:", df["timestamp"].max())


# --------------------------------------------------
# 11. Analyze anomaly VM associations
# --------------------------------------------------

print("\n========== ANOMALY VM ANALYSIS ==========")

print(
    "Records associated with known anomaly VMs:",
    df["is_known_anomaly_vm"].sum()
)

print(
    "Unique VM identifiers found:",
    df["vm_id"].nunique()
)


# --------------------------------------------------
# 12. Check data quality
# --------------------------------------------------

print("\n========== DATA QUALITY ==========")

print("Parsing failures:", df["parse_failed"].sum())

print("Exact duplicate raw log lines:", df["raw_log"].duplicated().sum())

print("\nMissing values:")
print(df.isnull().sum())

# --------------------------------------------------
# 13. Inspect failed records
# --------------------------------------------------

failed_records = df[df["parse_failed"] == True]

print("\n========== FAILED LOG RECORDS ==========")

for _, row in failed_records.iterrows():
    print("\nSource:", row["source_file"])
    print("Raw log:", repr(row["raw_log"]))


# --------------------------------------------------
# 14. Save processed records
# --------------------------------------------------

output_path = OUTPUT_DIR / "openstack_eda_records.csv"

df.to_csv(output_path, index=False)

print("\nEDA records saved to:")
print(output_path)

print("\nEDA COMPLETED SUCCESSFULLY")