# Requirements and Traceability for Aegis-Reach

Version: 0.1
Author: GitHub Copilot (assistant)
Date: 2026-06-09

## Overview
This document enumerates functional and non-functional requirements for Aegis-Reach, maps them to components in the SRD, and provides acceptance criteria and test plans.

## Functional Requirements (FR)
FR-1: Ingest community reports from PWA, SMS, and WhatsApp.
- Acceptance: System receives and normalizes incoming reports; acknowledges receipt to sender.
- Tests: Integration tests with simulated SMS and WhatsApp endpoints.

FR-2: Real-time social listening.
- Acceptance: WebSurfer agent identifies posts and aggregates signal velocity metrics within 30s.
- Tests: Mock feeds with synthetic rumor propagation.

FR-3: Multi-source verification using Foundry IQ.
- Acceptance: Agent must return cited sources with confidence scores.
- Tests: Unit tests validating retrieval logic and ACL enforcement.

FR-4: Triage scoring system.
- Acceptance: Triage score computed and stored for each rumor; documented formula.
- Tests: Deterministic tests for scoring with edge cases.

FR-5: Agent-based consensus negotiation.
- Acceptance: Orchestrator produces a consensus recommendation with stakeholder votes logged.
- Tests: Simulate multiple stakeholder agents with divergent objectives.

FR-6: Enterprise notification and artifact storage.
- Acceptance: Teams channel created, message posted, and report saved in SharePoint with correct labels.
- Tests: End-to-end integration with Work IQ sandbox.

FR-7: Human-in-the-loop approval flow.
- Acceptance: Actions requiring physical resource changes must be explicitly approved.
- Tests: Approval flow unit/integration tests.

FR-8: Audit logging and immutable provenance.
- Acceptance: All agent actions and decisions are logged with signatures and timestamps.
- Tests: Audit log integrity tests.

## Non-Functional Requirements (NFR)
NFR-1: Scalability - Support up to 10k concurrent active sessions.
NFR-2: Latency - End-to-end rumor triage under 30s for high-priority events.
NFR-3: Security - Data encryption at rest and in transit; enforce Entra ID RBAC.
NFR-4: Privacy - PII redaction for any community-submitted content.
NFR-5: Reliability - 99.9% uptime during active disasters.

## Data Model Requirements
- Normalize incoming reports to a `Report` entity with fields: id, source, content, location, timestamp, attachments, normalized_entities, triage_score, verification_status, citations.
- Fabric IQ ontology mappings for entities: Rumor, VerifiedFact, ResponseTeam, Infrastructure, CommunityMember.

## Traceability Matrix
 ## Traceability Matrix
 | Requirement | Component | Acceptance Criteria | Tests |
 |---|---|---|---|
 | FR-1: Ingest community reports | Community Tier (PWA, SMS, WhatsApp), Ingestion API | Acknowledges receipt; normalized `Report` saved with `id` | Integration tests with simulated SMS/WhatsApp; verify stored entity |
 | FR-2: Real-time social listening | WebSurfer agent, Social Listener | Detect posts and compute velocity within 30s | Mock feed propagation test; latency assertions |
 | FR-3: Multi-source verification | Foundry IQ connector | Returns cited sources with confidence scores | Unit tests for retrieval logic; ACL enforcement tests |
 | FR-4: Triage scoring system | Triage microservice, Orchestrator | Triage score computed and stored; formula documented | Deterministic unit tests; edge case tests |
 | FR-5: Agent-based consensus negotiation | Magentic-One Orchestrator, Stakeholder Agents | Consensus recommendation produced and votes logged | Simulated multi-agent negotiation test |
 | FR-6: Enterprise notification and artifact storage | Work IQ Connectors (Teams/SharePoint) | Teams channel created; report saved with correct labels | End-to-end integration with Work IQ sandbox |
 | FR-7: Human-in-the-loop approval flow | Orchestrator + Teams Approval UI | Physical-resource actions require explicit approval | Unit/integration approval flow tests |
 | FR-8: Audit logging and immutable provenance | Audit Log Store, OneLake | All actions logged with signatures & timestamps | Audit log tamper-detection tests |

 ## Prioritization
 - P0: FR-1, FR-3, FR-4, FR-6, FR-7 (minimal viable safety)
 - P1: FR-2, FR-5, FR-8
 - P2: Scalability / Optimization features

 ## Acceptance Criteria
 - Full E2E demo: community report → triage → verification → Teams alert within 45s.
 - Compliance: Demonstrable PII redaction and RBAC enforcement in logs.

 ## Open Items
 - Define production SLA for Foundry IQ queries under heavy load.
 - Confirm Work IQ access policy template for NGO partners.
 - Establish dataset schema versioning policy for Fabric IQ ontology.

