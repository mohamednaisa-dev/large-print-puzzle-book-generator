import json
import subprocess
import sys
from pathlib import Path

from largeprint_puzzles.book import BookSpec, build_book
from largeprint_puzzles.cli import main
from largeprint_puzzles.mcp_server import call_tool


def test_english_book_pdf(tmp_path: Path):
    output = tmp_path / "book.pdf"
    result = build_book(
        BookSpec(title="Garden Puzzles", language="en", count=1, kinds=["wordsearch", "sudoku", "maze"]),
        str(output),
    )
    data = output.read_bytes()
    assert data.startswith(b"%PDF")
    assert result["pages"] % 2 == 0
    assert result["puzzles"] == 3
    text = subprocess.check_output(["pdftotext", str(output), "-"], text=True)
    assert "Garden Puzzles" in text
    assert "Solutions" in text


def test_arabic_book_contains_arabic(tmp_path: Path):
    output = tmp_path / "ar.pdf"
    build_book(
        BookSpec(title="حديقة", language="ar", count=1, kinds=["wordsearch"], paper="a4"),
        str(output),
    )
    text = subprocess.check_output(["pdftotext", str(output), "-"], text=True)
    # pdftotext returns Arabic presentation forms, not the base letters.
    assert any("\u0600" <= ch <= "\u06ff" or "\ufe70" <= ch <= "\ufeff" for ch in text)


def test_cli_book(tmp_path: Path):
    output = tmp_path / "cli.pdf"
    code = main(
        [
            "book",
            "-o",
            str(output),
            "--language",
            "ja",
            "--kinds",
            "sudoku,maze",
            "--count",
            "1",
            "--title",
            "大きなパズル",
        ]
    )
    assert code == 0
    assert output.is_file()


def test_mcp_make_book(tmp_path: Path):
    output = tmp_path / "mcp.pdf"
    result = call_tool(
        "make_puzzle_book",
        {"output": str(output), "language": "de", "count": 1, "kinds": ["maze"]},
    )
    payload = json.loads(result["content"][0]["text"])
    assert payload["language"] == "de"
    assert output.read_bytes().startswith(b"%PDF")


def test_cli_rejects_unknown_language():
    proc = subprocess.run(
        [sys.executable, "-m", "largeprint_puzzles", "book", "-o", "/tmp/nope.pdf", "--language", "xx"],
        cwd=str(Path(__file__).resolve().parents[1]),
        capture_output=True,
        text=True,
        env={**dict(**{k: v for k, v in __import__("os").environ.items()}), "PYTHONPATH": "src"},
    )
    assert proc.returncode != 0
