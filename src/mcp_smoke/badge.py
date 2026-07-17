from __future__ import annotations


def badge_svg(success: bool, label: str = "mcp-smoke") -> str:
    status = "passing" if success else "failing"
    color = "#2ea043" if success else "#da3633"
    left_width = max(88, 9 * len(label))
    right_width = 68
    total = left_width + right_width
    return f"""<svg xmlns="http://www.w3.org/2000/svg"
  width="{total}" height="20" role="img" aria-label="{label}: {status}">
  <title>{label}: {status}</title>
  <linearGradient id="s" x2="0" y2="100%">
    <stop offset="0" stop-color="#bbb" stop-opacity=".1"/>
    <stop offset="1" stop-opacity=".1"/>
  </linearGradient>
  <clipPath id="r"><rect width="{total}" height="20" rx="3" fill="#fff"/></clipPath>
  <g clip-path="url(#r)">
    <rect width="{left_width}" height="20" fill="#555"/>
    <rect x="{left_width}" width="{right_width}" height="20" fill="{color}"/>
    <rect width="{total}" height="20" fill="url(#s)"/>
  </g>
  <g fill="#fff" text-anchor="middle"
    font-family="Verdana,Geneva,DejaVu Sans,sans-serif" font-size="11">
    <text x="{left_width / 2}" y="15" fill="#010101" fill-opacity=".3">{label}</text>
    <text x="{left_width / 2}" y="14">{label}</text>
    <text x="{left_width + right_width / 2}" y="15" fill="#010101" fill-opacity=".3">{status}</text>
    <text x="{left_width + right_width / 2}" y="14">{status}</text>
  </g>
</svg>
"""
