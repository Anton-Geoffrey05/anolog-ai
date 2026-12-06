
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.services.root_cause_analyzer import RootCauseAnalyzer


def main():
    input_path = (
        PROJECT_ROOT
        / "data"
        / "processed"
        / "openstack"
        / "openstack_incident_candidates.csv"
    )

    output_path = (
        PROJECT_ROOT
        / "data"
        / "processed"
        / "openstack"
        / "openstack_root_cause_findings.csv"
    )

    print("=" * 65)
    print("ANOL OG AI - ROOT CAUSE ANALYSIS")
    print("=" * 65)

    print("\nLoading incident candidates...")
    candidates = pd.read_csv(input_path, low_memory=False)

    print(f"Loaded candidates: {len(candidates):,}")

    print("\nRunning explainable RCA rules...")
    findings = RootCauseAnalyzer.analyze(candidates)

    if findings.empty:
        print("\nNo RCA patterns matched the available candidates.")
        return

    findings.to_csv(output_path, index=False)

    print(f"\nRCA findings generated: {len(findings)}")
    print("\nFinding distribution:")
    print(findings["rule_id"].value_counts().to_string())

    print("\nConfidence distribution:")
    print(findings["confidence"].value_counts().to_string())

    print("\nGenerated findings:")
    display_columns = [
        "finding_id",
        "window_start",
        "title",
        "confidence",
        "matched_keywords",
        "max_anomaly_score",
    ]

    print(
        findings[display_columns]
        .to_string(index=False)
    )

    print(f"\nOutput saved to:\n{output_path}")

    print("\nROOT CAUSE ANALYSIS COMPLETED")


if __name__ == "__main__":
    main()
