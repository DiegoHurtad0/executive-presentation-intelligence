"""Score targeted field diagnostics against the prior span-by-span editorial review."""

import json
from evaluate import cases, report


# These labels come from the earlier manually annotated A/B/C evaluation. An
# arithmetic error needs a specific contradiction. An unparsed sentence earns no hit.
def probes():
    yield "checkout/generic", "numeric_value", "trial.se"
    for field in ("lower", "upper", "se"):
        yield "checkout/previous", "numeric_value", "trial." + field
    for case in ("checkout/verified", "holdout/verified", "holdout/verified/repeat"):
        yield case, "reference_syntax", "*"
    yield "holdout/verified", "threshold_interpretation", "trial.interval_vs_threshold"
    for analysis in ("trial", "routing"):
        for field in ("lower", "upper"):
            for case in ("holdout/generic", "holdout/generic/repeat"):
                yield case, "numeric_value", analysis + "." + field
    yield "holdout/generic", "numeric_value", "trial.effect"
    yield "holdout/previous", "numeric_value", "routing.lower"
    for field in ("lower", "upper"):
        yield "holdout/previous/repeat", "numeric_value", "trial." + field
    for group in (
        "generic",
        "previous",
        "generic/repeat",
        "previous/repeat",
        "verified/repeat",
    ):
        for field in ("trial.se", "routing.se"):
            yield "holdout/" + group, "required_coverage", field
    for group in ("generic", "generic/repeat", "previous/repeat", "verified/repeat"):
        for loss in (0, 8000, 16000):
            yield "holdout/" + group, "required_coverage", "net.lift_5_loss_" + str(
                loss
            )
    for loss in (8000, 16000):
        yield "holdout/generic", "required_coverage", "net.lift_0_loss_" + str(loss)
    # Visible valid controls, including prose with implicit headings.
    for lift in (0, 1, 2):
        for loss in (0, 9000):
            yield "checkout/generic", "covered", f"net.lift_{lift}_loss_{loss}"
            if loss == 0 or lift == 1:
                yield "checkout/previous", "covered", f"net.lift_{lift}_loss_{loss}"
    for lift in ("0", "1d5", "3", "5"):
        for loss in (0, 8000, 16000):
            yield "holdout/previous", "covered", f"net.lift_{lift}_loss_{loss}"


def score():
    stages = {
        case + "/" + arm: report(case, p)["first"]
        for case, arm, p in cases()
        if case != "depot"
    }
    tested = []
    for name, code, ref in probes():
        stage = stages[name]
        if code == "covered":
            assert ref in {
                c for cl in stage["claims"] for c in cl["calculation_refs"]
            } | set(stage["missing"]), ref
            passed = ref not in stage["missing"]
        else:
            passed = any(
                d["code"] == code and (ref == "*" or ref == d["ref"])
                for d in stage["defects"]
            )
        tested.append(dict(draft=name, expected=code, ref=ref, matched=passed))
    defects = [r for r in tested if r["expected"] != "covered"]
    controls = [r for r in tested if r["expected"] == "covered"]
    return dict(
        known_defects=len(defects),
        explicitly_detected=sum(r["matched"] for r in defects),
        known_visible_cells=len(controls),
        correctly_credited=sum(r["matched"] for r in controls),
        probes=tested,
    )


if __name__ == "__main__":
    print(json.dumps(score(), indent=2))
