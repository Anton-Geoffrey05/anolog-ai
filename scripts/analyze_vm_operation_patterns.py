
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed" / "openstack"

FEATURE_FILE = DATA_DIR / "openstack_vm_operation_features.csv"
METADATA_FILE = DATA_DIR / "openstack_vm_operation_metadata.csv"

OPERATIONS = [
    "spawn",
    "build",
    "destroy",
    "deallocate_network",
]


def main():

    print("Loading per-VM operational datasets...")

    features = pd.read_csv(FEATURE_FILE)
    metadata = pd.read_csv(METADATA_FILE)

    # Join features with metadata for analysis only.
    data = features.merge(
        metadata,
        on="vm_id",
        how="inner",
        validate="one_to_one",
    )

    known = data[data["is_known_anomaly_vm"] == True]
    other = data[data["is_known_anomaly_vm"] == False]

    print("\n========== DATASET OVERVIEW ==========")
    print("Total VMs:", len(data))
    print("Known anomaly-associated VMs:", len(known))
    print("Other VMs:", len(other))

    # Compare operation duration distributions.
    print("\n========== OPERATION DURATION COMPARISON ==========")

    for operation in OPERATIONS:

        column = f"{operation}_duration_mean"
        count_column = f"{operation}_duration_count"

        known_values = known.loc[
            known[count_column] > 0, column
        ]

        other_values = other.loc[
            other[count_column] > 0, column
        ]

        print(f"\n--- {operation.upper()} ---")

        print("Known VM measurements:", len(known_values))
        print("Other VM measurements:", len(other_values))

        if len(known_values) == 0 or len(other_values) == 0:
            print("Insufficient measurements for comparison.")
            continue

        print("\nOther VMs:")
        print(other_values.describe(
            percentiles=[0.50, 0.90, 0.95, 0.99]
        ).round(3))

        print("\nKnown anomaly-associated VMs:")
        print(known_values.describe().round(3))

        other_median = other_values.median()
        known_median = known_values.median()

        if other_median > 0:
            ratio = known_median / other_median
            print(
                "\nKnown-to-other median ratio:",
                round(ratio, 3),
            )

        # Calculate percentile rank of each known VM.
        print("\nKnown VM percentile ranks:")

        for vm_id, value in zip(
            known.loc[known[count_column] > 0, "vm_id"],
            known_values,
        ):
            percentile = (other_values < value).mean() * 100

            print(
                f"VM: {vm_id} | "
                f"Duration: {value:.3f}s | "
                f"Above {percentile:.2f}% of other VMs"
            )

    # Display all known anomaly-associated VM measurements.
    print("\n========== KNOWN VM OPERATION DETAILS ==========")

    columns = ["vm_id", "dataset_class"]

    for operation in OPERATIONS:
        columns.extend([
            f"{operation}_duration_mean",
            f"{operation}_duration_count",
        ])

    print(
        known[columns].to_string(
            index=False
        )
    )

    # Save the four known VMs' operational measurements.
    output_file = DATA_DIR / "known_vm_operation_analysis.csv"

    known[columns].to_csv(output_file, index=False)

    print("\nAnalysis report saved to:")
    print(output_file)

    print("\n========== ANALYSIS COMPLETED ==========")


if __name__ == "__main__":
    main()
