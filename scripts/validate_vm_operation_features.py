
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = PROJECT_ROOT / "data" / "processed" / "openstack"

FEATURE_FILE = DATA_DIR / "openstack_vm_operation_features.csv"
METADATA_FILE = DATA_DIR / "openstack_vm_operation_metadata.csv"


def main():

    print("Loading per-VM operational features...")

    features = pd.read_csv(FEATURE_FILE)
    metadata = pd.read_csv(METADATA_FILE)

    print("\nDataset shapes:")
    print("Features:", features.shape)
    print("Metadata:", metadata.shape)

    # 1. Check expected observation count
    print("\n1. Observation count")
    print("Expected: 2069")
    print("Actual:", len(features))

    # 2. Check unique VM identifiers
    print("\n2. VM identifier validation")

    print("Unique VMs:", features["vm_id"].nunique())
    print("Duplicate VM IDs:", features["vm_id"].duplicated().sum())

    # 3. Check missing values
    print("\n3. Missing value validation")

    print("Missing feature values:", features.isna().sum().sum())
    print("Missing metadata values:", metadata.isna().sum().sum())

    # 4. Check numerical features
    print("\n4. Numerical feature validation")

    numeric_features = features.drop(columns=["vm_id"])

    print("Numeric columns:", numeric_features.select_dtypes(
        include=np.number
    ).shape[1])

    print(
        "Infinite values:",
        np.isinf(
            numeric_features.select_dtypes(include=np.number)
        ).sum().sum()
    )

    # 5. Check negative values
    print("\n5. Negative value validation")

    negative_counts = (
        numeric_features.select_dtypes(include=np.number) < 0
    ).sum()

    print(negative_counts[negative_counts > 0])

    # 6. Check operation duration columns
    print("\n6. Operation duration validation")

    duration_columns = [
        column for column in features.columns
        if "duration_mean" in column or "duration_max" in column
    ]

    for column in duration_columns:
        print(
            column,
            "negative values:",
            (features[column] < 0).sum()
        )

    # 7. Check operation count columns
    print("\n7. Operation count validation")

    count_columns = [
        column for column in features.columns
        if "duration_count" in column
    ]

    for column in count_columns:
        print(
            column,
            "total measurements:",
            features[column].sum()
        )

    # 8. Check feature and metadata alignment
    print("\n8. Feature and metadata alignment")

    feature_ids = set(features["vm_id"])
    metadata_ids = set(metadata["vm_id"])

    print("Same VM identifiers:", feature_ids == metadata_ids)

    # 9. Check scenario consistency
    print("\n9. Scenario consistency")

    print(metadata["dataset_class_count"].value_counts())

    # 10. Verify known anomaly metadata
    print("\n10. Known anomaly metadata")

    print(
        metadata["is_known_anomaly_vm"].value_counts(dropna=False)
    )

    print(
        "Known anomaly VM count:",
        metadata["is_known_anomaly_vm"].sum()
    )

    # 11. Verify metadata is separate from model features
    print("\n11. Metadata separation")

    forbidden_columns = [
        "dataset_class",
        "dataset_class_count",
        "is_known_anomaly_vm",
        "source_file_count",
    ]

    leaked_columns = [
        column for column in forbidden_columns
        if column in features.columns
    ]

    print("Metadata leakage columns:", leaked_columns)

    print("\n========== VALIDATION COMPLETED ==========")


if __name__ == "__main__":
    main()
