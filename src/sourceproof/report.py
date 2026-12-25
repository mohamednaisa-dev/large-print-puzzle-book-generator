"""Render check results as text, JSON, or HTML."""

from __future__ import annotations

import html
import json
from sourceproof.match import Finding, summarize

LABELS = {
    "exact": "EXACT",
    "normalized": "SAME WORDS",
    "altered": "ALTERED",
    "not_found": "NOT FOUND",
}


def render_text(findings: list[Finding]) -> str:
    lines: list[str] = []
    for finding in findings:
        label = LABELS[finding.verdict]
        where = ""
        if finding.source:
            where = f"  in {finding.source}"
            if finding.page:
                where += f" p.{finding.page}"
        lines.append(f"line {finding.line}: {label}  “{finding.quote}”{where}")
        if finding.verdict in {"altered", "not_found"} and finding.closest:
            lines.append(f"    closest: “{finding.closest}”")
        if finding.verdict != "exact":
            lines.append(f"    {finding.detail}")
    counts = summarize(findings)
    lines.append(
        f"{counts['total']} quotes: {counts['exact']} exact, "
        f"{counts['normalized']} same words, {counts['altered']} altered, "
        f"{counts['not_found']} not found"
    )
    return "\n".join(lines) + "\n"


def render_json(findings: list[Finding]) -> str:
    payload = {
        "summary": summarize(findings),
        "findings": [
            {
                "quote": item.quote,
                "line": item.line,
                "verdict": item.verdict,
                "source": item.source,
                "page": item.page,
                "closest": item.closest,
                "detail": item.detail,
            }
            for item in findings
        ],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def render_html(findings: list[Finding], title: str = "Sourceproof report") -> str:
    counts = summarize(findings)
    rows = []
    for finding in findings:
        closest = html.escape(finding.closest or "")
        source = html.escape(finding.source or "—")
        page = f"p.{finding.page}" if finding.page else ""
        rows.append(
            "<tr class='{verdict}'>"
            "<td>{line}</td>"
            "<td><span class='badge'>{label}</span></td>"
            "<td dir='auto'>{quote}</td>"
            "<td>{source} {page}</td>"
            "<td dir='auto'>{closest}</td>"
            "</tr>".format(
                verdict=html.escape(finding.verdict),
                line=finding.line,
                label=html.escape(LABELS[finding.verdict]),
                quote=html.escape(finding.quote),
                source=source,
                page=page,
                closest=closest,
            )
        )
    body = "\n".join(rows) or "<tr><td colspan='5'>No checkable quotes found.</td></tr>"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{html.escape(title)}</title>
  <style>
    body {{ font-family: "Noto Sans", "Noto Naskh Arabic", sans-serif; margin: 2rem; color: #1c1917; background: #fafaf9; }}
    h1 {{ font-size: 1.6rem; margin-bottom: 0.25rem; }}
    p.lead {{ color: #44403c; }}
    table {{ border-collapse: collapse; width: 100%; background: white; }}
    th, td {{ border-bottom: 1px solid #e7e5e4; text-align: start; padding: 0.6rem 0.7rem; vertical-align: top; }}
    th {{ font-size: 0.8rem; letter-spacing: 0.04em; text-transform: uppercase; color: #57534e; }}
    .badge {{ font-size: 0.75rem; font-weight: 700; white-space: nowrap; }}
    tr.exact .badge {{ color: #166534; }}
    tr.normalized .badge {{ color: #1d4ed8; }}
    tr.altered .badge {{ color: #a16207; }}
    tr.not_found .badge {{ color: #b91c1c; }}
  </style>
</head>
<body>
  <h1>{html.escape(title)}</h1>
  <p class="lead">{counts['total']} quotes checked:
    {counts['exact']} exact, {counts['normalized']} same words,
    {counts['altered']} altered, {counts['not_found']} not found.</p>
  <table>
    <thead><tr><th>Line</th><th>Verdict</th><th>Quote</th><th>Source</th><th>Closest passage</th></tr></thead>
    <tbody>
      {body}
    </tbody>
  </table>
</body>
</html>
"""
