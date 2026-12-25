# AADF v0.2 implementation checklist
- [x] Inspect original v0.1 archive and original AI Context scripts.
- [x] Preserve namespaced agents, commands and skills.
- [x] Add conservative upgrade with backup; preserve user changes and databases.
- [x] Anchor tracker to install root; read-only queries; structured dependencies, acceptance and event history.
- [x] Add bounded snapshot and explicit staged Gitingest / Graphify wrappers.
- [x] Add offline task dashboard and additional commands.
- [x] Verify command-to-agent mappings and static configuration.
- [x] Run regression tests and simulated external adapter tests.
- [x] Document migration, configuration, commands and limitations.
- [ ] Real OpenCode v2.4.2 command/agent/permission validation on Windows.
- [ ] Actual installed Gitingest/Graphify module integration smoke tests.

## v0.3
- [x] Preserve v0.2 files and extend installer with release hashes.
- [x] Fix Windows test fixture closing SQLite connection.
- [x] Add primary command /aadf-auto, advisory roles and orchestration skills.
- [x] Add separate SQLite run state with approval, budgets, retry, block/recover/resume, verification and independent-review gates.
- [x] Execute real local test commands and retain bounded tails/exit codes.
- [x] Add dashboard run summary and migration docs.
- [x] Run regressions including actual pass/failure test subprocess, rework and retry exhaustion; review reports simulated.
- [ ] Check real OpenCode Windows primary-session runtime, permissions, model and reviewer invocations.
