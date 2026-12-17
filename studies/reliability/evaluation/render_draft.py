"""Render a saved first-pass response through the fixed comparison layout."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from analytical_layout import compose_pages, validate_fit


def fixture(case, arm):
    folder = HERE / case / arm
    answer = json.loads((folder / "answer.txt").read_text())
    return compose_pages(
        [dict(slide, kind="rows") for slide in answer],
        "Synthetic study  |  "
        + ("Checkout trial" if case == "checkout" else "District repair trial"),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["checkout", "holdout"])
    parser.add_argument("arm", choices=["generic", "previous", "verified"])
    parser.add_argument("out", type=Path)
    parser.add_argument("--font-dir", type=Path, required=True)
    args = parser.parse_args()
    deck = fixture(args.case, args.arm)
    validate_fit(deck, args.font_dir)
    if args.out.exists():
        parser.error("use a fresh output file")
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "fixture.json"
        path.write_text(json.dumps(deck, ensure_ascii=False))
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "experiments/native/render_python.py"),
                str(path),
                str(args.out),
            ],
            check=True,
        )
