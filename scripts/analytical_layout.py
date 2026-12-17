"""Shared geometry for native analytical slides. Inputs are computed before layout."""

from design_theme import theme


def native_colors(palette):
    return {k: v.lstrip("#") for k, v in theme(palette)["colors"].items()}


def interval_plot(
    lo, effect, hi, ref, low, high, threshold_label="Commercial threshold", palette="A"
):
    # Place each series in its own contiguous run on a shared X column for PptxGenJS.
    # The point diamond uses a small fixed fraction of axis span and visual height.
    colors = native_colors(palette)
    d = 0.006 * (high - low)
    paths = [
        ("Zero effect", colors["zero"], [(0, 0.13), (0, 0.85)]),
        (threshold_label, colors["threshold"], [(ref, 0.10), (ref, 0.45)]),
        (
            "95% interval",
            colors["interval"],
            [(lo, 0.52), (lo, 0.64), (lo, 0.58), (hi, 0.58), (hi, 0.52), (hi, 0.64)],
        ),
        (
            "Observed difference",
            colors["estimate"],
            [
                (effect - d, 0.58),
                (effect, 0.64),
                (effect + d, 0.58),
                (effect, 0.52),
                (effect - d, 0.58),
            ],
        ),
    ]
    xs = [x for _, _, points in paths for x, _ in points]
    series = []
    index = 0
    for name, color, points in paths:
        values = [None] * len(xs)
        values[index : index + len(points)] = [y for _, y in points]
        index += len(points)
        series.append(dict(name=name, color=color, y=values))
    return dict(box=[0.9, 2.85, 11.5, 1.92], scale=[low, high], x=xs, series=series), (
        lo,
        effect,
        hi,
    )


def compose_pages(slides, source_label, palette="A"):
    colors = native_colors(palette)
    font = theme(palette)["typography"]["primary_font"]
    compiled = []
    for i, s in enumerate(slides, 1):
        blocks = []

        def text(
            name, value, x, y, w, h, pt, color=colors["title"], bold=False, align="left"
        ):
            if x < 0 or y < 0 or x + w > 13.333 or y + h > 7.5:
                raise ValueError(f"{name}: text box exceeds slide bounds")
            blocks.append(
                dict(
                    name=name,
                    text=value,
                    box=[x, y, w, h],
                    pt=pt,
                    color=color,
                    bold=bold,
                    align=align,
                )
            )

        text("Action title", s["title"], 0.6, 0.22, 12.1, 1.00, 30, bold=True)
        text("Context", s["context"], 0.62, 1.27, 12, 0.61, 18, colors["comparison"])
        item = dict(blocks=blocks, notes=s["notes"], kind=s["kind"])
        if s["kind"] == "interval":
            xy, (lo, point, hi) = s["plot"]
            item["xy"] = xy
            low, high = xy["scale"]
            x, y, w, h = xy["box"]

            def label(name, value, content, top, width, color, bold):
                pos = x + w * (0.03 + 0.94 * (value - low) / (high - low))
                text(
                    name,
                    content,
                    pos - width / 2,
                    top,
                    width,
                    0.49,
                    16,
                    color,
                    bold,
                    "center",
                )

            if w * 0.94 * (hi - lo) / (high - low) < 1.55:
                raise ValueError("interval endpoint labels collide at this scale")
            for name, v in [("Lower", lo), ("Upper", hi)]:
                label(
                    name,
                    v,
                    s.get("labels", {}).get(
                        name.lower(), f"{v:+.2f} pp".replace("-", "−")
                    ),
                    2.72,
                    1.55,
                    colors["focus"],
                    True,
                )
            label(
                "Estimate",
                point,
                s.get("labels", {}).get("effect", f"{point:+.2f} pp") + " observed",
                2.18 if "labels" in s else 2.39,
                2.65,
                colors["title"],
                True,
            )
            label("Zero", 0, "0 pp · No effect", 4.65, 2.6, colors["zero_label"], False)
            ref = s["threshold_pp"]
            label(
                "Threshold",
                ref,
                s.get("labels", {}).get("threshold", f"{ref:+g} pp")
                + " · "
                + s.get("threshold_label", "Business threshold"),
                5.23 if "labels" in s else 4.97,
                3.45,
                colors["threshold_label"],
                True,
            )
        elif s["kind"] == "sensitivity":
            item["matrix"] = s["matrix"]
        elif s["kind"] == "pair":
            if len(s["rows"]) != 2:
                raise ValueError("pair requires two metrics")
            for j, (label, detail) in enumerate(s["rows"]):
                x = 0.65 + j * 6.2
                text(
                    f"Metric {j}", label, x, 2.10, 5.67, 1.2, 48, colors["focus"], True
                )
                text(f"Definition {j}", detail, x, 3.45, 5.60, 1.4, 23)
        elif s["kind"] == "lead":
            if len(s["rows"]) != 2:
                raise ValueError("lead requires two statements")
            for j, (label, detail) in enumerate(s["rows"]):
                text(
                    f"Heading {j}",
                    label,
                    0.65,
                    2.1 + j * 1.68,
                    11.95,
                    0.42,
                    17,
                    colors["focus"],
                    True,
                )
                text(f"Statement {j}", detail, 0.65, 2.56 + j * 1.68, 11.7, 0.92, 23)
        elif s["kind"] == "rows":
            n = len(s["rows"])
            if n not in (2, 3, 4):
                raise ValueError("row layout requires two to four comparisons")
            for j, (label, detail) in enumerate(s["rows"]):
                top = 2.04 + j * 3.88 / n
                text(
                    f"Heading {j}",
                    label,
                    0.65,
                    top,
                    3.27,
                    3.5 / n,
                    17,
                    colors["focus"],
                    True,
                )
                text(f"Evidence {j}", detail, 4.11, top, 8.39, 3.5 / n, 19)
        else:
            raise ValueError("unsupported layout")
        if s.get("takeaway"):
            text("Implication", s["takeaway"], 0.65, 6, 12.02, 0.78, 17, colors["body"])
        text(
            "Source",
            source_label + "   |   " + " · ".join(s["source"]),
            0.65,
            7.00,
            10,
            0.3,
            10.5,
            colors["comparison"],
        )
        text(
            "Page",
            str(i),
            12,
            7.00,
            0.6,
            0.3,
            11,
            colors["comparison"],
            False,
            "center",
        )
        item["native_style"] = dict(
            font=font,
            title=colors["title"],
            header=colors["grid"],
            background=colors["background"],
        )
        compiled.append(item)
    return {
        "size": [13.333, 7.5],
        "slides": compiled,
        "font": font,
        "boxes": {},
        "colors": {},
        "sizes": {},
    }


def validate_fit(fixture, font_dir=None, fonts=None):
    from render_decision import fit_lines

    regular, bold = fonts or (font_dir / "Arial.ttf", font_dir / "Arial Bold.ttf")
    for slide in fixture["slides"]:
        for block in slide["blocks"]:
            face = bold if block["bold"] else regular
            fit_lines(block["text"], face, block["pt"], *block["box"][2:])
        if matrix := slide.get("matrix"):
            for i, row in enumerate(matrix["rows"]):
                for j, value in enumerate(row):
                    face = bold if i == 0 or j == 0 else regular
                    fit_lines(
                        value,
                        face,
                        15 if i == 0 else 19,
                        matrix["widths"][j] - 0.22,
                        matrix["box"][3] / len(matrix["rows"]),
                    )
