"""Generate the scoped three-format proof from a revalidated depot candidate."""

import argparse
from html import escape
from hashlib import sha256
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from evaluate import HERE, source
from candidate_claims import evaluate
from quantitative import ensure
from design_theme import theme, css
from validate_deck import parse_json


def material(draft):
    ctx = source("depot")
    result = evaluate(draft, ctx)
    ensure(
        result["final"]["status"] == "verified", "candidate has open release defects"
    )
    # Materialize only verified refs. No unreviewed draft text may reach a renderer.
    values = {
        c["ref"]: ctx["requirements"][c["ref"]]["value"]
        for c in result["final"]["claims"]
    }
    ensure(
        values.keys() == ctx["requirements"].keys(), "unexpected proof field inventory"
    )
    ledger = ctx["ledger"]
    trial = ledger["exchange"]
    finance = ledger["net"]
    ensure(
        values["exchange.interval_vs_zero"]
        == values["exchange.interval_vs_threshold"]
        == "below"
        and ctx["ledger"]["exchange"]["interpretation"]["effect_direction"]
        == "negative",
        "depot finding changed; reconsider the report narrative",
    )
    q = {
        k: values["policy." + k]
        for k in ("decision", "authority", "risk", "alternative", "gate", "scenario")
    }
    v = {k: item["display"] for k, item in trial["values"].items()}
    nums = {
        k: float(trial["values"][k]["raw"])
        for k in ("effect", "lower", "upper", "threshold")
    }
    lo, hi = (
        math.floor((min(nums.values()) - 1) / 2) * 2,
        math.ceil((max(nums.values()) + 1) / 2) * 2,
    )
    cells = finance["scenarios"]
    levels = finance["analysis"]["operands"]
    rows = [
        [cell["lift_pp"], cell["loss_usd"], values["net." + cell["id"]]]
        for cell in cells
    ]
    return dict(
        q=q,
        v=v,
        nums=nums,
        scale=[lo, hi],
        rows=rows,
        lifts=levels["lifts_pp"],
        losses=levels["losses_usd"],
        ledger=ledger,
        source=ctx["source"]["label"],
        passages=ctx["passages"],
        release_attempts=result["attempts"],
        interval=f'{v["confidence"]} interval from {v["lower"]} to {v["upper"]}.',
        conclusion=f'The interval lies below zero and the {v["threshold"]} investigation threshold.',
        units=f'{finance["values"]["eligible"]["display"]} eligible users per month · {finance["values"]["per_order"]["display"]} per additional exchange · {finance["values"]["fixed"]["display"]} fixed expense',
        method=f'Staffed booking: {v["control_count"]} / {v["control_n"]}. Self-service: {v["treatment_count"]} / {v["treatment_n"]}. Standard error {v["se"]}.',
        design=trial["analysis"]["population"]
        + ". "
        + trial["analysis"]["period"]
        + ". Independent assigned users, separate arm variances and fixed-horizon inference. No equivalence test was specified.",
    )


def matrix(b):
    rows = [["Change in completion", *(f"USD {int(x):,} loss" for x in b["losses"])]]
    for level in b["lifts"]:
        rows.append(
            [
                f"{int(level):+d} pp" if int(level) else "0 pp",
                *(
                    net.removeprefix("USD ")
                    for lift, loss, net in b["rows"]
                    if lift == level
                ),
            ]
        )
    return rows


def slides(b):
    from analytical_layout import compose_pages, interval_plot

    q = b["q"]
    v = b["v"]
    n = b["nums"]
    pages = [
        dict(
            kind="rows",
            title=q["decision"].rstrip("."),
            context="Depot exchange trial · Operating committee decision",
            rows=[
                ("Authority", q["authority"]),
                ("Inventory exposure", q["risk"]),
                ("Before another test", q["gate"]),
            ],
            source=["R1", "R4"],
            notes=q["alternative"],
        ),
        dict(
            kind="interval",
            title=f'Completed exchanges fell by {v["effect"].lstrip("−")}',
            context=v["confidence"]
            + " interval · self-service minus staffed booking per assigned user",
            labels=v,
            plot=interval_plot(
                n["lower"],
                n["effect"],
                n["upper"],
                n["threshold"],
                *b["scale"],
                "Investigation threshold",
            ),
            threshold_pp=n["threshold"],
            threshold_label="Planning threshold",
            takeaway=b["conclusion"],
            source=["R2"],
            notes=b["method"] + " " + b["design"],
        ),
        dict(
            kind="sensitivity",
            title=f"At {int(b['lifts'][-1]):+d} pp, the highest loss leaves {b['rows'][-1][2]} per month",
            context=b["units"],
            matrix=dict(
                rows=matrix(b), box=[0.65, 2.15, 12.03, 3.6], widths=[3.03, 3, 3, 3]
            ),
            takeaway=q["scenario"],
            source=["R3"],
            notes="One month of incremental contribution relative to staffed booking. The negative-lift sensitivity is separate from the observed trial difference.",
        ),
        dict(
            kind="rows",
            title="Use completed exchanges to judge a new test",
            context="Measurement and operating gate",
            rows=[
                ("Assigned outcomes", b["method"]),
                ("Alternative explanation", q["alternative"]),
                ("Decision gate", q["gate"]),
            ],
            takeaway=q["risk"],
            source=["R2", "R4"],
            notes=b["design"] + " " + q["authority"],
        ),
    ]
    return compose_pages(pages, "Synthetic study  |  " + b["source"])


def chart_svg(b):
    n = b["nums"]
    lo, hi = b["scale"]
    v = b["v"]

    def x(k):
        return 40 + 520 * (k - lo) / (hi - lo)

    return f"""<svg viewBox="0 0 600 112" role="img" aria-label="{escape(b['interval']+' '+b['conclusion'])}">
    <line x1="{x(0)}" x2="{x(0)}" y1="12" y2="73" class="zero"/>
    <line x1="{x(n['threshold'])}" x2="{x(n['threshold'])}" y1="50" y2="78" class="threshold"/>
    <path d="M{x(n['lower'])},39 v14 m0,-7 H{x(n['upper'])} m0,-7 v14" class="interval"/>
    <circle cx="{x(n['effect'])}" cy="46" r="6" class="point"/>
    <text x="{x(n['lower'])}" y="23">{v['lower']}</text><text x="{x(n['upper'])}" y="23">{v['upper']}</text>
    <text x="{x(0)-5}" y="88" text-anchor="end">Zero</text><text x="{x(n['threshold'])}" y="104">Threshold</text></svg>"""


def dashboard(b, out):
    q = b["q"]
    v = b["v"]
    table = matrix(b)
    thead = "".join("<th scope='col'>" + escape(x) + "</th>" for x in table[0])
    body = "".join(
        "<tr><th scope='row'>"
        + r[0]
        + "</th>"
        + "".join(f"<td>{x}</td>" for x in r[1:])
        + "</tr>"
        for r in table[1:]
    )
    base = next(v for lift, loss, v in b["rows"] if lift == "0" and loss == "0")
    options = "".join(
        f'<option value="{i}"{" selected" if lev=="0" else ""}>{lev} pp</option>'
        for i, lev in enumerate(b["lifts"])
    )
    losses = "".join(
        f'<option value="{i}">USD {int(l):,}</option>'
        for i, l in enumerate(b["losses"])
    )
    evidence = "".join(
        f"<dt>{k}</dt><dd>{escape(t)}</dd>" for k, t in b["passages"].items()
    )
    styles = (HERE / "dashboard.css").read_text()
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Depot exchange review</title><style>{css(theme())}{styles}</style><main>
<header><p>Depot exchange trial · Synthetic operating review</p><h1>{q['decision']}</h1><p>{q['authority']} {q['gate']}</p><small>Decision record · R1, R4</small></header>
<div class="columns"><section><h2>Completed exchanges</h2><p>Self-service minus staffed booking per assigned user</p>
<p class="measure">{v['effect']}</p><p>{b['interval']}</p>{chart_svg(b)}<p>{b['conclusion']}</p>
<p class="risk">{q['risk']}</p><small>Assignment ledger and analysis charter · R2, R4</small></section>
<section><h2>Monthly contribution</h2><p>{b['units']}</p>
<div class="controls"><label>Completion change<select id="lift">{options}</select></label><label>Inventory loss<select id="loss">{losses}</select></label></div>
<output id="net" aria-live="polite">{base}</output><p>Incremental to staffed booking for the selected month.</p><p class="risk">{q['scenario']}</p><small>Finance assumptions · R3</small></section></div>
<section class="wide"><h2>All nine financial scenarios</h2><p>Monthly net contribution in USD. The negative-lift sensitivity is separate from the observed trial difference.</p><div class="scroll"><table id="matrix"><thead><tr>{thead}</tr></thead><tbody>{body}</tbody></table></div></section>
<details><summary>Statistical method and source records</summary><p>{b['method']} {b['design']}</p><p>{q['alternative']}</p><dl>{evidence}</dl></details>
<footer>Executive Presentation Intelligence · Synthetic research</footer></main>
<script>
const lift = document.querySelector('#lift');
const loss = document.querySelector('#loss');
const grid = document.querySelector('#matrix');
function selectScenario() {{
  const row = grid.tBodies[0].rows[lift.selectedIndex];
  const cell = row.cells[loss.selectedIndex + 1];
  grid.querySelector('.selected')?.classList.remove('selected');
  cell.classList.add('selected');
  document.querySelector('#net').textContent = 'USD ' + cell.textContent;
}}
lift.addEventListener('change', selectScenario);
loss.addEventListener('change', selectScenario);
selectScenario();
</script></html>"""
    out.write_text(page, encoding="utf-8")


def build(draft, out, fonts):
    from quantitative_release import write_presentation
    from report import render_report

    raw = draft.read_bytes()
    b = material(parse_json(raw.decode("utf-8")))
    fixture = slides(b)
    ensure(not out.exists(), "use a fresh output directory")
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as tmp:
        dest = Path(tmp) / "release"
        write_presentation(fixture, b["ledger"], dest, "python", font_dir=fonts)
        dashboard(b, dest / "dashboard.html")
        render_report(b, matrix(b), dest / "report.pdf", theme(), fonts)
        receipt = dict(
            draft_sha256=sha256(raw).hexdigest(),
            correction_attempts=b["release_attempts"],
            token_version=theme()["version"],
        )
        for key, path in (
            ("packet", HERE / "depot/source.md"),
            ("source_review", HERE / "depot/reviewed-inputs.json"),
            ("policy", HERE / "policies/depot.json"),
        ):
            receipt[key + "_sha256"] = sha256(path.read_bytes()).hexdigest()
        (dest / "candidate-receipt.json").write_text(
            json.dumps(receipt, indent=2) + "\n"
        )
        dest.rename(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("draft", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--font-dir", required=True, type=Path)
    a = p.parse_args()
    build(a.draft, a.out, a.font_dir)
