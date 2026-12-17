"""Compile the shared study input from the validated manifest and synthetic sources."""
import csv
from decimal import Decimal
import json
from math import sqrt
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from validate_deck import read_json, validate_deck


def fixture():
    deck = read_json(ROOT / "examples/campaign/deck.json")
    errors = validate_deck(deck)
    if errors:
        raise ValueError(errors)
    tokens = read_json(ROOT / "design_tokens_proposed.json")
    geometry = tokens["geometry"]
    font = tokens["typography"]["projected"]
    palette = tokens["palettes"]["A"]
    colors = {k: palette[v].lstrip("#") for k, v in tokens["palette_roles"]["A"].items()}
    source = "Synthetic data  |  Source: synthetic_campaign_data.csv"
    with (ROOT / "synthetic_campaign_data.csv").open() as f:
        data = {r["campaign"]: r for r in csv.DictReader(f)}
    metrics = {m["id"]: Decimal(m["value"]) for m in deck["metrics"]}
    spec = deck["exhibits"][0]["chart"]
    labels = [p["label"] for p in spec["points"]]
    values = []
    for point in spec["points"]:
        row = data[point["label"]]
        value = Decimal(row["mature_payout_usd"]) / Decimal(row["media_spend_usd"])
        if value != metrics[point["metric_id"]]:
            raise ValueError("source/manifest disagreement")
        values.append(float(value))
    chart = dict(labels=labels, values=values, name="Payout / spend")

    def slide(title, context, caveat, footer, notes, **exhibit):
        return dict(title=title, context=context, caveat=caveat, footer=footer, notes=notes, **exhibit)

    first, combined = deck["slides"]
    slides = [slide(first["title"], "Mature payout per dollar spent. Media-spend break-even is 1.00×.",
                    first["material_caveats"][0], source,
                    "Each synthetic campaign spent $1,000. Only A returned more than its media spend.", chart=chart)]
    rows = [["Campaign", "Media spend", "Mature payout", "Media contribution"]]
    totals = [0, 0, 0]
    for label in labels:
        row = data[label]
        spend, payout = int(row["media_spend_usd"]), int(row["mature_payout_usd"])
        amounts = [spend, payout, payout - spend]
        totals = [a + b for a, b in zip(totals, amounts)]
        rows.append([label, *(f"{v:,}" for v in amounts)])
    if Decimal(totals[1]) / totals[0] != metrics["combined-ratio"]:
        raise ValueError("aggregate differs from manifest")
    rows.append(["Total", *(f"{v:,}" for v in totals)])
    slides.append(slide(combined["title"], "Campaign reconciliation in USD",
                        combined["material_caveats"][0], source, combined["speaker_notes"], table=rows))
    slides.append(slide("Solo la campaña A recuperó más de un dólar por cada dólar invertido en medios",
                        "Pago maduro por dólar invertido. El umbral de equilibrio es 1.00×.",
                        "Se desconocen los demás costos y los efectos incrementales.",
                        "Datos sintéticos  |  Fuente: synthetic_campaign_data.csv",
                        "La comparación incluye tres campañas hipotéticas con el mismo gasto en medios.",
                        chart={**chart, "name": "Pago / gasto"}))

    # Phase 1A section 9, independent Bernoulli observations and an unpooled Wald interval.
    control, treatment = 100 / 1000, 120 / 1000
    diff = 100 * (treatment - control)
    margin = 196 * sqrt((control * (1 - control) + treatment * (1 - treatment)) / 1000)
    slides.append(slide("The observed lift was two points, with a plausible downside",
                        "Conversion per assigned unit in a synthetic randomized experiment",
                        "The 95% interval includes zero. Equivalence remains untested.",
                        "Synthetic data  |  Source: Phase 1A, section 9",
                        "Independent Bernoulli units. The approximate unpooled Wald interval uses 1.96 standard errors.",
                        table=[["Estimate", "Observed result"], ["Control", "100 / 1,000 (10%)"],
                               ["Treatment", "120 / 1,000 (12%)"], ["Absolute difference", f"{diff:+.2f} pp"],
                               ["95% interval", f"{diff-margin:+.2f} to {diff+margin:+.2f} pp"]]))
    slides.append(slide("A scaling decision needs cost coverage and an incremental estimate",
                        "Options for the next commercial review",
                        "The options are proposals. No budget or rollout has been approved.",
                        source, "The media-only threshold cannot establish all-in profitability or incremental impact.",
                        table=[["Option", "Evidence needed", "Trade-off"],
                               ["Hold allocations", "Monitor mature payout", "Defers a growth decision"],
                               ["Run a scoped test", "Full costs and assignment design", "Requires time and test capacity"]]))
    # Authoring adapters receive exactly the same rectangles (inches) and text styles.
    width = geometry["width_in"]
    margin_x = geometry["outer_margin_x_in"]
    inner = width - 2 * margin_x
    boxes = {"title": [margin_x, geometry["title_y_in"], inner, .98],
             "context": [margin_x, 1.43, inner, .42],
             "exhibit": [margin_x, 2.08, inner, 3.85],
             "caveat": [margin_x, 6.24, inner, .48],
             "rule": [margin_x, 6.91, inner, .015],
             "footer": [margin_x, geometry["footer_y_in"], inner, .26]}
    return dict(size=[width, geometry["height_in"]], boxes=boxes, colors=colors,
                font=tokens["typography"]["primary_font"], sizes=font, slides=slides)


if __name__ == "__main__":
    with Path(sys.argv[1]).open("x", encoding="utf-8") as f:
        json.dump(fixture(), f, indent=2, ensure_ascii=False)
