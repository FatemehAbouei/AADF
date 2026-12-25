---
description: AADF plan workflow
subtask: false
---
User request: $ARGUMENTS

Read current context and tracker report. Load aadf-prompt-engineering and aadf-task-decomposition. Delegate planning to aadf-planner if available. Present dependencies and acceptance criteria; wait for approval. In Build mode after approval use aadf.py add with --depends and --acceptance (record real IDs). In Plan mode do not write. Report actual invocations and unresolved issues.
Follow AGENTS.md and report actual tool outputs.
