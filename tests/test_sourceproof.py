from __future__ import annotations

import json
import zipfile
from pathlib import Path

from sourceproof.cli import main
from sourceproof.match import check_quotes
from sourceproof.mcp_server import handle
from sourceproof.quotes import extract_quotes
from sourceproof.sources import load_sources


HANDBOOK = """Library handbook

The reading room closes at 6 pm on Fridays.
Members may borrow up to eight books for three weeks.
Late returns cost nothing during the first week.
The north entrance stays open during exams.
"""


def write_docx(path: Path, paragraphs: list[str]) -> None:
    body = "".join(
        f"<w:p><w:r><w:t>{text}</w:t></w:r></w:p>" for text in paragraphs
    )
    document = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body>{body}</w:body></w:document>"
    )
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types></Types>")
        archive.writestr("word/document.xml", document)


def write_pdf(path: Path, text: str) -> None:
    escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = f"BT /F1 12 Tf 72 720 Td ({escaped}) Tj ET".encode("latin-1")
    objects = []
    objects.append(b"1 0 obj<< /Type /Catalog /Pages 2 0 R >>endobj\n")
    objects.append(b"2 0 obj<< /Type /Pages /Kids [3 0 R] /Count 1 >>endobj\n")
    objects.append(
        b"3 0 obj<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>endobj\n"
    )
    objects.append(
        f"4 0 obj<< /Length {len(stream)} >>stream\n".encode("ascii")
        + stream
        + b"\nendstream\nendobj\n"
    )
    objects.append(b"5 0 obj<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>endobj\n")
    output = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(output))
        output.extend(obj)
    xref = len(output)
    output.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
    output.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        output.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    output.extend(
        f"trailer<< /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("ascii")
    )
    path.write_bytes(output)


def test_extracts_english_and_arabic_quotes():
    draft = (
        'The note says "The reading room closes at 6 pm on Fridays."\n'
        "وجاء في الدليل: «يحق للعضو استعارة ثمانية كتب لمدة ثلاثة أسابيع.»\n"
        'Short "nope" is ignored.\n'
    )
    quotes = extract_quotes(draft)
    assert [item.text for item in quotes] == [
        "The reading room closes at 6 pm on Fridays.",
        "يحق للعضو استعارة ثمانية كتب لمدة ثلاثة أسابيع.",
    ]


def test_exact_altered_and_missing(tmp_path: Path):
    source = tmp_path / "handbook.txt"
    source.write_text(HANDBOOK, encoding="utf-8")
    draft = (
        'Exact: "The reading room closes at 6 pm on Fridays."\n'
        'Changed: "Members may borrow up to ten books for three weeks."\n'
        'Invented: "The library will stay open all night during exams."\n'
    )
    findings = check_quotes(extract_quotes(draft), load_sources([source]))
    assert [item.verdict for item in findings] == ["exact", "altered", "not_found"]
    assert "eight books" in (findings[1].closest or "")


def test_hyphenation_and_curly_quotes_count_as_same_words(tmp_path: Path):
    source = tmp_path / "memo.txt"
    source.write_text("Please re-\nview the annual budget before Monday morning.\n", encoding="utf-8")
    draft = "She wrote “Please review the annual budget before Monday morning.”\n"
    findings = check_quotes(extract_quotes(draft), load_sources([source]))
    assert findings[0].verdict in {"exact", "normalized"}


def test_ellipsis_requires_parts_in_order(tmp_path: Path):
    source = tmp_path / "speech.txt"
    source.write_text(
        "We will publish the full budget in March and review it again in June.\n",
        encoding="utf-8",
    )
    draft = 'He said "We will publish the full budget ... review it again in June."\n'
    findings = check_quotes(extract_quotes(draft), load_sources([source]))
    assert findings[0].verdict in {"exact", "normalized"}


def test_arabic_diacritics_do_not_fail_a_real_quote(tmp_path: Path):
    source = tmp_path / "dalil.txt"
    source.write_text("يحق للعضو استعارة ثمانية كتب لمدة ثلاثة أسابيع.\n", encoding="utf-8")
    draft = "النص: «يَحِقُّ لِلْعُضْوِ اسْتِعَارَةُ ثَمَانِيَةِ كُتُبٍ لِمُدَّةِ ثَلَاثَةِ أَسَابِيعَ.»\n"
    findings = check_quotes(extract_quotes(draft), load_sources([source]))
    assert findings[0].verdict == "normalized"


def test_docx_and_pdf_sources(tmp_path: Path):
    docx = tmp_path / "policy.docx"
    pdf = tmp_path / "notice.pdf"
    write_docx(docx, ["Visitors must sign the register at the front desk."])
    write_pdf(pdf, "The archive opens at 9 am on weekdays.")
    draft = (
        'Policy: "Visitors must sign the register at the front desk."\n'
        'Notice: "The archive opens at 9 am on weekdays."\n'
    )
    findings = check_quotes(extract_quotes(draft), load_sources([docx, pdf]))
    assert [item.verdict for item in findings] == ["exact", "exact"]
    assert findings[1].page == 1


def test_cli_exit_codes(tmp_path: Path, capsys):
    source = tmp_path / "handbook.txt"
    draft = tmp_path / "draft.md"
    source.write_text(HANDBOOK, encoding="utf-8")
    draft.write_text('Quote: "The reading room closes at 6 pm on Fridays."\n', encoding="utf-8")
    assert main(["check", str(draft), "--sources", str(source)]) == 0
    capsys.readouterr()
    draft.write_text('Quote: "The reading room stays open until midnight."\n', encoding="utf-8")
    assert main(["check", str(draft), "--sources", str(source), "--format", "json"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["summary"]["not_found"] == 1


def test_mcp_lists_and_checks(tmp_path: Path):
    source = tmp_path / "handbook.txt"
    source.write_text(HANDBOOK, encoding="utf-8")
    listed = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    names = [tool["name"] for tool in listed["result"]["tools"]]
    assert names == ["check_draft", "check_quote"]
    reply = handle(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "check_quote",
                "arguments": {
                    "passage": "The reading room closes at 6 pm on Fridays.",
                    "sources": [str(source)],
                },
            },
        }
    )
    assert reply["result"]["isError"] is False
    assert "EXACT" in reply["result"]["content"][0]["text"]
