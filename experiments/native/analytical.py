"""Draw the analytical fixture using native PowerPoint text, tables, and XY series."""

from pptx.chart.data import XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_MARKER_STYLE
from pptx.enum.text import MSO_AUTO_SIZE, MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
from pptx.util import Inches, Pt


def draw(slide, item):
    style_values = item.get("native_style", {})

    def box(coords):
        return tuple(map(Inches, coords))

    def style(frame, text, size, color, bold=False, align="left"):
        frame.margin_top = frame.margin_bottom = frame.margin_left = (
            frame.margin_right
        ) = 0
        frame.word_wrap = True
        frame.auto_size = MSO_AUTO_SIZE.NONE
        frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        frame.text = text
        for p in frame.paragraphs:
            p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER}[align]
            for r in p.runs:
                r.font.name, r.font.size, r.font.bold = (
                    style_values.get("font", "Arial"),
                    Pt(size),
                    bold,
                )
                r.font.color.rgb = RGBColor.from_string(color)

    if spec := item.get("xy"):
        data = XyChartData()
        for series in spec["series"]:
            row = data.add_series(series["name"])
            for x, y in zip(spec["x"], series["y"]):
                row.add_data_point(x, y)
        chart = slide.shapes.add_chart(
            XL_CHART_TYPE.XY_SCATTER_LINES_NO_MARKERS, *box(spec["box"]), data
        ).chart
        chart.has_legend = chart.has_title = False
        # On scatter charts both axes are value axes. Use their declared order (X, Y).
        plot = chart._chartSpace.chart.plotArea
        for axis, limits in zip(plot.xpath("c:valAx"), [spec["scale"], [0, 1]]):
            for grid in axis.xpath("c:majorGridlines | c:minorGridlines"):
                axis.remove(grid)
            scaling = axis.find("{*}scaling")
            for tag, value in zip(["max", "min"], reversed(limits)):
                scaling.append(parse_xml(f'<c:{tag} {nsdecls("c")} val="{value}"/>'))
            axis.find("{*}delete").set("val", "1")
        chart.plots[0].vary_by_categories = False
        layout = plot.find("{*}layout")
        if layout is None:
            layout = parse_xml(f'<c:layout {nsdecls("c")}/>')
            plot.insert(0, layout)
        layout.append(
            parse_xml(
                f'<c:manualLayout {nsdecls("c")}><c:layoutTarget val="inner"/><c:xMode val="edge"/><c:yMode val="edge"/>'
                '<c:x val="0.03"/><c:y val="0.05"/><c:w val="0.94"/><c:h val="0.90"/></c:manualLayout>'
            )
        )
        for series, settings in zip(chart.series, spec["series"]):
            series.format.line.color.rgb = RGBColor.from_string(settings["color"])
            series.format.line.width = Pt(3)
            series.marker.style = XL_MARKER_STYLE.NONE
            series.smooth = False
    if spec := item.get("matrix"):
        rows, widths = spec["rows"], spec["widths"]
        table = slide.shapes.add_table(len(rows), len(widths), *box(spec["box"])).table
        for col, width in zip(table.columns, widths):
            col.width = Inches(width)
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                cell = table.cell(i, j)
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor.from_string(
                    style_values.get("header", "E6EDF1")
                    if i == 0
                    else style_values.get("background", "FFFFFF")
                )
                style(
                    cell.text_frame,
                    val,
                    15 if i == 0 else 19,
                    style_values.get("title", "0B2540"),
                    i == 0 or j == 0,
                )
                cell.margin_left, cell.margin_right = Inches(0.12), Inches(0.1)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    for t in item["blocks"]:
        shape = slide.shapes.add_textbox(*box(t["box"]))
        shape.name = t["name"]
        style(shape.text_frame, t["text"], t["pt"], t["color"], t["bold"], t["align"])
    slide.notes_slide.notes_text_frame.text = item["notes"]
