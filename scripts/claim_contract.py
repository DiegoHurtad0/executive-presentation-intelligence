"""Artifact-independent materiality and interpretation for a reviewed research packet."""

from decimal import Decimal
from hashlib import sha256
import re

from jsonschema import Draft202012Validator
from quantitative import TRIAL, compute, ensure
from validate_deck import SCHEMA_PATH, read_json
from verified_records import verify_records

VISIBLE = ["main", "exhibit"]
DETAIL = ["notes", "appendix", "exhibit", "main"]
LOCATIONS = {"main", "exhibit", "notes", "appendix", "register"}


def interval_relation(lower, upper, target):
    """Describe the whole closed interval, including contact at either endpoint."""
    if lower > upper:
        raise ValueError("reversed interval")
    if lower == upper == target:
        return "equal"
    if lower == target:
        return "touches_lower"
    if upper == target:
        return "touches_upper"
    if lower > target:
        return "above"
    if upper < target:
        return "below"
    return "crosses"


def inference(values):
    lo, hi, point, cut = (
        Decimal(values[k]["raw"]) for k in ("lower", "upper", "effect", "threshold")
    )
    return dict(
        interval_vs_threshold=interval_relation(lo, hi, cut),
        interval_vs_zero=interval_relation(lo, hi, 0),
        point_reaches_threshold=point >= cut,
        interval_supports_at_least_threshold=lo >= cut,
        interval_supports_strictly_above_threshold=lo > cut,
        inconclusive_for_direction=lo <= 0 <= hi,
        inconclusive_for_at_least_threshold=lo < cut <= hi,
    )


def context(packet, review, policy):
    """Use explicitly supplied source bytes and reviewed inputs. Never follow packet links."""
    ensure(sha256(packet).hexdigest() == review["packet_sha256"], "wrong source packet")
    parts = re.split(r"^## (R\d+) · [^\n]+\n", packet.decode(), flags=re.M)
    passages = {k: v.strip() for k, v in zip(parts[1::2], parts[2::2])}
    ensure(
        len(parts[1::2]) == len(passages)
        and set(passages) == set(review["evidence"].values()),
        "incomplete or duplicate source register",
    )
    evidence = [
        dict(id=k, locator=loc, summary=passages[loc])
        for k, loc in review["evidence"].items()
    ]
    schema = read_json(SCHEMA_PATH)
    validator = Draft202012Validator(
        {"$ref": "#/$defs/quantitativeAnalysis", "$defs": schema["$defs"]}
    )
    ledger = {}
    for ident, a in review["analyses"].items():
        validator.validate(a)
        ensure(
            ident == a["id"]
            and set(a["operand_evidence"]) == set(a["operands"])
            and set(a["operand_evidence"].values())
            <= set(a["evidence_ids"])
            <= review["evidence"].keys(),
            "invalid operand provenance",
        )
        ledger[ident] = compute(a)
    verify_records([review["source"]], evidence, ledger, review, packet)
    specs = {}
    exclusions = []
    for ident, record in ledger.items():
        a = record["analysis"]
        locators = [review["evidence"][k] for k in a["evidence_ids"]]
        if a["method"] == TRIAL:
            for field in (
                "effect",
                "lower",
                "upper",
                "threshold",
                "se",
                "confidence",
                "control_n",
                "treatment_n",
                "control_count",
                "treatment_count",
            ):
                locations = (
                    VISIBLE
                    if field in ("effect", "lower", "upper", "threshold")
                    else DETAIL
                )
                specs[ident + "." + field] = dict(
                    kind="quantity",
                    locations=locations,
                    evidence=locators,
                    value=record["values"][field]["display"],
                )
            for field, value in inference(record["values"]).items():
                if field in ("interval_vs_zero", "interval_vs_threshold"):
                    specs[ident + "." + field] = dict(
                        kind="interpretation",
                        locations=VISIBLE,
                        evidence=locators,
                        value=value,
                    )
        else:
            for cell in record["scenarios"]:
                placement = cell["placement"]
                if placement == "excluded":
                    row = next(
                        row
                        for row in a["coverage"]
                        if Decimal(row["lift_pp"]) == Decimal(cell["lift_pp"])
                    )
                    exclusions.append(
                        dict(
                            ref=ident + "." + cell["id"],
                            evidence=locators,
                            reason=row["reason"],
                            location="register",
                        )
                    )
                    continue
                locs = VISIBLE if placement == "main" else ["appendix", *VISIBLE]
                specs[ident + "." + cell["id"]] = dict(
                    kind="scenario",
                    locations=locs,
                    evidence=locators,
                    value=record["values"][cell["id"]]["display"],
                )
    for item in policy.get("quantities", []):
        ident, field = item["ref"].split(".")
        record = ledger[ident]
        evidence = set(item["evidence"])
        required_sources = {
            review["evidence"][e] for e in record["analysis"]["evidence_ids"]
        }
        ensure(
            item["ref"] not in specs
            and required_sources <= evidence <= passages.keys()
            and item["locations"]
            and set(item["locations"]) <= LOCATIONS,
            "invalid dossier-specific quantity requirement",
        )
        specs[item["ref"]] = dict(
            kind="quantity",
            locations=item["locations"],
            evidence=item["evidence"],
            value=record["values"][field]["display"],
        )
    sentences = {k: set(re.split(r"(?<=[.!?])\s+", v)) for k, v in passages.items()}
    for item in policy["qualifiers"]:
        ref = "policy." + item["id"]
        ensure(
            ref not in specs and item["text"] in sentences[item["evidence"]],
            "untraceable approved qualifier",
        )
        ensure(
            item["locations"] and set(item["locations"]) <= LOCATIONS,
            "invalid qualifier locations",
        )
        specs[ref] = dict(
            kind="qualifier",
            value=item["text"],
            locations=item["locations"],
            evidence=[item["evidence"]],
        )
    for entry in policy.get("exclusions", []):
        ensure(
            entry["reason"] and entry["reason"] in sentences[entry["evidence"]],
            "untraceable evidence exclusion",
        )
        exclusions.append(
            dict(
                ref=entry["id"],
                evidence=[entry["evidence"]],
                reason=entry["reason"],
                location="register",
            )
        )
    return dict(
        source=review["source"],
        packet_sha256=review["packet_sha256"],
        passages=passages,
        ledger=ledger,
        analysis_sources={
            k: [review["evidence"][e] for e in v["analysis"]["evidence_ids"]]
            for k, v in ledger.items()
        },
        requirements=specs,
        exclusions=exclusions,
    )
