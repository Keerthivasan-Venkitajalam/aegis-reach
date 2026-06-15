"""
End-to-end integration tests for Aegis-Reach.
Covers: ingest → verify → triage → approval → audit (FR-1,3,4,7,8).
"""
import time

from fastapi.testclient import TestClient


# ── helpers ───────────────────────────────────────────────────────────────────

def _wait_for_processing(client, report_id: int, max_wait: float = 8.0) -> dict:
    """Poll GET /api/reports/{id} until verification_status != 'unverified'."""
    deadline = time.time() + max_wait
    while time.time() < deadline:
        r = client.get(f"/api/reports/{report_id}")
        assert r.status_code == 200
        data = r.json()
        if data["verification_status"] != "unverified":
            return data
        time.sleep(0.1)
    return client.get(f"/api/reports/{report_id}").json()


# ── E2E scenario A: false rumor quickly debunked ──────────────────────────────

def test_e2e_false_rumor_debunked():
    """
    Scenario A (Acceptance_and_Tests.md):
    Submit known-false rumor → verification detects falsehood →
    triage score computed → situation report posted (score >= 50).
    """
    from app.main import app

    with TestClient(app) as client:
        r = client.post(
            "/api/reports",
            json={
                "source": "PWA",
                "content": "Rumor: water board flooding farmland",
                "place": "Flevoland",
            },
        )
        assert r.status_code == 200
        data = r.json()
        assert "id" in data
        report_id = data["id"]

        final = _wait_for_processing(client, report_id)
        assert final["verification_status"] == "verified_false", (
            f"Expected verified_false, got {final['verification_status']}"
        )
        assert final["triage_score"] > 0, "Triage score must be positive"
        assert final["citations"] is not None, "Should have Foundry IQ citations"


# ── E2E scenario B: high-priority rumor triggers approval flow ─────────────────

def test_e2e_high_priority_approval_flow():
    """
    Scenario B (Acceptance_and_Tests.md):
    High-priority (cholera + Flevoland) report → score >= 50 →
    situation report posted → commander approves → approval recorded in audit.
    """
    from app.main import app

    with TestClient(app) as client:
        r = client.post(
            "/api/reports",
            json={
                "source": "SMS",
                "content": "cholera outbreak near water treatment plant",
                "place": "Lelystad",
            },
        )
        assert r.status_code == 200
        report_id = r.json()["id"]

        final = _wait_for_processing(client, report_id)
        assert final["triage_score"] >= 50, (
            f"Expected high triage score, got {final['triage_score']}"
        )

        # Human-in-the-loop approval (FR-7)
        ar = client.post(
            f"/api/reports/{report_id}/approve",
            json={"approved": True, "note": "Confirmed with field team", "actor": "commander"},
        )
        assert ar.status_code == 200
        assert ar.json()["approved"] is True

        # Audit log should record both processing and approval (FR-8)
        logs_r = client.get(f"/api/audit?report_id={report_id}")
        assert logs_r.status_code == 200
        actions = [e["action"] for e in logs_r.json()]
        assert "report_ingested" in actions
        assert "report_processed" in actions
        assert "approval_decision" in actions


# ── Basic CRUD and list ────────────────────────────────────────────────────────

def test_list_reports():
    from app.main import app

    with TestClient(app) as client:
        client.post("/api/reports", json={"source": "SMS", "content": "flood near bridge"})
        client.post("/api/reports", json={"source": "WhatsApp", "content": "earthquake felt"})

        r = client.get("/api/reports")
        assert r.status_code == 200
        assert len(r.json()) == 2


def test_get_report_not_found():
    from app.main import app

    with TestClient(app) as client:
        r = client.get("/api/reports/99999")
        assert r.status_code == 404


def test_triage_recompute_endpoint():
    from app.main import app

    with TestClient(app) as client:
        r = client.post("/api/reports", json={"source": "PWA", "content": "poison detected in river"})
        assert r.status_code == 200
        report_id = r.json()["id"]

        rr = client.post(f"/api/triage/{report_id}/recompute")
        assert rr.status_code == 200
        assert rr.json()["triage_score"] > 0

        rr_missing = client.post("/api/triage/99999/recompute")
        assert rr_missing.status_code == 404


# ── Social signal velocity ────────────────────────────────────────────────────

def test_social_signal_injection():
    from app.main import app

    with TestClient(app) as client:
        r = client.post("/api/reports", json={"source": "PWA", "content": "bridge collapsed"})
        report_id = r.json()["id"]

        sig_r = client.post(
            "/api/social-signals",
            json={"report_id": report_id, "content": "bridge collapse viral post", "source": "Twitter"},
        )
        assert sig_r.status_code == 200
        assert sig_r.json()["status"] == "received"
        assert "id" in sig_r.json()


# ── PII redaction (NFR-4) ─────────────────────────────────────────────────────

def test_pii_redaction_email():
    from app.main import app

    with TestClient(app) as client:
        r = client.post(
            "/api/reports",
            json={"source": "PWA", "content": "Call victim@example.com about the flood damage"},
        )
        assert r.status_code == 200
        data = r.json()
        assert "victim@example.com" not in data["content"], "Raw email must not be stored"
        assert "[EMAIL]" in data["content"]
        assert data["pii_redacted"] is True


def test_no_pii_flag_when_clean():
    from app.main import app

    with TestClient(app) as client:
        r = client.post(
            "/api/reports",
            json={"source": "PWA", "content": "The river is rising near the dam"},
        )
        assert r.status_code == 200
        assert r.json()["pii_redacted"] is False


# ── Audit log completeness (FR-8) ─────────────────────────────────────────────

def test_audit_log_ingestion_entry():
    from app.main import app

    with TestClient(app) as client:
        r = client.post("/api/reports", json={"source": "PWA", "content": "Test event"})
        report_id = r.json()["id"]

        logs = client.get(f"/api/audit?report_id={report_id}").json()
        assert any(e["action"] == "report_ingested" for e in logs)


def test_global_audit_log():
    from app.main import app

    with TestClient(app) as client:
        client.post("/api/reports", json={"source": "PWA", "content": "Event one"})
        client.post("/api/reports", json={"source": "SMS", "content": "Event two"})

        logs = client.get("/api/audit").json()
        assert len(logs) >= 2
