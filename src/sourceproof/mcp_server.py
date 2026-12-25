"""A small stdio MCP server. No network access."""

from __future__ import annotations

import json
import sys
from typing import Any

from sourceproof import __version__
from sourceproof.cli import run_check
from sourceproof.match import check_quotes
from sourceproof.quotes import Quote
from sourceproof.report import render_json, render_text
from sourceproof.sources import SourceError, load_sources

PROTOCOL = "2024-11-05"

TOOLS = [
    {
        "name": "check_draft",
        "description": (
            "Check every quotation in a draft against local source files. "
            "Returns exact, same-words, altered, or not-found for each quote. "
            "Use this before presenting a quote as verbatim."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "draft": {"type": "string", "description": "Draft text containing quotations."},
                "sources": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Local source files or folders.",
                },
            },
            "required": ["draft", "sources"],
        },
    },
    {
        "name": "check_quote",
        "description": "Check whether one quoted passage appears in the local source files.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "passage": {"type": "string", "description": "Quoted passage without quote marks."},
                "sources": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Local source files or folders.",
                },
            },
            "required": ["passage", "sources"],
        },
    },
]


def _result(findings) -> dict[str, Any]:
    text = render_text(findings) + "\n" + render_json(findings)
    failed = any(item.verdict in {"altered", "not_found"} for item in findings)
    return {
        "content": [{"type": "text", "text": text}],
        "isError": failed,
    }


def call_tool(name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    try:
        if name == "check_draft":
            findings, _counts = run_check(arguments["draft"], list(arguments["sources"]))
            return _result(findings)
        if name == "check_quote":
            sources = load_sources(list(arguments["sources"]))
            findings = check_quotes(
                [Quote(text=str(arguments["passage"]), line=1, kind="quote")],
                sources,
            )
            return _result(findings)
    except (SourceError, KeyError, TypeError) as exc:
        return {"content": [{"type": "text", "text": str(exc)}], "isError": True}
    return {"content": [{"type": "text", "text": f"Unknown tool: {name}"}], "isError": True}


def handle(message: dict[str, Any]) -> dict[str, Any] | None:
    method = message.get("method")
    msg_id = message.get("id")
    if method == "notifications/initialized" or msg_id is None:
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": PROTOCOL,
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "sourceproof", "version": __version__},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = message.get("params") or {}
        result = call_tool(params.get("name", ""), params.get("arguments") or {})
        return {"jsonrpc": "2.0", "id": msg_id, "result": result}
    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def _read_message(stdin) -> dict[str, Any] | None:
    line = stdin.readline()
    if not line:
        return None
    if line.lstrip().startswith(b"{"):
        return json.loads(line.decode("utf-8"))
    header = line
    while True:
        line = stdin.readline()
        if not line:
            return None
        if line in (b"\r\n", b"\n"):
            break
        header += line
    length = None
    for raw in header.decode("ascii", errors="replace").splitlines():
        if raw.lower().startswith("content-length:"):
            length = int(raw.split(":", 1)[1].strip())
    if length is None:
        return None
    body = stdin.read(length)
    if not body:
        return None
    return json.loads(body.decode("utf-8"))


def _write_message(stdout, message: dict[str, Any]) -> None:
    body = json.dumps(message, ensure_ascii=False).encode("utf-8")
    stdout.write(f"Content-Length: {len(body)}\r\n\r\n".encode("ascii") + body)
    stdout.flush()


def serve() -> None:
    stdin = sys.stdin.buffer
    stdout = sys.stdout.buffer
    while True:
        message = _read_message(stdin)
        if message is None:
            return
        reply = handle(message)
        if reply is not None:
            _write_message(stdout, reply)
