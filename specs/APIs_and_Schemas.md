# API Contracts and JSON Schemas for Aegis-Reach

Version: 0.1
Author: GitHub Copilot (assistant)
Date: 2026-06-09

## POST /api/reports
Request JSON Schema:
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "Report",
  "type": "object",
  "required": ["source","content"],
  "properties": {
    "source": {"type":"string","enum":["PWA","SMS","WhatsApp","Other"]},
    "content": {"type":"string","maxLength":5000},
    "location": {"type":"object","properties":{"lat":{"type":"number"},"lon":{"type":"number"},"place":{"type":"string"}},"required":[]},
    "attachments": {"type":"array","items":{"type":"object","properties":{"url":{"type":"string"},"mime":{"type":"string"}}}}
  }
}
```

Response:
```json
{ "id": "string", "status": "received" }
```

## Report Entity Schema (stored)
```json
{
  "id": "string",
  "source": "PWA",
  "content": "...",
  "location": {"lat":0.0,"lon":0.0,"place":""},
  "timestamp": "2026-06-09T12:00:00Z",
  "triage_score": 0.0,
  "verification_status": "unverified",
  "citations": [{"source":"FoundryIQ","url":"https://...","confidence":0.9}]
}
```

## POST /api/triage/{id}/recompute
- Triggers recompute of triage_score for report `id` and returns updated `triage_score`.

## Webhook format for social listener
- Provide a compact event format for mock tests.

## Error codes
- 400: Bad Request
- 401: Unauthorized
- 404: Not Found
- 500: Internal Error

## Example flows
- Ingest → Verify → Triage → Orchestrator dispatch → Teams alert

