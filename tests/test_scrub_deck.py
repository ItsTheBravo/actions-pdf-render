"""The scrub keeps a deck's structure but removes its data: digits, chart values, embedded workbooks and images."""
import re
import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import make_fixture  # noqa: E402
import scrub_deck  # noqa: E402


@pytest.fixture(scope="module")
def decks(tmp_path_factory):
    folder = tmp_path_factory.mktemp("decks")
    original, scrubbed = folder / "original.pptx", folder / "scrubbed.pptx"
    make_fixture.build(str(original))
    scrub_deck.main(str(original), str(scrubbed))
    return zipfile.ZipFile(original), zipfile.ZipFile(scrubbed)


def names(zf, pattern):
    return sorted(n for n in zf.namelist() if re.match(pattern, n))


def test_every_slide_and_chart_is_kept(decks):
    before, after = decks
    assert names(before, r"ppt/slides/slide\d+\.xml$") == names(after, r"ppt/slides/slide\d+\.xml$")
    assert names(before, r"ppt/charts/chart\d+\.xml$") == names(after, r"ppt/charts/chart\d+\.xml$")
    assert len(names(after, r"ppt/charts/chart\d+\.xml$")) == 2


def test_embedded_workbooks_are_removed(decks):
    before, after = decks
    assert names(before, r"ppt/embeddings/")
    assert not names(after, r"ppt/embeddings/")
    for name in names(after, r"ppt/charts/_rels/chart\d+\.xml\.rels$"):
        assert "embeddings" not in after.read(name).decode("utf-8")


def test_chart_values_change_but_stay_in_range(decks):
    before, after = decks
    for name in names(before, r"ppt/charts/chart\d+\.xml$"):
        old = [float(v) for v in re.findall(r"<c:v>(-?[\d.]+)</c:v>", before.read(name).decode("utf-8"))]
        new = [float(v) for v in re.findall(r"<c:v>(-?[\d.]+)</c:v>", after.read(name).decode("utf-8"))]
        assert len(old) == len(new) and old != new
        assert min(old) - 1e-6 <= min(new) and max(new) <= max(old) + 1e-6


def test_slide_text_digits_are_scrambled(decks):
    before, after = decks
    text = lambda zf: "".join(re.findall(r"<a:t>([^<]*)</a:t>", zf.read("ppt/slides/slide1.xml").decode("utf-8")))
    assert text(before) != text(after)
    assert re.sub(r"\d", "#", text(before)) == re.sub(r"\d", "#", text(after))


def test_images_are_flat_grey_at_the_same_size(decks):
    from io import BytesIO
    from PIL import Image
    before, after = decks
    for name in names(after, r"ppt/media/.*\.(png|jpe?g)$"):
        with Image.open(BytesIO(after.read(name))) as img, Image.open(BytesIO(before.read(name))) as old:
            assert img.size == old.size
            assert img.convert("RGB").getcolors(maxcolors=5)[0][1] == (190, 190, 190)
