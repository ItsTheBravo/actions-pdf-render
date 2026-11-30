import sys
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import check_pdf  # noqa: E402


def make_pdf(path, pages):
    doc = pymupdf.open()
    for text in pages:
        doc.new_page().insert_text((72, 72), text)
    doc.save(str(path))


def test_passes_when_pages_and_words_match(tmp_path):
    pdf = tmp_path / "a.pdf"
    make_pdf(pdf, ["Weekly scorecard", "Trend"])
    assert check_pdf.check(str(pdf), 2, ["Weekly scorecard", "Trend"]) == []


def test_reports_wrong_page_count_and_missing_text(tmp_path):
    pdf = tmp_path / "b.pdf"
    make_pdf(pdf, ["Only one page"])
    problems = check_pdf.check(str(pdf), 3, ["Trend"])
    assert any("expected 3 pages" in p for p in problems)
    assert any("Trend" in p for p in problems)
