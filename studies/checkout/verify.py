"""Run the complete package and rendered audit on the saved evidence bundle."""

import argparse
import json

from compile import HERE, variant_fixture
from check_artifacts import check


def verify(previews=False):
    report = {}
    for name in ("reference", "interval", "outside", "generic", "skill"):
        evaluation = name in ("generic", "skill")
        fixture = variant_fixture(name)
        names = [name] if evaluation else [name + "-python", name + "-js"]
        for stem in names:
            folder = HERE / ("evaluation/proofs" if evaluation else "proofs")
            report[stem] = check(
                fixture,
                folder / (stem + ".pptx"),
                folder / (stem + ".pdf"),
                folder / "slides" if previews and stem == "reference-python" else None,
            )
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previews", action="store_true")
    print(json.dumps(verify(parser.parse_args().previews), indent=2))
