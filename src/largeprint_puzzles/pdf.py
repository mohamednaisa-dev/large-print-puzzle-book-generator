"""Draw large-print puzzle pages."""

from __future__ import annotations

from reportlab.lib.pagesizes import A4, letter
from reportlab.pdfgen import canvas

from .crossword import Crossword, entry_cells
from .fonts import font_for, glyph_available
from .languages import Language
from .maze import Maze
from .sudoku import Sudoku
from .text import shape
from .wordsearch import WordSearch

PAPER = {"letter": letter, "a4": A4}

MARGIN = 54  # 0.75 inch, inside common print and KDP no-bleed margins.


class BookCanvas:
    def __init__(self, path: str, paper: str, language: Language, title: str):
        if paper not in PAPER:
            raise ValueError("paper must be letter or a4")
        self.language = language
        self.title = title
        self.page_size = PAPER[paper]
        self.width, self.height = self.page_size
        self.c = canvas.Canvas(path, pagesize=self.page_size)
        self.c.setTitle(title)
        self.c.setAuthor("largeprint-puzzles")
        self.page_no = 0

    def _font(self, bold: bool = False) -> str:
        return font_for(self.language.script, bold=bold)

    def new_page(self) -> None:
        if self.page_no:
            self._footer()
            self.c.showPage()
        self.page_no += 1

    def _footer(self) -> None:
        self.c.setFillColorRGB(0.15, 0.15, 0.15)
        self.c.setFont(font_for("latin"), 11)
        label = str(self.page_no)
        self.c.drawCentredString(self.width / 2, 28, label)

    def save(self) -> None:
        if self.page_no:
            self._footer()
        self.c.save()

    def _runs(self, text: str, *, bold: bool) -> list[tuple[str, str]]:
        """Split shaped text into runs, using the Latin font for missing glyphs."""
        drawn = shape(text, self.language)
        primary = font_for("latin", bold=bold) if text.isascii() else self._font(bold)
        latin = font_for("latin", bold=bold)
        runs: list[tuple[str, str]] = []
        for char in drawn:
            font = primary if glyph_available(primary, char) else latin
            if runs and runs[-1][0] == font:
                runs[-1] = (font, runs[-1][1] + char)
            else:
                runs.append((font, char))
        return runs

    def _text_width(self, text: str, size: float, *, bold: bool = False) -> float:
        width = 0.0
        for font, chunk in self._runs(text, bold=bold):
            width += self.c.stringWidth(chunk, font, size)
        return width

    def draw_text(self, text: str, x: float, y: float, size: float, *, bold: bool = False, align: str = "left") -> None:
        runs = self._runs(text, bold=bold)
        width = sum(self.c.stringWidth(chunk, font, size) for font, chunk in runs)
        if align == "center":
            cursor = x - width / 2
        elif align == "right" or (align == "start" and self.language.rtl):
            cursor = x - width
        else:
            cursor = x
        for font, chunk in runs:
            self.c.setFont(font, size)
            self.c.drawString(cursor, y, chunk)
            cursor += self.c.stringWidth(chunk, font, size)

    def title_page(self, subtitle: str) -> None:
        self.new_page()
        self.c.setFillColorRGB(0, 0, 0)
        self.draw_text(self.title, self.width / 2, self.height * 0.62, 28, bold=True, align="center")
        self.draw_text(subtitle, self.width / 2, self.height * 0.62 - 40, 16, align="center")
        note = {
            "en": "Large print. Solutions are at the back.",
            "es": "Letra grande. Las soluciones están al final.",
            "de": "Große Schrift. Die Lösungen stehen hinten.",
            "fr": "Grands caractères. Les solutions sont à la fin.",
            "ja": "大きな文字です。こたえはうしろにあります。",
            "ar": "خط كبير. الحلول في آخر الكتاب.",
        }[self.language.code]
        self.draw_text(note, self.width / 2, self.height * 0.42, 14, align="center")

    def section_page(self, heading: str) -> None:
        self.new_page()
        self.c.setFillColorRGB(0, 0, 0)
        self.draw_text(heading, self.width / 2, self.height / 2, 28, bold=True, align="center")

    def wordsearch_page(self, puzzle: WordSearch, number: int, *, solution: bool, difficulty: str = "medium") -> None:
        self.new_page()
        lang = self.language
        self.c.setFillColorRGB(0, 0, 0)
        self._puzzle_heading(number)
        if not solution:
            hint = lang.how_wordsearch
            if difficulty == "easy":
                hint = {
                    "en": "Find every word in the grid. Words run across or down.",
                    "es": "Encuentra cada palabra. Van en horizontal o hacia abajo.",
                    "de": "Finden Sie jedes Wort. Die Wörter stehen waagerecht oder senkrecht.",
                    "fr": "Trouvez chaque mot. Les mots vont de gauche à droite ou de haut en bas.",
                    "ja": "かくれたことばをさがしましょう。ことばは、よこか、たてにならんでいます。",
                    "ar": "ابحث عن كل كلمة. الكلمات أفقية أو رأسية.",
                }[lang.code]
            self._wrapped(hint, self.height - MARGIN - 28, 13)

        size = puzzle.size
        top = self.height - MARGIN - (78 if not solution else 56)
        usable_w = self.width - 2 * MARGIN
        usable_h = top - 150
        cell = min(usable_w / size, usable_h / size, 36)
        grid_w = cell * size
        origin_x = (self.width - grid_w) / 2
        origin_y = top - grid_w

        marked = set()
        if solution:
            for placement in puzzle.placements:
                marked.update(placement.cells())

        letter_size = max(12, cell * 0.52)
        grid_font = font_for(lang.script, bold=True)
        for r in range(size):
            for col in range(size):
                x = origin_x + col * cell
                y = origin_y + (size - 1 - r) * cell
                if (r, col) in marked:
                    self.c.setFillColorRGB(0.82, 0.82, 0.82)
                    self.c.rect(x, y, cell, cell, fill=1, stroke=0)
                self.c.setStrokeColorRGB(0.15, 0.15, 0.15)
                self.c.setLineWidth(0.8)
                self.c.setFillColorRGB(0, 0, 0)
                self.c.rect(x, y, cell, cell, fill=0, stroke=1)
                self.c.setFont(grid_font, letter_size)
                ch = puzzle.grid[r][col]
                self.c.drawCentredString(x + cell / 2, y + cell * 0.28, ch)

        if not solution:
            self._word_list([p.display for p in puzzle.placements], origin_y - 28)

    def sudoku_page(self, puzzle: Sudoku, number: int, *, solution: bool) -> None:
        self.new_page()
        lang = self.language
        self.c.setFillColorRGB(0, 0, 0)
        self._puzzle_heading(number)
        hint_bottom = self.height - MARGIN - 28
        if not solution:
            hint_bottom = self._wrapped(lang.how_sudoku, self.height - MARGIN - 28, 13)
        grid = puzzle.solution if solution else puzzle.puzzle
        cell = min((self.width - 2 * MARGIN) / 9, 52)
        grid_w = cell * 9
        origin_x = (self.width - grid_w) / 2
        origin_y = min((self.height - grid_w) / 2 - 10, hint_bottom - 24 - grid_w)
        digit_font = font_for("latin", bold=True)
        for r in range(9):
            for col in range(9):
                x = origin_x + col * cell
                y = origin_y + (8 - r) * cell
                given = puzzle.puzzle[r][col] != 0
                if solution and not given:
                    self.c.setFillColorRGB(0.9, 0.9, 0.9)
                    self.c.rect(x, y, cell, cell, fill=1, stroke=0)
                self.c.setStrokeColorRGB(0, 0, 0)
                self.c.setLineWidth(0.8)
                self.c.rect(x, y, cell, cell, fill=0, stroke=1)
                value = grid[r][col]
                if value:
                    self.c.setFillColorRGB(0, 0, 0)
                    self.c.setFont(digit_font, cell * 0.52)
                    self.c.drawCentredString(x + cell / 2, y + cell * 0.28, str(value))
        self.c.setStrokeColorRGB(0, 0, 0)
        self.c.setLineWidth(2.4)
        for i in range(4):
            x = origin_x + i * 3 * cell
            self.c.line(x, origin_y, x, origin_y + grid_w)
            y = origin_y + i * 3 * cell
            self.c.line(origin_x, y, origin_x + grid_w, y)

    def maze_page(self, maze: Maze, number: int, *, solution: bool) -> None:
        self.new_page()
        lang = self.language
        self.c.setFillColorRGB(0, 0, 0)
        self._puzzle_heading(number)
        if not solution:
            self._wrapped(lang.how_maze, self.height - MARGIN - 28, 13)
        cell = min((self.width - 2 * MARGIN) / maze.cols, (self.height - 220) / maze.rows, 42)
        grid_w = cell * maze.cols
        grid_h = cell * maze.rows
        origin_x = (self.width - grid_w) / 2
        origin_y = (self.height - grid_h) / 2 - 16
        self.c.setStrokeColorRGB(0, 0, 0)
        self.c.setLineWidth(2.2)
        self.c.setLineCap(1)
        for r in range(maze.rows):
            for col in range(maze.cols):
                x = origin_x + col * cell
                y = origin_y + (maze.rows - 1 - r) * cell
                north, east, south, west = maze.walls[r][col]
                if north:
                    self.c.line(x, y + cell, x + cell, y + cell)
                if east:
                    self.c.line(x + cell, y, x + cell, y + cell)
                if south:
                    self.c.line(x, y, x + cell, y)
                if west:
                    self.c.line(x, y, x, y + cell)
        if solution:
            self.c.setStrokeColorRGB(0.15, 0.15, 0.15)
            self.c.setLineWidth(max(3.0, cell * 0.18))
            points = []
            for r, col in maze.solution:
                x = origin_x + col * cell + cell / 2
                y = origin_y + (maze.rows - 1 - r) * cell + cell / 2
                points.append((x, y))
            path = self.c.beginPath()
            path.moveTo(points[0][0], points[0][1])
            for x, y in points[1:]:
                path.lineTo(x, y)
            self.c.drawPath(path, stroke=1, fill=0)
        self.c.setFillColorRGB(0, 0, 0)
        self.draw_text(lang.start, origin_x, origin_y + grid_h + 8, 12, bold=True)
        finish_x = origin_x + grid_w
        self.draw_text(lang.finish, finish_x, origin_y - 18, 12, bold=True, align="right")

    def crossword_page(self, puzzle: Crossword, number: int, *, solution: bool) -> None:
        self.new_page()
        lang = self.language
        self.c.setFillColorRGB(0, 0, 0)
        self._puzzle_heading(number)
        if not solution:
            self._wrapped(lang.how_crossword, self.height - MARGIN - 26, 12)

        used = [
            (r, c)
            for r in range(puzzle.rows)
            for c in range(puzzle.cols)
            if puzzle.grid[r][c] is not None
        ]
        min_r = min(r for r, _ in used)
        max_r = max(r for r, _ in used)
        min_c = min(c for _, c in used)
        max_c = max(c for _, c in used)
        # Keep a real large-print crossword even when the placed words are short.
        min_span = 9
        while max_r - min_r + 1 < min_span and (min_r > 0 or max_r < puzzle.rows - 1):
            if min_r > 0:
                min_r -= 1
            if max_r - min_r + 1 < min_span and max_r < puzzle.rows - 1:
                max_r += 1
        while max_c - min_c + 1 < min_span and (min_c > 0 or max_c < puzzle.cols - 1):
            if min_c > 0:
                min_c -= 1
            if max_c - min_c + 1 < min_span and max_c < puzzle.cols - 1:
                max_c += 1
        rows = max_r - min_r + 1
        cols = max_c - min_c + 1
        clue_lines = 0
        if not solution:
            clue_lines = 4 + sum(1 for _entry in puzzle.entries)
        reserved = 70 + clue_lines * 15
        top = self.height - MARGIN - 52
        cell = min(
            (self.width - 2 * MARGIN) / max(cols, 1),
            (top - reserved) / max(rows, 1),
            42,
        )
        grid_w = cell * cols
        grid_h = cell * rows
        origin_x = (self.width - grid_w) / 2
        origin_y = top - grid_h
        starts = {(e.row, e.col): e.number for e in puzzle.entries}
        grid_font = font_for(lang.script, bold=True)
        for r in range(min_r, max_r + 1):
            for col in range(min_c, max_c + 1):
                x = origin_x + (col - min_c) * cell
                y = origin_y + (max_r - r) * cell
                value = puzzle.grid[r][col]
                if value is None:
                    self.c.setFillColorRGB(0.08, 0.08, 0.08)
                    self.c.rect(x, y, cell, cell, fill=1, stroke=0)
                    continue
                self.c.setFillColorRGB(1, 1, 1)
                self.c.setStrokeColorRGB(0, 0, 0)
                self.c.setLineWidth(0.9)
                self.c.rect(x, y, cell, cell, fill=1, stroke=1)
                if (r, col) in starts:
                    self.c.setFillColorRGB(0, 0, 0)
                    self.c.setFont(font_for("latin"), 7)
                    self.c.drawString(x + 2, y + cell - 9, str(starts[(r, col)]))
                if solution:
                    self.c.setFillColorRGB(0, 0, 0)
                    self.c.setFont(grid_font, cell * 0.48)
                    self.c.drawCentredString(x + cell / 2, y + cell * 0.22, value)

        if not solution:
            self._clues(puzzle, origin_y - 18)

    def _clues(self, puzzle: Crossword, top: float) -> None:
        lang = self.language
        across = [e for e in puzzle.entries if e.direction == "across"]
        down = [e for e in puzzle.entries if e.direction == "down"]
        y = top
        for heading, group in ((lang.across, across), (lang.down, down)):
            if y < 70:
                break
            self.c.setFillColorRGB(0, 0, 0)
            align = "right" if lang.rtl else "left"
            x = self.width - MARGIN if lang.rtl else MARGIN
            self.draw_text(heading, x, y, 13, bold=True, align=align)
            y -= 18
            for entry in group:
                if y < 48:
                    break
                line = f"{entry.number}. {entry.clue}"
                self.draw_text(line, x, y, 11, align=align)
                y -= 15
            y -= 6

    def _word_list(self, words: list[str], top: float) -> None:
        lang = self.language
        self.c.setFillColorRGB(0, 0, 0)
        align = "right" if lang.rtl else "left"
        x = self.width - MARGIN if lang.rtl else MARGIN
        self.draw_text(lang.word_list, x, top, 13, bold=True, align=align)
        y = top - 20
        col_w = (self.width - 2 * MARGIN) / 3
        for i, word in enumerate(words):
            col = i % 3
            row = i // 3
            yy = y - row * 18
            if lang.rtl:
                xx = self.width - MARGIN - col * col_w
                self.draw_text(word, xx, yy, 13, align="right")
            else:
                xx = MARGIN + col * col_w
                self.draw_text(word, xx, yy, 13, align="left")

    def _puzzle_heading(self, number: int) -> None:
        label = self.language.puzzle
        y = self.height - MARGIN
        self.c.setFillColorRGB(0, 0, 0)
        if label.isascii():
            self.draw_text(f"{label} {number}", self.width / 2, y, 20, bold=True, align="center")
            return
        # Keep the number in the Latin font so it is not dropped by a CJK fallback font.
        self.draw_text(label, self.width / 2 - 16, y, 20, bold=True, align="center")
        self.c.setFont(font_for("latin", bold=True), 20)
        self.c.drawString(self.width / 2 + 28, y, str(number))

    def _wrapped(self, text: str, y: float, size: float) -> float:
        """Draw centered instruction text and return the baseline of the last line."""
        max_width = self.width - 2 * MARGIN
        words = text.split()
        lines: list[str] = []
        current = ""
        if self.language.script == "japanese" or not words:
            current = ""
            for char in text:
                trial = current + char
                if current and self._text_width(trial, size) > max_width:
                    lines.append(current)
                    current = char
                else:
                    current = trial
            if current:
                lines.append(current)
        else:
            for word in words:
                trial = word if not current else current + " " + word
                if current and self._text_width(trial, size) > max_width:
                    lines.append(current)
                    current = word
                else:
                    current = trial
            if current:
                lines.append(current)
        for index, line in enumerate(lines):
            self.draw_text(line, self.width / 2, y - index * (size + 4), size, align="center")
        return y - (len(lines) - 1) * (size + 4)
