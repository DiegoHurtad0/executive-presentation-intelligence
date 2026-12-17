"""python-pptx adapter for the shared native comparison fixture."""
import json
from pathlib import Path
import sys

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_DATA_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt


def generate(f, output):
    prs = Presentation()
    prs.slide_width, prs.slide_height = map(Inches, f["size"])
    colors, sizes = f["colors"], f["sizes"]

    def box(role):
        return tuple(map(Inches, f["boxes"][role]))

    def style(font, size, color="body", bold=False):
        font.name, font.size, font.bold = f["font"], Pt(size), bold
        font.color.rgb = RGBColor.from_string(colors[color])

    for item in f["slides"]:
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        if "blocks" in item:
            from analytical import draw
            draw(slide, item)
            continue
        for role, size in [("title", "title_pt"), ("context", "subtitle_pt"),
                           ("caveat", "body_pt"), ("footer", "source_pt")]:
            shape = slide.shapes.add_textbox(*box(role))
            tf = shape.text_frame
            tf.auto_size, tf.word_wrap = MSO_AUTO_SIZE.NONE, True
            tf.margin_left = tf.margin_top = tf.margin_bottom = tf.margin_right = 0
            tf.vertical_anchor = MSO_ANCHOR.TOP
            tf.text = item[role]
            style(tf.paragraphs[0].runs[0].font, sizes[size], "title" if role == "title" else "body", role == "title")
        rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *box("rule"))
        rule.fill.solid()
        rule.fill.fore_color.rgb = RGBColor.from_string(colors["grid"])
        rule.line.fill.background()
        # Override the template's inherited shape shadow on the footer rule.
        rule._element.spPr.append(OxmlElement("a:effectLst"))
        if "chart" in item:
            spec = item["chart"]
            data = CategoryChartData()
            data.categories = spec["labels"]
            data.add_series(spec["name"], spec["values"], number_format='0.00"×"')
            chart = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, *box("exhibit"), data).chart
            chart.has_legend = chart.has_title = False
            chart.category_axis.reverse_order = True
            for axis in [chart.category_axis, chart.value_axis]:
                style(axis.tick_labels.font, sizes["chart_label_pt"])
            axis = chart.value_axis
            axis.minimum_scale, axis.maximum_scale, axis.major_unit = 0, 1.5, .5
            axis.tick_labels.number_format = '0.0"×"'
            axis.has_major_gridlines = True
            axis.major_gridlines.format.line.color.rgb = RGBColor.from_string(colors["grid"])
            plot = chart.plots[0]
            plot.gap_width = 80
            plot.has_data_labels = True
            labels = plot.data_labels
            labels.position = XL_DATA_LABEL_POSITION.OUTSIDE_END
            labels.show_value = True
            labels.number_format = '0.00"×"'
            style(labels.font, sizes["chart_label_pt"], "title", True)
            fill = chart.series[0].format.fill
            fill.solid()
            fill.fore_color.rgb = RGBColor.from_string(colors["focus"])
        else:
            rows = item["table"]
            table = slide.shapes.add_table(len(rows), len(rows[0]), *box("exhibit")).table
            for i, row in enumerate(rows):
                for j, value in enumerate(row):
                    cell = table.cell(i, j)
                    cell.text, cell.vertical_anchor = value, MSO_ANCHOR.MIDDLE
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = RGBColor.from_string(colors["surface" if i == 0 else "background"])
                    style(cell.text_frame.paragraphs[0].runs[0].font, sizes["body_pt"], bold=i == 0)
        slide.notes_slide.notes_text_frame.text = item["notes"]
    with output.open("xb") as stream:
        prs.save(stream)


if __name__ == "__main__":
    generate(json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2]))
