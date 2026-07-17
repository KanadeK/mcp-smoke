# Contributing

Thanks for helping make MCP servers easier to verify.

## Local setup

```bash
python -m pip install -e ".[dev]"
ruff check .
ruff format --check .
mypy src
pytest -q
python -m build
```

## Pull requests

- Use Conventional Commits in commit messages.
- Include tests for behavior changes.
- Update docs when user-facing commands, config, or reports change.
- Do not commit generated artifacts from `artifacts/`, `dist/`, `site/`, or coverage output.
