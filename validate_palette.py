"""Recompute the Phase 1A contrast register from canonical design tokens.

Modified for the functional preview. The canonical JSON is an input only.
"""
import argparse
import csv
import io
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
TOKENS = ROOT / "design_tokens_proposed.json"
BASELINE = ROOT / "contrast_results.csv"
COLUMNS = ("palette", "token", "foreground", "background_role", "background",
           "ratio", "normal_text_4_5", "large_text_3")


def luminance(color: str) -> float:
    if not re.fullmatch(r"#[a-fA-F0-9]{6}", color):
        raise ValueError(f"invalid RGB hex color {color!r}")
    rgb = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return sum(weight * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)
               for weight, v in zip((.2126, .7152, .0722), rgb))


def contrast(a: str, b: str) -> float:
    low, high = sorted((luminance(a), luminance(b)))
    return (high + .05) / (low + .05)


def rows(tokens):
    def screen(palette, token, foreground, role, background):
        ratio = contrast(foreground, background)
        return palette, token, foreground, role, background, f"{ratio:.4f}", ratio >= 4.5, ratio >= 3

    for name, palette in tokens["palettes"].items():
        for token, color in palette.items():
            if token != "background":
                for role in ("background", "surface"):
                    yield screen(name, token, color, role, palette[role])
    for name, pair in tokens["semantic"].items():
        yield screen("semantic", name, pair["text"], "surface", pair["surface"])


def screen_roles(tokens):
    errors = []
    if tokens["version"] not in {"1.0.0","1.1.0"} or set(tokens["palettes"]) != set("ABCDEF"):
        return ["expected v1 design tokens with six palettes"]
    if set(tokens["palette_roles"]) != set(tokens["palettes"]):
        return ["palette roles must cover all six palettes"]
    for name, palette in tokens["palettes"].items():
        mapping = tokens["palette_roles"][name]
        if set(mapping) != {"title", "body", "focus", "comparison", "grid", "background", "surface"}:
            errors.append(f"{name}: incorrect semantic role set")
            continue
        for role, minimum in (("title", 4.5), ("body", 4.5), ("focus", 3), ("comparison", 3)):
            for background in ("background", "surface"):
                ratio = contrast(palette[mapping[role]], palette[mapping[background]])
                if ratio < minimum:
                    errors.append(f"{name}: {role} on {background} fails {minimum}:1")
        luminance(palette[mapping["grid"]])
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--check-baseline", action="store_true")
    output.add_argument("--output", type=Path, help="create a new CSV without overwriting a file")
    args = parser.parse_args()
    try:
        tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
        errors = screen_roles(tokens)
        if errors:
            raise ValueError("\n".join(errors))
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows(rows(tokens))
        report = buffer.getvalue()
        if args.check_baseline:
            if report != BASELINE.read_text(encoding="utf-8"):
                raise ValueError("recomputed contrast rows differ from the Phase 1A register")
            print("83 contrast records reproduced and active palette roles passed")
        elif args.output:
            with args.output.open("x", encoding="utf-8", newline="") as stream:
                stream.write(report)
        else:
            print(report, end="")
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
