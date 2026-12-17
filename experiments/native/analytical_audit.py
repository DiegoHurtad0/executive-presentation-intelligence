"""Audit original analytical PPTX packages against their actual PDF exports and inputs."""

from contextlib import closing
from io import BytesIO
import re

from openpyxl import load_workbook
from PIL import Image, ImageChops
from pptx import Presentation
import pypdfium2 as pdf

from chart_relationships import check_relationships
from audit import workbook_values


def require(ok, message):
    if not ok:
        raise ValueError(message)


def normalized(text):
    return " ".join(text.replace("\x02", "-").split())


def near(a, b):
    if a is None or b is None:
        return a is b
    return abs(float(a) - float(b)) < 1e-8


def check_box(shape, expected):
    coords = (shape.left, shape.top, shape.width, shape.height)
    require(
        all(abs(c.inches - v) <= 0.002 for c, v in zip(coords, expected)),
        "shape geometry mismatch",
    )


def check_font(frame, size, bold):
    runs = [r for p in frame.paragraphs for r in p.runs]
    require(
        runs
        and all(
            r.font.name == "Arial"
            and r.font.size is not None
            and r.font.size.pt == size
            and bool(r.font.bold) == bold
            for r in runs
        ),
        "font mismatch",
    )


def check_series(chart, spec):
    axes = {}
    for axis in chart._chartSpace.xpath(".//c:plotArea/c:valAx"):
        position = axis.xpath("c:axPos/@val")[0]
        axes[position] = [
            float(axis.xpath(f"c:scaling/c:{name}/@val")[0]) for name in ("min", "max")
        ]
    require(axes == {"b": spec["scale"], "l": [0, 1]}, "native chart scale mismatch")
    layout = chart._chartSpace.xpath(".//c:plotArea/c:layout/c:manualLayout")[0]
    require(
        layout.xpath("c:layoutTarget/@val") == ["inner"]
        and all(
            near(layout.xpath(f"c:{key}/@val")[0], value)
            for key, value in (("x", 0.03), ("y", 0.05), ("w", 0.94), ("h", 0.90))
        ),
        "native plot layout mismatch",
    )
    with closing(
        load_workbook(
            BytesIO(chart.part.chart_workbook.xlsx_part.blob),
            read_only=True,
            data_only=True,
        )
    ) as wb:
        require(len(chart.series) == len(spec["series"]), "series count mismatch")
        for series, expected in zip(chart.series, spec["series"]):
            require(series.name == expected["name"], "series name mismatch")
            name_ref = series._element.xpath("c:tx/c:strRef/c:f/text()")
            require(
                len(name_ref) == 1
                and workbook_values(wb, name_ref[0]) == [expected["name"]],
                "workbook series label mismatch",
            )
            for axis, values in [("xVal", spec["x"]), ("yVal", expected["y"])]:
                ref = series._element.xpath(f"c:{axis}/c:numRef")[0]
                cells = workbook_values(wb, ref.find("{*}f").text)
                count = int(ref.find("{*}numCache/{*}ptCount").get("val"))
                require(len(cells) == len(values) == count, "workbook range mismatch")
                cache = [None] * count
                seen = set()
                for pt in ref.findall("{*}numCache/{*}pt"):
                    val = pt.find("{*}v").text
                    index = int(pt.get("idx"))
                    require(
                        0 <= index < count and index not in seen,
                        "invalid chart cache index",
                    )
                    seen.add(index)
                    cache[index] = float(val) if val else None
                require(
                    all(
                        near(v, c) and near(v, w)
                        for v, c, w in zip(values, cache, cells)
                    ),
                    f"{series.name} {axis}: worksheet or cache mismatch",
                )


def check_marks(image, spec):
    x, y, w, h = spec["box"]
    low, high = spec["scale"]
    dpi = image.width / (13 + 1 / 3)
    # Crop within plot bounds to exclude text of the same color in the labels.
    crop = (
        round(x * dpi),
        round((y + 0.29) * dpi),
        round((x + w) * dpi),
        round((y + h) * dpi),
    )
    plot = image.convert("RGB").crop(crop)
    max_error = 0
    for row in spec["series"]:
        rgb = tuple(bytes.fromhex(row["color"]))
        delta = ImageChops.difference(plot, Image.new("RGB", plot.size, rgb))
        red, green, blue = delta.split()
        mask = ImageChops.lighter(ImageChops.lighter(red, green), blue).point(
            lambda v: 255 if v == 0 else 0
        )
        bounds = mask.getbbox()
        require(bounds is not None, "missing rendered mark: " + row["name"])
        points = [(v, p) for v, p in zip(spec["x"], row["y"]) if p is not None]
        xs = [
            dpi * (x + w * (0.03 + 0.94 * (v - low) / (high - low))) for v, _ in points
        ]
        ys = [dpi * (y + h * (0.05 + 0.90 * (1 - p))) for _, p in points]
        actual = [
            bounds[0] + crop[0],
            bounds[1] + crop[1],
            bounds[2] - 1 + crop[0],
            bounds[3] - 1 + crop[1],
        ]
        expected = [min(xs), min(ys), max(xs), max(ys)]
        error = max(abs(a - b) for a, b in zip(actual, expected))
        require(error <= 4.5, f"{row['name']} rendered bounds {actual} vs {expected}")
        max_error = max(error, max_error)
    return round(max_error, 2)


def check(fixture, pptx, pdf_path, previews=None):
    check_relationships(pptx)
    prs = Presentation(pptx)
    report = dict(
        slides=len(prs.slides),
        text_regions=0,
        table_cells=0,
        workbooks=0,
        notes=0,
        mark_errors_px=[],
    )
    if previews:
        previews.mkdir(parents=True, exist_ok=True)
    with closing(pdf.PdfDocument(pdf_path)) as doc:
        require(
            len(doc) == len(prs.slides) == len(fixture["slides"]),
            "slide count mismatch",
        )
        for i, (slide, s) in enumerate(zip(prs.slides, fixture["slides"])):
            page = doc[i]
            tp = page.get_textpage()

            def check_region(value, box):
                x, y, w, h = box
                height = page.get_height()
                actual = tp.get_text_bounded(
                    x * 72 - 1.5,
                    height - (y + h) * 72 - 1.5,
                    (x + w) * 72 + 1.5,
                    height - y * 72 + 1.5,
                )
                # PDFium may insert a soft line wrap between a sign and its currency.
                actual = re.sub(r"([−+\-])\s*\r?\n\s*(?=\$)", r"\1", actual)
                require(
                    normalized(value) == normalized(actual),
                    f"slide {i+1} expected {value!r} in {box}; found {actual!r}",
                )

            require(
                slide.has_notes_slide
                and normalized(slide.notes_slide.notes_text_frame.text)
                == normalized(s["notes"]),
                "notes mismatch",
            )
            report["notes"] += 1
            shapes = {sh.name: sh for sh in slide.shapes}
            expected_names = {b["name"] for b in s["blocks"]}
            require(
                len(slide.shapes)
                == len(expected_names) + int("xy" in s) + int("matrix" in s)
                and expected_names.issubset(shapes),
                "unexpected, duplicate or missing slide object",
            )
            for b in s["blocks"]:
                sh = shapes[b["name"]]
                require(
                    sh.has_text_frame and normalized(sh.text) == normalized(b["text"]),
                    "native text mismatch",
                )
                check_box(sh, b["box"])
                check_font(sh.text_frame, b["pt"], b["bold"])
                check_region(sh.text, b["box"])
                report["text_regions"] += 1
            if matrix := s.get("matrix"):
                table_shape = next(sh for sh in slide.shapes if sh.has_table)
                check_box(table_shape, matrix["box"])
                table = table_shape.table
                require(
                    all(
                        abs(col.width.inches - width) < 0.002
                        for col, width in zip(table.columns, matrix["widths"])
                    ),
                    "table column width mismatch",
                )
                require(
                    len(table.rows) == len(matrix["rows"])
                    and len(table.columns) == len(matrix["widths"]),
                    "unexpected table dimensions",
                )
                x, y, w, h = matrix["box"]
                rh = h / len(matrix["rows"])
                require(
                    all(abs(row.height.inches - rh) < 0.002 for row in table.rows),
                    "native table row height mismatch",
                )
                for ri, row in enumerate(matrix["rows"]):
                    for ci, val in enumerate(row):
                        require(table.cell(ri, ci).text == val, "native table mismatch")
                        check_font(
                            table.cell(ri, ci).text_frame,
                            15 if ri == 0 else 19,
                            ri == 0 or ci == 0,
                        )
                        check_region(
                            val,
                            [
                                x + sum(matrix["widths"][:ci]),
                                y + ri * rh,
                                matrix["widths"][ci],
                                rh,
                            ],
                        )
                        report["table_cells"] += 1
            if previews or s.get("xy"):
                image = page.render(scale=1.25).to_pil()
                if previews:
                    image.save(previews / f"slide-{i+1:02d}.png")
                if xy := s.get("xy"):
                    chart_shape = next(sh for sh in slide.shapes if sh.has_chart)
                    check_box(chart_shape, xy["box"])
                    check_series(chart_shape.chart, xy)
                    report["workbooks"] += 1
                    report["mark_errors_px"].append(check_marks(image, xy))
    return report
