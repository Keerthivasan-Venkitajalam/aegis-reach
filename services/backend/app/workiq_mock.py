"""
Work IQ / Teams mock (FR-6, FR-7).
Writes situation reports as JSON files for local inspection.
In production, this calls the Work IQ MCP to post Teams cards and save
SharePoint artifacts with sensitivity labels.
"""
import json
import os
from app.models import Report

_OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "workiq_out")


def post_situation_report(report: Report) -> dict:
    """Write a situation report JSON and return a mock approval token."""
    os.makedirs(_OUT_DIR, exist_ok=True)
    fname = os.path.join(_OUT_DIR, f"situation_report_{report.id}.json")
    payload = {
        "report_id": report.id,
        "triage_score": report.triage_score,
        "verification_status": report.verification_status,
        "citations": json.loads(report.citations) if report.citations else [],
        "content": report.content,
        "place": report.place,
        "channel": f"incident-{report.id}",
        "needs_approval": True,
    }
    with open(fname, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    return {
        "status": "posted",
        "channel": f"incident-{report.id}",
        "needs_approval": True,
    }
