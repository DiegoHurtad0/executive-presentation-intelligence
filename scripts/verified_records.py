"""Independent source, arithmetic and interpretation checks shared by artifact formats."""

from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from math import isclose, sqrt
import re

from quantitative import TRIAL, ensure
from validate_deck import round_half_up


def verify_displays(result):
    """Check displayed unit, sign and rounding with integer/rational arithmetic."""
    spec = result["analysis"]
    count = spec["count_unit"]
    if spec["method"] == TRIAL:
        rule = {
            field: ("pp", 2, True)
            for field in ("effect", "upper", "lower", "threshold")
        }
        rule.update(
            se=("pp", 4, False),
            z=("ratio", 2, False),
            confidence=("%", 0, False),
            total=(count, 0, False),
        )
        for arm in ("control", "treatment"):
            for suffix in ("count", "n"):
                rule[arm + "_" + suffix] = (count, 0, False)
            rule[arm + "_rate"] = ("%", 2, False)
    else:
        rule = {c["id"]: ("USD", 0, True) for c in result["scenarios"]}
        rule.update(
            {
                c["id"] + "_per_eligible": ("USD/" + count.removesuffix("s"), 2, True)
                for c in result["scenarios"]
            }
        )
        rule.update(
            eligible=(count, 0, False),
            fixed=("USD", 0, False),
            per_order=("USD", 2, False),
        )
    ensure(rule.keys() == result["values"].keys(), "unexpected result fields")
    for field, (unit, places, signed) in rule.items():
        item = result["values"][field]
        value = round_half_up(Fraction(item["raw"]), places)
        scaled = int(abs(value) * 10**places)
        whole, remainder = divmod(scaled, 10**places)
        digits = f"{whole:,}" + (f".{remainder:0{places}d}" if places else "")
        prefix = "−" if value < 0 else "+" if signed else ""
        display = (
            ("USD " if unit.startswith("USD") else "")
            + prefix
            + digits
            + {
                "pp": " pp",
                "%": "%",
                "USD/request": " per request",
                "USD/user": " per user",
            }.get(unit, "")
        )
        ensure(
            (item["unit"], item["precision"], item["display"])
            == (unit, places, display),
            "display or unit mismatch: " + field,
        )


def interval_interpretation(values):
    """Classify unrounded results separately from any executive recommendation."""
    lo, effect, hi, ref = (
        Decimal(values[k]["raw"]) for k in ("lower", "effect", "upper", "threshold")
    )

    def relation(point):
        if point < lo:
            return "above"
        if point > hi:
            return "below"
        return "includes"

    return dict(
        effect_direction=(
            "positive" if effect > 0 else "negative" if effect < 0 else "zero"
        ),
        interval_vs_zero=relation(0),
        interval_vs_threshold=relation(ref),
        estimate_vs_threshold=(
            "above" if effect > ref else "below" if effect < ref else "at"
        ),
    )


def verify_records(sources, evidence, ledger, review, packet):
    ensure(sha256(packet).hexdigest() == review["packet_sha256"], "wrong source packet")
    parts = re.split(r"^## (R\d+) · [^\n]+\n", packet.decode(), flags=re.M)
    records = dict(zip(parts[1::2], (s.strip() for s in parts[2::2])))
    ensure(
        len(sources) == 1 and sources[0] == review["source"],
        "source identity mismatch",
    )
    ensure(len(parts[1::2]) == len(records), "repeated source heading")
    ensure(
        {e["id"]: e["locator"] for e in evidence} == review["evidence"],
        "source locator inventory mismatch",
    )
    for e in evidence:
        ensure(
            review["evidence"].get(e["id"]) == e["locator"]
            and records.get(e["locator"]) == e["summary"],
            "source locator or evidence passage mismatch: " + e["id"],
        )
    ensure(set(ledger) == set(review["analyses"]), "calculation inventory mismatch")
    for ident, r in ledger.items():
        a = r["analysis"]
        ensure(
            a == review["analyses"][ident],
            "reviewed operands or method mismatch: " + ident,
        )
        x = a["operands"]
        if a["method"] == TRIAL:
            # Independent integer/Fraction variance formula k(n-k)/n^3 with binary sqrt.
            counts = [
                (int(x[arm]["successes"]), int(x[arm]["assigned"]))
                for arm in ("control", "treatment")
            ]
            p = [Fraction(k, n) for k, n in counts]
            v = sum(Fraction(k * (n - k), n**3) for k, n in counts)
            delta = float(100 * (p[1] - p[0]))
            se = 100 * sqrt(v)
            expected = dict(
                effect=delta, se=se, lower=delta - 1.96 * se, upper=delta + 1.96 * se
            )
            expected.update(
                total=x["total_assigned"],
                threshold=float(x["threshold_pp"]),
                confidence=95,
                z=1.96,
            )
            for arm, rate in zip(("control", "treatment"), p):
                expected[arm + "_rate"] = float(100 * rate)
                expected[arm + "_count"] = x[arm]["successes"]
                expected[arm + "_n"] = x[arm]["assigned"]
            for field, value in expected.items():
                ensure(
                    isclose(
                        value,
                        float(r["values"][field]["raw"]),
                        abs_tol=1e-12,
                        rel_tol=1e-13,
                    ),
                    "independent trial check failed: " + field,
                )
        else:
            expected = {
                (Fraction(l), Fraction(f)): Fraction(l)
                * int(x["eligible"])
                * Fraction(x["per_order_usd"])
                / 100
                - Fraction(f)
                - Fraction(x["fixed_usd"])
                for l in x["lifts_pp"]
                for f in x["losses_usd"]
            }
            actual = {
                (Fraction(c["lift_pp"]), Fraction(c["loss_usd"])): Fraction(
                    r["values"][c["id"]]["raw"]
                )
                for c in r["scenarios"]
            }
            ensure(
                expected == actual and len(actual) == len(r["scenarios"]),
                "independent financial reconciliation failed",
            )
            placements = {
                Fraction(row["lift_pp"]): row["placement"]
                for row in review["analyses"][ident]["coverage"]
            }
            for cell in r["scenarios"]:
                lift, loss = Fraction(cell["lift_pp"]), Fraction(cell["loss_usd"])
                ensure(
                    cell["placement"] == placements[lift], "wrong scenario placement"
                )
                per_unit = expected[lift, loss] / int(x["eligible"])
                actual_unit = Fraction(r["values"][cell["id"] + "_per_eligible"]["raw"])
                ensure(
                    abs(per_unit - actual_unit)
                    <= max(abs(per_unit), 1) * Fraction(1, 10**48),
                    "per-eligible financial reconciliation failed",
                )
            for field, source in (
                ("eligible", "eligible"),
                ("fixed", "fixed_usd"),
                ("per_order", "per_order_usd"),
            ):
                ensure(
                    Fraction(r["values"][field]["raw"]) == Fraction(x[source]),
                    "financial driver mismatch",
                )
        if a["method"] == TRIAL:
            interpretation = interval_interpretation(r["values"])
        else:
            interpretation = {
                cell["id"]: (
                    "loss"
                    if Fraction(r["values"][cell["id"]]["raw"]) < 0
                    else (
                        "gain"
                        if Fraction(r["values"][cell["id"]]["raw"]) > 0
                        else "break-even"
                    )
                )
                for cell in r["scenarios"]
            }
        ensure(
            interpretation == review["interpretations"][ident],
            "quantitative interpretation changed; review dependent claims: " + ident,
        )
        r["interpretation"] = interpretation
        verify_displays(r)
        r["status"] = "source-reconciled and independently recomputed"
