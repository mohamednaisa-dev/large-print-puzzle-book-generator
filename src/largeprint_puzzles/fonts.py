"""Find fonts that can draw Latin, Arabic, and Japanese text."""

from __future__ import annotations

import os
from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


_REGISTERED = False

_LATIN = [
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/Library/Fonts/Arial Unicode.ttf",
    "C:\\Windows\\Fonts\\arial.ttf",
    "C:\\Windows\\Fonts\\segoeui.ttf",
]
_LATIN_BOLD = [
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "C:\\Windows\\Fonts\\arialbd.ttf",
]
_ARABIC = [
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoKufiArabic-Regular.ttf",
    "/Library/Fonts/Arial Unicode.ttf",
    "C:\\Windows\\Fonts\\arial.ttf",
    "C:\\Windows\\Fonts\\tahoma.ttf",
]
_ARABIC_BOLD = [
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf",
    "C:\\Windows\\Fonts\\arialbd.ttf",
]
_JAPANESE = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJKjp-Regular.otf",
    "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
    "/System/Library/Fonts/Hiragino Sans GB.ttc",
    "C:\\Windows\\Fonts\\YuGothR.ttc",
    "C:\\Windows\\Fonts\\msgothic.ttc",
    "C:\\Windows\\Fonts\\meiryo.ttc",
]


def _first_existing(paths: list[str]) -> str | None:
    extra = os.environ.get("LARGEPRINT_FONT_DIR")
    candidates = list(paths)
    if extra:
        for path in paths:
            candidates.insert(0, str(Path(extra) / Path(path).name))
    for path in candidates:
        if Path(path).is_file():
            return path
    return None


def _register(name: str, path: str) -> None:
    # TTC collections need a subfont index. ReportLab accepts subfontIndex.
    if path.lower().endswith(".ttc"):
        pdfmetrics.registerFont(TTFont(name, path, subfontIndex=0))
    else:
        pdfmetrics.registerFont(TTFont(name, path))


def ensure_fonts() -> dict[str, str]:
    """Register fonts once. Returns the ReportLab font names to use."""
    global _REGISTERED
    latin = _first_existing(_LATIN)
    latin_bold = _first_existing(_LATIN_BOLD) or latin
    arabic = _first_existing(_ARABIC)
    arabic_bold = _first_existing(_ARABIC_BOLD) or arabic
    japanese = _first_existing(_JAPANESE)
    missing = []
    if not latin:
        missing.append("a Latin font (Noto Sans, DejaVu Sans, or Arial)")
    if not arabic:
        missing.append("an Arabic font (Noto Naskh Arabic or Arial)")
    if not japanese:
        missing.append("a Japanese font (Noto Sans CJK, Droid Sans Fallback, or Yu Gothic)")
    if missing:
        raise RuntimeError(
            "Missing fonts: "
            + "; ".join(missing)
            + ". Install the Noto fonts, or set LARGEPRINT_FONT_DIR to a folder that contains them."
        )
    if not _REGISTERED:
        _register("LP-Latin", latin)  # type: ignore[arg-type]
        _register("LP-Latin-Bold", latin_bold)  # type: ignore[arg-type]
        _register("LP-Arabic", arabic)  # type: ignore[arg-type]
        _register("LP-Arabic-Bold", arabic_bold)  # type: ignore[arg-type]
        _register("LP-Japanese", japanese)  # type: ignore[arg-type]
        _REGISTERED = True
    return {
        "latin": "LP-Latin",
        "latin_bold": "LP-Latin-Bold",
        "arabic": "LP-Arabic",
        "arabic_bold": "LP-Arabic-Bold",
        "japanese": "LP-Japanese",
    }


def font_for(script: str, *, bold: bool = False) -> str:
    names = ensure_fonts()
    if script == "arabic":
        return names["arabic_bold" if bold else "arabic"]
    if script == "japanese":
        return names["japanese"]
    return names["latin_bold" if bold else "latin"]
