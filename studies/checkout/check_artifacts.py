"""Audit original analytical PPTX packages against their actual PDF exports and inputs."""

import argparse
import json
from pathlib import Path
import sys
from compile import ROOT

sys.path.insert(0, str(ROOT / "experiments/native"))
from analytical_audit import check, check_marks, check_series

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("pptx", type=Path)
    parser.add_argument("--previews", type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            check(
                json.loads(args.fixture.read_text()),
                args.pptx,
                args.pptx.with_suffix(".pdf"),
                args.previews,
            ),
            indent=2,
        )
    )
