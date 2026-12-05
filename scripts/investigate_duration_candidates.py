
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed" / "openstack"

FEATURE_FILE = DATA_DIR / "openstack_vm_operation_features.csv"
METADATA_FILE = DATA_DIR / "openstack_vm_operation_metadata.csv"

SPAWN_THRESHOLD = 21.532
BUILD_THRESHOLD = 22.384


def main():

    features = pd.read_csv(FEATURE_FILE)
    metadata = pd.read_csv(METADATA_FILE)

    data = features.merge(
        metadata,
        on="vm_id",
        how="inner",
        validate="one_to_one",
    )

    # Apply the AND rule.
    candidates = data[
        (data["spawn_duration_mean"] > SPAWN_THRESHOLD)
        & (data["build_duration_mean"] > BUILD_THRESHOLD)
        & (~data["is_known_anomaly_vm"])
    ].copy()

    candidates = candidates.sort_values(
        by="spawn_duration_mean",
        ascending=False,
    )

    print("========== CANDIDATE INVESTIGATION ==========")
    print("Total candidate VMs:", len(candidates))

    print("\nScenario distribution:")
    print(candidates["dataset_class"].value_counts())

    print("\nCandidate operational details:")

    columns = [
        "vm_id",
        "dataset_class",
        "total_logs",
        "unique_components",
        "pending_task_count",
        "vm_started_count",
        "vm_stopped_count",
        "vm_paused_count",
        "vm_resumed_count",
        "spawn_duration_mean",
        "build_duration_mean",
        "destroy_duration_mean",
        "deallocate_network_duration_mean",
        "source_file_count",
    ]

    print(
        candidates[columns].to_string(index=False)
    )

    print("\n========== CANDIDATE SUMMARY ==========")

    summary_columns = [
        "total_logs",
        "pending_task_count",
        "spawn_duration_mean",
        "build_duration_mean",
        "destroy_duration_mean",
        "deallocate_network_duration_mean",
    ]

    print(
        candidates[summary_columns]
        .describe()
        .round(3)
    )

    output_file = DATA_DIR / "vm_duration_rule_candidates.csv"

    candidates[columns].to_csv(
        output_file,
        index=False,
    )

    print("\nCandidate report saved to:")
    print(output_file)

    print("\n========== INVESTIGATION COMPLETED ==========")


if __name__ == "__main__":
    main()
