---
description: AADF orchestrate-resume workflow
subtask: false
---
User request: $ARGUMENTS

In primary Build session load aadf-orchestration and .aadf/ORCHESTRATION.md. Read orchestrator.py list/next/history. If active, follow /aadf-auto state machine from the current phase; if blocked, ask for approval and resolution then run resume only when allowed. If verifying, avoid duplicate execution; use recover only after process and children confirmed stopped. Do not reset counters or create duplicate runs. Respect approval and report actual evidence.
