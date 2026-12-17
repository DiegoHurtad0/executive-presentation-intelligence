"""Check observable properties and reviewer-located numeric statements in the saved arms."""

from decimal import Decimal
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
# Locate statements with different precisions without treating lexical matches as qualitative grades.
annotations = {
    "generic": {
        "standard_error": ("rows", "1.26 percentage points"),
        "interval": ("rows", "−0.47 to +4.47"),
    },
    "skill": {
        "standard_error": ("notes", "1.38 percentage points"),
        "interval": ("rows", "−0.7 to +4.7"),
    },
}


def score():
    report = {}
    records = set(
        re.findall(r"^## (R\d+) ·", (HERE.parent / "source.md").read_text(), re.M)
    )
    # Recompute independently on the proportion scale, then convert to percentage points.
    p, q = Decimal(100) / 1000, Decimal(120) / 1000
    se = 100 * ((p * (1 - p) + q * (1 - q)) / 1000).sqrt()
    estimate = 100 * (q - p)
    margin = Decimal("1.96") * se
    for arm, evidence in annotations.items():
        slides = json.loads((HERE / (arm + ".json")).read_text())
        rows = [row for s in slides for row in s["rows"]]
        body = [
            line
            for s in slides
            for line in [
                s["title"],
                s["context"],
                *[v for row in s["rows"] for v in row],
            ]
        ]
        scores = dict(
            slides=len(slides),
            rows=len(rows),
            visible_words_excluding_footer=sum(len(t.split()) for t in body),
            detail_lengths_over_90=sum(len(v) > 90 for _, v in rows),
            slides_with_resolvable_citations=sum(
                bool(s["source"]) and set(s["source"]) <= records for s in slides
            ),
        )
        for key, (field, span) in evidence.items():
            actual = slides[2][field]
            if not isinstance(actual, str):
                actual = " ".join(v for row in actual for v in row)
            if span not in actual:
                raise ValueError(f"{arm}: numeric annotation no longer matches")
            values = list(
                map(Decimal, re.findall(r"[+-]?\d+\.\d+", span.replace("−", "-")))
            )
            expected = (
                [se]
                if key == "standard_error"
                else [estimate - margin, estimate + margin]
            )
            scores[key + "_correct_at_stated_precision"] = len(values) == len(
                expected
            ) and all(
                value == truth.quantize(Decimal(1).scaleb(value.as_tuple().exponent))
                for value, truth in zip(values, expected)
            )
        report[arm] = scores
    return report


if __name__ == "__main__":
    print(json.dumps(score(), indent=2))
