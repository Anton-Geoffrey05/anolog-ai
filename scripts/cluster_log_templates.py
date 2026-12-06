
from pathlib import Path
import sys

import pandas as pd

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.services.log_clustering import (
    LogTemplateClustering,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT
    / "data/processed/openstack/openstack_preprocessed.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data/processed/openstack/openstack_log_template_clusters.csv"
)


def main():

    print("Loading OpenStack logs...")

    logs = pd.read_csv(
        INPUT_FILE,
        usecols=[
            "normalized_content",
            "level",
            "component",
        ],
    )

    print("Total records:", len(logs))

    clusterer = LogTemplateClustering(
        eps=0.35,
        min_samples=2,
    )

    print("\nGenerating templates and clustering...")

    results = clusterer.fit_predict(logs)

    results.to_csv(OUTPUT_FILE, index=False)

    cluster_count = (
        results.loc[
            results["cluster_id"] != -1,
            "cluster_id",
        ].nunique()
    )

    noise_count = (
        results["cluster_id"] == -1
    ).sum()

    print("\nCLUSTERING RESULTS")
    print("-" * 55)

    print("Unique templates:", len(results))
    print("Clusters identified:", cluster_count)
    print("Noise templates:", noise_count)
    print(
        "Templates assigned to clusters:",
        len(results) - noise_count,
    )

    print("\nTOP CLUSTERS BY FREQUENCY")

    grouped = (
        results[results["cluster_id"] != -1]
        .groupby("cluster_id")
        .agg(
            template_count=("template", "size"),
            total_log_count=("frequency", "sum"),
        )
        .sort_values(
            "total_log_count",
            ascending=False,
        )
        .head(10)
    )

    print(grouped.to_string())

    print("\nSAMPLE CLUSTERED TEMPLATES")

    for cluster_id in results.loc[
        results["cluster_id"] != -1,
        "cluster_id",
    ].drop_duplicates().head(5):

        print(f"\nCluster {cluster_id}")

        samples = results.loc[
            results["cluster_id"] == cluster_id,
            "template",
        ].head(3)

        for sample in samples:
            print("-", sample[:180])

    print("\nSaved results:", OUTPUT_FILE)
    print("\nCLUSTERING COMPLETED")


if __name__ == "__main__":
    main()
