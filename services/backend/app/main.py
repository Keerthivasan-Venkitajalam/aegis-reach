"""
Aegis-Reach — FastAPI backend
Implements the minimal E2E prototype covering:
  FR-1  Report ingestion (PWA / SMS / WhatsApp)
  FR-3  Mock Foundry IQ verification
  FR-4  Triage scoring with PII redaction
  FR-6  Work IQ / Teams situation report dispatch
  FR-7  Human-in-the-loop approval endpoint
  FR-8  Append-only audit log
"""
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlmodel import select

from app.audit import audit
from app.db import get_session, init_db
from app.models import AuditLog, Report, ReportCreate, ReportRead, SocialSignal, SocialSignalCreate
from app.orchestrator import orch
from app.pii import redact_pii
from app.seed_data import ensure_knowledge_base
from app.social_listener import SocialListener
from app.triage import compute_triage

import os

# ── Lifespan (replaces deprecated @app.on_event) ─────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_knowledge_base()
    init_db()
    _listener = SocialListener(poll_interval=0.5)
    _listener.start()
    yield
    _listener.stop()


app = FastAPI(title="Aegis-Reach — Minimal E2E Prototype", lifespan=lifespan)


# ── Background processing ─────────────────────────────────────────────────────

async def _process_report(report_id: int) -> None:
    """Async background task: runs orchestrator pipeline after response is sent."""
    await orch.handle_report(report_id)


# ── Report endpoints (FR-1) ───────────────────────────────────────────────────

@app.post("/api/reports", response_model=ReportRead, status_code=200)
def create_report(report_in: ReportCreate, background_tasks: BackgroundTasks):
    """Ingest a community report.  PII is redacted before storage."""
    data = report_in.model_dump()

    # PII redaction (NFR-4)
    clean_content, was_redacted = redact_pii(data.get("content", ""))
    data["content"] = clean_content

    with get_session() as session:
        report = Report(**data, pii_redacted=was_redacted)
        session.add(report)
        session.commit()
        session.refresh(report)
        report_id = report.id

    audit("report_ingested", report_id=report_id, source=report_in.source)

    # Enqueue verify → triage → dispatch (runs after response is returned)
    background_tasks.add_task(_process_report, report_id)

    with get_session() as session:
        return session.get(Report, report_id)


@app.get("/api/reports", response_model=list[ReportRead])
def list_reports(skip: int = 0, limit: int = 50):
    """List all ingested reports (newest first, paginated)."""
    with get_session() as session:
        reports = session.exec(
            select(Report).order_by(Report.id.desc()).offset(skip).limit(limit)
        ).all()
        return reports


@app.get("/api/reports/{report_id}", response_model=ReportRead)
def get_report(report_id: int):
    with get_session() as session:
        report = session.get(Report, report_id)
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        return report


# ── Triage endpoint (FR-4) ────────────────────────────────────────────────────

@app.post("/api/triage/{report_id}/recompute", response_model=ReportRead)
def recompute_triage(report_id: int):
    """Manually trigger a triage recompute for a given report."""
    updated = compute_triage(report_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Report not found")
    audit("triage_recomputed", report_id=report_id, triage_score=updated.triage_score)
    with get_session() as session:
        return session.get(Report, report_id)


# ── Human-in-the-loop approval (FR-7) ────────────────────────────────────────

class ApprovalRequest(BaseModel):
    approved: bool
    note: Optional[str] = None
    actor: Optional[str] = "commander"


@app.post("/api/reports/{report_id}/approve", response_model=ReportRead)
def approve_report(report_id: int, req: ApprovalRequest):
    """Record an incident commander's approval or rejection of a resource action."""
    with get_session() as session:
        report = session.get(Report, report_id)
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        report.approved = req.approved
        report.approval_note = req.note
        session.add(report)
        session.commit()
        session.refresh(report)

    audit(
        "approval_decision",
        report_id=report_id,
        approved=req.approved,
        actor=req.actor or "commander",
        note=req.note,
    )

    with get_session() as session:
        return session.get(Report, report_id)


# ── Social signal injection (FR-2) ────────────────────────────────────────────

@app.post("/api/social-signals", response_model=dict)
def ingest_social_signal(sig_in: SocialSignalCreate):
    """Inject a social-media signal linked to a report (velocity tracking)."""
    with get_session() as session:
        sig = SocialSignal(**sig_in.model_dump())
        session.add(sig)
        session.commit()
        session.refresh(sig)
        return {"id": sig.id, "status": "received"}


# ── Audit log endpoint (FR-8) ─────────────────────────────────────────────────

@app.get("/api/audit", response_model=list[dict])
def get_audit_log(report_id: Optional[int] = None, limit: int = 100):
    """Return audit log entries, optionally filtered by report_id."""
    with get_session() as session:
        q = select(AuditLog).order_by(AuditLog.id.desc()).limit(limit)
        if report_id is not None:
            q = select(AuditLog).where(AuditLog.report_id == report_id).order_by(AuditLog.id.desc()).limit(limit)
        logs = session.exec(q).all()
        return [
            {
                "id": log.id,
                "timestamp": str(log.timestamp),
                "action": log.action,
                "report_id": log.report_id,
                "actor": log.actor,
                "details": log.details,
            }
            for log in logs
        ]


# ── PWA static files ──────────────────────────────────────────────────────────

_frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.isdir(_frontend_dir):
    app.mount("/static", StaticFiles(directory=_frontend_dir), name="static")
