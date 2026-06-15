"""
Magentic-One Orchestrator stub (FR-5).
Coordinates verification, triage, and Work IQ dispatch for each report.
"""
from app.db import get_session
from app.models import Report
from app.verification import verify_report
from app.triage import compute_triage
from app.workiq_mock import post_situation_report
from app.audit import audit

# Triage score threshold above which a situation report is dispatched to Work IQ
_HIGH_PRIORITY_THRESHOLD = 50.0


class Orchestrator:
    async def handle_report(self, report_id: int) -> None:
        """Full pipeline: verify → triage → (optionally) dispatch to Work IQ."""
        # Both functions are synchronous DB operations; fine in async for prototype
        verify_report(report_id)
        compute_triage(report_id)

        with get_session() as session:
            report = session.get(Report, report_id)
            if not report:
                return

        audit(
            "report_processed",
            report_id=report_id,
            verification_status=report.verification_status,
            triage_score=report.triage_score,
        )

        if report.triage_score >= _HIGH_PRIORITY_THRESHOLD:
            result = post_situation_report(report)
            audit(
                "situation_report_posted",
                report_id=report_id,
                channel=result.get("channel"),
                needs_approval=result.get("needs_approval"),
            )


orch = Orchestrator()
