<div align="center">

<img src="assets/logo.png" width="110" alt="Aegis-Reach" />

# Aegis-Reach

### Multi-Agent Humanitarian Orchestration Against Harmful Information

**Submit a rumor. Agents verify it against grounded sources, score the risk, and orchestrate a human-approved, fully-auditable response — before panic spreads.**

<br/>

[![Microsoft Agents League](https://img.shields.io/badge/Microsoft%20Agents%20League-2026-0078D4?style=for-the-badge&logo=microsoft)](https://developer.microsoft.com/en-us/reactor/series/s-1658/)
[![Demo Video](https://img.shields.io/badge/▶%20Demo%20Video-MP4-FF0000?style=for-the-badge)](media/Aegis-Reach-Demo.mp4)
[![Tests](https://img.shields.io/badge/tests-26%2F26%20passing-22c55e?style=for-the-badge)](services/backend/tests)
[![License](https://img.shields.io/badge/license-MIT-22c55e?style=for-the-badge)](LICENSE)

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.136-009688?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com)
[![SQLModel](https://img.shields.io/badge/SQLModel-0.0.38-7e56c2?style=flat-square)](https://sqlmodel.tiangolo.com)
[![Track](https://img.shields.io/badge/Track-Reasoning%20Agents-1f6feb?style=flat-square)](https://developer.microsoft.com/en-us/reactor/series/s-1658/)

<br/>

[Thesis](#the-thesis) · [Pipeline](#what-it-does) · [Demo](#live-demo) · [Architecture](#system-architecture) · [Agents](#the-agents) · [API](#rest-api) · [Getting Started](#getting-started) · [Tracks](#one-platform--all-three-tracks)

<br/>

![Aegis-Reach Hero](media/screenshots/01-hero.png)

</div>

---

## Deliverables

> Everything a judge needs — one table, zero hunting.

| Artifact | Link | Description |
| :--- | :--- | :--- |
| **Video Demo** | [`media/Aegis-Reach-Demo.mp4`](media/Aegis-Reach-Demo.mp4) | 36s promo + animated PWA walkthrough |
| **Backend (runnable)** | [`services/backend`](services/backend) | FastAPI E2E prototype — `uvicorn app.main:app` |
| **PWA frontend** | [`services/backend/frontend`](services/backend/frontend) | Report submission UI with live triage feedback |
| **Test suite** | [`services/backend/tests`](services/backend/tests) | 26 tests — 10 E2E + 16 unit, all passing |
| **Full specs** | [`specs/`](specs) | SRD, Requirements, Design, API schemas, test plans |
| **Strategic blueprint** | [`Mass Scale .txt`](Mass%20Scale%20.txt) | The research thesis behind Aegis-Reach |

> **Bonus for judges:** the demo flow in the video is the *real* app — same UI, same `verified_false` verdict, same 56.5 triage score you'll see if you run it locally.

---

## The Thesis

The IFRC's **World Disasters Report 2026** makes it official: *harmful information is a humanitarian crisis.* During climate disasters, misinformation, disinformation, and malinformation actively obstruct aid distribution, erode institutional trust, and **cost lives**.

Between 2020 and 2024, disasters affected nearly **700 million people** — and in case after case, false narratives compounded the tragedy. A rumor that "the water board is deliberately flooding farmland to save the city" spreads faster than any correction, triggering panic, resistance to evacuation, and violence against responders.

**The bottleneck isn't detection — it's trusted, fast, accountable verification at scale.**

A human fact-checking team can't read every social post, cross-reference every official crisis document, and broadcast a cited correction within the 30-second window before a rumor goes viral. A single LLM can't either — it hallucinates, it can't cite primary sources, and it can't be trusted to deploy physical resources unsupervised.

**Aegis-Reach inverts the model: a swarm of specialized agents does the reading, an orchestrator does the reasoning, and a human commander does the deciding — with every step written to an immutable audit log.**

```
A disaster correction that is fast but unsourced is just another rumor.
```

That's why every verdict in Aegis-Reach carries its citations — or it ships as `unverified`.

---

## What It Does

One community report flows through an autonomous, human-approved, fully-auditable pipeline:

![Pipeline](media/screenshots/02-pipeline.png)

| Stage | Module | What happens |
| :--- | :--- | :--- |
| **1 · Ingest** | `app/main.py` | Reports arrive from PWA / SMS / WhatsApp and are normalized into a `Report` entity |
| **2 · Redact** | `app/pii.py` | A PII pipeline strips emails, phones, IBANs, BSNs, and card numbers *before storage* (NFR-4) |
| **3 · Verify** | `app/verification.py` | A Foundry IQ–style connector returns `verified_true` / `verified_false` / `unverified` **with cited sources + confidence** (FR-3) |
| **4 · Triage** | `app/triage.py` | A transparent weighted model scores hazard × velocity × vulnerability × trust (FR-4) |
| **5 · Orchestrate** | `app/orchestrator.py` | A Magentic-One–style orchestrator coordinates the agents and dispatches a Situation Report when risk ≥ 50 (FR-5/FR-6) |
| **6 · Approve** | `app/main.py` | **Human-in-the-loop**: a commander must explicitly approve any physical-resource action (FR-7) |
| **7 · Audit** | `app/audit.py` | Every action — ingest, process, dispatch, approval — is written to an append-only log (FR-8) |

> **Honest scope:** this is a **local E2E prototype**. The Foundry IQ, Work IQ/Teams, and social-listener integrations are faithful **mocks** with clean seams for real Microsoft IQ services — the orchestration, scoring, redaction, approval, and audit logic are fully implemented and tested.

---

## Live Demo

The 36-second walkthrough — **[`media/Aegis-Reach-Demo.mp4`](media/Aegis-Reach-Demo.mp4)** — types a real rumor, watches the agents work, and ends with a commander approval and the audit trail.

![Demo — result card](media/screenshots/03-demo.png)

<p align="center"><em>A false rumor (<code>water board flooding farmland</code>) is verified against the Waterschap Zuiderzeeland crisis plan, scored 56.5/100, and routed to a commander for approval.</em></p>

### Proof it's real

Every decision is queryable through the immutable audit log, and the whole pipeline is covered by a passing test suite:

![Proof — audit + tests](media/screenshots/04-proof.png)

---

## System Architecture

Aegis-Reach is a **fan-out / fan-in** orchestration. One report → parallel agent work → one scored, cited, human-approved Situation Report.

```mermaid
graph TB
    User[👤 Community Member] -->|PWA · SMS · WhatsApp| Form[📝 Report Form]
    Form -->|POST /api/reports| API[🔌 FastAPI Ingestion]
    API -->|redact PII| PII[🛡️ PII Pipeline]
    PII -->|store| DB[(💾 SQLModel / SQLite)]
    API -->|background task| Orch[🧠 Orchestrator]

    subgraph "📡 Microsoft IQ Layer (mocked, swappable)"
        Foundry[Foundry IQ<br/>grounded verification]
        WorkIQ[Work IQ / Teams<br/>situation reports]
        Fabric[Fabric IQ Ontology<br/>semantic grounding]
    end

    subgraph "🤖 Agent Pipeline"
        Orch --> Verify[Verification Agent]
        Orch --> Triage[Triage Agent]
        Orch --> Listen[Social Listener<br/>velocity tracking]
    end

    Verify -->|cited claims| Foundry
    Triage -->|hazard·velocity·vuln·trust| Score[📊 Risk Score]
    Listen -->|signal velocity| Triage

    Score -->|≥ 50| Dispatch[📤 Situation Report]
    Dispatch --> WorkIQ
    Dispatch --> Human[🧑‍✈️ Commander Approval]
    Human -->|approve / reject| Audit

    Verify & Triage & Dispatch & Human --> Audit[📜 Append-only Audit Log]

    classDef iq fill:#0078D4,stroke:#005a9e,stroke-width:2px,color:#fff;
    classDef agent fill:#1f6feb,stroke:#1158c7,stroke-width:2px,color:#fff;
    classDef sink fill:#22c55e,stroke:#15803d,stroke-width:2px,color:#fff;

    class Foundry,WorkIQ,Fabric iq;
    class Verify,Triage,Listen agent;
    class Audit,Human sink;
```

### The Triage Model

```
Score = (w_h·Hazard + w_v·Velocity + w_p·Vulnerability + w_t·Trust) × 100
```

| Symbol | Meaning | Default weight | Signal source |
| :---: | :--- | :---: | :--- |
| **H** | Hazard severity | 0.4 | Keyword match (cholera, flood, poison, earthquake…) |
| **V** | Velocity of spread | 0.3 | Live social-signal count, with deterministic fallback |
| **P** | Physical vulnerability | 0.2 | Place-based index (e.g. Flevoland polder = 0.9) |
| **T** | Institutional trust | 0.1 | Source-credibility heuristic |

Reports scoring **≥ 50** trigger a Situation Report and unlock the commander approval flow.

---

## The Agents

Every agent is an independent, replaceable module with a clean contract — independently testable, independently failable.

| # | Agent | Module | Microsoft mapping | Output |
| :---: | :--- | :--- | :--- | :--- |
| 01 | **Verification** | `verification.py` | Foundry IQ agentic retrieval | Status + cited sources + confidence |
| 02 | **Triage** | `triage.py` | Reasoning agent | Risk score 0–100 |
| 03 | **Social Listener** | `social_listener.py` | WebSurfer agent | Per-report signal velocity |
| 04 | **Orchestrator** | `orchestrator.py` | Magentic-One orchestrator | Coordinated pipeline + dispatch |
| 05 | **Work IQ Dispatch** | `workiq_mock.py` | Work IQ / Teams + SharePoint | Situation Report artifact |
| 06 | **Audit** | `audit.py` | OneLake immutable store | Append-only provenance |

---

## REST API

| Method | Path | Purpose |
| :--- | :--- | :--- |
| `POST` | `/api/reports` | Ingest a community report (PII auto-redacted) |
| `GET` | `/api/reports` | List all reports, newest first |
| `GET` | `/api/reports/{id}` | Fetch a report with score + citations |
| `POST` | `/api/triage/{id}/recompute` | Recompute triage score |
| `POST` | `/api/reports/{id}/approve` | Commander approves / rejects (human-in-the-loop) |
| `POST` | `/api/social-signals` | Inject a social signal for velocity tracking |
| `GET` | `/api/audit` | Query the immutable audit log |

```bash
# Ingest a rumor
curl -X POST http://127.0.0.1:8000/api/reports \
  -H "Content-Type: application/json" \
  -d '{"source":"PWA","content":"Rumor: water board flooding farmland","place":"Flevoland"}'

# Poll for the verdict (verified_false, score, citations)
curl http://127.0.0.1:8000/api/reports/1

# Commander approves the high-priority action
curl -X POST http://127.0.0.1:8000/api/reports/1/approve \
  -H "Content-Type: application/json" \
  -d '{"approved":true,"note":"Confirmed with field team","actor":"commander"}'
```

Interactive OpenAPI docs at **`/docs`** when the server is running.

---

## Getting Started

### Prerequisites

- **Python 3.12+**

### Run it

```bash
# 1. Clone
git clone https://github.com/Keerthivasan-Venkitajalam/aegis-reach.git
cd aegis-reach/services/backend

# 2. Virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

# 3. Install
pip install -r requirements.txt

# 4. Run
uvicorn app.main:app --reload
```

- **PWA:** http://127.0.0.1:8000/static/index.html
- **API docs:** http://127.0.0.1:8000/docs

### Run the tests

```bash
pytest -v          # → 26 passed
```

---

## Project Structure

```text
aegis-reach/
├── README.md
├── LICENSE
├── Mass Scale .txt                  # Strategic blueprint / research thesis
├── assets/
│   └── logo.png
├── media/
│   ├── Aegis-Reach-Demo.mp4         # 36s promo + demo video
│   ├── make_frames.py               # Frame renderer (Pillow)
│   ├── render_stills.py             # README still + logo generator
│   └── screenshots/                 # README imagery
├── specs/                           # Spec-driven artifacts
│   ├── SRD.md                       # System Requirements Document
│   ├── Requirements.md              # FR/NFR + traceability matrix
│   ├── Design.md                    # Architecture, data flows, sequences
│   ├── APIs_and_Schemas.md          # Contracts + JSON schemas
│   ├── Acceptance_and_Tests.md      # Acceptance criteria + test plans
│   ├── Spec_Tasks.md                # Prioritized backlog
│   └── GITHUB_ISSUES.md             # Ready-to-import issues
└── services/
    └── backend/
        ├── app/
        │   ├── main.py              # FastAPI app + all endpoints
        │   ├── models.py            # Report · SocialSignal · AuditLog
        │   ├── db.py                # Lazy engine + session mgmt
        │   ├── pii.py               # PII redaction pipeline (NFR-4)
        │   ├── verification.py      # Foundry IQ mock (FR-3)
        │   ├── triage.py            # Risk scoring (FR-4)
        │   ├── social_listener.py   # Velocity agent (FR-2)
        │   ├── orchestrator.py      # Magentic-One orchestrator (FR-5)
        │   ├── workiq_mock.py       # Work IQ / Teams dispatch (FR-6)
        │   ├── audit.py             # Append-only audit log (FR-8)
        │   ├── seed_data.py         # Knowledge-base seeding
        │   └── data/knowledge.json  # Grounded fact base
        ├── frontend/                # PWA stub (index.html + manifest)
        ├── tests/                   # 26 tests (E2E + unit)
        ├── requirements.txt
        └── pytest.ini
```

---

## One Platform · All Three Tracks

Aegis-Reach is designed to bridge every track of the Microsoft Agents League simultaneously.

![Three Tracks](media/screenshots/05-tracks.png)

| Track | Technology | Role in Aegis-Reach |
| :--- | :--- | :--- |
| **Creative Apps** | GitHub Copilot | Accessible PWA + SMS / WhatsApp gateways for grassroots reach |
| **Reasoning Agents** ⭐ | Microsoft Foundry · Magentic-One | Autonomous rumor detection, grounded verification, orchestration |
| **Enterprise Agents** | Work IQ · Microsoft 365 | Verified intel into Teams & SharePoint with RBAC + sensitivity labels |

⭐ *Primary submission track. Semantic grounding is provided by the Fabric IQ Ontology (Rumor, VerifiedFact, ResponseTeam, Infrastructure, CommunityMember).*

---

## Requirements Traceability

| Requirement | Status | Where |
| :--- | :---: | :--- |
| FR-1 · Ingest community reports | ✅ | `main.py` · `POST /api/reports` |
| FR-2 · Real-time social listening | ✅ (mock) | `social_listener.py` |
| FR-3 · Multi-source verification | ✅ (mock) | `verification.py` |
| FR-4 · Triage scoring | ✅ | `triage.py` |
| FR-5 · Agent consensus / orchestration | ✅ | `orchestrator.py` |
| FR-6 · Enterprise notification | ✅ (mock) | `workiq_mock.py` |
| FR-7 · Human-in-the-loop approval | ✅ | `POST /api/reports/{id}/approve` |
| FR-8 · Audit logging | ✅ | `audit.py` · `GET /api/audit` |
| NFR-4 · PII redaction | ✅ | `pii.py` |

---

## Roadmap

- [ ] Replace mock connectors with live **Foundry IQ** agentic retrieval
- [ ] Wire **Work IQ** for real Teams cards + SharePoint artifacts with sensitivity labels
- [ ] Multi-stakeholder **consensus negotiation** (Polder Model) via Agent-to-Agent protocol
- [ ] **Fabric IQ Ontology** graph for topology-aware resource allocation
- [ ] Entra ID RBAC + Purview labels on enterprise endpoints
- [ ] Postgres data plane + scale-to-zero hosting on Foundry Agent Service

---

<div align="center">

**Built for the Microsoft Agents League · 2026**

[Demo Video](media/Aegis-Reach-Demo.mp4) · [Specs](specs) · [Report an Issue](https://github.com/Keerthivasan-Venkitajalam/aegis-reach/issues)

*Harmful information spreads in seconds. So should the truth — sourced, scored, and signed-off.*

</div>
