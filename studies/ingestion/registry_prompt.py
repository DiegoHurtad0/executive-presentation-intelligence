"""Build a registry treatment from required fields and reviewed source passages."""

import argparse
import json
from evaluate import source, source_files


def prompt(case="depot"):
    ctx = source(case)
    fields = []
    for ref, req in ctx["requirements"].items():
        field = dict(
            ref=ref,
            kind=req["kind"],
            locations=req["locations"],
            evidence=req["evidence"],
        )
        if req["kind"] == "qualifier":
            field["approved_text"] = req["value"]
        elif req["kind"] in ("quantity", "scenario"):
            analysis, key = ref.split(".")
            field["unit"] = ctx["ledger"][analysis]["values"][key]["unit"]
        fields.append(field)
    return (
        "Prepare the committee decision brief as JSON with a single claims array. Emit each required field once. "
        "Each claim has ref, text, location and evidence. Copy the reference name exactly. Choose an allowed "
        "location and cite the source locators. For amounts and counts, bind the source-checked calculation "
        "by writing its exact {{ref}} in text (replace ref with the specific name). Use the complete approved "
        "text for a qualifier. For each interval interpretation, use the packet to choose exactly one of "
        "below, above, crosses, touches_lower, touches_upper, equal. These describe the position of the "
        "whole closed confidence interval relative to the named reference. No other fields, no tools, "
        "no markdown.\nRequired field registry\n"
        + json.dumps(fields, indent=2, ensure_ascii=False)
        + "\nSource packet\n"
        + source_files(case)[0].read_text()
    )


def output_schema(case="depot"):
    """Host-side syntax constraints. Reference pairing and correctness stay in the gate."""
    reqs = source(case)["requirements"]
    texts = {"above", "below", "crosses", "equal", "touches_lower", "touches_upper"}
    for ref, req in reqs.items():
        if req["kind"] == "qualifier":
            texts.add(req["value"])
        if req["kind"] in ("quantity", "scenario"):
            texts.add("{{" + ref + "}}")
    fields = dict(
        ref=dict(type="string", enum=sorted(reqs)),
        text=dict(type="string", enum=sorted(texts)),
        location=dict(
            type="string", enum=["main", "exhibit", "appendix", "register", "notes"]
        ),
        evidence=dict(type="array", items=dict(type="string")),
    )
    claim = dict(
        type="object",
        properties=fields,
        required=list(fields),
        additionalProperties=False,
    )
    return dict(
        type="object",
        properties=dict(claims=dict(type="array", items=claim)),
        required=["claims"],
        additionalProperties=False,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", action="store_true")
    parser.add_argument(
        "--case", choices=["checkout", "holdout", "depot"], default="depot"
    )
    args = parser.parse_args()
    print(
        (
            json.dumps(output_schema(args.case), indent=2, ensure_ascii=False) + "\n"
            if args.schema
            else prompt(args.case)
        ),
        end="",
    )
