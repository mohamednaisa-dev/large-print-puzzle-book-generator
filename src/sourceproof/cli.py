"""Command-line interface."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sourceproof import __version__
from sourceproof.match import check_quotes, summarize
from sourceproof.quotes import extract_quotes
from sourceproof.report import render_html, render_json, render_text
from sourceproof.sources import SourceError, load_sources


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sourceproof",
        description="Check that quotes in a draft actually appear in the source documents.",
    )
    parser.add_argument("--version", action="version", version=f"sourceproof {__version__}")
    sub = parser.add_subparsers(dest="command")

    check = sub.add_parser("check", help="Check quotes in a draft against source files")
    check.add_argument("draft", nargs="?", help="Draft file to check. Omit when using --text.")
    check.add_argument("--text", help="Draft text to check instead of a file")
    check.add_argument(
        "--sources",
        nargs="+",
        required=True,
        help="Source files or folders (PDF, DOCX, Markdown, text, CSV, HTML)",
    )
    check.add_argument("--format", choices=("text", "json", "html"), default="text")
    check.add_argument("--output", help="Write the report to this file instead of stdout")
    check.add_argument("--min-words", type=int, default=4, help="Ignore shorter quotes (default: 4)")

    quote = sub.add_parser("quote", help="Check one quoted passage")
    quote.add_argument("passage", help="The quoted passage, without surrounding quote marks")
    quote.add_argument("--sources", nargs="+", required=True)
    quote.add_argument("--format", choices=("text", "json", "html"), default="text")

    sub.add_parser("mcp", help="Run the MCP server on stdin/stdout")
    return parser


def _read_draft(args: argparse.Namespace) -> str:
    if args.text is not None:
        return args.text
    if not args.draft:
        raise SourceError("Provide a draft file or --text.")
    path = Path(args.draft)
    if not path.is_file():
        raise SourceError(f"{path}: no such draft file")
    return path.read_text(encoding="utf-8")


def _emit(report: str, output: str | None) -> None:
    if output:
        Path(output).write_text(report, encoding="utf-8")
    else:
        sys.stdout.write(report)


def run_check(draft: str, source_paths: list[str], min_words: int = 4) -> tuple[list, dict]:
    quotes = extract_quotes(draft, min_words=min_words)
    sources = load_sources(source_paths)
    findings = check_quotes(quotes, sources)
    return findings, summarize(findings)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 2
    if args.command == "mcp":
        from sourceproof.mcp_server import serve

        serve()
        return 0
    try:
        if args.command == "quote":
            from sourceproof.quotes import Quote

            sources = load_sources(args.sources)
            findings = check_quotes([Quote(text=args.passage, line=1, kind="quote")], sources)
            fmt = args.format
            output = None
        else:
            draft = _read_draft(args)
            findings, _counts = run_check(draft, args.sources, min_words=args.min_words)
            fmt = args.format
            output = args.output
    except SourceError as exc:
        sys.stderr.write(f"sourceproof: {exc}\n")
        return 2

    if fmt == "json":
        report = render_json(findings)
    elif fmt == "html":
        report = render_html(findings)
    else:
        report = render_text(findings)
    _emit(report, output)
    counts = summarize(findings)
    return 1 if counts["failed"] else 0
