# mcp-smoke

CI-first contract testing and HTML reporting for MCP servers.

`mcp-smoke` is the "pytest for MCP servers": point it at a server, assert the
tools/resources/prompts you expect, run scenario steps from YAML, and publish
JSON, Markdown, HTML, and badge outputs from CI.

![mcp-smoke badge](docs/assets/mcp-smoke-passing.svg)

## 30-second start

```bash
python -m pip install mcp-smoke
mcp-smoke init
mcp-smoke test mcp-smoke.yaml -o artifacts
```

Local development from source:

```bash
python -m pip install -e ".[dev]"
mcp-smoke test examples/basic.yaml -o artifacts
```

Open `artifacts/report.html` for a shareable report.

## Minimal scenario

```yaml
server:
  transport: stdio
  command: python
  args:
    - examples/fake_server.py

assertions:
  require_tools:
    - ping
  require_resources: []
  require_prompts: []

scenarios:
  - name: ping tool should return pong
    steps:
      - type: call_tool
        tool: ping
        arguments:
          message: hello
        expect:
          status: success
          jsonpath:
            "$.content[0].text": "pong: hello"
```

## Outputs

Every run writes:

- `report.json` for machines and baselines
- `report.md` for PR comments and release notes
- `report.html` for humans and GitHub Pages
- `badge.svg` for README status blocks

![Report preview](docs/assets/report-preview.svg)

## GitHub Actions integration

```yaml
name: mcp-smoke

on:
  pull_request:
  push:
    branches: [main]

jobs:
  smoke:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python -m pip install mcp-smoke
      - run: mcp-smoke test examples/basic.yaml -o artifacts
      - uses: actions/upload-artifact@v4
        with:
          name: mcp-smoke-report
          path: artifacts/
```

## Commands

```bash
mcp-smoke test <config.yaml> -o artifacts
mcp-smoke inspect <config.yaml>
mcp-smoke init [path]
```

## Transport support

- `stdio`: framed JSON-RPC over server stdin/stdout
- `streamable_http`: JSON-RPC POST endpoint
- `sse`: compatibility adapter for deployments with a POST message endpoint

## Roadmap

- Baseline diff between releases
- Batch runs across multiple MCP servers
- Snapshot approvals for tool output contracts
- PR comment summaries
- Registry compatibility badges

## Contributing

Issues and pull requests are welcome. Please run the local verification suite
before opening a PR:

```bash
python -m pip install -e ".[dev]"
ruff check .
ruff format --check .
mypy src
pytest -q
python -m build
```

Releases use Conventional Commits and start with `v0.1.0`. PyPI publishing is
ready for trusted publishing or a `PYPI_API_TOKEN` secret, but the first GitHub
release does not require PyPI credentials.
