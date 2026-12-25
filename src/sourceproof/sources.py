"""Load source documents as plain text, keeping PDF page numbers."""

from __future__ import annotations

import csv
import io
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree

TEXT_SUFFIXES = {
    ".txt",
    ".md",
    ".markdown",
    ".rst",
    ".csv",
    ".tsv",
    ".json",
    ".html",
    ".htm",
    ".xml",
}
SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", ".venv", "venv", "__pycache__", "dist", "build"}


@dataclass(frozen=True)
class SourceDoc:
    path: str
    text: str
    pages: tuple[str, ...] = ()


class SourceError(Exception):
    """A source could not be read."""


def _read_text(path: Path) -> str:
    data = path.read_bytes()
    for encoding in ("utf-8", "utf-8-sig", "cp1256", "cp1252", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def _strip_html(text: str) -> str:
    text = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    return re.sub(r"[ \t]+", " ", text)


def _read_csv(path: Path) -> str:
    raw = _read_text(path)
    dialect = csv.excel_tab if path.suffix.lower() == ".tsv" else csv.excel
    rows = csv.reader(io.StringIO(raw), dialect)
    return "\n".join(" ".join(cell.strip() for cell in row if cell.strip()) for row in rows)


def _read_docx(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as archive:
            xml = archive.read("word/document.xml")
    except (KeyError, zipfile.BadZipFile) as exc:
        raise SourceError(f"{path}: not a readable .docx file") from exc
    root = ElementTree.fromstring(xml)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs: list[str] = []
    for paragraph in root.findall(".//w:p", ns):
        texts = [node.text or "" for node in paragraph.findall(".//w:t", ns)]
        line = "".join(texts).strip()
        if line:
            paragraphs.append(line)
    return "\n".join(paragraphs)


def _read_pdf(path: Path) -> tuple[str, tuple[str, ...]]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:  # pragma: no cover - dependency is declared
        raise SourceError("Reading PDF files requires the pypdf package.") from exc
    try:
        reader = PdfReader(str(path))
    except Exception as exc:
        raise SourceError(f"{path}: could not read PDF ({exc})") from exc
    pages: list[str] = []
    for page in reader.pages:
        try:
            pages.append(page.extract_text() or "")
        except Exception:
            pages.append("")
    return "\n".join(pages), tuple(pages)


def load_file(path: Path) -> SourceDoc:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        text, pages = _read_pdf(path)
        return SourceDoc(path=str(path), text=text, pages=pages)
    if suffix == ".docx":
        return SourceDoc(path=str(path), text=_read_docx(path))
    if suffix in {".csv", ".tsv"}:
        return SourceDoc(path=str(path), text=_read_csv(path))
    if suffix in {".html", ".htm"}:
        return SourceDoc(path=str(path), text=_strip_html(_read_text(path)))
    if suffix in TEXT_SUFFIXES or suffix == "":
        return SourceDoc(path=str(path), text=_read_text(path))
    raise SourceError(f"{path}: unsupported file type '{suffix}'")


def iter_source_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_file():
            files.append(path)
            continue
        if not path.is_dir():
            raise SourceError(f"{path}: no such file or directory")
        for child in sorted(path.rglob("*")):
            if not child.is_file():
                continue
            if any(part in SKIP_DIRS or part.startswith(".") for part in child.parts):
                continue
            if child.suffix.lower() in TEXT_SUFFIXES | {".pdf", ".docx"}:
                files.append(child)
    if not files:
        raise SourceError("No readable source files found.")
    return files


def load_sources(paths: list[str | Path]) -> list[SourceDoc]:
    files = iter_source_files([Path(path) for path in paths])
    return [load_file(path) for path in files]


def locate_page(doc: SourceDoc, needle: str) -> int | None:
    if not doc.pages or not needle:
        return None
    compact = re.sub(r"\s+", " ", needle).strip()
    for index, page in enumerate(doc.pages, start=1):
        haystack = re.sub(r"\s+", " ", page)
        if compact and compact[:80] in haystack:
            return index
    return None
