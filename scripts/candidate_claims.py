"""Ingest a frozen draft, diagnose claims and run at most one correction pass."""

import argparse
from copy import deepcopy
from decimal import Decimal, DecimalException, ROUND_HALF_UP
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from jsonschema import ValidationError
from claim_contract import LOCATIONS, context, inference
from quantitative import TRIAL, ensure, key
from validate_deck import parse_json, read_json

FIELDS = {"ref", "text", "location", "evidence"}
NUMBER = r"[+−-]?\d[\d,]*(?:\.\d+)?"
BIND = re.compile(r"\{\{([^{}]+)\}\}")
NUMERIC_TEXT = re.compile(
    r"(?P<currency>USD )?(?P<number>[+−-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)"
    r"(?P<scale> pp|%| percentage points| per request| per user)?"
)
INCORRECT = "contradictory"


def dec(s):
    return Decimal(s.replace("−", "-").replace(",", ""))


def unit_matches(match, expected):
    """A bare typed number inherits its field unit. An explicit unit must agree."""
    if match["currency"]:
        denominator = next(
            (s for s in (" per request", " per user") if expected.endswith(s)), None
        )
        return expected.startswith("USD ") and match["scale"] == denominator
    if match["scale"] == "%":
        return expected.endswith("%")
    if match["scale"]:
        return match["scale"] in (" pp", " percentage points") and expected.endswith(
            " pp"
        )
    return True


def raw_number(ctx, ref):
    ident, field = ref.split(".")
    return Decimal(ctx["ledger"][ident]["values"][field]["raw"])


def to_claim(path, text, loc, refs, ref=None):
    return dict(id=path, original=text, text=text, location=loc, evidence=refs, ref=ref)


def trial_for(refs, ctx):
    possible = [
        k
        for k, v in ctx["ledger"].items()
        if v["analysis"]["method"] == TRIAL
        and set(refs).intersection(ctx["requirements"][k + ".effect"]["evidence"])
    ]
    return possible[0] if len(possible) == 1 else None


def financial_row(c, ctx):
    """Credit explicit lift/loss coordinates. Never match a cell by its dollar amount alone."""
    lift = re.match(rf"^({NUMBER})(?:-point| points?| pp)", c.get("label", ""), re.I)
    if not lift or "{{" in c["text"]:
        return [], []
    finance = [
        (a, r)
        for a, r in ctx["ledger"].items()
        if r["scenarios"]
        and set(c["evidence"]).intersection(ctx["analysis_sources"][a])
    ]
    if len(finance) != 1:
        return [], []
    ident, record = finance[0]
    text = c["text"].replace("−", "-").replace("$", "").replace("USD", "").strip()
    money = r"([+-]?\d[\d,]*(?:\.\d+)?k?)"

    def amount(token):
        return dec(token.rstrip("k")) * (1000 if token.endswith("k") else 1)

    pairs = [
        (amount(m[1]), amount(m[2]) if m[2].lower() != "zero" else 0)
        for m in re.finditer(
            money
            + r"\s*(?:net )?at\s+(zero|[0-9][0-9,]*k?)\s+(?:rework |refund )?loss",
            text,
            re.I,
        )
    ]
    matrix = re.search(
        r"((?:[+-]?[\d,]+k?\s*/\s*)+[+-]?[\d,]+k?)\s*(?:net )?at\s+((?:[\d,]+k?\s*/\s*)+[\d,]+k?)",
        text,
        re.I,
    )
    if matrix:
        nets, losses = (
            [amount(v.strip()) for v in group.split("/")] for group in matrix.groups()
        )
        if len(nets) == len(losses):
            pairs = list(zip(nets, losses))
    if re.fullmatch(
        r"Losses?\s+"
        + money
        + r":\s*"
        + money
        + r"(?:;\s*"
        + money
        + r":\s*"
        + money
        + r")*\.?",
        text,
        re.I,
    ):
        pairs = [
            (amount(net), amount(loss))
            for loss, net in re.findall(money + r":\s*" + money, text)
        ]
    ok = []
    issues = []
    for net, loss in pairs:
        ref = ident + ".lift_" + key(dec(lift[1])) + "_loss_" + key(loss)
        if ref not in ctx["requirements"]:
            issues.append(["unsupported", "unknown_scenario", ref])
        elif net != Decimal(record["values"][ref.split(".")[1]]["raw"]):
            issues.append([INCORRECT, "scenario_value", ref])
        else:
            ok.append(ref)
    return ok, issues


def diagnose_prose(c, ctx):
    """Recognize limited numerical constructions. Remaining prose always needs review."""
    text = c["text"]
    matches, issues = financial_row(c, ctx)
    specs = ctx["requirements"]
    for m in BIND.finditer(text):
        name = m[1]
        short = name.removeprefix("analysis.")
        if short not in specs:
            issues.append(["unsupported", "unknown_reference", name])
            continue
        matches.append(short)
        if name != short:
            issues.append(["ambiguous", "reference_syntax", name])
    ident = trial_for(c["evidence"], ctx)
    if ident:
        vals = ctx["ledger"][ident]["values"]

        def number(field, span):
            ref = ident + "." + field
            observed = dec(span)
            v = Decimal(vals[field]["raw"]).quantize(
                Decimal(1).scaleb(observed.as_tuple().exponent), rounding=ROUND_HALF_UP
            )
            if v != observed:
                issues.append([INCORRECT, "numeric_value", ref])
            else:
                matches.append(ref)

        label = c.get("label", "").lower()
        counts = re.findall(r"(\d[\d,]*)\s*(?:/|of)\s*(\d[\d,]*)", text)
        arm = None
        if re.search(r"current|control|^staffed", label):
            arm = "control"
        if re.search(r"treatment|new screen|revised|self-service", label):
            arm = "treatment"
        if len(counts) == 1 and arm:
            number(arm + "_count", counts[0][0])
            number(arm + "_n", counts[0][1])
        # Ordered pairs require an explicit current/new arm label in that order.
        if len(counts) == 2 and re.search(r"current.*(?:new|revis)", text, re.I):
            for arm, pair in zip(("control", "treatment"), counts):
                number(arm + "_count", pair[0])
                number(arm + "_n", pair[1])
        if re.search(r"95% (?:interval|ci)", label):
            scan = label + " " + text
        else:
            scan = text
        for m in re.finditer(
            rf"(?:95%\s*(?:CI|interval)|interval|CI)\s*(?:about|from|of|is|:|approximately)?\s*({NUMBER})\s*(?:pp\s*)?(?:to|and)\s*({NUMBER})",
            scan,
            re.I,
        ):
            number("lower", m[1])
            number("upper", m[2])
        for m in re.finditer(
            rf"(?:standard error|\bSE)\s*(?:is|of|:|=)?\s*({NUMBER})\s*(?:pp|percentage points)",
            text,
            re.I,
        ):
            number("se", m[1])
        if c.get("label", "").casefold() == "standard error":
            m = re.match(rf"({NUMBER})\s*(?:pp|percentage points)", text, re.I)
            if m:
                number("se", m[1])
        for m in re.finditer(
            rf"(?:estimates? (?:a |an )?|(?:increased|rose) (?:by )?)({NUMBER})[- ](?:point|percentage point)",
            text,
            re.I,
        ):
            number("effect", m[1])
        if re.search(r"\b95% (?:confidence |two-sided )?(?:interval|CI)\b", scan, re.I):
            matches.append(ident + ".confidence")
        relation = ctx["requirements"][ident + ".interval_vs_threshold"]["value"]
        for m in re.finditer(
            r"\binterval (?:is|lies|falls|remains) (?:(?:above|below) zero (?:but|and) )?(?:entirely )?(above|below) (?:the |a |an )?(?!zero\b)[^.;,]{0,58}?(?:threshold|trigger)",
            text,
            re.I,
        ):
            if m[1].lower() != relation:
                issues.append(
                    [
                        INCORRECT,
                        "threshold_interpretation",
                        ident + ".interval_vs_threshold",
                    ]
                )
        for m in re.finditer(
            r"\b(?:proves?|establish(?:es)?|demonstrates?) equivalence\b", text, re.I
        ):
            if not re.search(
                r"\b(?:not|never|cannot|cannot by itself)\s+$", text[: m.start()], re.I
            ):
                issues.append(["unsupported", "equivalence_claim", ident])
    return list(dict.fromkeys(matches)), issues


def ingest(draft):
    claims = []
    if isinstance(draft, dict):
        ensure(
            set(draft) == {"claims"} and isinstance(draft["claims"], list),
            "invalid typed envelope",
        )
        for i, item in enumerate(draft["claims"]):
            ensure(
                isinstance(item, dict)
                and set(item) == FIELDS
                and isinstance(item["ref"], str)
                and item["ref"],
                "invalid typed claim",
            )
            claims.append(
                to_claim(
                    f"/claims/{i}",
                    item["text"],
                    item["location"],
                    item["evidence"],
                    item["ref"],
                )
            )
    elif isinstance(draft, list):
        for i, page in enumerate(draft):
            ensure(
                isinstance(page, dict)
                and set(page)
                == {"title", "context", "rows", "source", "notes", "exhibit"},
                "unsupported legacy page structure",
            )
            base = f"/{i}"
            refs = page["source"]
            for field in ("title", "context", "notes", "exhibit"):
                claims.append(
                    to_claim(
                        base + "/" + field,
                        page[field],
                        "notes" if field == "notes" else "main",
                        refs,
                    )
                )
            ensure(isinstance(page["rows"], list), "invalid rows")
            for j, row in enumerate(page["rows"]):
                ensure(
                    isinstance(row, list)
                    and len(row) == 2
                    and all(isinstance(x, str) for x in row),
                    "invalid row",
                )
                for col, value in enumerate(row):
                    c = to_claim(f"{base}/rows/{j}/{col}", value, "exhibit", refs)
                    if col:
                        c["label"] = row[0]
                    claims.append(c)
    else:
        raise ValueError("expected a legacy slide array or typed claims")
    ensure(0 < len(claims) <= 4000, "empty draft or excessive claim count")
    for c in claims:
        ensure(
            isinstance(c["text"], str)
            and 0 < len(c["text"]) <= 16000
            and c["location"] in LOCATIONS,
            "invalid claim text or location",
        )
        ensure(
            isinstance(c["evidence"], list)
            and all(isinstance(e, str) for e in c["evidence"]),
            "invalid evidence list",
        )
    return claims


def assess(claims, ctx):
    specs = ctx["requirements"]
    covered = set()
    findings = []
    items = []
    for c in claims:
        ref = c["ref"]
        txt = c["text"]
        matched = []
        issues = []
        if not c["evidence"] or not set(c["evidence"]) <= ctx["passages"].keys():
            issues.append(["unsupported", "unknown_source", ",".join(c["evidence"])])
        if ref is None:
            matched, raw_issues = diagnose_prose(c, ctx)
            issues.extend(raw_issues)
            exact = [
                k
                for k, v in specs.items()
                if v["kind"] == "qualifier" and txt == v["value"]
            ]
            if exact:
                matched.extend(exact)
            else:
                issues.append(["requires_semantic_review", "unmapped_prose", ""])
        elif ref not in specs:
            issues.append(["unsupported", "unknown_reference", ref])
        else:
            req = specs[ref]
            if req["kind"] in ("qualifier", "interpretation"):
                if txt != req["value"]:
                    issues.append(
                        [
                            (
                                INCORRECT
                                if req["kind"] == "interpretation"
                                else "requires_semantic_review"
                            ),
                            req["kind"] + "_mismatch",
                            ref,
                        ]
                    )
                else:
                    matched = [ref]
            elif txt in (req["value"], "{{" + ref + "}}"):
                matched = [ref]
            elif txt == "{{analysis." + ref + "}}":
                issues.append(["ambiguous", "reference_syntax", ref])
            elif m := NUMERIC_TEXT.fullmatch(txt):
                if not unit_matches(m, req["value"]):
                    issues.append(["ambiguous", "unit_mismatch", ref])
                else:
                    number = dec(m["number"])
                    if (
                        raw_number(ctx, ref).quantize(
                            Decimal(1).scaleb(number.as_tuple().exponent),
                            rounding=ROUND_HALF_UP,
                        )
                        == number
                    ):
                        issues.append(["ambiguous", "numeric_format", ref])
                    else:
                        issues.append([INCORRECT, "numeric_value", ref])
            else:
                issues.append(["ambiguous", "unmapped_numeric_text", ref])
        for k in matched:
            req = specs[k]
            if not set(req["evidence"]) <= set(c["evidence"]):
                issues.append(["unsupported", "insufficient_evidence", k])
            elif c["location"] not in req["locations"]:
                issues.append(["missing", "wrong_location", k])
            elif set(c["evidence"]) <= ctx["passages"].keys():
                covered.add(k)
        for state, code, key in issues:
            findings.append(dict(claim=c["id"], status=state, code=code, ref=key))
        items.append(
            dict(
                c,
                status=issues[0][0] if issues else "verified",
                detected=[v[1] for v in issues],
                calculation_refs=[k for k in matched if not k.startswith("policy.")],
            )
        )
    missing = [k for k in specs if k not in covered]
    findings.extend(
        dict(claim=None, status="missing", code="required_coverage", ref=k)
        for k in missing
    )
    return dict(
        claims=items,
        missing=missing,
        defects=findings,
        status="review_required" if findings else "verified",
    )


def evaluate(draft, ctx, correct=True):
    claims = ingest(draft)
    initial = assess(claims, ctx)
    changes = []
    stops = []
    updated = deepcopy(claims)
    specs = ctx["requirements"]
    if correct and initial["defects"]:
        for c in updated:
            old = c["text"]
            ref = c["ref"]
            value = old
            if (
                ref
                and ref.endswith("_USD")
                and specs.get(ref[:-4], {}).get("kind") == "scenario"
            ):
                changes.append(
                    dict(
                        claim=c["id"],
                        ref=ref[:-4],
                        action="normalize_reference",
                        before=ref,
                        after=ref[:-4],
                    )
                )
                c["ref"] = ref = ref[:-4]
            if ref is None:
                value = BIND.sub(
                    lambda m: (
                        "{{" + m[1][9:] + "}}"
                        if m[1].startswith("analysis.") and m[1][9:] in specs
                        else m[0]
                    ),
                    old,
                )
            elif (
                ref in specs
                and specs[ref]["kind"] in ("quantity", "scenario")
                and (
                    (m := NUMERIC_TEXT.fullmatch(old))
                    and unit_matches(m, specs[ref]["value"])
                    or old == "{{analysis." + ref + "}}"
                )
            ):
                value = specs[ref]["value"]
                if m and old != value:
                    before = dec(m["number"])
                    after = raw_number(ctx, ref)
                    if ref.endswith(("_n", "_count")) and before != after:
                        stops.append(
                            dict(
                                claim=c["id"],
                                status="requires_semantic_review",
                                code="population_changed",
                                ref=ref,
                            )
                        )
                    if ref.endswith((".threshold", ".confidence")) and before != after:
                        stops.append(
                            dict(
                                claim=c["id"],
                                status="requires_semantic_review",
                                code="decision_rule_changed",
                                ref=ref,
                            )
                        )
                    if (before > 0) != (after > 0) or (before < 0) != (after < 0):
                        stops.append(
                            dict(
                                claim=c["id"],
                                status="requires_semantic_review",
                                code="direction_changed",
                                ref=ref,
                            )
                        )
                    if ref.rsplit(".", 1)[-1] in ("effect", "lower", "upper"):
                        cut = Decimal(
                            ctx["ledger"][ref.split(".")[0]]["values"]["threshold"][
                                "raw"
                            ]
                        )
                        if (before >= cut) != (after >= cut) or (before > cut) != (
                            after > cut
                        ):
                            stops.append(
                                dict(
                                    claim=c["id"],
                                    status="requires_semantic_review",
                                    code="threshold_attainment_changed",
                                    ref=ref,
                                )
                            )
            if old != value:
                changes.append(
                    dict(
                        claim=c["id"],
                        ref=ref,
                        action="replace",
                        before=old,
                        after=value,
                    )
                )
                c["text"] = value
        remaining = assess(updated, ctx)
        for ref in remaining["missing"]:
            req = specs[ref]
            if req["kind"] == "qualifier":
                continue
            claim = to_claim(
                "supplement/" + ref,
                req["value"],
                req["locations"][0],
                req["evidence"],
                ref,
            )
            if req["kind"] == "scenario":
                ident, field = ref.split(".")
                if Decimal(ctx["ledger"][ident]["values"][field]["raw"]) <= 0:
                    stops.append(
                        dict(
                            claim=claim["id"],
                            status="requires_semantic_review",
                            code="material_downside_added",
                            ref=ref,
                        )
                    )
            updated.append(claim)
            changes.append(
                dict(
                    claim=claim["id"],
                    ref=ref,
                    action="supply",
                    before=None,
                    after=claim["text"],
                )
            )
        final = assess(updated, ctx)
        if stops:
            final["defects"].extend(stops)
            final["status"] = "review_required"
            by_id = {c["id"]: c for c in final["claims"]}
            for stop in stops:
                item = by_id[stop["claim"]]
                item["status"] = stop["status"]
                item["detected"].append(stop["code"])
    else:
        final = initial
    # The corrective action is attached to every finding even when automation must stop.
    for stage in (initial, final):
        for defect in stage["defects"]:
            k = defect["ref"]
            if (
                defect["code"] == "required_coverage"
                and specs[k]["kind"] != "qualifier"
            ):
                action = "supply canonical value at required location"
            elif defect["code"] in (
                "reference_syntax",
                "numeric_value",
                "numeric_format",
            ):
                action = "reconcile the typed operand or reference and revalidate"
            else:
                action = (
                    "review the original assertion and cited passage before release"
                )
            defect["requirement"] = action
    return dict(
        version=1,
        source_sha256=ctx["packet_sha256"],
        requirements=specs,
        inferences={
            ident: inference(r["values"])
            for ident, r in ctx["ledger"].items()
            if r["analysis"]["method"] == TRIAL
        },
        exclusions=ctx["exclusions"],
        first=initial,
        changes=changes,
        attempts=int(bool(correct and initial["defects"])),
        final=final,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("draft", "packet", "review", "policy"):
        p.add_argument(k, type=Path)
    p.add_argument("--inspect-only", action="store_true")
    args = p.parse_args()
    try:
        ctx = context(
            args.packet.read_bytes(), read_json(args.review), read_json(args.policy)
        )
        raw = args.draft.read_bytes()
        result = evaluate(parse_json(raw.decode("utf-8")), ctx, not args.inspect_only)
        result["draft_sha256"] = sha256(raw).hexdigest()
    except (
        ValueError,
        KeyError,
        TypeError,
        OSError,
        DecimalException,
        ValidationError,
    ) as exc:
        result = {"version": 1, "final": {"status": "rejected"}, "error": str(exc)}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return {"verified": 0, "review_required": 2, "rejected": 3}[
        result["final"]["status"]
    ]


if __name__ == "__main__":
    sys.exit(main())
