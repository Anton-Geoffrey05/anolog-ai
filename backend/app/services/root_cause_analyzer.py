from __future__ import annotations

import re
from typing import Any

import pandas as pd


class RootCauseAnalyzer:
    """
    Explainable, rule-based root-cause analysis for correlated log candidates.

    Findings are hypotheses supported by log evidence, not confirmed diagnoses.
    """

    RULES = [
        {
            "rule_id": "NOVA_IMAGE_DISK_FAILURE",
            "title": "Nova image-cache disk inspection failure",
            "components": ["nova.virt.libvirt.imagecache", "oslo_service.periodic_task"],
            "keywords": [
    "invaliddiskinfo",
    "qemu-img",
    "no such file or directory",
    "error during computemanager._run_image_cache_manager_pass",
],
            "cause": (
                "Nova's image-cache verification encountered a disk image that "
                "qemu-img could not inspect. The available logs indicate that "
                "the referenced instance disk file was missing."
            ),
            "alternatives": [
                "Instance cleanup or deletion may have overlapped with image-cache verification.",
                "The instance disk may have been removed or become inaccessible.",
                "A storage or filesystem problem may have affected the disk path.",
            ],
            "actions": [
                "Check whether the affected instance directory and disk file exist.",
                "Review Nova instance lifecycle, cleanup, and deletion logs.",
                "Inspect image-cache references and backing-image metadata.",
                "Check storage service health and filesystem errors.",
            ],
        },
        {
            "rule_id": "IDENTITY_TOKEN_VALIDATION_FAILURE",
            "title": "Identity service token-validation failure",
            "components": ["keystonemiddleware.auth_token"],
            "keywords": [
                "validating token",
                "unable to validate token",
                "failed to fetch token data",
                "identity server",
                "503",
            ],
            "cause": (
                "The token-validation request received an HTTP 503 response, "
                "and the middleware could not retrieve token data from the "
                "identity server."
            ),
            "alternatives": [
                "The identity service may have been temporarily unavailable.",
                "A reverse proxy or load balancer may have returned the 503 response.",
                "A network or connectivity problem may have interrupted the request.",
            ],
            "actions": [
                "Check identity service health and logs around the event.",
                "Verify connectivity from the Nova service to the identity endpoint.",
                "Inspect reverse proxy and load-balancer logs.",
                "Retry token validation after identity service recovery.",
            ],
        },
    ]

    @staticmethod
    def _safe_text(value: Any) -> str:
        if pd.isna(value):
            return ""
        return str(value)

    @classmethod
    def _row_text(cls, row: pd.Series) -> str:
        fields = [
            "component",
            "sample_template",
            "sample_message",
            "evidence",
        ]
        return " ".join(cls._safe_text(row.get(field, "")) for field in fields).lower()

    @staticmethod
    def _confidence(rule_id: str, text: str) -> str:
        if rule_id == "NOVA_IMAGE_DISK_FAILURE":
            direct_evidence = (
                "invaliddiskinfo" in text
                and "qemu-img" in text
                and "no such file or directory" in text
            )
            return "HIGH" if direct_evidence else "MEDIUM"

        if rule_id == "IDENTITY_TOKEN_VALIDATION_FAILURE":
            direct_evidence = (
                "503" in text
                and (
                    "unable to validate token" in text
                    or "failed to fetch token data" in text
                )
            )
            return "HIGH" if direct_evidence else "MEDIUM"

        return "LOW"


    @classmethod
    def analyze(cls, candidates: pd.DataFrame) -> pd.DataFrame:
        required = {
            "candidate_id",
            "window_start",
            "component",
            "sample_template",
            "sample_message",
            "evidence",
            "priority",
            "anomaly_score",
        }

        missing = required.difference(candidates.columns)
        if missing:
            raise ValueError(
                f"Missing required candidate columns: {sorted(missing)}"
            )

        findings = []

        for window, group in candidates.groupby("window_start", dropna=False):
            combined_text = " ".join(
                cls._row_text(row) for _, row in group.iterrows()
            )

            for rule in cls.RULES:
                matched_keywords = [
                    keyword
                    for keyword in rule["keywords"]
                    if keyword in combined_text
                ]

                if rule["rule_id"] == "NOVA_IMAGE_DISK_FAILURE":
                    has_disk_error = (
                        "invaliddiskinfo" in combined_text
                        and "qemu-img" in combined_text
                    )

                    has_cache_failure = (
                        "error during computemanager._run_image_cache_manager_pass"
                        in combined_text
                        and "image_cache_manager" in combined_text
                    )

                    if not (has_disk_error or has_cache_failure):
                        continue

                elif not matched_keywords:
                    continue

                evidence_rows = []

                for _, row in group.iterrows():
                    row_text = cls._row_text(row)

                    if any(
                        keyword in row_text
                        for keyword in matched_keywords
                    ):
                        evidence_rows.append({
                            "candidate_id": cls._safe_text(
                                row.get("candidate_id", "")
                            ),
                            "component": cls._safe_text(
                                row.get("component", "")
                            ),
                            "sample": cls._safe_text(
                                row.get("sample_message", "")
                            ) or cls._safe_text(
                                row.get("sample_template", "")
                            ),
                        })

                components = sorted({
                    cls._safe_text(value)
                    for value in group["component"].dropna()
                })

                scores = pd.to_numeric(
                    group["anomaly_score"],
                    errors="coerce"
                ).dropna()

                findings.append({
                    "finding_id": (
                        f"{pd.Timestamp(window).strftime('%Y%m%d%H%M')}_"
                        f"{rule['rule_id']}"
                    ),
                    "window_start": window,
                    "rule_id": rule["rule_id"],
                    "title": rule["title"],
                    "confidence": cls._confidence(
                        rule["rule_id"], combined_text
                    ),
                    "probable_root_cause": rule["cause"],
                    "alternative_causes": " | ".join(
                        rule["alternatives"]
                    ),
                    "recommended_actions": " | ".join(
                        rule["actions"]
                    ),
                    "matched_keywords": ", ".join(matched_keywords),
                    "affected_components": ", ".join(components),
                    "candidate_count": len(group),
                    "candidate_ids": ", ".join(
                        group["candidate_id"].dropna().astype(str).tolist()
                    ),
                    "evidence_examples": " | ".join(
                        f"{item['candidate_id']} "
                        f"[{item['component']}]: {item['sample']}"
                        for item in evidence_rows[:8]
                    ),
                    "max_anomaly_score": (
                        float(scores.max()) if not scores.empty else None
                    ),
                    "assessment_status": "PROBABLE_CAUSE_REQUIRES_REVIEW",
                })

        return pd.DataFrame(findings)
