---
description: AADF implement workflow
subtask: false
---
User request: $ARGUMENTS

Act as the primary orchestrator in Build mode. Read tracker report and ready tasks; confirm approved scope. Delegate tasks to aadf-developer where supported; update state to doing before work. Load relevant skills. Verify actual tests; then ask aadf-tester, aadf-reviewer and aadf-security to review separately, and aadf-documentation to document. Fix verified issues, rerun tests, update status with evidence only when acceptance criteria and dependencies pass. Respect approval rules. Do not edit the framework or create duplicate tasks. Disclose if subagents were unavailable.
Follow AGENTS.md and report actual tool outputs.
