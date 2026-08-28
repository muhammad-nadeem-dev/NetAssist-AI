from datetime import datetime

from src.groq_client import generate_text


class ReportAgent:
    SYSTEM = (
        "You are NetAssist AI Incident Report Agent. "
        "Create concise, professional IT and network incident reports. "
        "Use only the facts supplied by the user and analysis results. "
        "Do not invent evidence."
    )

    def generate_incident_report(
        self,
        title: str,
        symptoms: str,
        diagnosis: str,
        root_cause: str,
        recommended_actions: str,
        confidence: float
    ) -> str:

        prompt = f"""
Create a professional network incident report.

TITLE:
{title}

DATE:
{datetime.now().strftime("%Y-%m-%d %H:%M")}

SYMPTOMS:
{symptoms}

DIAGNOSIS:
{diagnosis}

ROOT CAUSE:
{root_cause}

CONFIDENCE:
{confidence}%

RECOMMENDED ACTIONS:
{recommended_actions}

Use this structure:

# Incident Report

## Incident Summary

## Observed Symptoms

## Diagnosis

## Root Cause

## Confidence

## Recommended Actions

## Verification Steps

## Preventive Recommendations

Keep it professional and suitable for an IT helpdesk or network operations team.
"""

        return generate_text(
            prompt,
            system=self.SYSTEM
        )
