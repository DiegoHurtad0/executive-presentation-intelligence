"""Resolve only recognized model reference spellings for editorial review."""

import argparse
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
from quantitative import ensure, resolve
from quantitative_release import prepare
from validate_deck import read_json


def repair(slides, ledger):
    changes = []

    def visit(value, path):
        if isinstance(value, list):
            return [visit(v, f"{path}/{i}") for i, v in enumerate(value)]
        if isinstance(value, dict):
            return {k: visit(v, f"{path}/{k}") for k, v in value.items()}
        if not isinstance(value, str):
            return value

        def bind(match):
            body = match.group(1)
            if body.startswith("analysis.") and body.count(".") == 2:
                body = body[len("analysis.") :]
            canonical = "{{" + body + "}}"
            display = resolve(canonical, ledger, set(ledger))
            changes.append(
                dict(
                    path=path,
                    original=match.group(),
                    canonical=canonical,
                    display=display,
                )
            )
            return display

        result = re.sub(r"\{\{([^{}]+)\}\}", bind, value)
        ensure(
            "{" not in result and "}" not in result, "malformed reference at " + path
        )
        return result

    reviewed = visit(slides, "")
    return dict(status="draft for editorial review", bindings=changes, slides=reviewed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["checkout", "holdout"])
    parser.add_argument("answer", type=Path)
    args = parser.parse_args()
    folder = HERE.parent / args.case
    packet = (
        HERE.parents[1] / "checkout/source.md"
        if args.case == "checkout"
        else folder / "source.md"
    )
    _, ledger = prepare(
        read_json(folder / "manifest.json"),
        read_json(folder / "reviewed-inputs.json"),
        packet.read_bytes(),
    )
    print(
        json.dumps(repair(read_json(args.answer), ledger), indent=2, ensure_ascii=False)
    )
