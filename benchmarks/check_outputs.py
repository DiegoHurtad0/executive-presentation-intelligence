"""Export original benchmark PPTX files to PDF and audit each delivered pair."""

import argparse
from contextlib import closing
from pathlib import Path
import json
from math import ceil
import re
import subprocess
import tempfile

import pypdfium2 as pdf
from pptx import Presentation
from PIL import Image

ROOT = Path(__file__).resolve().parent


def norm(text):
    return " ".join(text.split())


def check(case, soffice=None, proof=None):
    proof = proof or case / "proof"
    pptx = proof / "presentation.pptx"
    export = proof / "presentation.pdf"
    if soffice:
        if export.exists():
            raise FileExistsError(export)
        with tempfile.TemporaryDirectory() as temp:
            subprocess.run(
                [
                    soffice,
                    "-env:UserInstallation=" + Path(temp).as_uri(),
                    "--headless",
                    "--convert-to",
                    "pdf",
                    "--outdir",
                    str(proof),
                    str(pptx),
                ],
                check=True,
                timeout=90,
            )
    manifest = json.loads((case / "manifest.json").read_text())
    packet = (case / "source.md").read_text()
    parts = re.split(r"^## (.+)$", packet, flags=re.MULTILINE)
    records = [
        (heading, body.strip()) for heading, body in zip(parts[1::2], parts[2::2])
    ]
    register = [(item["locator"], item["summary"]) for item in manifest["evidence"]]
    if sorted(records) != sorted(register):
        raise ValueError(
            f"{case.name}: evidence register differs from labeled source records"
        )
    regions = json.loads((proof / "regions.json").read_text())
    native = Presentation(pptx)
    slides = {s["id"]: s for s in manifest["slides"]}
    checks = 0
    with closing(pdf.PdfDocument(export)) as doc:
        if not len(doc) == len(native.slides) == len(regions) == len(slides):
            raise ValueError("Page count mismatch")
        for i, key in enumerate(manifest["storyline"]):
            page = doc[i]
            text = page.get_textpage()
            height = page.get_height()
            source = slides[key]
            slide = native.slides[i]
            editable = [s for s in slide.shapes if s.has_text_frame]
            shapes = {s.name: s for s in editable}
            if (
                len(shapes) != len(editable)
                or len(shapes) != len(regions[i])
                or set(shapes) != {r["name"] for r in regions[i]}
            ):
                raise ValueError(f"{key}: unexpected or missing editable text")
            if slide.notes_slide.notes_text_frame.text != source["speaker_notes"]:
                raise ValueError(f"{key}: notes mismatch")
            if shapes["Action title"].text.replace("\v", " ") != source["title"]:
                raise ValueError(f"{key}: governing message mismatch")
            for region in regions[i]:
                name = region["name"]
                shape = shapes[name]
                if norm(shape.text) != norm(region["text"]):
                    raise ValueError(f"{key}: editable {name} differs")
                x, y, w, h = region["box"]
                actual = [
                    shape.left.inches,
                    shape.top.inches,
                    shape.width.inches,
                    shape.height.inches,
                ]
                if any(abs(a - b) > 0.001 for a, b in zip(actual, (x, y, w, h))):
                    raise ValueError(f"{key}: native geometry differs for {name}")
                found = text.get_text_bounded(
                    x * 72 - 2,
                    height - (y + h) * 72 - 2,
                    (x + w) * 72 + 2,
                    height - y * 72 + 2,
                )
                if norm(region["text"]) != norm(found):
                    raise ValueError(
                        f"{key}: {name} outside its designated region: {found!r}"
                    )
                checks += 1
            if soffice:
                page.render(scale=1.25).to_pil().save(proof / f"slide-{i+1}.png")
            with Image.open(proof / f"slide-{i+1}.png") as preview:
                if preview.size != tuple(ceil(n * 1.25) for n in page.get_size()):
                    raise ValueError(f"{key}: preview size differs")
                preview.verify()
    return {
        "case": case.name,
        "slides": len(slides),
        "notes": len(slides),
        "evidence_matches": len(manifest["evidence"]),
        "editable_and_rendered_regions": checks,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--soffice", help="export to fresh PDF and PNG paths first")
    parser.add_argument(
        "--artifact-root",
        type=Path,
        help="read/write CASE/proof beneath this directory",
    )
    parser.add_argument(
        "--write-reports",
        action="store_true",
        help="save machine checks beside the delivered decks",
    )
    args = parser.parse_args()
    for manifest in sorted(ROOT.glob("*/manifest.json")):
        case = manifest.parent
        proof = (args.artifact_root or ROOT) / case.name / "proof"
        report = check(case, args.soffice, proof)
        if args.write_reports:
            (proof / "qa.json").write_text(
                json.dumps(report, indent=2) + "\n", encoding="utf-8"
            )
        print(json.dumps(report))
