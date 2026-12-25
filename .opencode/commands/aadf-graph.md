---
description: AADF graph workflow
subtask: false
---
User request: $ARGUMENTS

Load aadf-context-engineering. Ask for explicit approval of selected source glob(s) and third-party Graphify execution. Run context.py --include-source --include "selected/pattern" --graphify --allow-external only after approval. Verify manifest and actual exit codes. Do not run Graphify install commands or full-repo extraction. Explain that staged graphs may omit edges.
Follow AGENTS.md and report actual tool outputs.
