
# AADF — Autonomous Agentic Development Framework

[![Version](https://img.shields.io/badge/version-0.3.0-blue)](https://github.com/FatemehAbouei/AADF)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://www.python.org/)
[![Tests](https://github.com/FatemehAbouei/AADF/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/FatemehAbouei/AADF/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux-lightgrey)]()
[![OpenCode](https://img.shields.io/badge/OpenCode-Compatible-orange)](https://opencode.ai/)

## Overview

AADF is a reusable, model-agnostic agentic development framework designed to improve AI-assisted software engineering through structured workflows, specialized agents, context engineering, persistent task management, and bounded orchestration.

Built to work with OpenCode, AADF transforms development requests into structured plans, controlled implementation, executable tests, independent reviews, and documented outcomes.

Unlike unstructured AI coding workflows, AADF emphasizes human oversight, reproducibility, verification, and continuity across development sessions.

## Key Features

- Multi-agent development architecture
- Automated task decomposition and planning
- Persistent SQLite-based task management
- Bounded autonomous orchestration
- Human-in-the-loop approval mechanisms
- Context-aware repository analysis
- Optional Gitingest and Graphify integration
- Automated testing and regression verification
- Independent code and security reviews
- Corrective feedback loops
- Offline HTML progress dashboards
- Reusable project templates

## Framework at a Glance

| Component | Count |
|---|---:|
| Specialized AI Agents | 12 |
| Custom Commands | 21 |
| Reusable Skills | 14 |
| Automated Tests | 25 |
| Project Templates | 3 |
| Execution Modes | 2 |

## System Architecture

```mermaid
flowchart TD
    U[Developer] --> O[OpenCode Primary Session]
    O --> P[Planning and Prompt Engineering]
    P --> A{Human Approval}
    A -->|Approved| C[Bounded Orchestrator]
    C --> D[Specialized Developer Agent]
    D --> T[Automated Verification]
    T --> R[Independent Review]
    R -->|Issues Found| F[Corrective Feedback Loop]
    F --> D
    R -->|Accepted| E[Verified Delivery]

    C --> M[(SQLite Task and Run State)]
    C --> X[Context Engineering]
    X --> G[Optional Gitingest and Graphify]
    M --> H[Offline HTML Dashboard]
```

## Execution Modes

### Manual Mode

Explicit approval is required before each active orchestration phase.

### Bounded Mode

The framework operates within a user-approved plan, acceptance criteria, verification commands, retry limits, step limits, and time budget.

Sensitive operations and changes outside the approved scope require human approval.

## Specialized Agents

| Agent | Responsibility |
|---|---|
| Architect | Software architecture and system design |
| Planner | Requirements and task decomposition |
| Developer | Software implementation |
| Tester | Testing and verification |
| Reviewer | Code quality and review |
| Security | Security analysis |
| Documentation | Technical documentation |
| Supervisor | Workflow supervision |
| Critic | Critical evaluation |
| Recovery | Failure analysis and recovery |
| Context Manager | Context engineering |
| Prompt Engineer | Prompt refinement and task formulation |

## Quick Start

### Prerequisites

- Python 3.10+
- Git
- OpenCode
- A configured AI model provider in OpenCode

Gitingest and Graphify are optional.

### Clone the Framework

```bash
git clone https://github.com/FatemehAbouei/AADF.git
cd AADF
```

### Validate the Installation

```bash
python tools/check.py
python -m unittest discover -s tests -v
```

### Integrate with an Existing Project

Windows:

```cmd
install.bat "C:\Projects\MyProject" --template python
install.bat "C:\Projects\MyProject" --template python --apply
```

Available project context templates:

- Python
- RAG
- Enterprise

### Start Development

Open the target project directory:

```cmd
cd /d C:\Projects\MyProject
opencode
```

Example workflow in the primary Build session:

```text
/aadf-init
/aadf-analyze
/aadf-plan
/aadf-implement
```

For bounded orchestration:

```text
/aadf-auto Implement the requested feature, run regression tests, and perform independent code and security reviews.
```

Review and approve the proposed plan before execution.

## Core Commands

| Command | Description |
|---|---|
| /aadf-init | Inspect project context |
| /aadf-analyze | Analyze project architecture |
| /aadf-plan | Create a structured implementation plan |
| /aadf-implement | Execute approved tasks |
| /aadf-auto | Run bounded orchestration |
| /aadf-debug | Investigate and resolve errors |
| /aadf-test | Execute approved tests |
| /aadf-review | Review code changes |
| /aadf-security | Analyze security risks |
| /aadf-context | Generate project context |
| /aadf-graph | Generate optional dependency graphs |
| /aadf-impact | Analyze change impact |
| /aadf-progress | Report task progress |
| /aadf-dashboard | Generate a local HTML dashboard |
| /aadf-orchestrate-status | Inspect orchestration status |
| /aadf-orchestrate-resume | Resume an existing orchestration run |

## Persistent Project State

AADF maintains project-specific state locally:

```text
.aadf/
├── context.md
├── tasks.sqlite3
├── orchestrator.sqlite3
├── run-plans/
├── context-output/
├── tools/
└── backups/
```

State files are created as needed.

### Progress Dashboard

```bash
python .aadf/tools/dashboard.py
```

### Task Report

```bash
python .aadf/tools/aadf.py report
```

### Orchestration Status

```bash
python .aadf/tools/orchestrator.py list
```

## Use Cases

- Enterprise software development
- AI and machine learning projects
- Retrieval-Augmented Generation (RAG)
- Research and experimentation
- API and backend development
- Software maintenance
- Development automation
- Repository analysis and knowledge management

## Security and Limitations

AADF (AI Agentic Development Framework) is a development framework, not a standalone LLM runtime or a security sandbox.

Agent execution depends on the OpenCode runtime and configured model. Workflow budgets are not hard API cost or token limits. Context filtering is best effort, and review evidence requires independent verification.

Human approval is required for sensitive operations, including destructive changes, credential access, external uploads, and unauthorized scope expansion.

AADF is currently an early-stage project.

# AADF — AI Agentic Development Framework

## Roadmap

- Expanded live OpenCode compatibility validation
- Improved graph-based context retrieval
- Stronger evidence and verification mechanisms
- Additional domain-specific project templates
- Enhanced workflow analytics
- Improved multi-agent coordination

## Documentation

- [Architecture](docs/architecture.md)
- [Persian Documentation](docs/README_FA.md)
- [Migration Guide](docs/MIGRATION_FA.md)
- [Orchestration Guide](docs/ORCHESTRATION_FA.md)
- [Validation Report](docs/VALIDATION.md)

## Author

**Fatemeh Abouei Mehrizi**

GitHub: [@FatemehAbouei](https://github.com/FatemehAbouei)

---

Built for structured, context-aware, and responsible AI-assisted software engineering.

## License

This project is licensed under the MIT License.
See the [LICENSE](LICENSE) file for details.
