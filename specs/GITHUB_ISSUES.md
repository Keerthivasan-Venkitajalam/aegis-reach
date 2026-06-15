# Ready-to-import GitHub Issues (top P0 tasks)

### TASK-010: Implement Report ingestion API
**Description**
Implement a REST API to receive community reports from PWA, SMS, and WhatsApp. Normalize incoming payloads and store a `Report` entity in OneLake.

**Acceptance Criteria**
- POST /api/reports accepts `source`, `content`, `location`, `attachments`.
- Returns `{ id, status }` and acknowledges sender.
- Normalized `Report` entity saved with triage fields defaulted.

**Labels**: P0, backend, api
**Estimate**: 7d

---

### TASK-012: Implement Foundry IQ connector for verification
**Description**
Build the connector that performs agentic retrieval and verification against Foundry IQ and external web sources. Must enforce ACLs and return citations with confidence scores.

**Acceptance Criteria**
- Connector returns structured citations and confidence values.
- Honors caller identity and Purview labels when querying.

**Labels**: P0, integration, foundry
**Estimate**: 7d

---

### TASK-013: Implement Triage scoring microservice
**Description**
Create the microservice that computes the triage score using the hazard/velocity/vulnerability/trust formula and persists the value on the `Report` entity.

**Acceptance Criteria**
- Deterministic computation with configurable weights.
- Exposes endpoint to recompute triage: POST /api/triage/{id}/recompute

**Labels**: P0, backend, math
**Estimate**: 5d

---

### TASK-014: Teams integration to post Situation Reports
**Description**
Implement Work IQ / Teams connector to create incident channels, post synthesized Situation Reports, and capture approvals.

**Acceptance Criteria**
- Creates Teams channel and posts Situation Report with citations.
- Applies SharePoint save with sensitivity labels.

**Labels**: P0, integration, work-iq
**Estimate**: 4d

---

### TASK-022: Human-in-the-loop approval UI in Teams
**Description**
Add an approval card/action in Teams to allow incident commanders to approve or reject Orchestrator proposals.

**Acceptance Criteria**
- Approval recorded and returned to Orchestrator with signer identity.
- Rejection path logs reason and notifies relevant stakeholders.

**Labels**: P0, ui, teams
**Estimate**: 4d

---

# How to use
Copy each block into a new GitHub Issue or use the GitHub CLI to create them from this file.
