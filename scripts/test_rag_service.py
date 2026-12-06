
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from backend.app.services.rag_service import RAGService


def main():

    findings_path = (
        "data/processed/openstack/"
        "openstack_root_cause_findings.csv"
    )

    print("Loading RCA findings...")

    findings = pd.read_csv(findings_path)

    if findings.empty:
        print("No RCA findings available.")
        return

    print(f"Loaded {len(findings)} RCA findings")

    rag = RAGService()

    # Select one Nova and one Identity finding.
    test_findings = []

    nova = findings[
        findings["rule_id"] == "NOVA_IMAGE_DISK_FAILURE"
    ]

    identity = findings[
        findings["rule_id"] == "IDENTITY_TOKEN_VALIDATION_FAILURE"
    ]

    if not nova.empty:
        test_findings.append(nova.iloc[0].to_dict())

    if not identity.empty:
        test_findings.append(identity.iloc[0].to_dict())

    for finding in test_findings:

        print("\n" + "=" * 75)
        print("GENERATING INCIDENT REPORT")
        print("=" * 75)

        result = rag.generate_report(
            finding=finding,
            top_k=3,
        )

        print("Finding ID:", result["finding_id"])
        print("Provider:", result["provider"])
        print("Retrieved chunks:", result["retrieved_chunks"])
        print("\nREPORT:\n")
        print(result["report"])

    print("\nRAG SERVICE TEST COMPLETED")


if __name__ == "__main__":
    main()
