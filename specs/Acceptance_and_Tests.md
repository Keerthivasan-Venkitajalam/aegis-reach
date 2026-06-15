# Acceptance Criteria and Test Plans for Aegis-Reach

Version: 0.1
Author: GitHub Copilot (assistant)
Date: 2026-06-09

## Overview
This document lists acceptance tests, integration tests, and end-to-end scenarios that validate SRD and requirements.

## Unit Tests
- Triage scoring function: test weights and edge cases
- Foundry IQ connector: test query parsing and ACL enforcement (mocked)
- Ingestion normalization: test location parsing and PII redaction

## Integration Tests
- Ingest a report via POST /api/reports and verify stored entity in OneLake emulator
- WebSurfer mock emits social signals; triage recompute updates score
- Teams integration posts message and creates channel (mock)

## End-to-End Scenarios
- Scenario A: Single verified rumor quickly debunked
  - Steps: Submit report → Orchestrator verifies false claim → Situation Report posted
  - Acceptance: Teams message posted with citations; community receives a correction

- Scenario B: High-priority rumor triggers resource allocation
  - Steps: Submit viral rumor threatening supply chain → Triage score high → Human approval requested → On approval, resource allocation plan logged
  - Acceptance: Approval recorded, plan saved in SharePoint with sensitivity label

## Performance Tests
- Simulate 10k simultaneous report submissions
- Measure triage latency percentiles (p50/p90/p99)

## Security Tests
- Penetration test for ingestion endpoints
- Verify RBAC enforcement for Work IQ connectors

## Compliance Tests
- Verify PII redaction deterministic for sample payloads
- Audit log immutability test (tamper attempt)

## Test Environment Setup
- Provide mock Foundry and Work IQ endpoints for local tests
- Use Azure Storage emulator or local OneLake mock

