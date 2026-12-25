"""Language rules for puzzle grids and page text.

Latin-script puzzles keep the letters people actually read: Ñ stays Ñ, and
German umlauts stay umlauts. Arabic grids use isolated letter forms, which is
how printed Arabic word searches are set. Japanese grids use the characters
of each word, with spaces removed.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass


# Tashkeel and Quranic annotation marks. Printed word-search grids omit them.
_ARABIC_MARKS = set(
    [chr(c) for c in range(0x064B, 0x0660)]
    + [chr(c) for c in range(0x06D6, 0x06EE)]
    + ["\u0640"]  # tatweel
)

_ALEF = {"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"}


@dataclass(frozen=True)
class Language:
    code: str
    name: str
    native_name: str
    script: str  # latin, arabic, japanese
    rtl: bool
    alphabet: str
    how_wordsearch: str
    how_crossword: str
    how_sudoku: str
    how_maze: str
    solutions: str
    puzzle: str
    across: str
    down: str
    start: str
    finish: str
    word_list: str


LANGUAGES: dict[str, Language] = {
    "en": Language(
        code="en",
        name="English",
        native_name="English",
        script="latin",
        rtl=False,
        alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        how_wordsearch="Find every word in the grid. Words may run across, down, or diagonally.",
        how_crossword="Fill the grid using the clues. Each numbered square starts a word.",
        how_sudoku="Fill the grid so every row, column, and box contains the digits 1 to 9 once.",
        how_maze="Draw a path from Start to Finish without crossing a wall.",
        solutions="Solutions",
        puzzle="Puzzle",
        across="Across",
        down="Down",
        start="Start",
        finish="Finish",
        word_list="Word list",
    ),
    "es": Language(
        code="es",
        name="Spanish",
        native_name="Español",
        script="latin",
        rtl=False,
        alphabet="ABCDEFGHIJKLMNÑOPQRSTUVWXYZÁÉÍÓÚÜ",
        how_wordsearch="Encuentra cada palabra en la cuadrícula. Pueden ir en horizontal, vertical o diagonal.",
        how_crossword="Completa la cuadrícula con las pistas. Cada casilla numerada empieza una palabra.",
        how_sudoku="Completa la cuadrícula: cada fila, columna y caja debe tener los números del 1 al 9 una sola vez.",
        how_maze="Traza un camino desde la Salida hasta la Meta sin cruzar las paredes.",
        solutions="Soluciones",
        puzzle="Pasatiempo",
        across="Horizontales",
        down="Verticales",
        start="Salida",
        finish="Meta",
        word_list="Lista de palabras",
    ),
    "de": Language(
        code="de",
        name="German",
        native_name="Deutsch",
        script="latin",
        rtl=False,
        alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜẞ",
        how_wordsearch="Finden Sie jedes Wort im Gitter. Wörter können waagerecht, senkrecht oder diagonal stehen.",
        how_crossword="Füllen Sie das Gitter mithilfe der Hinweise. Jedes nummerierte Feld beginnt ein Wort.",
        how_sudoku="Füllen Sie das Gitter so, dass jede Zeile, Spalte und jeder Block die Ziffern 1 bis 9 genau einmal enthält.",
        how_maze="Zeichnen Sie einen Weg vom Start zum Ziel, ohne eine Wand zu kreuzen.",
        solutions="Lösungen",
        puzzle="Rätsel",
        across="Waagerecht",
        down="Senkrecht",
        start="Start",
        finish="Ziel",
        word_list="Wortliste",
    ),
    "fr": Language(
        code="fr",
        name="French",
        native_name="Français",
        script="latin",
        rtl=False,
        alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZÀÂÆÇÉÈÊËÎÏÔŒÙÛÜŸ",
        how_wordsearch="Trouvez chaque mot dans la grille. Les mots peuvent être horizontaux, verticaux ou diagonaux.",
        how_crossword="Remplissez la grille à l'aide des définitions. Chaque case numérotée commence un mot.",
        how_sudoku="Remplissez la grille pour que chaque ligne, colonne et bloc contienne les chiffres de 1 à 9 une seule fois.",
        how_maze="Tracez un chemin du Départ à l'Arrivée sans traverser un mur.",
        solutions="Solutions",
        puzzle="Jeu",
        across="Horizontalement",
        down="Verticalement",
        start="Départ",
        finish="Arrivée",
        word_list="Liste de mots",
    ),
    "ja": Language(
        code="ja",
        name="Japanese",
        native_name="日本語",
        script="japanese",
        rtl=False,
        alphabet="あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん",
        how_wordsearch="かくれたことばをさがしましょう。ことばは、よこ・たて・ななめにならんでいます。",
        how_crossword="ヒントを見て、マス目をうめましょう。ばんごうのあるマスが、ことばのはじまりです。",
        how_sudoku="どの行にも、どの列にも、どのブロックにも、1から9までの数字が1回ずつ入るようにしましょう。",
        how_maze="スタートからゴールまで、かべをこえないで道をたどりましょう。",
        solutions="こたえ",
        puzzle="パズル",
        across="よこ",
        down="たて",
        start="スタート",
        finish="ゴール",
        word_list="ことばのリスト",
    ),
    "ar": Language(
        code="ar",
        name="Arabic",
        native_name="العربية",
        script="arabic",
        rtl=True,
        alphabet="ابتثجحخدذرزسشصضطظعغفقكلمنهوي",
        how_wordsearch="ابحث عن كل كلمة في الشبكة. قد تكون الكلمات أفقية أو رأسية أو قطرية.",
        how_crossword="املأ الشبكة مستعيناً بالتعريفات. كل مربع مرقم يبدأ كلمة.",
        how_sudoku="املأ الشبكة بحيث يحتوي كل صف وعمود ومربع على الأرقام من 1 إلى 9 مرة واحدة.",
        how_maze="ارسم طريقاً من البداية إلى النهاية دون عبور الجدران.",
        solutions="الحلول",
        puzzle="لغز",
        across="أفقي",
        down="رأسي",
        start="البداية",
        finish="النهاية",
        word_list="قائمة الكلمات",
    ),
}


def get_language(code: str) -> Language:
    key = code.strip().lower()
    if key not in LANGUAGES:
        known = ", ".join(LANGUAGES)
        raise ValueError(f"Unknown language {code!r}. Use one of: {known}.")
    return LANGUAGES[key]


def normalize_word(word: str, language: Language) -> str:
    """Return the grid form of a word. Raises ValueError if nothing remains."""
    text = unicodedata.normalize("NFC", word).strip()
    if language.script == "latin":
        text = text.replace("ß", "ẞ").replace("ς", "σ")
        text = text.upper()
        kept = [ch for ch in text if ch in language.alphabet]
    elif language.script == "arabic":
        chars = []
        for ch in text:
            if ch in _ARABIC_MARKS or ch.isspace():
                continue
            chars.append(_ALEF.get(ch, ch))
        kept = [ch for ch in chars if ch in language.alphabet or ("\u0621" <= ch <= "\u064a")]
    elif language.script == "japanese":
        kept = [ch for ch in text if not ch.isspace() and ch not in "・、。"]
    else:
        raise ValueError(f"Unsupported script {language.script}")
    grid = "".join(kept)
    if len(grid) < 2:
        raise ValueError(f"Word {word!r} is too short for a {language.name} puzzle.")
    return grid


def display_word(word: str, language: Language) -> str:
    """Human-readable form printed in the word list."""
    if language.script == "latin":
        return normalize_word(word, language)
    if language.script == "arabic":
        return normalize_word(word, language)
    return normalize_word(word, language)
