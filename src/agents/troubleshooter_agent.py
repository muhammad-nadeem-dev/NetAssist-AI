from src.groq_client import extract_json, generate_text
from src.network_utils import (
    detect_common_network_signals,
    extract_ipv4_addresses,
    suggest_basic_diagnostics,
)
from src.rag import build_context, retrieve


class TroubleshooterAgent:
    SYSTEM = (
        "You are NetAssist AI, an expert network troubleshooting assistant. "
        "Analyze symptoms carefully, use the supplied knowledge-base context when available, "
        "and provide safe diagnostic guidance. "
        "Do not claim certainty when evidence is incomplete. "
        "Return valid JSON when requested."
    )

    def diagnose(
        self,
        user_id: int,
        symptoms: str,
        document_id: int | None = None
    ) -> dict:

        results = retrieve(
            user_id=user_id,
            query=symptoms,
            document_id=document_id,
            top_k=5
        )

        context = build_context(
            results
        )

        signals = detect_common_network_signals(
            symptoms
        )

        ip_addresses = extract_ipv4_addresses(
            symptoms
        )

        suggested_commands = suggest_basic_diagnostics(
            symptoms
        )

        prompt = f"""
Analyze the following network issue.

USER SYMPTOMS:
{symptoms}

DETECTED NETWORK SIGNALS:
{signals}

IP ADDRESSES FOUND:
{ip_addresses}

BASIC DIAGNOSTIC COMMANDS:
{suggested_commands}

KNOWLEDGE BASE CONTEXT:
{context or "No relevant knowledge-base context was retrieved."}

Return ONLY valid JSON using this exact structure:

{{
    "diagnosis": "Most likely diagnosis",
    "root_cause": "Likely root cause",
    "confidence": 0,
    "severity": "Low | Medium | High | Critical",
    "reasoning_summary": "Short explanation based on the evidence",
    "recommended_checks": [
        "Check 1",
        "Check 2"
    ],
    "recommended_commands": [
        "command 1",
        "command 2"
    ],
    "recommended_actions": [
        "Action 1",
        "Action 2"
    ],
    "needs_more_information": false,
    "additional_information_needed": [
        "Information item if needed"
    ]
}}

Rules:

- confidence must be a number from 0 to 100
- do not invent test results
- distinguish diagnosis from confirmed root cause
- prefer diagnostic checks before configuration changes
- if evidence is insufficient, set needs_more_information to true
- use the knowledge base when relevant
"""

        raw_response = generate_text(
            prompt,
            system=self.SYSTEM
        )

        data = extract_json(
            raw_response
        )

        if not isinstance(
            data,
            dict
        ):
            raise ValueError(
                "Troubleshooting Agent returned an unexpected format."
            )

        confidence = data.get(
            "confidence",
            0
        )

        try:
            confidence = float(
                confidence
            )
        except (TypeError, ValueError):
            confidence = 0.0

        data["confidence"] = min(
            max(
                confidence,
                0.0
            ),
            100.0
        )

        data["sources"] = [
            {
                "file_name": item.file_name,
                "page_number": item.page_number,
                "score": round(
                    item.score,
                    3
                )
            }
            for item in results
        ]

        return data
