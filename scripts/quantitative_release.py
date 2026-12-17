"""Compile and audit a quantitative v1 manifest against a separately reviewed source extraction."""

import argparse
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from analytical_layout import compose_pages, interval_plot, validate_fit
from quantitative import ensure, inspect, resolve
from verified_records import verify_records, interval_interpretation
from validate_deck import ROOT, read_json, validate_deck


def reviewed_copy_hash(deck):
    fields = ("metadata", "decision", "storyline", "claims", "exhibits", "slides")
    payload = json.dumps(
        {k: deck[k] for k in fields},
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return sha256(payload.encode()).hexdigest()


def verify_inputs(deck, ledger, review, packet):
    ensure(
        reviewed_copy_hash(deck) == review["copy_sha256"],
        "reviewed copy or binding changed",
    )
    verify_records(deck["sources"], deck["evidence"], ledger, review, packet)


def prepare(deck, review, packet):
    errors = validate_deck(deck)
    ensure(not errors, "\n".join(errors))
    ensure(deck.get("analyses"), "expected a quantitative manifest")
    ledger = inspect(deck)
    verify_inputs(deck, ledger, review, packet)
    claims = {c["id"]: c for c in deck["claims"]}
    exhibits = {e["id"]: e["chart"] for e in deck["exhibits"]}
    evidence = {e["id"]: e for e in deck["evidence"]}
    slides = {s["id"]: s for s in deck["slides"]}
    pages = []
    for sid in deck["storyline"]:
        s = slides[sid]
        linked = [claims[k] for k in s["claim_ids"]]
        ids = {i for c in linked for i in c.get("analysis_ids", [])}

        def bind(t):
            return resolve(t, ledger, ids)

        page = dict(
            title=bind(s["title"]),
            context=bind(s.get("context", "")),
            notes=bind(s["speaker_notes"]),
            takeaway=bind(" ".join(s["material_caveats"])),
            source=list(
                dict.fromkeys(
                    evidence[k]["locator"] for c in linked for k in c["evidence_ids"]
                )
            ),
            kind="rows",
            rows=[
                (bind(row["heading"]), bind(claims[row["claim_id"]]["statement"]))
                for row in s.get("claim_rows", [])
            ],
        )
        if s["exhibit_ids"]:
            chart = exhibits[s["exhibit_ids"][0]]
            result = ledger[chart["analysis_id"]]
            vals = result["values"]
            page["kind"] = chart["type"]
            if chart["type"] == "interval":
                low, high = map(float, chart["axis_pp"])
                threshold = float(vals["threshold"]["raw"])
                threshold_label = (
                    "Operating guardrail"
                    if result["analysis"]["threshold_role"] == "operating"
                    else "Business threshold"
                )
                relation = result["interpretation"]["interval_vs_threshold"]
                predicate = {
                    "above": "lies above",
                    "below": "lies below",
                    "includes": "includes",
                }[relation]
                page[
                    "notes"
                ] += f" The interval {predicate} the {threshold_label.lower()}."
                page.update(
                    plot=interval_plot(
                        *(float(vals[k]["raw"]) for k in ("lower", "effect", "upper")),
                        threshold,
                        low,
                        high,
                        threshold_label,
                    ),
                    threshold_pp=threshold,
                    threshold_label=threshold_label,
                    labels={k: v["display"] for k, v in vals.items()},
                )
            else:
                spec = result["analysis"]["operands"]
                losses = spec["losses_usd"]
                cells = [
                    c
                    for c in result["scenarios"]
                    if c["placement"] == chart["placement"]
                ]
                lookup = {
                    (Decimal(c["lift_pp"]), Decimal(c["loss_usd"])): vals[c["id"]][
                        "display"
                    ].removeprefix("USD ")
                    for c in cells
                }
                rows = [
                    ["Change in rate", *(f"USD {Decimal(v):,} loss" for v in losses)]
                ]
                for lift in dict.fromkeys(Decimal(c["lift_pp"]) for c in cells):
                    rows.append(
                        [
                            f"{lift:+g} pp" if lift else "0 pp",
                            *(lookup[lift, Decimal(v)] for v in losses),
                        ]
                    )
                page["matrix"] = dict(
                    box=[0.65, 2.15, 12.03, min(3.6, 0.9 * len(rows))],
                    widths=[3.03, *([9 / len(losses)] * len(losses))],
                    rows=rows,
                )
        pages.append(page)
    source = deck["sources"][0]
    label = ("Synthetic study  |  " if source["kind"] == "synthetic" else "") + source[
        "label"
    ]
    return compose_pages(pages, label), ledger


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--packet", type=Path, required=True)
    sub = parser.add_subparsers(dest="action", required=True)
    render = sub.add_parser("render")
    render.add_argument("out", type=Path)
    render.add_argument("--engine", choices=["python", "js"], required=True)
    render.add_argument("--font-dir", type=Path, required=True)
    audit = sub.add_parser("audit")
    audit.add_argument("pptx", type=Path)
    audit.add_argument("pdf", type=Path)
    args = parser.parse_args()
    fixture, ledger = prepare(
        read_json(args.manifest), read_json(args.ledger), args.packet.read_bytes()
    )
    if args.action == "audit":
        print(json.dumps(audit_release(fixture, ledger, args.pptx, args.pdf), indent=2))
        return
    write_presentation(fixture, ledger, args.out, args.engine, args.font_dir)


def audit_release(fixture, ledger, pptx, pdf):
    sys.path.insert(0, str(ROOT / "experiments/native"))
    from analytical_audit import check

    ensure(
        read_json(pptx.parent / "calculations.json") == ledger,
        "stale or modified calculation artifact",
    )
    return check(fixture, pptx, pdf)


def write_presentation(fixture, ledger, out, engine, font_dir=None, fonts=None):
    native = ROOT / "experiments/native"
    validate_fit(fixture, font_dir, fonts)
    ensure(not out.exists(), "output directory already exists")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        staging = Path(tmp) / "output"
        staging.mkdir()
        inp = Path(tmp) / "fixture.json"
        inp.write_text(json.dumps(fixture, ensure_ascii=False))
        cmd = (
            [sys.executable, str(native / "render_python.py")]
            if engine == "python"
            else ["node", str(native / "render_js.cjs")]
        )
        subprocess.run([*cmd, str(inp), str(staging / "presentation.pptx")], check=True)
        (staging / "calculations.json").write_text(
            json.dumps(ledger, indent=2, ensure_ascii=False) + "\n"
        )
        staging.rename(out)


if __name__ == "__main__":
    main()
