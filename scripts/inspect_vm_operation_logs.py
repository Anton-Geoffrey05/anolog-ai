
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "processed" / "openstack"

LOG_FILE = DATA_DIR / "openstack_preprocessed.csv"
CANDIDATE_FILE = DATA_DIR / "vm_duration_rule_candidates.csv"
METADATA_FILE = DATA_DIR / "openstack_vm_operation_metadata.csv"

DURATION_PATTERN = (
    r"took\s+\d+(?:\.\d+)?\s+seconds?\s+to\s+"
    r"(?:spawn|build|destroy|deallocate\s+network)\b"
)


def main():

    print("Loading original preprocessed logs...")

    logs = pd.read_csv(LOG_FILE)
    candidates = pd.read_csv(CANDIDATE_FILE)
    metadata = pd.read_csv(METADATA_FILE)

    known_ids = set(
        metadata.loc[
            metadata["is_known_anomaly_vm"], "vm_id"
        ]
    )

    candidate_ids = set(candidates["vm_id"])

    logs["vm_id"] = logs["vm_id"].astype(str)

    known_logs = logs[logs["vm_id"].isin(known_ids)].copy()
    candidate_logs = logs[
        logs["vm_id"].isin(candidate_ids)
    ].copy()

    # Select the available message column.
    message_column = (
        "normalized_content"
        if "normalized_content" in logs.columns
        else "content"
    )

    if message_column not in logs.columns:
        raise ValueError(
            "Could not find a message column. Available columns: "
            + str(logs.columns.tolist())
        )

    # Select useful fields that exist in this dataset.
    display_columns = [
        column for column in [
            "vm_id",
            "timestamp",
            "level",
            "component",
            "source_file",
            message_column,
        ]
        if column in logs.columns
    ]

    for group_name, group in [
        ("KNOWN ANOMALY-ASSOCIATED VMS", known_logs),
        ("ADDITIONAL CANDIDATE VMS", candidate_logs),
    ]:

        print(f"\n========== {group_name} ==========")

        operation_logs = group[
            group[message_column]
            .astype(str)
            .str.contains(DURATION_PATTERN, case=False, regex=True)
        ].copy()

        print("VMs:", group["vm_id"].nunique())
        print("Operation duration messages:", len(operation_logs))

        if "timestamp" in operation_logs.columns:
            operation_logs["timestamp"] = pd.to_datetime(
                operation_logs["timestamp"],
                errors="coerce",
            )

        operation_logs = operation_logs.sort_values(
            ["vm_id", "timestamp"]
            if "timestamp" in operation_logs.columns
            else ["vm_id"]
        )

        print(
            operation_logs[display_columns].to_string(
                index=False
            )
        )

    print("\n========== INSPECTION COMPLETED ==========")


if __name__ == "__main__":
    main()
