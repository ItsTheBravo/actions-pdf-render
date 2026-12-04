# CI and cloud PDF rendering

[![Check](https://github.com/ItsTheBravo/actions-pdf-render/actions/workflows/check.yml/badge.svg)](https://github.com/ItsTheBravo/actions-pdf-render/actions/workflows/check.yml) [![PDF render](https://github.com/ItsTheBravo/actions-pdf-render/actions/workflows/pdf-render.yml/badge.svg)](https://github.com/ItsTheBravo/actions-pdf-render/actions/workflows/pdf-render.yml) [![Runs from a clean clone](https://github.com/ItsTheBravo/actions-pdf-render/actions/workflows/run-from-clone.yml/badge.svg)](https://github.com/ItsTheBravo/actions-pdf-render/actions/workflows/run-from-clone.yml)

GitHub Actions workflows and small Python tools for moving report-building off a single PC: a code check on every push,
and a scheduled test that renders a PowerPoint deck to PDF on a GitHub-hosted machine with LibreOffice, so the output can
be compared with PowerPoint's own PDF before a build is moved to the cloud. This is a clean, standalone version of the
CI and cloud pieces of a real work project: the original ran on real client decks, so this copy uses a synthetic one and
holds no client data.

## Approach

- **`.github/workflows/check.yml`**: installs the pinned packages, compiles every script and runs the tests on each push
  and pull request. It reads no data and signs in to nothing.
- **`.github/workflows/pdf-render.yml`**: builds a synthetic deck (`tools/make_fixture.py`), installs LibreOffice and a
  metric-compatible Calibri font (Carlito), converts the deck to PDF, checks the page count and key text
  (`tools/check_pdf.py`), and keeps the PDF as an artifact for 7 days. It also runs every Monday to show the runner image
  still renders the deck.
- **`tools/scrub_deck.py`**: turns a real deck into a test fixture with no client data: every digit becomes a random digit,
  every chart value a random value within its series' range, embedded workbooks are removed, images become flat grey at
  the same size, and author fields are cleared. It keeps slide layouts, chart types and fonts so rendering is tested like
  for like. Check a scrubbed deck's remaining words before it goes anywhere.
- **`tools/compare_pdfs.py`**: compares two PDFs of the same deck page by page (pixels that differ, words shared) and
  saves side-by-side images of the worst pages. Run it on a PC: real decks' PDFs are client data and never go to GitHub.

## How to run it

You need Git and Python 3.12.

**Windows (PowerShell)**
```powershell
git clone https://github.com/ItsTheBravo/actions-pdf-render.git
cd actions-pdf-render
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt pytest
python -m pytest -q
python tools/make_fixture.py sample.pptx
```
If PowerShell blocks `Activate.ps1`, skip it and type `.venv\Scripts\python` in place of `python`.

**macOS**
```bash
git clone https://github.com/ItsTheBravo/actions-pdf-render.git
cd actions-pdf-render
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt pytest
python -m pytest -q
python tools/make_fixture.py sample.pptx
```

The `run-from-clone` workflow runs these steps on Windows and macOS whenever this section changes.

The render workflow needs GitHub's runners (it installs LibreOffice with `apt`). The local tests cover the scrubber and
the PDF check; they do not run LibreOffice.

## Guardrails

- Workflows use `permissions: contents: read`, read no data and publish nothing.
- The deck under test is generated, and `scrub_deck.py` removes data from any real deck before it is used as a fixture.
- Real decks, PDFs and photos are excluded by design and never committed.

## What this proves

- Testing a cloud migration before making it: a scheduled job renders a deck to PDF on GitHub's machines and checks its page count and key text.
- Safe test fixtures from real decks: a scrubber randomises every digit and chart value and strips embedded data, but keeps layouts, chart types and fonts.
- A like-for-like comparison with the reference PDF, run on a PC so real output never leaves it.

Built with Claude Code.
