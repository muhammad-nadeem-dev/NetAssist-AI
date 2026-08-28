from src.groq_client import extract_json, generate_text


class NetworkOrchestrator:
    SYSTEM = (
        "You are the routing brain of NetAssist AI. "
        "Choose the best specialist agent for the user's request. "
        "Return valid JSON only."
    )

    def route(
        self,
        message: str
    ) -> dict:

        prompt = f"""
Classify the user's request into one route:

- troubleshoot
- config_analysis
- ticket
- report
- knowledge

USER REQUEST:
{message}

Return ONLY valid JSON:

{{
    "route": "troubleshoot",
    "reason": "Short reason for the selected route"
}}
"""

        try:
            raw_response = generate_text(
                prompt,
                system=self.SYSTEM
            )

            data = extract_json(
                raw_response
            )

            allowed_routes = {
                "troubleshoot",
                "config_analysis",
                "ticket",
                "report",
                "knowledge"
            }

            if (
                isinstance(data, dict)
                and data.get("route") in allowed_routes
            ):
                return data

        except Exception:
            pass

        text = message.lower()

        if any(
            word in text
            for word in (
                "running-config",
                "configuration",
                "config",
                "show run",
                "router config",
                "switch config"
            )
        ):
            route = "config_analysis"

        elif any(
            word in text
            for word in (
                "ticket",
                "helpdesk",
                "severity",
                "priority"
            )
        ):
            route = "ticket"

        elif any(
            word in text
            for word in (
                "report",
                "incident report",
                "documentation"
            )
        ):
            route = "report"

        elif any(
            word in text
            for word in (
                "manual",
                "knowledge base",
                "documentation",
                "pdf"
            )
        ):
            route = "knowledge"

        else:
            route = "troubleshoot"

        return {
            "route": route,
            "reason": "Fallback keyword routing"
        }
