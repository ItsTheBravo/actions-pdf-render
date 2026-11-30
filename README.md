# CI and cloud PDF rendering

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

## How to run

```powershell
py -m pip install -r requirements.txt pytest
py -m pytest -q
py tools/make_fixture.py sample.pptx
```

The render workflow needs GitHub's runners (it installs LibreOffice with `apt`). The local tests cover the scrubber and
the PDF check; they do not run LibreOffice.

## Guardrails

- Workflows use `permissions: contents: read`, read no data and publish nothing.
- The deck under test is generated, and `scrub_deck.py` removes data from any real deck before it is used as a fixture.
- Real decks, PDFs and photos are excluded by design and never committed.

## What it proves

Using GitHub Actions to test a cloud migration safely: a repeatable render check, a way to make safe fixtures from real
decks, and an automated comparison against the reference output.
