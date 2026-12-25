"""Shape text for PDF drawing."""

from __future__ import annotations

import arabic_reshaper
from bidi.algorithm import get_display

from .languages import Language


def shape(text: str, language: Language) -> str:
    """Return text ready to draw left-to-right with ReportLab.

    Arabic is reshaped and reordered. Other scripts are returned unchanged.
    Grid letters are drawn one cell at a time and must not pass through here.
    """
    if language.script != "arabic" or not text:
        return text
    return get_display(arabic_reshaper.reshape(text))
