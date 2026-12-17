"""Compute source-linked, presentation-wide values in decimal arithmetic."""

from decimal import Decimal as D, ROUND_HALF_UP, localcontext
import re

TRIAL = "independent-proportions-wald95"
TOKEN = re.compile(r"\{\{([a-z][a-z0-9-]*)\.([a-z][a-z0-9_-]*)\}\}")


def ensure(ok, message):
    if not ok:
        raise ValueError(message)


def key(value):
    return format(D(value).normalize(), "f").replace("-", "m").replace(".", "d")


def compute(analysis):
    spec = analysis["operands"]
    values = {}

    def record(name, value, unit, precision, signed=False):
        raw = D(value)
        rounded = raw.quantize(D(1).scaleb(-precision), rounding=ROUND_HALF_UP)
        # Suppress signed zero after rounding.
        if not rounded:
            rounded = abs(rounded)
        figure = format(rounded, ("+" if signed else "") + f",.{precision}f").replace(
            "-", "−"
        )
        display = {
            "USD": "USD " + figure,
            "USD/request": "USD " + figure + " per request",
            "USD/user": "USD " + figure + " per user",
            "%": figure + "%",
            "pp": figure + " pp",
            "users": figure,
            "requests": figure,
            "ratio": figure,
        }[unit]
        values[name] = dict(
            raw=str(raw), unit=unit, precision=precision, display=display
        )

    with localcontext() as ctx:
        ctx.prec = 50
        if analysis["method"] == TRIAL:
            rates = []
            for arm in ("control", "treatment"):
                k, n = int(spec[arm]["successes"]), int(spec[arm]["assigned"])
                ensure(
                    min(k, n - k) >= 10,
                    "normal approximation requires ten successes and failures per arm",
                )
                rate = D(k) / n
                rates.append(rate)
                record(arm + "_count", k, analysis["count_unit"], 0)
                record(arm + "_n", n, analysis["count_unit"], 0)
                record(arm + "_rate", 100 * rate, "%", 2)
            ensure(
                sum(spec[a]["assigned"] for a in ("control", "treatment"))
                == spec["total_assigned"],
                "assignment totals do not reconcile",
            )
            record("total", spec["total_assigned"], analysis["count_unit"], 0)
            effect = 100 * (rates[1] - rates[0])
            se = (
                100
                * sum(
                    p * (1 - p) / int(spec[a]["assigned"])
                    for a, p in zip(("control", "treatment"), rates)
                ).sqrt()
            )
            record("confidence", 95, "%", 0)
            record("z", "1.96", "ratio", 2)
            record("effect", effect, "pp", 2, True)
            record("se", se, "pp", 4)
            record("lower", effect - D("1.96") * se, "pp", 2, True)
            record("upper", effect + D("1.96") * se, "pp", 2, True)
            record("threshold", spec["threshold_pp"], "pp", 2, True)
            return dict(
                analysis=analysis, values=values, status="computed", scenarios=[]
            )
        lifts = list(map(D, spec["lifts_pp"]))
        losses = list(map(D, spec["losses_usd"]))
        ensure(
            len(set(lifts)) == len(lifts) and len(set(losses)) == len(losses),
            "duplicate scenario level",
        )
        ensure(
            0 in lifts and all(abs(x) <= 100 for x in lifts),
            "scenario domain must include zero lift and feasible differences",
        )
        ensure(
            all(x >= 0 for x in losses)
            and min(D(spec["fixed_usd"]), D(spec["per_order_usd"])) >= 0,
            "negative cost or value driver",
        )
        placements = {
            D(row["lift_pp"]): row["placement"] for row in analysis["coverage"]
        }
        ensure(
            len(placements) == len(analysis["coverage"])
            and set(placements) == set(lifts),
            "coverage must exhaust lift levels once",
        )
        record("eligible", spec["eligible"], analysis["count_unit"], 0)
        record("fixed", spec["fixed_usd"], "USD", 0)
        record("per_order", spec["per_order_usd"], "USD", 2)
        cells = []
        for lift in lifts:
            for loss in losses:
                net = (
                    D(spec["eligible"]) * lift / 100 * D(spec["per_order_usd"])
                    - D(spec["fixed_usd"])
                    - loss
                )
                name = f"lift_{key(lift)}_loss_{key(loss)}"
                place = placements[lift]
                ensure(
                    place == "main" or (lift != 0 and net > 0),
                    "material downside and zero lift must be on the main slide",
                )
                record(name, net, "USD", 0, True)
                single = analysis["count_unit"].removesuffix("s")
                record(
                    name + "_per_eligible",
                    net / D(spec["eligible"]),
                    "USD/" + single,
                    2,
                    True,
                )
                cells.append(
                    dict(
                        id=name, lift_pp=str(lift), loss_usd=str(loss), placement=place
                    )
                )
        ensure(any(c["placement"] == "main" for c in cells), "no main scenarios")
        return dict(
            analysis=analysis, values=values, status="computed", scenarios=cells
        )


def resolve(text, ledger, allowed):
    # Numerical narrative uses typed references; numbers in source extracts are unrestricted.
    literal = TOKEN.sub("", text)
    ensure(
        not re.search(r"\d|[{}]", literal),
        "unbound numeric literal or invalid quantitative reference: " + text,
    )

    def replace(match):
        ident, field = match.groups()
        ensure(ident in allowed and ident in ledger, "unlinked calculation " + ident)
        ensure(field in ledger[ident]["values"], "unknown quantity " + match.group())
        return ledger[ident]["values"][field]["display"]

    return TOKEN.sub(replace, text)


def inspect(deck):
    meta = deck["metadata"]
    ensure(
        (meta["mode"], meta["language"], meta["palette"]) == ("projected", "en", "A"),
        "quantitative layout supports projected English palette A",
    )
    analyses = deck.get("analyses", [])
    ledger = {a["id"]: compute(a) for a in analyses}
    all_ids = [
        r["id"]
        for c in ("sources", "evidence", "metrics", "claims", "exhibits", "slides")
        for r in deck[c]
    ]
    ensure(
        len(ledger) == len(analyses) and not set(ledger).intersection(all_ids),
        "duplicate analysis ID",
    )
    evidence = {e["id"]: e for e in deck["evidence"]}
    claims = {c["id"]: c for c in deck["claims"]}
    exhibits = {e["id"]: e for e in deck["exhibits"]}
    for a in analyses:
        ensure(set(a["evidence_ids"]) <= evidence.keys(), "unknown operand evidence")
        ensure(
            set(a["operand_evidence"]) == set(a["operands"])
            and set(a["operand_evidence"].values()) <= set(a["evidence_ids"]),
            "each operand requires its source record",
        )
        if a["method"] == TRIAL:
            ensure(
                any(
                    evidence[e]["kind"] == "randomized-experiment"
                    and evidence[e].get("identification_method")
                    for e in a["evidence_ids"]
                ),
                "trial method requires documented randomized assignment",
            )
    for c in claims.values():
        ids = c.get("analysis_ids", [])
        for ident in ids:
            ensure(ident in ledger, "unknown analysis " + ident)
            ensure(
                set(ledger[ident]["analysis"]["evidence_ids"])
                <= set(c["evidence_ids"]),
                "claim missing operand evidence",
            )
        resolve(c["statement"], ledger, ids)
    seen = []
    for slide in deck["slides"]:
        linked = [claims[k] for k in slide["claim_ids"]]
        ids = {i for c in linked for i in c.get("analysis_ids", [])}
        ensure(
            slide["title"] == linked[0]["statement"],
            "governing claim and action title differ",
        )
        ensure(
            "composition" not in slide and not slide.get("qa_status") == "blocked",
            "unsupported or blocked quantitative slide",
        )
        for t in [
            slide["title"],
            slide["speaker_notes"],
            slide.get("context", ""),
            *slide["material_caveats"],
        ]:
            resolve(t, ledger, ids)
        rows = slide.get("claim_rows", [])
        for row in rows:
            resolve(row["heading"], ledger, ids)
        ensure(
            slide["layout"] == ("L04" if slide["exhibit_ids"] else "L02"),
            "unsupported quantitative slide layout",
        )
        if not slide["exhibit_ids"]:
            ensure(
                [r["claim_id"] for r in rows] == slide["claim_ids"][1:]
                and len(rows) >= 2,
                "display each supporting claim in order",
            )
            continue
        ensure(
            len(slide["exhibit_ids"]) == 1 and not rows and len(linked) == 1,
            "analytical exhibit requires one governing claim",
        )
        e = exhibits[slide["exhibit_ids"][0]]
        ch = e["chart"]
        ident = ch.get("analysis_id")
        ensure(
            ident in ids and linked[0]["id"] in e["claim_ids"],
            "exhibit missing its claim or calculation",
        )
        a = ledger[ident]["analysis"]
        ensure(
            a["limitation"] in slide["material_caveats"],
            "missing visible method limitation",
        )
        if ch["type"] == "interval":
            ensure(a["method"] == TRIAL, "interval requires trial method")
            ensure(
                (ident, "se") in TOKEN.findall(slide["speaker_notes"]),
                "interval notes must bind its SE",
            )
            lo, hi = map(D, ch["axis_pp"])
            points = [
                D(ledger[ident]["values"][k]["raw"])
                for k in ("lower", "upper", "threshold")
            ] + [D(0)]
            ensure(
                lo < min(points) and hi > max(points),
                "axis clips interval or reference",
            )
            seen.append((ident, "interval"))
        else:
            ensure(
                ch["type"] == "sensitivity"
                and a["method"] != "independent-proportions-wald95",
                "invalid sensitivity method",
            )
            ensure(
                slide.get("section", "main") == ch["placement"],
                "incorrect scenario placement",
            )
            seen.append((ident, ch["placement"]))
    expected = [
        (ident, place)
        for ident, r in ledger.items()
        for place in (
            {"interval"}
            if r["analysis"]["method"] == TRIAL
            else {c["placement"] for c in r["scenarios"]} - {"excluded"}
        )
    ]
    ensure(
        sorted(seen) == sorted(expected),
        "missing or repeated required exhibit placement",
    )
    return ledger
