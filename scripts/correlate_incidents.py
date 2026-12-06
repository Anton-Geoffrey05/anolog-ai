
from pathlib import Path
import sys

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.services.incident_correlation import (
    IncidentCorrelationService,
)


DATA_DIR = (
    PROJECT_ROOT
    / "data/processed/openstack"
)


def main():

    print("Loading original log records...")

    logs = pd.read_csv(
        DATA_DIR / "openstack_preprocessed.csv",
        usecols=[
            "timestamp",
            "level",
            "component",
            "vm_id",
            "normalized_content",
        ],
        dtype={"vm_id": "string"},
        low_memory=False,
    )

    print("Loading DBSCAN cluster assignments...")

    clusters = pd.read_csv(
        DATA_DIR / "openstack_log_template_clusters.csv"
    )

    print("Loading Isolation Forest predictions...")

    predictions = pd.read_csv(
        DATA_DIR / "openstack_anomaly_predictions.csv"
    )

    print("\nInput records:", len(logs))
    print("Available clusters:", clusters["cluster_id"].nunique())
    print("Prediction windows:", len(predictions))

    service = IncidentCorrelationService()

    print("\nCorrelating investigation candidates...")

    results = service.correlate(
        logs=logs,
        clusters=clusters,
        predictions=predictions,
    )

    output_path = (
        DATA_DIR / "openstack_incident_candidates.csv"
    )

    results.to_csv(output_path, index=False)

    print("\nCORRELATION RESULTS")
    print("-" * 55)

    print("Investigation candidates:", len(results))

    print("\nPriority distribution")

    print(
        results["priority"]
        .value_counts()
        .to_string()
    )

    print("\nIsolation Forest evidence")

    print(
        results["isolation_forest_flag"]
        .value_counts()
        .to_string()
    )

    print("\nSeverity evidence")

    print(
        results[
            [
                "warning_count",
                "error_count",
                "critical_count",
            ]
        ].sum().to_string()
    )

    print("\nTOP 10 INVESTIGATION CANDIDATES")

    display_columns = [
        "candidate_id",
        "window_start",
        "component",
        "vm_id",
        "cluster_id",
        "log_count",
        "priority",
        "evidence",
    ]

    print(
        results[display_columns]
        .head(10)
        .to_string(index=False)
    )

    print("\nSaved results:", output_path)
    print("\nINCIDENT CORRELATION COMPLETED")


if __name__ == "__main__":
    main()
