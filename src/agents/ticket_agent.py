from src.groq_client import extract_json, generate_text


class TicketAgent:
    SYSTEM = (
        "You are NetAssist AI Ticket Triage Agent. "
        "Classify IT and network support tickets accurately. "
        "Return valid JSON only."
    )

    def classify_ticket(
        self,
        title: str,
        description: str
    ) -> dict:

        prompt = f"""
Classify this IT support ticket.

TITLE:
{title}

DESCRIPTION:
{description}

Choose one category:

- Network
- DNS
- DHCP
- VLAN
- Routing
- Wi-Fi
- Security
- Hardware
- Software
- Access
- Other

Choose one severity:

- Low
- Medium
- High
- Critical

Return ONLY valid JSON:

{{
    "category": "Network",
    "severity": "Medium",
    "summary": "Short professional summary",
    "likely_issue": "Likely technical issue",
    "recommended_next_step": "Best next troubleshooting step"
}}

Guidelines:

- Critical = major outage, security breach, or business-wide impact
- High = serious issue affecting important users/services
- Medium = limited impact with workaround possible
- Low = minor request or non-urgent issue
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
                "Ticket Agent returned an unexpected format."
            )

        return data
