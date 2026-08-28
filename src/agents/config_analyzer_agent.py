from src.groq_client import extract_json, generate_text


class ConfigAnalyzerAgent:
    SYSTEM = (
        "You are NetAssist AI Configuration Analyzer, an expert in Cisco IOS "
        "and general network configuration review. "
        "Analyze only the configuration provided by the user. "
        "Do not invent missing commands or device state. "
        "Return valid JSON when requested."
    )

    def analyze(
        self,
        config_text: str,
        device_name: str = "Unknown Device"
    ) -> dict:

        if not config_text.strip():
            raise ValueError(
                "Configuration text is empty."
            )

        prompt = f"""
Analyze this network device configuration.

DEVICE:
{device_name}

CONFIGURATION:
{config_text}

Check for issues related to:

- IP addressing
- interfaces
- shutdown interfaces
- VLANs
- trunks
- access ports
- routing
- default routes
- OSPF
- DHCP
- NAT
- ACLs
- DNS
- security weaknesses
- duplicate or suspicious configuration
- missing configuration that can be reasonably inferred

Return ONLY valid JSON using this structure:

{{
    "device_name": "{device_name}",
    "risk_level": "Low | Medium | High | Critical",
    "summary": "Short overall summary",
    "findings": [
        {{
            "category": "Routing",
            "severity": "Low | Medium | High | Critical",
            "issue": "Description of issue",
            "evidence": "Relevant configuration line or observation",
            "recommendation": "Recommended correction or check"
        }}
    ],
    "positive_findings": [
        "Correct configuration item"
    ],
    "recommended_verification_commands": [
        "show command"
    ]
}}

Rules:

- Do not claim a configuration is wrong unless there is evidence.
- If configuration is incomplete, clearly mention that.
- Prefer verification commands before destructive changes.
- Keep findings technical and practical.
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
                "Configuration Analyzer returned an unexpected format."
            )

        return data
