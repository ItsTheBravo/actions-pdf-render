"""Make a small synthetic deck (text, a bar chart, a line chart, a table and a picture) to test PDF rendering on a CI
machine. Everything in it is invented, so it holds no client data.

Usage: py tools/make_fixture.py <out.pptx>
"""
from __future__ import annotations

import io
import random
import sys

from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.util import Inches

WEEKS = [f"W{n}" for n in range(40, 48)]


def build(path: str, seed: int = 7) -> None:
    rng = random.Random(seed)
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)
    blank, title_only = deck.slide_layouts[6], deck.slide_layouts[5]

    slide = deck.slides.add_slide(title_only)
    slide.shapes.title.text = "Weekly scorecard W47 (sample)"
    box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11), Inches(1.5))
    box.text_frame.text = "Distribution 87% (up 2 points on W46). 1,204 stores audited."

    slide = deck.slides.add_slide(title_only)
    slide.shapes.title.text = "Distribution by region"
    data = CategoryChartData()
    data.categories = ["North", "South", "East", "West"]
    data.add_series("This week", [round(rng.uniform(60, 95), 1) for _ in range(4)])
    data.add_series("Last week", [round(rng.uniform(60, 95), 1) for _ in range(4)])
    slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.8), Inches(1.6), Inches(11), Inches(5), data)

    slide = deck.slides.add_slide(title_only)
    slide.shapes.title.text = "Trend"
    data = CategoryChartData()
    data.categories = WEEKS
    data.add_series("Distribution %", [round(rng.uniform(70, 92), 1) for _ in WEEKS])
    slide.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(0.8), Inches(1.6), Inches(11), Inches(5), data)

    slide = deck.slides.add_slide(blank)
    table = slide.shapes.add_table(4, 3, Inches(0.8), Inches(1.0), Inches(8), Inches(2.4)).table
    for col, head in enumerate(["Region", "Stores", "Distribution %"]):
        table.cell(0, col).text = head
    for row, region in enumerate(["North", "South", "East"], start=1):
        table.cell(row, 0).text = region
        table.cell(row, 1).text = str(rng.randint(200, 600))
        table.cell(row, 2).text = f"{rng.uniform(60, 95):.1f}"
    picture = io.BytesIO()
    Image.new("RGB", (400, 240), (30, 120, 200)).save(picture, format="PNG")
    picture.seek(0)
    slide.shapes.add_picture(picture, Inches(9), Inches(1.0), width=Inches(3.5))

    deck.save(path)


if __name__ == "__main__":
    build(sys.argv[1])
    print(f"wrote {sys.argv[1]}")
