"""Evaluate all frozen drafts; write detailed reports only when an output directory is supplied."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

from jsonschema import validate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from candidate_claims import evaluate
from claim_contract import context
from validate_deck import read_json


def source_files(case):
    folder = HERE / "depot" if case == "depot" else HERE.parent / "reliability" / case
    packet = (
        HERE.parent / "checkout/source.md"
        if case == "checkout"
        else folder / "source.md"
    )
    return packet, folder / "reviewed-inputs.json", HERE / "policies" / (case + ".json")


def source(case):
    packet, review, policy = source_files(case)
    return context(packet.read_bytes(), read_json(review), read_json(policy))


def cases():
    for c in ("checkout", "holdout", "depot"):
        base = (
            HERE / "depot"
            if c == "depot"
            else HERE.parent / "reliability/evaluation" / c
        )
        for f in sorted(base.glob("**/answer.txt")):
            yield c, str(f.parent.relative_to(base)), f


def report(case, path):
    result = evaluate(read_json(path), source(case))
    result["draft_sha256"] = sha256(path.read_bytes()).hexdigest()
    validate(result, read_json(ROOT / "assets/schemas/candidate-v1.schema.json"))
    return result


def summarize(result):
    return dict(
        draft_sha256=result["draft_sha256"],
        first=result["first"]["status"],
        final=result["final"]["status"],
        attempts=result["attempts"],
        corrections=dict(Counter(c["action"] for c in result["changes"])),
        correction_log=result["changes"],
        first_defects=dict(Counter(d["code"] for d in result["first"]["defects"])),
        absent_or_unmapped=result["first"]["missing"],
        final_defects=dict(Counter(d["code"] for d in result["final"]["defects"])),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reports", type=Path)
    args = p.parse_args()
    summary = {}
    for case, arm, path in cases():
        result = report(case, path)
        summary[case + "/" + arm] = summarize(result)
        if args.reports:
            directory = args.reports / case / arm
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "assessment.json").write_text(
                json.dumps(result, indent=2, ensure_ascii=False) + "\n"
            )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
