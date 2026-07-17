from __future__ import annotations

import html
import json
from pathlib import Path

from .badge import badge_svg
from .models import SmokeResult, dump_model


def write_reports(result: SmokeResult, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "report.json").write_text(
        json.dumps(dump_model(result), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (output_dir / "report.md").write_text(_markdown(result), encoding="utf-8")
    (output_dir / "report.html").write_text(_html(result), encoding="utf-8")
    (output_dir / "badge.svg").write_text(badge_svg(result.success), encoding="utf-8")


def _markdown(result: SmokeResult) -> str:
    lines = [
        "# MCP Smoke Report",
        "",
        f"- Success: `{result.success}`",
        f"- Total checks: `{result.total_checks}`",
        f"- Failed checks: `{result.failed_checks}`",
        "",
        "## Contract Checks",
        "",
    ]
    for check in result.checks:
        lines.append(f"- `{check.status}` **{check.name}** - {check.message}")
    lines.extend(["", "## Scenario Steps", ""])
    for step in result.steps:
        lines.append(
            f"- `{step.status}` **{step.scenario} #{step.step_index}** "
            f"({step.step_type}) - {step.message}"
        )
    lines.append("")
    return "\n".join(lines)


def _html(result: SmokeResult) -> str:
    status_class = "pass" if result.success else "fail"
    rows = "\n".join(
        _row(item.status, item.name, item.message) for item in result.checks
    ) + "\n".join(
        _row(
            item.status,
            f"{item.scenario} / step {item.step_index}",
            f"{item.step_type}: {item.message}",
        )
        for item in result.steps
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>MCP Smoke Report</title>
  <style>
    :root {{
      color-scheme: light dark;
      --bg: #f6f8fa;
      --panel: #ffffff;
      --text: #24292f;
      --muted: #57606a;
      --line: #d0d7de;
      --ok: #1a7f37;
      --bad: #cf222e;
      --warn: #9a6700;
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        --bg: #0d1117;
        --panel: #161b22;
        --text: #e6edf3;
        --muted: #8b949e;
        --line: #30363d;
      }}
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system,
        BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}
    main {{ max-width: 1080px; margin: 0 auto; padding: 40px 20px; }}
    header {{ display: grid; gap: 18px; margin-bottom: 24px; }}
    h1 {{ margin: 0; font-size: 34px; line-height: 1.1; letter-spacing: 0; }}
    .summary {{ display: flex; flex-wrap: wrap; gap: 12px; }}
    .metric {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 14px 16px;
      min-width: 150px;
    }}
    .metric strong {{ display: block; font-size: 24px; }}
    .metric span {{ color: var(--muted); font-size: 13px; }}
    .banner {{
      border-left: 4px solid var(--ok);
      background: var(--panel);
      border-radius: 8px;
      padding: 16px 18px;
      box-shadow: 0 1px 2px rgba(0,0,0,.04);
    }}
    .banner.fail {{ border-left-color: var(--bad); }}
    table {{
      width: 100%;
      border-collapse: collapse;
      background: var(--panel);
      border: 1px solid var(--line);
    }}
    th, td {{
      padding: 12px 14px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
    }}
    th {{ color: var(--muted); font-size: 12px; text-transform: uppercase; letter-spacing: .04em; }}
    code {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    .pill {{
      display: inline-block;
      min-width: 52px;
      text-align: center;
      border-radius: 999px;
      color: #fff;
      padding: 3px 8px;
      font-size: 12px;
    }}
    .pill.pass {{ background: var(--ok); }}
    .pill.fail {{ background: var(--bad); }}
    .pill.warn {{ background: var(--warn); }}
  </style>
</head>
<body>
  <main>
    <header>
      <h1>MCP Smoke Report</h1>
      <div class="banner {status_class}">
        <strong>{html.escape("Passed" if result.success else "Failed")}</strong>
        <div>{html.escape(result.summary())}</div>
      </div>
      <section class="summary" aria-label="summary">
        <div class="metric"><strong>{result.total_checks}</strong><span>Total checks</span></div>
        <div class="metric"><strong>{result.failed_checks}</strong><span>Failed checks</span></div>
        <div class="metric"><strong>{len(result.discovery.tools)}</strong><span>Tools</span></div>
        <div class="metric">
          <strong>{len(result.discovery.resources)}</strong><span>Resources</span>
        </div>
        <div class="metric">
          <strong>{len(result.discovery.prompts)}</strong><span>Prompts</span>
        </div>
      </section>
    </header>
    <table>
      <thead><tr><th>Status</th><th>Check</th><th>Message</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </main>
</body>
</html>
"""


def _row(status: str, name: str, message: str) -> str:
    return (
        "<tr>"
        f'<td><span class="pill {html.escape(status)}">{html.escape(status)}</span></td>'
        f"<td><code>{html.escape(name)}</code></td>"
        f"<td>{html.escape(message)}</td>"
        "</tr>"
    )
