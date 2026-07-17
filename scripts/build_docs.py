from __future__ import annotations

import html
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
OUT = ROOT / "_site"


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    if (DOCS / "assets").exists():
        shutil.copytree(DOCS / "assets", OUT / "assets")
    for path in DOCS.glob("*.md"):
        target = OUT / f"{path.stem}.html"
        target.write_text(render(path.read_text(encoding="utf-8")), encoding="utf-8")


def render(markdown: str) -> str:
    title = "mcp-smoke"
    body: list[str] = []
    in_code = False
    code_lines: list[str] = []
    for line in markdown.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            body.append(f"<h1>{html.escape(title)}</h1>")
        elif line.startswith("## "):
            body.append(f"<h2>{html.escape(line[3:].strip())}</h2>")
        elif line.startswith("```"):
            if in_code:
                body.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
                code_lines = []
                in_code = False
            else:
                in_code = True
        elif in_code:
            code_lines.append(line)
        elif line.startswith("- "):
            body.append(f'<p class="list-item">{html.escape(line[2:])}</p>')
        elif not line.strip():
            continue
        else:
            body.append(f"<p>{_links(html.escape(line))}</p>")
    return page(title, "\n".join(body))


def _links(text: str) -> str:
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)


def page(title: str, body: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} - mcp-smoke</title>
  <style>
    :root {{
      --bg: #f6f8fa;
      --text: #24292f;
      --muted: #57606a;
      --panel: #fff;
      --line: #d0d7de;
      --accent: #1a7f37;
    }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--text);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system,
        BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}
    nav {{
      border-bottom: 1px solid var(--line);
      background: var(--panel);
      padding: 14px 22px;
      display: flex;
      gap: 18px;
      align-items: center;
      flex-wrap: wrap;
    }}
    nav strong {{ margin-right: 10px; }}
    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    main {{ max-width: 880px; margin: 0 auto; padding: 36px 20px 56px; }}
    h1 {{ font-size: 42px; line-height: 1.08; letter-spacing: 0; margin: 0 0 18px; }}
    h2 {{ margin-top: 34px; }}
    p {{ color: var(--muted); line-height: 1.65; }}
    pre {{
      overflow-x: auto;
      padding: 16px;
      background: #0d1117;
      color: #e6edf3;
      border-radius: 8px;
      line-height: 1.45;
    }}
    .list-item {{
      margin: 8px 0 8px 18px;
      color: var(--text);
    }}
    .list-item::before {{ content: "- "; color: var(--accent); }}
  </style>
</head>
<body>
  <nav>
    <strong>mcp-smoke</strong>
    <a href="index.html">Home</a>
    <a href="quickstart.html">Quickstart</a>
    <a href="scenarios.html">Scenarios</a>
    <a href="ci-integration.html">CI</a>
    <a href="faq.html">FAQ</a>
  </nav>
  <main>{body}</main>
</body>
</html>
"""


if __name__ == "__main__":
    main()
