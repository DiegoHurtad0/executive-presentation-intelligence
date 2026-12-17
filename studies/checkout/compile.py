"""Compile the checkout study, or a saved comparison response, for either native adapter."""

import argparse
from decimal import Decimal
import json
import math
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from analytical_layout import compose_pages, interval_plot, validate_fit


def interval(spec):
    rates = []
    for arm in ("control", "treatment"):
        k, n = spec[arm]
        if type(n) is not int or type(k) is not int or not 0 < k < n:
            raise ValueError(
                "interval requires integer counts and positive denominators"
            )
        if min(k, n - k) < 10:
            raise ValueError("normal approximation unsupported for sparse cells")
        rates.append(k / n)
    p, q = rates
    se = 100 * math.sqrt(
        p * (1 - p) / spec["control"][1] + q * (1 - q) / spec["treatment"][1]
    )
    effect = 100 * (q - p)
    lo, hi = effect - 1.96 * se, effect + 1.96 * se
    ref = spec["threshold_pp"]
    low, high = spec["axis_pp"]
    if not all(type(v) in (float, int) and math.isfinite(v) for v in (low, high, ref)):
        raise ValueError("references and axis bounds must be finite numbers")
    if not low < min(lo, 0, ref) or not high > max(hi, 0, ref):
        raise ValueError("the axis must enclose the interval and both references")
    return interval_plot(lo, effect, hi, ref, low, high)


def sensitivity(spec):
    inputs = [
        spec["contribution_usd"],
        spec["fixed_usd"],
        *spec["lifts_pp"],
        *spec["refund_losses_usd"],
    ]
    if type(spec["eligible"]) is not int or not all(
        type(v) in (float, int) and math.isfinite(v) for v in inputs
    ):
        raise ValueError("expected integer eligible volume and finite scenario inputs")
    if any(abs(v) > 100 for v in spec["lifts_pp"]):
        raise ValueError("conversion change exceeds 100 percentage points")
    if (
        spec["eligible"] <= 0
        or spec["fixed_usd"] < 0
        or spec["contribution_usd"] < 0
        or any(loss < 0 for loss in spec["refund_losses_usd"])
    ):
        raise ValueError("invalid scenario inputs")
    loss = spec["refund_losses_usd"]
    lifts = spec["lifts_pp"]
    if len(loss) != 2 or len(set(loss)) != 2 or len(lifts) != 3 or len(set(lifts)) != 3:
        raise ValueError(
            "expected three distinct lift levels and two refund-loss levels"
        )
    rows = [["Conversion gain", *(f"USD {v:,} refund loss" for v in loss)]]
    for lift in lifts:
        gross = (
            Decimal(str(lift))
            * spec["eligible"]
            * Decimal(str(spec["contribution_usd"]))
            / 100
        )
        values = [
            gross - Decimal(str(spec["fixed_usd"])) - Decimal(str(v)) for v in loss
        ]
        if any(v != v.to_integral_value() for v in values):
            raise ValueError("this exhibit supports whole-dollar outcomes")
        rows.append(
            [
                f"{lift:+g} pp" if lift else "0 pp",
                *(f"{v:+,.0f}".replace("-", "−") for v in values),
            ]
        )
    return dict(box=[0.65, 2.22, 12.03, 3.07], widths=[3.05, 4.49, 4.49], rows=rows)


def compile_deck(case, slides, case_dir=HERE):
    packet = (case_dir / "source.md").read_text()
    records = set(re.findall(r"^## (R\d+) ·", packet, re.M))
    compiled = []
    for i, s in enumerate(slides, 1):
        if not s["source"] or not set(s["source"]).issubset(records):
            raise ValueError("every slide requires resolvable packet record IDs")
        spec_key = {"interval": "experiment", "sensitivity": "economics"}.get(s["kind"])
        if spec_key and (
            not case[spec_key]["source"]
            or not set(case[spec_key]["source"]).issubset(s["source"])
        ):
            raise ValueError("analytical slide must cite every input source")
        item = dict(s)
        if s["kind"] == "interval":
            item["plot"] = interval(case["experiment"])
            item["threshold_pp"] = case["experiment"]["threshold_pp"]
        elif s["kind"] == "sensitivity":
            item["matrix"] = sensitivity(case["economics"])
        compiled.append(item)
    return compose_pages(compiled, case["source_label"])


def outside_control(case, slide):
    case["experiment"].update(threshold_pp=5.5, axis_pp=[-2, 8])
    slide.update(
        title="Geometry control: the test threshold falls above the interval",
        notes="QA-only variant. The +5.5 pp line is an artificial test input.",
        context="QA-only threshold of +5.5 pp. The packet's commercial threshold remains +2 pp.",
    )


def variant_fixture(variant, case_dir=HERE):
    case = json.loads((case_dir / "case.json").read_text())
    slides = case["slides"]
    if variant in ("generic", "skill"):
        response = json.loads(
            (case_dir / "evaluation" / (variant + ".json")).read_text()
        )
        slides = [dict(s, kind="rows") for s in response]
    if variant in ("interval", "outside"):
        slides = [dict(slides[2])]
        if variant == "outside":
            outside_control(case, slides[0])
    return compile_deck(case, slides, case_dir)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument(
        "--variant",
        choices=["reference", "interval", "outside", "generic", "skill"],
        default="reference",
    )
    parser.add_argument(
        "--font-dir",
        type=Path,
        required=True,
        help="directory containing Arial regular and bold",
    )
    parser.add_argument("--case-dir", type=Path, default=HERE)
    args = parser.parse_args()
    fixture = variant_fixture(args.variant, args.case_dir)
    validate_fit(fixture, args.font_dir)
    with args.out.open("x") as f:
        json.dump(fixture, f, ensure_ascii=False, indent=2)
