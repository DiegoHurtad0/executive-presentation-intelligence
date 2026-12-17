"""Render L01/L03 claim compositions from a v1 manifest. See references/native-layouts.md."""

import argparse
import json
from pathlib import Path
import re

from PIL import ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.util import Inches, Pt

from validate_deck import ROOT, read_json, validate_deck


def fit_lines(text, face, size, width, height):
    """Measure at 144 dpi, reserving modest horizontal and vertical substitution room."""
    font = ImageFont.truetype(str(face), round(size * 2))
    limit = width * 144 * 0.96
    lines = []
    for paragraph in text.splitlines():
        current = ""
        for word in re.findall(r"(?:USD |EUR )?\S+", paragraph):
            trial = f"{current} {word}".strip()
            if font.getlength(word) > limit:
                raise ValueError(f"unbreakable text exceeds box: {word}")
            if current and font.getlength(trial) > limit:
                lines.append(current)
                current = word
            else:
                current = trial
        lines.append(current)
    if len(lines) * size * 1.2 > height * 72:
        raise ValueError(f"text too tall for {width:.2f} × {height:.2f} in: {text}")
    return lines


def compose(deck, regular, bold):
    errors = validate_deck(deck)
    if errors:
        raise ValueError("\n".join(errors))
    tokens = read_json(ROOT / "design_tokens_proposed.json")
    g = tokens["geometry"]
    theme = deck["metadata"]["palette"]
    colors = {
        role: RGBColor.from_string(tokens["palettes"][theme][k][1:])
        for role, k in tokens["palette_roles"][theme].items()
    }
    sizes = tokens["typography"][deck["metadata"]["mode"]]
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(g["width_in"]), Inches(g["height_in"])
    claims = {c["id"]: c for c in deck["claims"]}
    evidence = {e["id"]: e for e in deck["evidence"]}
    sources = {s["id"]: s for s in deck["sources"]}
    slides = {s["id"]: s for s in deck["slides"]}
    left = g["outer_margin_x_in"]
    width = g["width_in"] - 2 * left
    gutter = g["column_gutter_in"]
    ghost = [
        f'# {deck["metadata"]["title"]}',
        "",
        f'Audience — {deck["metadata"]["audience"]}',
        "",
        deck["decision"]["question"],
    ]
    regions = []
    for sid in deck["storyline"]:
        s = slides[sid]
        if s["layout"] not in ("L01", "L03") or "composition" not in s:
            raise ValueError(f"{sid}: expected a linked L01 or L03 composition")
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        boxes = []

        def block(
            name, value, x, y, w, h, pt, role="body", strong=False, compact=False
        ):
            lines = fit_lines(value, bold if strong else regular, pt, w, h)
            measured = len(lines) * pt * 1.2 / 72
            if compact:
                h = measured
            shape = slide.shapes.add_textbox(*map(Inches, (x, y, w, h)))
            shape.name = name
            frame = shape.text_frame
            frame.margin_left = frame.margin_right = frame.margin_top = (
                frame.margin_bottom
            ) = 0
            frame.word_wrap = False
            frame.auto_size = MSO_AUTO_SIZE.NONE
            frame.vertical_anchor = MSO_ANCHOR.TOP
            frame.text = "\v".join(lines)
            for paragraph in frame.paragraphs:
                for run in paragraph.runs:
                    run.font.name = tokens["typography"]["primary_font"]
                    run.font.size, run.font.bold = Pt(pt), strong
                    run.font.color.rgb = colors[role]
            boxes.append(dict(name=name, text=value, box=[x, y, w, h]))
            return measured

        def rule(x, y, w):
            shape = slide.shapes.add_connector(
                MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(y), Inches(x + w), Inches(y)
            )
            shape.line.width = Pt(0.75)
            shape.line.color.rgb = colors["focus"]
            shape.shadow.inherit = False

        block(
            "Action title",
            s["title"],
            left,
            g["title_y_in"],
            width,
            1.08,
            sizes["title_pt"],
            "title",
            True,
        )
        decision = deck["decision"]
        sections = s["composition"]["sections"]
        if s["layout"] == "L01":
            first = (width + gutter) * 2 / 3 - gutter
            for index, section in enumerate(sections):
                y = 1.76 + index * 1.76
                block(
                    section["claim_id"] + " heading",
                    section["heading"],
                    left,
                    y,
                    first,
                    0.44,
                    16,
                    "focus",
                    True,
                )
                block(
                    section["claim_id"],
                    claims[section["claim_id"]]["statement"],
                    left,
                    y + 0.50,
                    first,
                    1.16,
                    20,
                    "title",
                )
            x = left + first + gutter
            side = width - first - gutter
            rule(x, 1.68, side)
            block(
                "Alternative heading",
                "Alternative",
                x,
                1.88,
                side,
                0.40,
                16,
                "focus",
                True,
            )
            block(
                "Alternatives",
                " / ".join(decision["alternatives"]),
                x,
                2.40,
                side,
                1.10,
                18,
                "title",
            )
            block(
                "Trade-off heading", "Trade-off", x, 3.65, side, 0.4, 16, "focus", True
            )
            block(
                "Trade-offs", " ".join(decision["tradeoffs"]), x, 4.16, side, 1.55, 16
            )
        else:
            half = (width - gutter) / 2
            for index, section in enumerate(sections):
                x = left + index * (half + gutter)
                rule(x, 1.82, half)
                claim = claims[section["claim_id"]]
                block(
                    claim["id"] + " heading",
                    section["heading"],
                    x,
                    2.02,
                    half,
                    0.6,
                    19,
                    "focus",
                    True,
                )
                body_height = block(
                    claim["id"],
                    claim["statement"],
                    x,
                    2.72,
                    half,
                    2.10,
                    22,
                    "title",
                    compact=True,
                )
                locators = [evidence[e]["locator"] for e in claim["evidence_ids"]]
                block(
                    claim["id"] + " locators",
                    ", ".join(locators),
                    x,
                    2.72 + body_height + 0.28,
                    half,
                    0.42,
                    13,
                )
        caveat = " ".join(s["material_caveats"])
        if caveat:
            block(
                "Material limitation",
                caveat,
                left,
                6.06,
                width,
                0.82,
                sizes["body_pt"],
                "body",
            )
        cited = list(
            dict.fromkeys(
                evidence[e]["source_id"]
                for c in s["claim_ids"]
                for e in claims[c]["evidence_ids"]
            )
        )
        footer = " · ".join(sources[i]["label"] for i in cited)
        if s.get("disclosure") == "synthetic":
            footer = "Synthetic research  |  " + footer
        block("Source", footer, left, g["footer_y_in"], width, 0.30, sizes["source_pt"])
        slide.notes_slide.notes_text_frame.text = s["speaker_notes"]
        regions.append(boxes)
        ghost += [
            "",
            f'## {s["title"]}',
            "",
            f'Layout {s["layout"]} · Governing claim {s["composition"]["title_claim_id"]}',
        ]
        for section in sections:
            claim = claims[section["claim_id"]]
            ghost += [
                "",
                f'{section["heading"]} — {claim["statement"]} ({", ".join(claim["evidence_ids"])})',
            ]
        if s["layout"] == "L01":
            ghost += [
                "",
                "Alternatives — " + " / ".join(decision["alternatives"]),
                "",
                "Trade-offs — " + " ".join(decision["tradeoffs"]),
            ]
        ghost += ["", caveat, "", s["speaker_notes"]]
    return prs, "\n".join(ghost) + "\n", regions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--font", required=True, type=Path)
    parser.add_argument("--bold-font", required=True, type=Path)
    parser.add_argument("--engine", choices=["python", "js"], default="python")
    parser.add_argument(
        "--ledger",
        type=Path,
        help="reviewed source extraction for quantitative analyses",
    )
    parser.add_argument(
        "--packet", type=Path, help="explicitly authorized research packet"
    )
    args = parser.parse_args()
    deck = read_json(args.manifest)
    if deck.get("analyses"):
        if not args.ledger or not args.packet:
            parser.error("quantitative manifests require --ledger and --packet")
        from quantitative_release import prepare, write_presentation

        fixture, ledger = prepare(
            deck, read_json(args.ledger), args.packet.read_bytes()
        )
        write_presentation(
            fixture, ledger, args.out, args.engine, fonts=(args.font, args.bold_font)
        )
        return
    if args.engine != "python":
        parser.error("JS rendering here requires a quantitative manifest")
    prs, ghost, regions = compose(deck, args.font, args.bold_font)
    args.out.mkdir(parents=True, exist_ok=False)
    prs.save(args.out / "presentation.pptx")
    (args.out / "ghost-deck.md").write_text(ghost, encoding="utf-8")
    (args.out / "regions.json").write_text(
        json.dumps(regions, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
