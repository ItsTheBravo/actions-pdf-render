"""Check a rendered PDF: the page count and that given phrases appear. Exits non-zero on any miss, so CI fails loudly.

Usage: py tools/check_pdf.py <file.pdf> --pages 4 --words "Weekly scorecard" "Trend"
"""
from __future__ import annotations

import argparse
import sys

import pymupdf


def check(path: str, pages: int | None, words: list[str]) -> list[str]:
    problems = []
    with pymupdf.open(path) as doc:
        if pages is not None and doc.page_count != pages:
            problems.append(f"expected {pages} pages, found {doc.page_count}")
        text = " ".join(page.get_text() for page in doc)
    for word in words:
        if word not in text:
            problems.append(f"missing text: {word!r}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf")
    parser.add_argument("--pages", type=int)
    parser.add_argument("--words", nargs="*", default=[])
    args = parser.parse_args()
    problems = check(args.pdf, args.pages, args.words)
    for problem in problems:
        print("FAIL:", problem)
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
