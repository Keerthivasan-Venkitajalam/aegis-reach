"""
Mock Foundry IQ connector (FR-3).
Performs deterministic keyword-based verification against the local knowledge base.
In production this would call Foundry IQ's agentic retrieval API.
"""
import json
import os
from app.db import get_session
from app.models import Report
from app.seed_data import KNOWLEDGE_PATH


def verify_report(report_id: int):
    """Return the updated Report, or None if not found."""
    with get_session() as session:
        report = session.get(Report, report_id)
        if not report:
            return None

        try:
            with open(KNOWLEDGE_PATH, "r", encoding="utf-8") as f:
                knowledge = json.load(f)
        except Exception:
            knowledge = []

        content = (report.content or "").lower()
        citations = []
        status = "unverified"

        for fact in knowledge:
            key = fact.get("claim_keyword", "").lower()
            if key and key in content:
                status = "verified_true" if fact.get("truth") else "verified_false"
                citations.append(
                    {
                        "source": fact.get("source"),
                        "url": fact.get("url"),
                        "confidence": fact.get("confidence", 0.95),
                    }
                )
                break  # first match wins

        report.verification_status = status
        report.citations = json.dumps(citations) if citations else None
        session.add(report)
        session.commit()
        session.refresh(report)
        return report
