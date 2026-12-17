"""Inspect authored packages, their PDF exports and optional Office round trips."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import re
from itertools import groupby
from statistics import median

from openpyxl import load_workbook
from openpyxl.utils.cell import range_boundaries
from PIL import Image, ImageChops
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
import pypdfium2 as pdf

from chart_relationships import check_relationships


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def workbook_values(workbook, formula):
    sheet, area = formula.rsplit("!", 1)
    ws = workbook[sheet.strip("'")]
    x1, y1, x2, y2 = range_boundaries(area)
    return [v for row in ws.iter_rows(min_row=y1, max_row=y2, min_col=x1, max_col=x2,
                                        values_only=True) for v in row]


def check_chart(chart, spec, authored):
    plot = chart.plots[0]
    require(len(chart.plots) == len(chart.series) == 1, "expected one chart series")
    series = chart.series[0]
    require([c.label for c in plot.categories] == spec["labels"], "category cache mismatch")
    require(list(series.values) == spec["values"] and series.name == spec["name"], "series cache mismatch")
    workbook_part = chart.part.chart_workbook.xlsx_part
    if authored:
        require(chart.value_axis.minimum_scale == 0 and chart.value_axis.maximum_scale == 1.5
                and chart.value_axis.major_unit == .5, "axis scale differs")
        require(plot.gap_width == 80 and chart.category_axis.reverse_order, "bar geometry differs")
        require(plot.has_data_labels and plot.data_labels.show_value and plot.data_labels.font.bold,
                "chart labels must show bold values")
        require(workbook_part is not None, "missing embedded workbook")
    if workbook_part is not None:
        workbook = load_workbook(BytesIO(workbook_part.blob), read_only=True, data_only=True)
        try:
            for field, expected in [("tx", [spec["name"]]), ("cat", spec["labels"]), ("val", spec["values"])]:
                formulas = series._element.xpath(f"./c:{field}//c:f")
                require(len(formulas) == 1 and workbook_values(workbook, formulas[0].text) == expected,
                        f"referenced workbook {field} differs")
        finally:
            workbook.close()
    return workbook_part is not None


def inspect_package(f, path, authored=True):
    check_relationships(path, require_workbook=authored)
    prs = Presentation(path)
    require(len(prs.slides) == len(f["slides"]), "slide count differs")
    require(all(abs(n/914400-v) < .001 for n,v in zip((prs.slide_width, prs.slide_height), f["size"])),
            "canvas differs")
    counts = dict(slides=0, charts=0, workbooks=0, tables=0, notes=0, text_blocks=0, rules=0)
    for n, (slide, item) in enumerate(zip(prs.slides, f["slides"]), 1):
        require(slide.has_notes_slide and slide.notes_slide.notes_text_frame.text.strip() == item["notes"],
                f"slide {n}: notes differ")
        counts["notes"] += 1
        shapes = list(slide.shapes)
        def geometry(shape, role):
            if authored:
                actual = [v/914400 for v in (shape.left, shape.top, shape.width, shape.height)]
                require(all(abs(a-b) <= .01 for a,b in zip(actual, f["boxes"][role])),
                        f"slide {n}: {role} bounds {actual}")
        for role, size in [("title", "title_pt"), ("context", "subtitle_pt"), ("caveat", "body_pt"), ("footer", "source_pt")]:
            matches = [s for s in shapes if s.has_text_frame and s.text.strip() == item[role]]
            require(len(matches) == 1, f"slide {n}: editable {role} differs")
            shape = matches[0]
            geometry(shape, role)
            if authored:
                font = shape.text_frame.paragraphs[0].runs[0].font
                require(font.name == f["font"] and font.size.pt == f["sizes"][size], f"slide {n}: {role} font")
            counts["text_blocks"] += 1
        rules = [s for s in shapes if s.has_text_frame and not s.text and s.auto_shape_type == MSO_SHAPE.RECTANGLE]
        require(len(rules) == 1, f"slide {n}: expected editable rule")
        geometry(rules[0], "rule")
        counts["rules"] += 1
        exhibits = [s for s in shapes if s.has_chart or s.has_table]
        require(len(exhibits) == 1, f"slide {n}: expected one native exhibit")
        exhibit = exhibits[0]
        geometry(exhibit, "exhibit")
        if "chart" in item:
            require(exhibit.has_chart, f"slide {n}: missing chart")
            counts["workbooks"] += check_chart(exhibit.chart, item["chart"], authored)
            counts["charts"] += 1
        else:
            require(exhibit.has_table, f"slide {n}: missing table")
            table = exhibit.table
            require([[cell.text for cell in row.cells] for row in table.rows] == item["table"],
                    f"slide {n}: table cells differ")
            counts["tables"] += 1
        counts["slides"] += 1
    return counts


def normalized(s):
    return re.sub(r"\s+", " ", s).strip()


def inspect_bars(image, color, values):
    """Recover horizontal mark lengths from the exact authored fill in the actual page."""
    rgb = image.convert("RGB")
    delta = ImageChops.difference(rgb, Image.new("RGB", rgb.size, "#" + color))
    red, green, blue = delta.split()
    mask = ImageChops.lighter(ImageChops.lighter(red, green), blue).point(lambda v: 255 if v == 0 else 0)
    lengths = []
    for y in range(mask.height):
        bounds = mask.crop((0, y, mask.width, y + 1)).getbbox()
        lengths.append(bounds[2] - bounds[0] if bounds else 0)
    bands = [median(group) for visible, group in groupby(lengths, key=lambda width: width > 20) if visible]
    require(len(bands) == len(values), "rendered bar count differs")
    for width, value in zip(bands, values):
        require(abs(width / bands[0] - value / values[0]) <= .01, "rendered bar proportions differ")


def inspect_pdf(f, path, output=None):
    doc = pdf.PdfDocument(path)
    checks = 0
    try:
        require(len(doc) == len(f["slides"]), "export page count differs")
        for i, (page, item) in enumerate(zip(doc, f["slides"]), 1):
            text = page.get_textpage()
            width, height = page.get_size()
            require(abs(width/height - 16/9) < .001, "PDF aspect ratio differs")
            for role in ("title", "context", "caveat", "footer", "exhibit"):
                x,y,w,h = f["boxes"][role]
                # PDF and OOXML use opposite vertical origins. Allow 2 pt for font metrics.
                found = normalized(text.get_text_bounded(x*72-2, height-(y+h)*72-2,
                                                          (x+w)*72+2, height-y*72+2))
                if role != "exhibit":
                    targets = [item[role]]
                elif "table" in item:
                    targets = [value for row in item["table"] for value in row]
                else:
                    targets = [*item["chart"]["labels"], *(f"{v:.2f}×" for v in item["chart"]["values"])]
                for value in targets:
                    require(normalized(value) in found, f"{path.name} page {i}: missing {value!r} inside {role}")
                    checks += 1
            if output or "chart" in item:
                image = page.render(scale=1.5).to_pil()
                if "chart" in item:
                    inspect_bars(image, f["colors"]["focus"], item["chart"]["values"])
                if output:
                    image.save(output / f"{path.stem}-{i}.png")
    finally:
        doc.close()
    return checks


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--roundtrip", type=Path)
    parser.add_argument("--png-dir", type=Path)
    args = parser.parse_args()
    f = json.loads((args.folder / "fixture.json").read_text())
    report = {}
    if args.png_dir:
        args.png_dir.mkdir(parents=True, exist_ok=False)
    for engine in ["python-pptx", "pptxgenjs"]:
        name = engine + ".pptx"
        report[engine] = {"authored": inspect_package(f, args.folder / name),
                          "pdf_region_checks": inspect_pdf(f, args.folder / (engine + ".pdf"), args.png_dir)}
        if args.roundtrip:
            report[engine]["roundtrip"] = inspect_package(f, args.roundtrip / name, authored=False)
    print(json.dumps(report, indent=2))
