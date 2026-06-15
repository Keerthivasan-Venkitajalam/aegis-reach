"""
Append-only audit log (FR-8 — immutable provenance).
Every agent action and API decision writes a row to AuditLog.
"""
import json
from typing import Optional
from app.db import get_session
from app.models import AuditLog


def audit(
    action: str,
    report_id: Optional[int] = None,
    actor: str = "system",
    **details,
) -> None:
    """Append a single audit log entry.  Never raises — failures are swallowed
    so that a logging error never blocks the critical path."""
    try:
        with get_session() as session:
            entry = AuditLog(
                action=action,
                report_id=report_id,
                actor=actor,
                details=json.dumps(details, default=str) if details else None,
            )
            session.add(entry)
            session.commit()
    except Exception:
        pass  # audit failure must not break the main flow
