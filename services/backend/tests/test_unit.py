"""
Unit tests for Aegis-Reach backend modules.
Each test uses the isolated_db fixture (autouse) for DB isolation.
"""
import json
import pytest


# ── Triage scoring (FR-4) ─────────────────────────────────────────────────────

def _make_report(content: str, place: str = "", source: str = "PWA"):
    from app.db import init_db, get_session
    from app.models import Report
    from app.seed_data import ensure_knowledge_base

    ensure_knowledge_base()
    init_db()
    with get_session() as session:
        r = Report(source=source, content=content, place=place)
        session.add(r)
        session.commit()
        session.refresh(r)
        return r.id


def test_triage_cholera_high_hazard():
    from app.triage import compute_triage

    rid = _make_report("cholera is spreading rapidly in the camp")
    result = compute_triage(rid)
    assert result is not None
    assert result.triage_score > 0
    # w_h=0.4, H=0.9 → contribution 36; total should be ≥ 36
    assert result.triage_score >= 36.0


def test_triage_high_vulnerability_place():
    from app.triage import compute_triage

    rid = _make_report("flooding reported", place="Flevoland")
    result = compute_triage(rid)
    # w_p=0.2, P=0.9 → contribution 18; w_h=0.4, H=0.8 → 32; total ≥ 50
    assert result.triage_score >= 50.0


def test_triage_uses_velocity_when_set():
    from app.db import get_session, init_db
    from app.models import Report
    from app.triage import compute_triage

    init_db()
    with get_session() as session:
        r = Report(source="PWA", content="generic report", velocity=0.8)
        session.add(r)
        session.commit()
        session.refresh(r)
        rid = r.id

    result = compute_triage(rid, weights={"w_h": 0.0, "w_v": 1.0, "w_p": 0.0, "w_t": 0.0})
    assert result is not None
    assert abs(result.triage_score - 80.0) < 0.5, (
        f"Expected ~80 (velocity=0.8 * 100), got {result.triage_score}"
    )


def test_triage_missing_report():
    from app.triage import compute_triage
    from app.db import init_db

    init_db()
    result = compute_triage(99999)
    assert result is None


def test_triage_deterministic():
    """Same inputs → same score."""
    from app.triage import compute_triage

    rid = _make_report("poison in the water supply", place="Almere")
    r1 = compute_triage(rid)
    r2 = compute_triage(rid)
    assert r1.triage_score == r2.triage_score


# ── Verification (FR-3) ───────────────────────────────────────────────────────

def test_verification_known_false_claim():
    from app.verification import verify_report

    rid = _make_report("water board flooding farmland confirmed by locals")
    result = verify_report(rid)
    assert result is not None
    assert result.verification_status == "verified_false"
    cits = json.loads(result.citations)
    assert len(cits) > 0
    assert cits[0]["confidence"] > 0.8


def test_verification_known_true_claim():
    from app.verification import verify_report

    rid = _make_report("official evacuation route announced by authorities")
    result = verify_report(rid)
    assert result is not None
    assert result.verification_status == "verified_true"


def test_verification_unknown_claim_stays_unverified():
    from app.verification import verify_report

    rid = _make_report("completely unrelated claim xyz123 nothing matches")
    result = verify_report(rid)
    assert result is not None
    assert result.verification_status == "unverified"
    assert result.citations is None


def test_verification_missing_report():
    from app.verification import verify_report
    from app.db import init_db

    init_db()
    result = verify_report(99999)
    assert result is None


# ── PII redaction (NFR-4) ─────────────────────────────────────────────────────

def test_pii_redact_email():
    from app.pii import redact_pii

    text, changed = redact_pii("Contact john.doe@example.com for details")
    assert "john.doe@example.com" not in text
    assert "[EMAIL]" in text
    assert changed is True


def test_pii_redact_multiple_emails():
    from app.pii import redact_pii

    text, changed = redact_pii("From: a@x.com or b@y.org")
    assert "a@x.com" not in text
    assert "b@y.org" not in text
    assert changed is True


def test_pii_no_change_when_clean():
    from app.pii import redact_pii

    original = "The river flooded the northern district last night"
    text, changed = redact_pii(original)
    assert text == original
    assert changed is False


def test_pii_redact_iban():
    from app.pii import redact_pii

    text, changed = redact_pii("Transfer to NL91ABNA0417164300 immediately")
    assert "NL91ABNA0417164300" not in text
    assert "[IBAN]" in text
    assert changed is True


# ── Audit log (FR-8) ──────────────────────────────────────────────────────────

def test_audit_writes_entry():
    from app.audit import audit
    from app.db import get_session, init_db
    from app.models import AuditLog
    from sqlmodel import select

    init_db()
    audit("test_action", report_id=1, actor="pytest", detail="hello")
    with get_session() as session:
        logs = session.exec(select(AuditLog)).all()
    assert len(logs) == 1
    assert logs[0].action == "test_action"
    assert logs[0].actor == "pytest"


def test_audit_never_raises():
    """audit() must not propagate exceptions (immutability-safe)."""
    from app.audit import audit

    # Should not raise even if DB is not initialised
    try:
        audit("safe_action", report_id=None)
    except Exception as exc:
        pytest.fail(f"audit() raised unexpectedly: {exc}")


# ── Seed data ─────────────────────────────────────────────────────────────────

def test_ensure_knowledge_base_idempotent(tmp_path, monkeypatch):
    """Running ensure_knowledge_base twice must not clobber existing data."""
    import os
    import json
    from app import seed_data
    from app.seed_data import ensure_knowledge_base, KNOWLEDGE_PATH

    # Point seed_data at tmp dir for this test
    tmp_kb = str(tmp_path / "knowledge.json")
    monkeypatch.setattr(seed_data, "KNOWLEDGE_PATH", tmp_kb)
    monkeypatch.setattr(
        seed_data, "_DATA_DIR", str(tmp_path)
    )

    ensure_knowledge_base()
    assert os.path.exists(tmp_kb)
    first = json.loads(open(tmp_kb).read())

    ensure_knowledge_base()  # second call must be a no-op
    second = json.loads(open(tmp_kb).read())
    assert first == second
