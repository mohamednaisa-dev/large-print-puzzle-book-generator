"""A small stdio MCP server. No extra MCP SDK is required."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from .book import PUZZLE_TYPES, BookSpec, build_book
from .languages import LANGUAGES
from .themes import theme_names

PROTOCOL = "2024-11-05"

TOOLS = [
    {
        "name": "make_puzzle_book",
        "description": (
            "Create a large-print puzzle book PDF with solutions. "
            "Languages: en, es, de, fr, ja, ar. "
            "Puzzle types: wordsearch, crossword, sudoku, maze."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "output": {"type": "string", "description": "PDF path to write"},
                "title": {"type": "string"},
                "language": {"type": "string", "enum": sorted(LANGUAGES)},
                "paper": {"type": "string", "enum": ["letter", "a4"]},
                "theme": {"type": "string", "enum": theme_names()},
                "difficulty": {"type": "string", "enum": ["easy", "medium", "hard"]},
                "count": {"type": "integer", "minimum": 1, "maximum": 20},
                "kinds": {
                    "type": "array",
                    "items": {"type": "string", "enum": list(PUZZLE_TYPES)},
                },
                "seed": {"type": "integer"},
                "words": {
                    "type": "array",
                    "description": "Optional custom words. Each item is a string or {word, clue}.",
                    "items": {},
                },
            },
            "required": ["output"],
        },
    },
    {
        "name": "list_puzzle_options",
        "description": "List languages, themes, and puzzle types this server can make.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def _words(raw) -> list[tuple[str, str]] | None:
    if not raw:
        return None
    items = []
    for item in raw:
        if isinstance(item, str):
            items.append((item, item))
        elif isinstance(item, dict) and "word" in item:
            items.append((str(item["word"]), str(item.get("clue") or item["word"])))
        else:
            raise ValueError("Each word must be a string or an object with a word field.")
    return items


def call_tool(name: str, arguments: dict) -> dict:
    if name == "list_puzzle_options":
        payload = {
            "languages": [
                {"code": code, "name": lang.name, "native_name": lang.native_name}
                for code, lang in LANGUAGES.items()
            ],
            "themes": theme_names(),
            "kinds": list(PUZZLE_TYPES),
        }
        return {"content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}]}
    if name != "make_puzzle_book":
        raise ValueError(f"Unknown tool {name}")
    output = arguments.get("output")
    if not output:
        raise ValueError("output is required")
    spec = BookSpec(
        title=arguments.get("title") or "Large Print Puzzles",
        language=arguments.get("language") or "en",
        paper=arguments.get("paper") or "letter",
        theme=arguments.get("theme") or "garden",
        difficulty=arguments.get("difficulty") or "medium",
        seed=int(arguments.get("seed") or 1),
        kinds=list(arguments.get("kinds") or ["wordsearch", "sudoku", "maze", "crossword"]),
        count=int(arguments.get("count") or 2),
        words=_words(arguments.get("words")),
    )
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    result = build_book(spec, output)
    return {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]}


def _read_message() -> dict | None:
    headers = {}
    while True:
        line = sys.stdin.buffer.readline()
        if not line:
            return None
        if line in (b"\r\n", b"\n"):
            break
        key, _, value = line.decode("utf-8").partition(":")
        headers[key.strip().lower()] = value.strip()
    length = int(headers.get("content-length", "0"))
    if length <= 0:
        return None
    body = sys.stdin.buffer.read(length)
    return json.loads(body.decode("utf-8"))


def _write_message(message: dict) -> None:
    body = json.dumps(message, ensure_ascii=False).encode("utf-8")
    sys.stdout.buffer.write(f"Content-Length: {len(body)}\r\n\r\n".encode("ascii"))
    sys.stdout.buffer.write(body)
    sys.stdout.buffer.flush()


def serve() -> None:
    while True:
        message = _read_message()
        if message is None:
            return
        if "id" not in message:
            continue
        msg_id = message["id"]
        method = message.get("method")
        try:
            if method == "initialize":
                result = {
                    "protocolVersion": PROTOCOL,
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "largeprint-puzzles", "version": "0.1.0"},
                }
            elif method == "ping":
                result = {}
            elif method == "tools/list":
                result = {"tools": TOOLS}
            elif method == "tools/call":
                params = message.get("params") or {}
                result = call_tool(params.get("name"), params.get("arguments") or {})
            else:
                _write_message(
                    {
                        "jsonrpc": "2.0",
                        "id": msg_id,
                        "error": {"code": -32601, "message": f"Method not found: {method}"},
                    }
                )
                continue
            _write_message({"jsonrpc": "2.0", "id": msg_id, "result": result})
        except Exception as exc:  # MCP tools report errors as tool results when possible
            if method == "tools/call":
                _write_message(
                    {
                        "jsonrpc": "2.0",
                        "id": msg_id,
                        "result": {
                            "content": [{"type": "text", "text": f"error: {exc}"}],
                            "isError": True,
                        },
                    }
                )
            else:
                _write_message(
                    {
                        "jsonrpc": "2.0",
                        "id": msg_id,
                        "error": {"code": -32000, "message": str(exc)},
                    }
                )
