"""Render one validated L04 slide as a local PNG design proof."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

if __package__:
    from .validate_deck import ROOT, read_json, validate_deck
else:
    from validate_deck import ROOT, read_json, validate_deck

PIXELS_PER_INCH = 120


def render(deck, slide_id, palette_id, font_path, bold_path):
    errors = validate_deck(deck)
    if errors:
        raise ValueError("\n".join(errors))
    palette_id = palette_id or deck["metadata"]["palette"]
    slide = next((item for item in deck["slides"] if item["id"] == slide_id), None)
    if not slide or slide["layout"] != "L04" or len(slide["exhibit_ids"]) != 1:
        raise ValueError("preview requires an L04 slide with exactly one chart")
    exhibit = next(item for item in deck["exhibits"] if item["id"] == slide["exhibit_ids"][0])
    chart = exhibit["chart"]
    metrics = {metric["id"]: metric for metric in deck["metrics"]}
    values = [Fraction(metrics[point["metric_id"]]["value"]) for point in chart["points"]]
    reference = Fraction(chart.get("reference_value", "0"))
    if min(*values, reference) < 0 or len(values) > 6 or max(*values, reference) <= 0:
        raise ValueError("preview supports one to six nonnegative bars and a positive scale")

    tokens = json.loads((ROOT / "design_tokens_proposed.json").read_text(encoding="utf-8"))
    palette = tokens["palettes"][palette_id]
    colors = {role: palette[token] for role, token in tokens["palette_roles"][palette_id].items()}
    geometry = tokens["geometry"]
    sizes = tokens["typography"][deck["metadata"]["mode"]]
    px = PIXELS_PER_INCH

    def inch(value):
        return round(px * value)

    width, height = (inch(geometry[key]) for key in ("width_in", "height_in"))
    left = inch(geometry["outer_margin_x_in"])
    right = width - left
    image = Image.new("RGB", (width, height), colors["background"])
    draw = ImageDraw.Draw(image)

    def write(text, x, y, role, limit, *, bold=False, anchor="lt", color="body", clear_behind=False):
        font_file = bold_path if bold else font_path
        face = ImageFont.truetype(str(font_file), round(px * sizes[f"{role}_pt"] / 72))
        if any(char in text for char in "\r\n\t"):
            raise ValueError(f"{role} contains an unsupported line break or tab")
        box = draw.textbbox((x, y), text, font=face, anchor=anchor)
        if box[2] - box[0] > limit or box[0] < left or box[2] > right or box[3] > height:
            raise ValueError(f"{role} overflows its region: {text!r}")
        if clear_behind:
            draw.rectangle((box[0] - 4, box[1] - 4, box[2] + 4, box[3] + 4), fill=colors["background"])
        draw.text((x, y), text, font=face, fill=colors[color], anchor=anchor)

    body_top = inch(geometry["body_y_in"])
    body_bottom = inch(geometry["body_bottom_in"])
    footer_y = inch(geometry["footer_y_in"])
    content_width = right - left
    write(slide["title"], left, inch(geometry["title_y_in"]), "title", content_width,
          bold=True, color="title")
    if slide.get("context"):
        write(slide["context"], left, inch(1.05), "subtitle", content_width)
    plot_top, plot_bottom = body_top + inch(.40), body_bottom - inch(.82)
    origin = left + inch(1.45)
    plot_width = right - origin - inch(1.53)
    step = (plot_bottom - plot_top) / len(values)
    upper = max(*values, reference) * Fraction(6, 5)

    def coordinate(value):
        return origin + round(plot_width * value / upper)

    draw.line((origin, plot_top, origin, plot_bottom), fill=colors["comparison"], width=2)
    marks = []
    for index, (point, value) in enumerate(zip(chart["points"], values)):
        y = round(plot_top + (index + .5) * step)
        end = coordinate(value)
        half_bar = min(inch(.22), int(step / 4))
        if end > origin:
            draw.rectangle((origin + 1, y - half_bar, end, y + half_bar), fill=colors["focus"])
        marks.append((point, end, y))

    def unit_label(value):
        unit = chart["unit"]
        return f"{value}×" if unit == "x" else f"{value} {unit}"

    if "reference_label" in chart:
        x = coordinate(reference)
        line_color = colors["comparison"] if reference == 0 else colors["title"]
        for y in range(plot_top, plot_bottom, 14):
            # A light under-stroke keeps the dashed reference visible where it crosses a bar.
            draw.line((x, y, x, min(y + 8, plot_bottom)), fill=colors["background"], width=6)
            draw.line((x, y, x, min(y + 8, plot_bottom)), fill=line_color, width=2)
        label = f"{chart['reference_label']} ({unit_label(chart['reference_value'])})"
        anchor = "lt" if reference == 0 else "mt"
        write(label, x, body_top, "chart_label", content_width // 2, anchor=anchor)

    for point, end, y in marks:
        write(point["label"], origin - inch(.17), y, "chart_label", inch(1.28), anchor="rm")
        value = metrics[point["metric_id"]]["value"]
        write(unit_label(value), end + inch(.10), y, "chart_label",
              right - end - inch(.10), anchor="lm", bold=True, color="title", clear_behind=True)

    zero = unit_label("0")
    write(zero, origin, plot_bottom + inch(.12), "chart_label", inch(1.4), anchor="mt")
    if len(slide["material_caveats"]) > 1:
        raise ValueError("preview can display one material caveat")
    if slide["material_caveats"]:
        write(slide["material_caveats"][0], left, body_bottom - inch(.29), "body", content_width)

    claim_ids = set(slide["claim_ids"])
    evidence_ids = {eid for c in deck["claims"] if c["id"] in claim_ids for eid in c["evidence_ids"]}
    source_ids = {e["source_id"] for e in deck["evidence"] if e["id"] in evidence_ids}
    disclosure = "Synthetic data  |  " if slide.get("disclosure") == "synthetic" else ""
    source_labels = [source["label"] for source in deck["sources"] if source["id"] in source_ids]
    draw.line((left, footer_y - inch(.12), right, footer_y - inch(.12)), fill=colors["grid"], width=2)
    source_prefix = "Sources" if len(source_labels) > 1 else "Source"
    write(f"{disclosure}{source_prefix}: {', '.join(source_labels)}", left, footer_y, "source", content_width)
    return image


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("slide")
    parser.add_argument("output", type=Path)
    parser.add_argument("--palette", choices=tuple("ABCDEF"))
    parser.add_argument("--font", type=Path, required=True, help="regular TrueType/OpenType font")
    parser.add_argument("--bold-font", type=Path, required=True, help="bold TrueType/OpenType font")
    parser.add_argument("--grayscale", action="store_true")
    args = parser.parse_args()
    try:
        deck = read_json(args.manifest)
        image = render(deck, args.slide, args.palette, args.font, args.bold_font)
        if args.grayscale:
            image = ImageOps.grayscale(image)
        with args.output.open("xb") as stream:
            image.save(stream, format="PNG")
    except (OSError, ValueError, RecursionError) as exc:
        print(exc, file=sys.stderr)
        return 1
    print(args.output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
