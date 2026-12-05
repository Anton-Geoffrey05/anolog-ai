
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "processed" / "openstack"

FEATURE_FILE = DATA_DIR / "openstack_vm_operation_features.csv"
METADATA_FILE = DATA_DIR / "openstack_vm_operation_metadata.csv"

SPAWN = "spawn_duration_mean"
BUILD = "build_duration_mean"


def main():

    features = pd.read_csv(FEATURE_FILE)
    metadata = pd.read_csv(METADATA_FILE)

    data = features.merge(
        metadata,
        on="vm_id",
        how="inner",
        validate="one_to_one",
    )

    known = data[data["is_known_anomaly_vm"]]
    reference = data[~data["is_known_anomaly_vm"]].copy()

    # Calculate thresholds using only the reference VMs.
    spawn_threshold = reference[SPAWN].quantile(0.99)
    build_threshold = reference[BUILD].quantile(0.99)

    print("========== REFERENCE THRESHOLDS ==========")
    print(f"Spawn 99th percentile: {spawn_threshold:.3f}s")
    print(f"Build 99th percentile: {build_threshold:.3f}s")

    # Evaluate candidate rules.
    for label, frame in [
        ("Other VMs", reference),
        ("Known anomaly-associated VMs", known),
    ]:

        spawn_flag = frame[SPAWN] > spawn_threshold
        build_flag = frame[BUILD] > build_threshold

        or_flag = spawn_flag | build_flag
        and_flag = spawn_flag & build_flag

        print(f"\n========== {label.upper()} ==========")
        print("Total VMs:", len(frame))
        print("Spawn threshold exceeded:", spawn_flag.sum())
        print("Build threshold exceeded:", build_flag.sum())
        print("OR rule flagged:", or_flag.sum())
        print("AND rule flagged:", and_flag.sum())

    # Display individual known VM results.
    print("\n========== KNOWN VM RULE RESULTS ==========")

    results = known[
        ["vm_id", SPAWN, BUILD]
    ].copy()

    results["spawn_flag"] = results[SPAWN] > spawn_threshold
    results["build_flag"] = results[BUILD] > build_threshold

    results["or_rule_flag"] = (
        results["spawn_flag"] | results["build_flag"]
    )

    results["and_rule_flag"] = (
        results["spawn_flag"] & results["build_flag"]
    )

    print(results.to_string(index=False))

    # Save the results.
    output_file = DATA_DIR / "vm_duration_rule_evaluation.csv"
    results.to_csv(output_file, index=False)

    print("\nEvaluation saved to:")
    print(output_file)

    print("\n========== EVALUATION COMPLETED ==========")


if __name__ == "__main__":
    main()
