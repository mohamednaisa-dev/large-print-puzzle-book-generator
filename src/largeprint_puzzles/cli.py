"""Command-line interface for large-print puzzle books."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .book import PUZZLE_TYPES, BookSpec, build_book
from .languages import LANGUAGES
from .themes import theme_names


def _parse_words(path: str) -> list[tuple[str, str]]:
    text = Path(path).read_text(encoding="utf-8")
    items: list[tuple[str, str]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "|" in line:
            word, clue = line.split("|", 1)
            items.append((word.strip(), clue.strip()))
        elif "," in line:
            word, clue = line.split(",", 1)
            items.append((word.strip(), clue.strip()))
        else:
            items.append((line, line))
    if len(items) < 3:
        raise ValueError("A word file needs at least three words.")
    return items


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="largeprint-puzzles",
        description="Make a large-print puzzle book: word search, crossword, sudoku, and mazes.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    book = sub.add_parser("book", help="Write a complete puzzle book PDF")
    book.add_argument("-o", "--output", required=True, help="Output PDF path")
    book.add_argument("--title", default="Large Print Puzzles")
    book.add_argument("--language", default="en", choices=sorted(LANGUAGES))
    book.add_argument("--paper", default="letter", choices=("letter", "a4"))
    book.add_argument("--theme", default="garden", choices=theme_names())
    book.add_argument("--difficulty", default="medium", choices=("easy", "medium", "hard"))
    book.add_argument("--seed", type=int, default=1)
    book.add_argument("--count", type=int, default=2, help="Puzzles of each chosen type")
    book.add_argument(
        "--kinds",
        default="wordsearch,sudoku,maze,crossword",
        help="Comma-separated puzzle types",
    )
    book.add_argument("--words", help="Optional word file: one word per line, or word|clue")

    sub.add_parser("languages", help="List supported languages")
    sub.add_parser("themes", help="List built-in themes")
    sub.add_parser("mcp", help="Run the MCP server on stdin/stdout")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "languages":
            for code, lang in LANGUAGES.items():
                print(f"{code}\t{lang.name}\t{lang.native_name}")
            return 0
        if args.command == "themes":
            for name in theme_names():
                print(name)
            return 0
        if args.command == "mcp":
            from .mcp_server import serve

            serve()
            return 0
        kinds = [part.strip() for part in args.kinds.split(",") if part.strip()]
        for kind in kinds:
            if kind not in PUZZLE_TYPES:
                raise ValueError(f"Unknown puzzle type {kind!r}")
        words = _parse_words(args.words) if args.words else None
        spec = BookSpec(
            title=args.title,
            language=args.language,
            paper=args.paper,
            theme=args.theme,
            difficulty=args.difficulty,
            seed=args.seed,
            kinds=kinds,
            count=args.count,
            words=words,
        )
        result = build_book(spec, args.output)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
