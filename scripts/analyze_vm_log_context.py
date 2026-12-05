
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed" / "openstack"

LOG_FILE = DATA_DIR / "openstack_preprocessed.csv"
CANDIDATE_FILE = DATA_DIR / "vm_duration_rule_candidates.csv"
METADATA_FILE = DATA_DIR / "openstack_vm_operation_metadata.csv"

KEYWORDS = [
    "error",
    "exception",
    "failed",
    "failure",
    "timeout",
    "timed out",
    "retry",
    "retrying",
    "warning",
    "traceback",
    "refused",
]


def main():

    print("Loading VM log context...")

    logs = pd.read_csv(LOG_FILE, low_memory=False)
    candidates = pd.read_csv(CANDIDATE_FILE)
    metadata = pd.read_csv(METADATA_FILE)

    message_column = "normalized_content"

    known_ids = set(
        metadata.loc[
            metadata["is_known_anomaly_vm"], "vm_id"
        ]
    )

    candidate_ids = set(candidates["vm_id"])

    logs["vm_id"] = logs["vm_id"].astype(str)

    groups = {
        "KNOWN VMS": known_ids,
        "ADDITIONAL CANDIDATES": candidate_ids,
    }

    for group_name, vm_ids in groups.items():

        group = logs[logs["vm_id"].isin(vm_ids)].copy()

        print(f"\n========== {group_name} ==========")
        print("VMs:", group["vm_id"].nunique())
        print("Total log records:", len(group))

        if "level" in group.columns:
            print("\nSeverity distribution:")
            print(group["level"].value_counts(dropna=False))

        if "component" in group.columns:
            print("\nComponent distribution:")
            print(group["component"].value_counts().head(10))

        # Search message contents for operational warning signals.
        messages = group[message_column].fillna("").astype(str)

        print("\nKeyword matches:")

        for keyword in KEYWORDS:

            mask = messages.str.contains(
                keyword,
                case=False,
                regex=False,
            )

            print(f"{keyword}: {mask.sum()}")

        # Display matching messages for manual review.
        pattern = "|".join(
            pd.Series(KEYWORDS).map(
                lambda x: x.replace("|", r"\|")
            )
        )

        matches = group[
            messages.str.contains(
                pattern,
                case=False,
                regex=True,
            )
        ]

        print("\nMatching log samples:")

        columns = [
            column for column in [
                "vm_id",
                "timestamp",
                "level",
                "component",
                message_column,
            ]
            if column in matches.columns
        ]

        if matches.empty:
            print("No keyword matches found.")
        else:
            print(matches[columns].head(30).to_string(index=False))

    print("\n========== CONTEXT ANALYSIS COMPLETED ==========")


if __name__ == "__main__":
    main()
