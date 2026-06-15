# Aegis-Reach — Backend (E2E Prototype)

Minimal FastAPI backend implementing the core Aegis-Reach pipeline:  
**ingest → PII-redact → verify → triage → dispatch → human approval → audit**

---

## Quick start

```bash
# From this folder (services/backend)
python -m venv .venv
# Windows:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000/static/index.html** for the PWA report submission UI.  
Interactive API docs: **http://127.0.0.1:8000/docs**

---

## Run tests

```bash
pytest -v
```

Expected: **26 passed**.

---

## API reference

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/reports` | Ingest a community report (FR-1). PII redacted automatically. |
| `GET`  | `/api/reports` | List all reports (newest first, `?skip=&limit=`). |
| `GET`  | `/api/reports/{id}` | Fetch a single report with triage score and citations. |
| `POST` | `/api/triage/{id}/recompute` | Manually recompute triage score (FR-4). |
| `POST` | `/api/reports/{id}/approve` | Commander approves/rejects a high-priority action (FR-7). |
| `POST` | `/api/social-signals` | Inject a social-media signal for velocity tracking (FR-2). |
| `GET`  | `/api/audit` | Query the immutable audit log (`?report_id=&limit=`) (FR-8). |

### Example: ingest a report

```bash
curl -X POST http://127.0.0.1:8000/api/reports \
  -H "Content-Type: application/json" \
  -d '{"source":"PWA","content":"Rumor: water board flooding farmland","place":"Flevoland"}'
```

### Example: approve a high-priority report

```bash
curl -X POST http://127.0.0.1:8000/api/reports/1/approve \
  -H "Content-Type: application/json" \
  -d '{"approved":true,"note":"Confirmed with field team","actor":"commander"}'
```

### Example: inject social signal (velocity)

```bash
curl -X POST http://127.0.0.1:8000/api/social-signals \
  -H "Content-Type: application/json" \
  -d '{"report_id":1,"content":"viral post about flooding","source":"Twitter"}'
```

---

## Architecture

```
POST /api/reports
  └─ PII redaction (app/pii.py)
  └─ DB insert (SQLite via SQLModel)
  └─ Background task → Orchestrator (app/orchestrator.py)
        ├─ verify_report()  — mock Foundry IQ (app/verification.py)
        ├─ compute_triage() — hazard/velocity/vulnerability/trust formula (app/triage.py)
        ├─ audit()          — append-only AuditLog table (app/audit.py)
        └─ post_situation_report() — Work IQ mock → workiq_out/ (app/workiq_mock.py)

SocialListener (app/social_listener.py)
  └─ Background thread: polls SocialSignal table, updates report.velocity

GET /api/reports/{id}/approve
  └─ Records commander decision + audit entry
```

### Triage formula (from SRD)

```
Score = (w_h × H + w_v × V + w_p × P + w_t × T) × 100
```

| Symbol | Meaning | Default weight |
|--------|---------|---------------|
| H | Hazard severity (keyword-matched) | 0.4 |
| V | Velocity (social spread, live or hash-fallback) | 0.3 |
| P | Physical vulnerability index (by place) | 0.2 |
| T | Institutional trust metric | 0.1 |

Reports with `triage_score ≥ 50` trigger a situation report to `workiq_out/` and expose the approval endpoint.

---

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `sqlite:///./aegis_reach.db` | SQLAlchemy DB URL |
