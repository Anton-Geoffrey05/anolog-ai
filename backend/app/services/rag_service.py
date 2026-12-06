import re
from pathlib import Path
from typing import Any

from backend.app.services.retrieval_engine import KnowledgeRetriever
from backend.app.services.llm_provider import (
    LLMProvider,
    LLMProviderError,
)


class RAGService:
    """
    Retrieval-Augmented Generation service for OpsSage AI.

    Combines RCA findings, log evidence, and knowledge-base
    documents to generate explainable incident assessments.
    """

    SYSTEM_PROMPT = """
You are OpsSage AI, an IT incident investigation assistant.

Rules:
1. Use only the supplied incident evidence and retrieved knowledge.
2. Clearly distinguish observed facts from probable causes.
3. Never claim that a hypothesis is a confirmed root cause.
4. Do not invent logs, metrics, timestamps, or system states.
5. Provide practical, ordered investigation recommendations.
6. Include safety precautions before suggesting destructive actions.
7. Mention when available evidence is insufficient.
8. Be concise, technical, and explainable.

Structure your response using:
- Incident Summary
- Observed Evidence
- Probable Root Cause
- Alternative Explanations
- Recommended Investigation Steps
- Safety Precautions
- Confidence and Limitations
"""
    RUNBOOKS = {
        "NOVA_IMAGE_DISK_FAILURE":
            "nova_image_cache_failure.md",

        "IDENTITY_TOKEN_VALIDATION_FAILURE":
            "identity_token_validation_failure.md",
    }

    def __init__(
        self,
        retriever: KnowledgeRetriever | None = None,
        llm_provider: LLMProvider | None = None,
    ):
        self.retriever = retriever or KnowledgeRetriever()
        self.llm_provider = llm_provider or LLMProvider()

    @staticmethod
    def _split_values(value: Any) -> list[str]:
        if value is None:
            return []

        if isinstance(value, float) and value != value:
            return []

        return [
            item.strip()
            for item in str(value).split("|")
            if item.strip()
        ]
    @staticmethod
    def _extract_safety_precautions(rule_id: str) -> list[str]:

        runbook_name = RAGService.RUNBOOKS.get(rule_id)

        if not runbook_name:
            return []

        runbook_path = (
            Path("data/knowledge_base/runbooks")
            / runbook_name
        )

        if not runbook_path.exists():
            return []

        content = runbook_path.read_text(encoding="utf-8")

        match = re.search(
            r"##\s*6\.\s*Safety Precautions\s*(.*?)(?=\n##\s|\Z)",
            content,
            re.IGNORECASE | re.DOTALL,
        )

        if not match:
            return []

        return [
            line.strip()[2:].strip()
            for line in match.group(1).splitlines()
            if line.strip().startswith("- ")
        ]
    def build_context(
        self,
        finding: dict,
        top_k: int = 3,
    ) -> dict:

        query = " ".join([
            str(finding.get("title", "")),
            str(finding.get("probable_root_cause", "")),
            str(finding.get("matched_keywords", "")),
        ]).strip()

        retrieved_chunks = self.retriever.search(
            query=query,
            top_k=top_k,
        )

        evidence = str(
            finding.get("evidence_examples", "")
        )

        context = {
            "incident": {
                "finding_id": finding.get("finding_id"),
                "title": finding.get("title"),
                "window_start": str(
                    finding.get("window_start", "")
                ),
                "confidence": finding.get("confidence"),
                "status": finding.get("assessment_status"),
            },
            "observed_evidence": evidence,
            "probable_root_cause": finding.get(
                "probable_root_cause"
            ),
            "alternative_causes": self._split_values(
                finding.get("alternative_causes")
            ),
            "recommended_actions": self._split_values(
                finding.get("recommended_actions")
            ),
            "affected_components": self._split_values(
                finding.get("affected_components")
            ),
            "safety_precautions": self._extract_safety_precautions(
                finding.get("rule_id", "")
            ),
            "retrieved_knowledge": [
                {
                    "source": chunk["source"],
                    "chunk_id": chunk["chunk_id"],
                    "content": chunk["content"],
                }
                for chunk in retrieved_chunks
            ],
        }

        return context

    def _build_prompt(self, context: dict) -> str:

        knowledge = "\n\n".join(
            (
                f"Source: {item['source']}\n"
                f"Content: {item['content']}"
            )
            for item in context["retrieved_knowledge"]
        )

        return f"""
Investigate the following IT incident using the supplied information.

INCIDENT:
{context['incident']}

OBSERVED LOG EVIDENCE:
{context['observed_evidence']}

RULE-BASED RCA HYPOTHESIS:
{context['probable_root_cause']}

ALTERNATIVE EXPLANATIONS:
{context['alternative_causes']}

EXISTING RECOMMENDED ACTIONS:
{context['recommended_actions']}

AFFECTED COMPONENTS:
{context['affected_components']}

RETRIEVED KNOWLEDGE-BASE DOCUMENTS:
{knowledge}

Prepare an explainable incident investigation report.

Do not treat the RCA hypothesis as a confirmed diagnosis.
Do not introduce unsupported facts.
"""

    @staticmethod
    def _fallback_response(context: dict) -> str:

        incident = context["incident"]

        alternatives = context["alternative_causes"]
        actions = context["recommended_actions"]
        knowledge = context["retrieved_knowledge"]

        sections = [
            "# Incident Summary",
            (
                f"{incident.get('title')}. "
                f"Finding ID: {incident.get('finding_id')}. "
                f"Event window: {incident.get('window_start')}."
            ),
            "",
            "## Observed Evidence",
            context["observed_evidence"] or (
                "No detailed evidence examples were supplied."
            ),
            "",
            "## Probable Root Cause",
            context["probable_root_cause"] or (
                "No probable cause was supplied by the RCA analyzer."
            ),
            "",
            "## Alternative Explanations",
        ]

        if alternatives:
            sections.extend(f"- {item}" for item in alternatives)
        else:
            sections.append("No alternative explanations supplied.")

        sections.extend([
            "",
            "## Recommended Investigation Steps",
        ])

        if actions:
            sections.extend(
                f"{index}. {action}"
                for index, action in enumerate(actions, start=1)
            )
        else:
            sections.append("No investigation actions supplied.")

        sections.extend([
            "",
            "## Knowledge-Base References",
        ])

        if knowledge:
            for item in knowledge:
                sections.append(
                    f"- {item['source']} "
                    f"({item['chunk_id']})"
                )
        else:
            sections.append("No relevant knowledge chunks retrieved.")

        sections.extend([
            "",
            "## Safety Precautions",
        ])

        precautions = context.get("safety_precautions", [])

        if precautions:
            sections.extend(
                f"- {item}" for item in precautions
            )
        else:
            sections.append(
                "Consult the relevant runbook before performing recovery."
            )

        sections.extend([
            "",
            "## Confidence and Limitations",
            (
                f"RCA confidence classification: "
                f"{incident.get('confidence')}. "
                "This is a rule-based assessment, not a calibrated "
                "probability or confirmed root cause. "
                "The investigation findings require operator review."
            ),
        ])

        return "\n".join(sections)

    def generate_report(
        self,
        finding: dict,
        top_k: int = 3,
    ) -> dict:

        context = self.build_context(
            finding=finding,
            top_k=top_k,
        )

        prompt = self._build_prompt(context)

        provider_used = "deterministic_fallback"

        try:
            if self.llm_provider.is_configured():
                response = self.llm_provider.generate(
                    prompt=prompt,
                    system_prompt=self.SYSTEM_PROMPT,
                )
                provider_used = self.llm_provider.provider
            else:
                response = self._fallback_response(context)

        except LLMProviderError:
            response = self._fallback_response(context)

        return {
            "finding_id": context["incident"]["finding_id"],
            "report": response,
            "provider": provider_used,
            "retrieved_chunks": len(
                context["retrieved_knowledge"]
            ),
            "assessment_status": context["incident"]["status"],
        }
