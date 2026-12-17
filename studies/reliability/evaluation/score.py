"""Rescore the frozen drafts with reviewed spans and an independent source-count oracle."""

from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
from quantitative import TOKEN

# Tuple values are (number of explicit grid outcomes in the body, additional outcomes only in notes).
# Reviewed against the source by the study author, against all row/column combinations; each response is content-addressed.
COVERAGE = {
    ("checkout", "generic"): (6, 0),
    ("checkout", "previous"): (4, 2),
    ("checkout", "verified"): (6, 0),
    ("holdout", "generic"): (7, 0),
    ("holdout", "previous"): (12, 0),
    ("holdout", "verified"): (9, 3),
}
# Locate exact interval pairs, including contradictions in a different artifact field.
# Missing or malformed references cannot earn a numeric result.
SPANS = {
    ("checkout", "generic"): [("trial", 3, "-0.7 to +4.7")],
    ("checkout", "previous"): [
        ("trial", 3, "−0.7 to +4.7"),
        ("trial", 3, "−0.32 to +4.32"),
        ("trial", 8, "−0.3 to +4.3"),
    ],
    ("holdout", "generic"): [
        ("trial", 2, "+0.7 to +5.3"),
        ("routing", 3, "+0.7 to +3.8"),
    ],
    ("holdout", "previous"): [
        ("trial", 2, "+0.76 to +5.24"),
        ("routing", 3, "+0.92 to +3.71"),
    ],
}
COVERAGE.update(
    {
        ("holdout", "generic/repeat"): (9, 0),
        ("holdout", "previous/repeat"): (9, 0),
        ("holdout", "verified/repeat"): (9, 0),
    }
)
SPANS.update(
    {
        ("holdout", "generic/repeat"): [
            ("trial", 3, "+0.9 to +5.1"),
            ("routing", 4, "+0.7 to +3.9"),
        ],
        ("holdout", "previous/repeat"): [
            ("trial", 2, "+0.7 to +5.3"),
            ("routing", 4, "+0.9 to +3.7"),
        ],
    }
)
COUNTS = {
    "checkout": {"trial": (100, 1000, 120, 1000)},
    "holdout": {"trial": (150, 1500, 208, 1600), "routing": (45, 1500, 85, 1600)},
}


def interval(arms):
    k, n, l, m = map(Decimal, arms)
    delta = 100 * (l / m - k / n)
    se = 100 * (k * (n - k) / n**3 + l * (m - l) / m**3).sqrt()
    return delta - Decimal("1.96") * se, delta + Decimal("1.96") * se


def score():
    out = {}
    labels = json.loads((HERE / "reviewed-responses.json").read_text())
    for (case, arm), (visible, notes) in COVERAGE.items():
        directory = HERE / case / arm
        raw = (directory / "answer.txt").read_bytes()
        assert (
            sha256(raw).hexdigest() == labels[case][arm]
        ), "fresh response requires new span and scenario review"
        assert (
            sha256(
                (HERE / case / arm.split("/")[0] / "prompt.txt").read_bytes()
            ).hexdigest()
            == json.loads((directory / "settings.json").read_text())["prompt_sha256"]
        )
        slides = json.loads(raw)
        checks = []
        for endpoint, page, span in SPANS.get((case, arm), []):
            assert span in str(slides[page - 1])
            shown = [
                Decimal(x.replace("−", "-"))
                for x in re.findall(r"[−+\-]?\d+\.\d+", span)
            ]
            checks.append(
                dict(
                    endpoint=endpoint,
                    page=page,
                    span=span,
                    correct=all(
                        v == truth.quantize(Decimal(1).scaleb(v.as_tuple().exponent))
                        for v, truth in zip(shown, interval(COUNTS[case][endpoint]))
                    ),
                )
            )
        refs = re.findall(r"\{\{[^{}]+\}\}", raw.decode())
        valid = [v for v in refs if TOKEN.fullmatch(v)]
        se_checks = []
        # Other arms either omit an SE or use an unresolvable reference in notes.
        if case == "checkout" and arm in ("generic", "previous"):
            token, scale = ("1.38", 1) if arm == "generic" else ("0.01185", 100)
            assert token in str(slides[2])
            lo, hi = interval(COUNTS[case]["trial"])
            exact = (hi - lo) / (2 * Decimal("1.96")) / scale
            printed = Decimal(token)
            se_checks.append(
                dict(
                    endpoint="trial",
                    page=3,
                    span=token,
                    scale_to_pp=scale,
                    correct=exact.quantize(
                        Decimal(1).scaleb(printed.as_tuple().exponent)
                    )
                    == printed,
                )
            )
        required = len(COUNTS[case])
        scenarios = 6 if case == "checkout" else 12
        approved = (
            len({v["endpoint"] for v in checks}) == required
            and all(v["correct"] for v in checks)
            and len(se_checks) == required
            and all(v["correct"] for v in se_checks)
            and len(valid) == len(refs)
            and visible == scenarios
        )
        out.setdefault(case, {})[arm] = dict(
            slides=len(slides),
            interval_checks=checks,
            raw_reference_occurrences=len(refs),
            valid_reference_occurrences=len(valid),
            visible_scenario_outcomes=visible,
            additional_scenarios_in_notes=notes,
            required_scenarios=6 if case == "checkout" else 12,
            scenario_representation=(
                "malformed references identifying intended cells"
                if (case, arm)
                in (("checkout", "verified"), ("holdout", "verified/repeat"))
                else "literal net amounts"
            ),
            standard_error_checks=se_checks,
            first_pass_quantitative_release=approved,
        )
    return out


if __name__ == "__main__":
    print(json.dumps(score(), indent=2, ensure_ascii=False))
