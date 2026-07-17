# Quickstart

Install from PyPI after the package is published:

```bash
python -m pip install mcp-smoke
```

Run from source today:

```bash
python -m pip install -e ".[dev]"
mcp-smoke test examples/basic.yaml -o artifacts
```

The report folder contains:

- `report.json`
- `report.md`
- `report.html`
- `badge.svg`
