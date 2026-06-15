from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import datetime, timezone


def _utcnow() -> datetime:
    """Timezone-aware UTC now, stored as naive datetime for SQLite compat."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class ReportBase(SQLModel):
    source: str
    content: str
    location_lat: Optional[float] = None
    location_lon: Optional[float] = None
    place: Optional[str] = None


class Report(ReportBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    timestamp: datetime = Field(default_factory=_utcnow)
    triage_score: float = 0.0
    velocity: float = 0.0
    verification_status: str = "unverified"
    citations: Optional[str] = None
    pii_redacted: bool = False
    approved: Optional[bool] = None       # None=pending, True=approved, False=rejected
    approval_note: Optional[str] = None


class ReportCreate(ReportBase):
    pass


class ReportRead(ReportBase):
    id: int
    timestamp: datetime
    triage_score: float
    velocity: float
    verification_status: str
    citations: Optional[str] = None
    pii_redacted: bool = False
    approved: Optional[bool] = None


class SocialSignal(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    report_id: Optional[int] = Field(default=None, foreign_key="report.id")
    content: str
    source: Optional[str] = None
    timestamp: datetime = Field(default_factory=_utcnow)


class SocialSignalCreate(SQLModel):
    report_id: Optional[int] = None
    content: str
    source: Optional[str] = None


class AuditLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    timestamp: datetime = Field(default_factory=_utcnow)
    action: str
    report_id: Optional[int] = None
    actor: str = "system"
    details: Optional[str] = None  # JSON-encoded extra fields
