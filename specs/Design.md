# System Design & Architecture for Aegis-Reach

Version: 0.1
Author: GitHub Copilot (assistant)
Date: 2026-06-09

## Overview
This document details the architecture, components, data flows, APIs, and sequence diagrams required to implement Aegis-Reach.

## High-Level Components
- Community Tier
  - Progressive Web App (PWA)
  - SMS gateway (Twilio or Azure Communication Services)
  - WhatsApp Business API integration

- Intelligence Tier
  - Magentic-One Orchestrator (Hosted Agent)
  - WebSurfer agent
  - FileSurfer agent
  - Coder agent (sandboxed execution)
  - Triage microservice
  - Foundry IQ connector

- Enterprise Tier
  - Work IQ connectors for Teams and SharePoint
  - RBAC and Entra ID integration

- Data & Metadata
  - OneLake: raw community reports, analytics
  - Fabric IQ Ontology: semantic model
  - Audit Log store (immutable append-only)

## Data Flow (Event Sequence)
1. User submits report via PWA/SMS/WhatsApp.
2. Ingestion API normalizes and stores report in OneLake.
3. WebSurfer agent monitors social streams and computes velocity.
4. Foundry IQ connector performs agentic retrieval to verify claims.
5. Triage service computes score using hazard, velocity, vulnerability, trust.
6. Orchestrator evaluates and dispatches sub-agents for consensus negotiation.
7. If high-priority, Orchestrator asks for human approval via Teams (Work IQ).
8. Upon approval, Orchestrator triggers operational tasks and records audit logs.

## Triage Model (Formula)
Score = w_h*H + w_v*V + w_p*P + w_t*T
- H: Hazard weight (severity)
- V: Velocity (social spread)
- P: Physical vulnerability index
- T: Institutional trust metric
- w_*: Tunable weights

## API Contracts
- POST /api/reports
  - Body: { source, content, location, attachments }
  - Response: { id, status }

- GET /api/reports/{id}
  - Response: Report entity with triage_score and citations

- POST /api/triage/{id}/recompute
  - Triggers recompute and returns updated score

## Sequence Diagram
```mermaid
sequenceDiagram
  participant Community as Community App
  participant Ingest as Ingestion API
  participant OneLake as OneLake
  participant Web as WebSurfer
  participant Foundry as Foundry IQ
  participant Triage as Triage Service
  participant Orch as Orchestrator
  participant Teams as Work IQ / Teams
  Community->>Ingest: POST /api/reports
  Ingest->>OneLake: store Report
  Web->>Triage: send velocity metrics
  Foundry->>Orch: provide verification + citations
  Triage->>Orch: triage_score
  Orch->>Teams: request human approval (if high)
  Teams->>Orch: approval response
  Orch->>SharePoint: save Situation Report
```

## Architecture Diagram (high level)
```mermaid
flowchart TB
  subgraph Community Tier
    A[PWA/SMS/WhatsApp]
  end
  subgraph Intelligence Tier
    B[Magentic-One Orchestrator]
    C[WebSurfer] --> B
    D[FileSurfer] --> B
    E[Foundry IQ] --> B
    F[Triage Service] --> B
  end
  subgraph Enterprise Tier
    G[Work IQ - Teams/SharePoint]
  end
  A --> Ingest[Ingestion API] --> OneLake[OneLake Storage]
  OneLake --> E
  B --> G
```

Notes:
- The sequence diagram shows the minimal E2E flow for report ingestion, verification, triage, orchestration, approval, and artifact storage.
- The architecture diagram shows how tiers communicate via OneLake and IQ services.

## Security
- Enforce Entra ID OAuth for all enterprise endpoints.
- Use Fabric IQ ACLs and Purview labels for data access.
- PII redaction pipeline before storage for community content.

## Scalability & Hosting
- Host agents using Foundry Agent Service (scale-to-zero)
- Use event-driven serverless functions for ingestion and triage microservice
- Use Azure Container Instances or AKS for orchestrator if long-running workloads needed

## Observability
- Centralized telemetry via Azure Monitor
- Audit logs pushed to an append-only storage with immutability controls
- Real-time dashboards for incident commanders

## Developer Experience
- Local dev: emulator for Foundry IQ and Work IQ connectors
- Containerized agents with docker-compose for local testing

## Appendix
- Detailed component diagrams (TBD)
- Considerations for offline operation and delayed sync (TBD)

