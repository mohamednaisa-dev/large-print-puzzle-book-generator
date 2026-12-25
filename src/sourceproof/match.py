"""Compare quotes with source text."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from difflib import SequenceMatcher

from sourceproof.quotes import Quote
from sourceproof.sources import SourceDoc, locate_page

_ARABIC_DIACRITICS = re.compile(r"[\u064B-\u065F\u0670\u06D6-\u06ED]")
_ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_DASHES = str.maketrans({
    "\u2010": "-",
    "\u2011": "-",
    "\u2012": "-",
    "\u2013": "-",
    "\u2014": "-",
    "\u2015": "-",
    "\u2212": "-",
})
_QUOTES = str.maketrans({
    "\u2018": "'",
    "\u2019": "'",
    "\u201A": "'",
    "\u201C": '"',
    "\u201D": '"',
    "\u201E": '"',
    "\u00AB": '"',
    "\u00BB": '"',
})
_ELLIPSIS = re.compile(r"\s*(?:\.\.\.|…|\[\.\.\.\])\s*")


@dataclass(frozen=True)
class Finding:
    quote: str
    line: int
    verdict: str
    source: str | None
    page: int | None
    closest: str | None
    detail: str


def loosen(text: str) -> str:
    """Fold printing differences that do not change the words."""
    text = unicodedata.normalize("NFKC", text)
    text = text.translate(_ARABIC_DIGITS).translate(_DASHES).translate(_QUOTES)
    text = _ARABIC_DIACRITICS.sub("", text)
    text = text.replace("\u0640", "")  # tatweel
    text = text.replace("\u00ad", "")  # soft hyphen
    text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\s+", " ", text)
    return text.strip().casefold()


def tighten(text: str) -> str:
    """Whitespace and hyphenation only, for an exact verdict."""
    text = text.replace("\u00ad", "")
    text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _fragments(quote: str) -> list[str]:
    parts = [part.strip(" .,;:!?") for part in _ELLIPSIS.split(quote) if part.strip(" .,;:!?")]
    return parts or [quote]


def _contains_in_order(haystack: str, fragments: list[str], normalizer) -> bool:
    cursor = 0
    for fragment in fragments:
        needle = normalizer(fragment)
        if not needle:
            continue
        index = haystack.find(needle, cursor)
        if index < 0:
            return False
        cursor = index + len(needle)
    return True


def _windows(source: str, size: int) -> list[str]:
    words = source.split()
    if not words:
        return []
    width = max(4, size)
    spans: list[str] = []
    step = max(1, width // 3)
    for start in range(0, len(words), step):
        chunk = words[start : start + width + 4]
        if chunk:
            spans.append(" ".join(chunk))
        if start + width >= len(words):
            break
    # Sentences catch short altered quotes that a wide window would dilute.
    spans.extend(part.strip() for part in re.split(r"(?<=[.!?؟。])\s+", source) if part.strip())
    return spans


def closest_span(quote: str, source: str) -> tuple[float, str]:
    needle = loosen(quote)
    best_ratio = 0.0
    best_text = ""
    for span in _windows(source, max(4, len(quote.split()))):
        ratio = SequenceMatcher(None, needle, loosen(span)).ratio()
        if ratio > best_ratio:
            best_ratio = ratio
            best_text = span
    return best_ratio, best_text


def check_quote(quote: Quote, sources: list[SourceDoc]) -> Finding:
    fragments = _fragments(quote.text)
    for doc in sources:
        if _contains_in_order(tighten(doc.text), fragments, tighten):
            page = locate_page(doc, fragments[0])
            return Finding(
                quote=quote.text,
                line=quote.line,
                verdict="exact",
                source=doc.path,
                page=page,
                closest=None,
                detail="Appears word for word.",
            )
    for doc in sources:
        if _contains_in_order(loosen(doc.text), fragments, loosen):
            page = locate_page(doc, fragments[0])
            return Finding(
                quote=quote.text,
                line=quote.line,
                verdict="normalized",
                source=doc.path,
                page=page,
                closest=None,
                detail="Same words; only spacing, case, quotes, dashes, or diacritics differ.",
            )

    best_ratio = 0.0
    best_text = ""
    best_doc: SourceDoc | None = None
    for doc in sources:
        ratio, span = closest_span(quote.text, doc.text)
        if ratio > best_ratio:
            best_ratio = ratio
            best_text = span
            best_doc = doc

    if best_doc is not None and best_ratio >= 0.78:
        return Finding(
            quote=quote.text,
            line=quote.line,
            verdict="altered",
            source=best_doc.path,
            page=locate_page(best_doc, best_text),
            closest=best_text,
            detail=f"Closest passage differs ({best_ratio:.0%} similar).",
        )
    return Finding(
        quote=quote.text,
        line=quote.line,
        verdict="not_found",
        source=None,
        page=None,
        closest=None,
        detail="No source contains this passage.",
    )


def check_quotes(quotes: list[Quote], sources: list[SourceDoc]) -> list[Finding]:
    return [check_quote(quote, sources) for quote in quotes]


def summarize(findings: list[Finding]) -> dict[str, int]:
    counts = {"exact": 0, "normalized": 0, "altered": 0, "not_found": 0}
    for finding in findings:
        counts[finding.verdict] = counts.get(finding.verdict, 0) + 1
    counts["total"] = len(findings)
    counts["failed"] = counts["altered"] + counts["not_found"]
    return counts
