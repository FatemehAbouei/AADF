# Contributing to AADF

Thank you for your interest in contributing to the AI Agentic Development Framework (AADF).

We welcome contributions related to agentic AI, software engineering, context engineering, orchestration, automation, and developer productivity.

## Getting Started

1. Clone or fork the repository.
2. Create a dedicated feature branch.
3. Make focused and well-documented changes.
4. Run the automated test suite.
5. Submit a pull request describing your changes.

## Development Setup

```bash
git clone https://github.com/FatemehAbouei/AADF.git
cd AADF
python tools/check.py
python -m unittest discover -s tests -v
```

## Contribution Areas

- Specialized AI agents
- Reusable skills
- Custom workflow commands
- Context engineering
- Multi-agent orchestration
- Knowledge graph integration
- Testing and validation
- Security and governance
- Documentation
- Project templates

## Development Guidelines

- Preserve existing functionality and backward compatibility.
- Follow the existing modular architecture.
- Keep reusable components separate from project-specific data.
- Add regression tests for new functionality.
- Maintain explicit human approval for sensitive operations.
- Never include API keys, credentials, or confidential project data.
- Report actual test results and known limitations.

## Pull Request Checklist

- [ ] Changes are documented.
- [ ] Automated tests pass.
- [ ] Existing functionality is preserved.
- [ ] Security implications are considered.
- [ ] No sensitive information is included.

## License

By contributing, you agree that your contributions are licensed under the project's MIT License.
