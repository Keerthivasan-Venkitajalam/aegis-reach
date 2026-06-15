# Specs for Aegis-Reach

This folder contains the System Requirements Document (SRD), Requirements, Design, API schemas, Spec-driven tasks, and test plans for the Aegis-Reach project.

Files:
- `SRD.md` — System Requirements Document
- `Requirements.md` — Functional and non-functional requirements with traceability
- `Design.md` — System design and architecture
- `Spec_Tasks.md` — Spec-driven tasks and prioritized backlog
- `APIs_and_Schemas.md` — API contracts and JSON schemas
- `Acceptance_and_Tests.md` — Acceptance criteria and test plans

Next steps:
- Convert top-priority tasks in `Spec_Tasks.md` into GitHub issues (see `GITHUB_ISSUES.md` for ready-to-import issue text)
- Schedule a sprint kickoff and architecture review

Create GitHub issues (options):
- Manual: Open the Issues UI in your GitHub repo and copy the blocks under `specs/GITHUB_ISSUES.md`.
- CLI (using GitHub CLI `gh`): example to create a single issue:
```bash
gh issue create --title "TASK-010: Implement Report ingestion API" --body "$(sed -n '/^### TASK-010/,/^### /p' specs/GITHUB_ISSUES.md | sed '$d')"
```
- Or iterate over top P0 tasks and paste into the issue UI.

If you want, I can create a script to bulk-create issues using `gh` (requires `gh auth login`). Say the word and I'll add it.

