"""Find quoted passages in a draft."""

from __future__ import annotations

import re
from dataclasses import dataclass

# Straight, curly, guillemets, German low quotes, and corner brackets.
_QUOTE_PATTERNS = (
    re.compile(r'"([^"\n]+)"'),
    re.compile(r"“([^”\n]+)”"),
    re.compile(r"«([^»\n]+)»"),
    re.compile(r"„([^“\n]+)“"),
    re.compile(r"「([^」\n]+)」"),
    re.compile(r"『([^』\n]+)』"),
)

_BLOCKQUOTE = re.compile(r"(?m)^(?:>\s?)(.+)$")

MIN_WORDS = 4
MIN_CHARS = 16


@dataclass(frozen=True)
class Quote:
    text: str
    line: int
    kind: str


def _word_count(text: str) -> int:
    return len([part for part in re.split(r"\s+", text.strip()) if part])


def is_checkable(text: str, min_words: int = MIN_WORDS) -> bool:
    cleaned = text.strip()
    if len(cleaned) < MIN_CHARS:
        return False
    # Scripts that do not separate words still need a length floor.
    if _word_count(cleaned) >= min_words:
        return True
    return len(cleaned) >= 24 and _word_count(cleaned) >= 2


def extract_quotes(draft: str, min_words: int = MIN_WORDS) -> list[Quote]:
    """Return checkable quotes in document order, without duplicates on the same line."""
    found: list[Quote] = []
    seen: set[tuple[int, str]] = set()

    for line_no, line in enumerate(draft.splitlines(), start=1):
        for pattern in _QUOTE_PATTERNS:
            for match in pattern.finditer(line):
                text = match.group(1).strip()
                key = (line_no, text)
                if key in seen or not is_checkable(text, min_words):
                    continue
                seen.add(key)
                found.append(Quote(text=text, line=line_no, kind="quote"))

    for match in _BLOCKQUOTE.finditer(draft):
        text = match.group(1).strip().strip('"“”«»')
        line_no = draft[: match.start()].count("\n") + 1
        key = (line_no, text)
        if key in seen or not is_checkable(text, min_words):
            continue
        seen.add(key)
        found.append(Quote(text=text, line=line_no, kind="blockquote"))

    found.sort(key=lambda item: (item.line, item.text))
    return found
