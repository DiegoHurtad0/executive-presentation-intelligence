"""Independently compare the final files with the accepted draft and source."""

import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path

import pypdfium2 as pdf
from PIL import Image
from bs4 import BeautifulSoup

from cross_format import material, matrix, slides
from evaluate import HERE, read_json
from quantitative_release import audit_release


def audit(folder, screens=None, draft=HERE / "depot/constrained/answer.txt"):
    receipt = read_json(folder / "candidate-receipt.json")
    for key, path in (
        ("draft", draft),
        ("packet", HERE / "depot/source.md"),
        ("source_review", HERE / "depot/reviewed-inputs.json"),
        ("policy", HERE / "policies/depot.json"),
    ):
        assert receipt[key + "_sha256"] == sha256(path.read_bytes()).hexdigest(), key
    b = material(read_json(draft))
    assert receipt["correction_attempts"] == b["release_attempts"]
    assert read_json(folder / "calculations.json") == b["ledger"]
    native = audit_release(
        slides(b),
        b["ledger"],
        folder / "presentation.pptx",
        folder / "presentation.pdf",
    )
    html = BeautifulSoup((folder / "dashboard.html").read_text(), "html.parser")
    assert [
        [c.get_text(strip=True) for c in r.find_all(["td", "th"])]
        for r in html.select("#matrix tr")
    ] == matrix(b)
    html_text = " ".join(html.stripped_strings)
    for quote in b["q"].values():
        assert quote in html_text
    for field in ("effect", "se", "upper", "lower", "threshold", "confidence"):
        assert b["v"][field] in html_text
    with closing(pdf.PdfDocument(folder / "report.pdf")) as doc:
        assert len(doc) == 2
        pages = []
        for page in doc:
            assert page.get_height() > page.get_width()
            pages.append(" ".join(page.get_textpage().get_text_bounded().split()))
        prose = " ".join(pages)
        for text in [*b["q"].values(), b["method"], b["interval"], b["conclusion"]]:
            assert text in prose, text
        for text in ("R1", "R2", "R3", "R4"):
            assert text in prose
        for row in matrix(b)[1:]:
            assert " ".join(row) in pages[1], row
    if screens:
        screens.mkdir(parents=True, exist_ok=True)
        for name in ("report", "presentation"):
            with closing(pdf.PdfDocument(folder / f"{name}.pdf")) as doc:
                thumbs = []
                for page in doc:
                    im = page.render(scale=1.25).to_pil().convert("RGB")
                    im.thumbnail((640, 780))
                    thumbs.append(im)
                width, height = thumbs[0].size
                contact = Image.new(
                    "RGB",
                    ((width + 3) * 2, (height + 3) * ((len(thumbs) + 1) // 2)),
                    "#dddddd",
                )
                for i, im in enumerate(thumbs):
                    contact.paste(im, ((i % 2) * (width + 3), (i // 2) * (height + 3)))
                contact.save(screens / f"{name}.png")
    return dict(
        powerpoint=native,
        report_pages=2,
        report_financial_cells=9,
        html_financial_cells=9,
        visible_risk_and_gate=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--screens", type=Path)
    p.add_argument("--draft", type=Path, default=HERE / "depot/constrained/answer.txt")
    a = p.parse_args()
    print(json.dumps(audit(a.folder, a.screens, a.draft), indent=2))
