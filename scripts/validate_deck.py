"""Validate a v1 manifest without resolving any user-supplied source locators."""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "assets/schemas/presentation-v1.schema.json"
COLLECTIONS = ("sources", "evidence", "metrics", "claims", "exhibits", "slides")


def read_json(path: Path) -> dict:
    return parse_json(path.read_text(encoding="utf-8"))


def parse_json(text):
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key {key!r}")
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError(f"invalid JSON constant {value!r}")

    return json.loads(text, object_pairs_hook=unique_keys,
                      parse_constant=reject_constant)


def calculate(spec: dict) -> Fraction:
    operation = spec["operation"]
    if operation in {"ratio-of-sums", "percentage-of-total"}:
        denominator = sum(map(Fraction, spec["denominators"]))
        if denominator <= 0:
            raise ValueError("ratio denominator must be positive")
        ratio = sum(map(Fraction, spec["numerators"])) / denominator
        if operation == "percentage-of-total":
            if not 0 <= ratio <= 1:
                raise ValueError("part must be between zero and total")
            return 100 * ratio
        return ratio
    operands = list(map(Fraction, spec["operands"]))
    if operation == "sum":
        return sum(operands)
    current, baseline = operands
    if operation == "difference":
        return current - baseline
    if any(not 0 <= rate <= 1 for rate in operands):
        raise ValueError("rate operands must be proportions between zero and one")
    scale = 100 if operation == "percentage-point-change" else 10000
    return (current - baseline) * scale


def round_half_up(value: Fraction, places: int) -> Fraction:
    scale = 10 ** places
    rounded = int(abs(value) * scale + Fraction(1, 2))
    return Fraction(rounded if value >= 0 else -rounded, scale)


def validate_deck(deck: dict) -> list[str]:
    schema_validator = Draft202012Validator(read_json(SCHEMA_PATH))
    errors = [
        f"{error.json_path}: {error.message}"
        for error in sorted(schema_validator.iter_errors(deck), key=lambda item: item.json_path)
    ]
    if errors:
        return errors

    index = {}
    seen = set()
    for collection in COLLECTIONS:
        records = index[collection] = {}
        for record in deck[collection]:
            key = record["id"]
            if key in seen:
                errors.append(f"{collection}: duplicate ID {key}")
            seen.add(key)
            records[key] = record
    if errors:
        return errors

    def resolve(owner, ids, collection):
        result = []
        for key in ids:
            record = index[collection].get(key)
            if record is None:
                errors.append(f"{owner}: unknown {collection} ID {key}")
            else:
                result.append(record)
        return result

    if set(deck["storyline"]) != index["slides"].keys():
        errors.append("storyline must list every slide exactly once")

    for evidence in deck["evidence"]:
        resolve(evidence["id"], [evidence["source_id"]], "sources")

    for metric in deck["metrics"]:
        key = metric["id"]
        resolve(key, metric["evidence_ids"], "evidence")
        try:
            actual = round_half_up(calculate(metric["calculation"]), metric["precision"])
            if Fraction(metric["value"]) != actual:
                errors.append(f"{key}: arithmetic mismatch (expected {actual}, got {metric['value']})")
            if len(metric["value"].partition(".")[2]) > metric["precision"]:
                errors.append(f"{key}: value exceeds declared precision")
            expected_unit = {
                "percentage-point-change": "pp", "basis-point-change": "bp", "percentage-of-total": "%"
            }.get(metric["calculation"]["operation"])
            if expected_unit and metric["unit"] != expected_unit:
                errors.append(f"{key}: operation requires unit {expected_unit}")
        except ValueError as exc:
            errors.append(f"{key}: {exc}")

    synthetic_claims = set()
    for claim in deck["claims"]:
        key = claim["id"]
        evidence = resolve(key, claim["evidence_ids"], "evidence")
        for metric in resolve(key, claim["metric_ids"], "metrics"):
            if not set(metric["evidence_ids"]).issubset(claim["evidence_ids"]):
                errors.append(f"{key}: missing evidence for metric {metric['id']}")
        sources = [index["sources"].get(item["source_id"]) for item in evidence]
        if any(source and source["kind"] == "synthetic" for source in sources):
            synthetic_claims.add(key)
        if claim["causal_status"] == "identified-effect":
            study = any(
                item["kind"] in {"randomized-experiment", "quasi-experiment"}
                and item.get("identification_method")
                and index["sources"].get(item["source_id"], {}).get("kind") == "observed"
                for item in evidence
            )
            if not study or claim["epistemic_status"] != "finding":
                errors.append(f"{key}: identified effect requires a finding and observed evidence with an identification method")

    for exhibit in deck["exhibits"]:
        key = exhibit["id"]
        claims = resolve(key, exhibit["claim_ids"], "claims")
        allowed_metrics = {metric for claim in claims for metric in claim["metric_ids"]}
        chart = exhibit["chart"]
        if chart["type"] != "horizontal-bar":
            if not deck.get("analyses"):
                errors.append(f"{key}: analytical exhibit requires analyses")
            continue
        labels = [point["label"].strip().casefold() for point in chart["points"]]
        if len(labels) != len(set(labels)):
            errors.append(f"{key}: chart category labels must be unique")
        if ("reference_value" in chart) != ("reference_label" in chart):
            errors.append(f"{key}: chart reference requires both a value and label")
        for point in chart["points"]:
            for metric in resolve(key, [point["metric_id"]], "metrics"):
                if metric["id"] not in allowed_metrics:
                    errors.append(f"{key}: metric {metric['id']} is absent from exhibit claims")
                if metric["unit"] != chart["unit"]:
                    errors.append(f"{key}: metric {metric['id']} does not use chart unit {chart['unit']}")

    for slide in deck["slides"]:
        key = slide["id"]
        resolve(key, slide["claim_ids"], "claims")
        if composition := slide.get("composition"):
            title_id = composition["title_claim_id"]
            ids = [title_id, *(section["claim_id"] for section in composition["sections"])]
            if slide["layout"] not in {"L01", "L03"} or slide["exhibit_ids"]:
                errors.append(f"{key}: two-section composition requires L01 or L03 without exhibits")
            if slide["layout"] == "L01" and deck["decision"]["purpose"] == "inform":
                errors.append(f"{key}: recommendation layout requires a decision or approval contract")
            elif slide["layout"] == "L01":
                decision = deck["decision"]
                statements = [index["claims"].get(i, {}).get("statement") for i in ids]
                if statements != [decision["recommendation"], decision["ask"], decision["next_gate"]]:
                    errors.append(f"{key}: L01 claims must display the recommendation, ask and next gate in order")
            if len(set(ids)) != len(ids) or set(ids) != set(slide["claim_ids"]):
                errors.append(f"{key}: composition must display each slide claim exactly once")
            if index["claims"].get(title_id, {}).get("statement") != slide["title"]:
                errors.append(f"{key}: action title differs from governing claim")
        for exhibit in resolve(key, slide["exhibit_ids"], "exhibits"):
            if not set(exhibit["claim_ids"]).issubset(slide["claim_ids"]):
                errors.append(f"{key}: missing claims for exhibit {exhibit['id']}")
        if synthetic_claims.intersection(slide["claim_ids"]):
            if slide.get("disclosure") != "synthetic":
                errors.append(f"{key}: synthetic evidence requires disclosure 'synthetic'")
    if not errors and deck.get("analyses"):
        from quantitative import inspect
        try:
            inspect(deck)
        except ValueError as exc:
            errors.append(str(exc))
    elif not deck.get("analyses") and (any(c.get("analysis_ids") for c in deck["claims"]) or any("claim_rows" in s for s in deck["slides"])):
        errors.append("claim references an absent analysis")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        errors = validate_deck(read_json(args.manifest))
    except (ValueError, OSError, RecursionError) as exc:
        errors = [str(exc)]
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"{args.manifest}: v1 manifest, evidence links and declared calculations passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
