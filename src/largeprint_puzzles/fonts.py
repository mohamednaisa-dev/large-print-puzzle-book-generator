"""Load only the fonts a book needs, and only fonts the PDF library can draw."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

_FONT_DIR = Path(__file__).resolve().parent / "fonts"
_REGISTERED: dict[str, str] = {}

_LATIN = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/Library/Fonts/Arial Unicode.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "C:\\Windows\\Fonts\\arial.ttf",
    "C:\\Windows\\Fonts\\segoeui.ttf",
]
_LATIN_BOLD = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "C:\\Windows\\Fonts\\arialbd.ttf",
]
_ARABIC = [
    str(_FONT_DIR / "NotoNaskhArabic-Regular.ttf"),
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoKufiArabic-Regular.ttf",
    "/usr/share/fonts/truetype/fonts-arabeyes/ae_AlArabiya.ttf",
    "C:\\Windows\\Fonts\\arial.ttf",
    "C:\\Windows\\Fonts\\tahoma.ttf",
]
_ARABIC_BOLD = [
    "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf",
    "C:\\Windows\\Fonts\\arialbd.ttf",
    "C:\\Windows\\Fonts\\tahomabd.ttf",
]
_JAPANESE = [
    str(_FONT_DIR / "SawarabiGothic-Regular.ttf"),
    "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
    "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf",
    "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",
    "/usr/share/fonts/truetype/fonts-japanese-mincho.ttf",
    "/Library/Fonts/Arial Unicode.ttf",
    "C:\\Windows\\Fonts\\YuGothR.ttc",
    "C:\\Windows\\Fonts\\msgothic.ttc",
    "C:\\Windows\\Fonts\\meiryo.ttc",
]

_FC_PATTERNS = {
    "latin": ["DejaVu Sans", "Liberation Sans", "Noto Sans", "Arial"],
    "arabic": ["Noto Naskh Arabic", "Noto Sans Arabic", "Amiri", "Arial"],
    "japanese": ["Sawarabi Gothic", "Noto Sans JP", "IPAexGothic", "IPAGothic"],
}


class FontError(RuntimeError):
    """Raised when no loadable font is available for a script."""


def _extra_dir_candidates(paths: list[str]) -> list[str]:
    extra = os.environ.get("LARGEPRINT_FONT_DIR")
    if not extra:
        return list(paths)
    found = [str(Path(extra) / Path(path).name) for path in paths]
    found.extend(paths)
    return found


def _fc_files(script: str) -> list[str]:
    files: list[str] = []
    for pattern in _FC_PATTERNS.get(script, []):
        try:
            result = subprocess.run(
                ["fc-match", "-f", "%{file}", pattern],
                check=False,
                capture_output=True,
                text=True,
                timeout=5,
            )
        except (OSError, subprocess.TimeoutExpired):
            return files
        path = result.stdout.strip()
        if path and path not in files:
            files.append(path)
    return files


def _can_load(path: str) -> bool:
    """Return True only when ReportLab can open the font and draw from it."""
    if not Path(path).is_file():
        return False
    suffix = Path(path).suffix.lower()
    # CFF OpenType fonts are not supported by ReportLab's TTFont loader.
    if suffix == ".otf":
        return False
    try:
        if suffix == ".ttc":
            TTFont("LP-probe", path, subfontIndex=0)
        else:
            TTFont("LP-probe", path)
    except Exception:
        return False
    return True


def _first_loadable(paths: list[str], script: str) -> str | None:
    seen: set[str] = set()
    for path in _extra_dir_candidates(paths) + _fc_files(script):
        if path in seen:
            continue
        seen.add(path)
        if _can_load(path):
            return path
    return None


def _register(name: str, path: str) -> None:
    if path.lower().endswith(".ttc"):
        pdfmetrics.registerFont(TTFont(name, path, subfontIndex=0))
    else:
        pdfmetrics.registerFont(TTFont(name, path))


def _ensure(script: str, *, bold: bool) -> str:
    key = f"{script}:{'bold' if bold else 'regular'}"
    if key in _REGISTERED:
        return _REGISTERED[key]
    if script == "latin":
        path = _first_loadable(_LATIN_BOLD if bold else _LATIN, "latin")
        if path is None and bold:
            return _ensure("latin", bold=False)
        label = "a Latin font such as DejaVu Sans or Arial"
    elif script == "arabic":
        path = _first_loadable(_ARABIC_BOLD if bold else _ARABIC, "arabic")
        if path is None and bold:
            return _ensure("arabic", bold=False)
        label = "an Arabic font such as Noto Naskh Arabic or Amiri"
    elif script == "japanese":
        path = _first_loadable(_JAPANESE, "japanese")
        label = "a Japanese TrueType font such as Sawarabi Gothic or Noto Sans JP"
    else:
        raise FontError(f"Unknown script {script!r}.")
    if path is None:
        raise FontError(
            f"Could not load {label}. "
            "The bundled font is missing, or no installed font can be opened by the PDF library. "
            "Install a TrueType font for this language, or set LARGEPRINT_FONT_DIR to a folder that contains one. "
            "Noto Sans CJK .ttc/.otf files from fonts-noto-cjk often cannot be loaded."
        )
    name = f"LP-{script}-{'Bold' if bold else 'Regular'}"
    _register(name, path)
    _REGISTERED[key] = name
    return name


def font_for(script: str, *, bold: bool = False) -> str:
    """Return a registered font for one script. Other scripts are not loaded."""
    if script not in {"latin", "arabic", "japanese"}:
        script = "latin"
    return _ensure(script, bold=bold)


def glyph_available(font_name: str, char: str) -> bool:
    if not char:
        return True
    font = pdfmetrics.getFont(font_name)
    face = getattr(font, "face", None)
    if face is None:
        return True
    try:
        return face.charToGlyph.get(ord(char), 0) != 0
    except Exception:
        return True
