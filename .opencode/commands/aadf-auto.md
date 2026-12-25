---
description: AADF auto workflow
subtask: false
---
User request: $ARGUMENTS

PRIMARY BUILD SESSION ONLY. You are the orchestrator, not a child agent. Load aadf-orchestration, aadf-corrective-loop, aadf-run-governance, prompt engineering and applicable domain skills. Read .aadf/README.md and .aadf/ORCHESTRATION.md (or docs/PROJECT_FA.md and docs/ORCHESTRATION_FA.md in the mother repo) for CLI contract and examples. Read orchestrator.py list and aadf.py report first. If an unfinished run exists, resume it rather than duplicate. If Plan mode, only plan; ask the user to switch to Build for execution.

For new work: delegate to aadf-planner directly from the primary session if available, propose scope, actual test argv arrays, acceptance criteria, linked tasks, budgets and mode. Ask for explicit approval of these terms before writing plan/tasks. Use existing task IDs when suitable; persist genuinely new approved tasks only once. Write a local JSON plan with exactly scope, acceptance, task_ids, verification; use .aadf/run-plans/ with approval. Run orchestrator.py start with plan, inspect actual resolved executable paths and plan_hash; approve only the identical user-approved plan. Ask again if paths/scope differ. State notes are attestations, not authentication.
Then repeat next/status until blocked or done. Before any new delegated action check within_budget and current phase. Stop if false: do not delegate or run commands merely to consume exhausted budget. If controller blocks, report it:
- implementation: delegate directly to aadf-developer. In manual mode obtain phase approval via allow. Record actual changed paths and tool evidence with implemented, not merely intention.
- verification: after approval as required, use verify. It runs exact approved test argv via subprocess without shell and records actual exit/tail. Never use an unrelated test to satisfy acceptance.
- review: delegate directly and separately to aadf-tester, aadf-reviewer, aadf-security, aadf-documentation. Do not use a child as orchestrator. Gather actual invocation references and evidence in a local JSON file (role, verdict pass/fail/unavailable, invocation, evidence). Use review. If any reviewer unavailable, report blocked; never invent IDs or silently substitute self-review.
- If retry occurs, inspect history and derive focused next prompt from actual failure. Use recovery/prompt-engineer/critic optionally. Respect maximum retries/steps/time; do not start fresh runs to evade limits. If evidence becomes stale after edits, rework and rerun verification/reviews.
- finalize: check all acceptance criteria, mark linked tracker tasks done only with evidence, then complete. If an acceptance criterion is unmet, rework or block. Do not mark unrelated tasks.
- blocked: report exact reason and next action; resume only after approval and blocker resolution. If interrupted inside verifying, check test process and children actually stopped, then recover with explicit confirmation; never duplicate active verification.
Honor tool permissions and human approval; no auto approval for destructive changes, secret access, installs, uploads, commits, pushes or new scope. Passing phase gate is not proof of correct code; report actual results, unresolved limits and real invocations. Do not read full context dumps. No claim about token/cost unless actual provider metrics exist.
