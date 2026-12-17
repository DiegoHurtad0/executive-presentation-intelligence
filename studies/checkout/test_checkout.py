"""Independent oracles and regressions for the advanced checkout benchmark."""

from copy import deepcopy
import json
from io import BytesIO
import os
from pathlib import Path
import unittest

from pptx import Presentation
from pptx.chart.data import XyChartData
from PIL import ImageDraw
import pypdfium2 as pdf

from compile import (
    HERE,
    compile_deck,
    interval,
    sensitivity,
    validate_fit,
    variant_fixture,
)
from check_artifacts import check_marks, check_series
from verify import verify


class CheckoutTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads((HERE / "case.json").read_text())

    def test_fixed_stop_interval_and_shared_source(self):
        spec = self.case["experiment"]
        original = json.loads(
            (HERE.parents[1] / "benchmarks/experiment/manifest.json").read_text()
        )
        for arm, metric in zip(("control", "treatment"), original["metrics"][1:]):
            calc = metric["calculation"]
            self.assertEqual(
                spec[arm], [int(calc["numerators"][0]), int(calc["denominators"][0])]
            )
        _, values = interval(spec)
        self.assertEqual([round(x, 2) for x in values], [-0.74, 2, 4.74])
        self.assertEqual(spec["threshold_pp"], 2)
        self.assertIn("1.3986", self.case["slides"][7]["rows"][1][1])

    def test_invalid_denominators_sparse_counts_and_axis(self):
        for key, value in [
            ("control", [100, 0]),
            ("treatment", [1, 1000]),
            ("control", [1100, 1000]),
            ("axis_pp", [0, 5]),
        ]:
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                interval(dict(self.case["experiment"], **{key: value}))

    def test_finance_scenarios_from_source_assumptions(self):
        rows = sensitivity(self.case["economics"])["rows"]
        self.assertEqual(
            rows[1:],
            [
                ["0 pp", "−6,000", "−15,000"],
                ["+1 pp", "+3,000", "−6,000"],
                ["+2 pp", "+12,000", "+3,000"],
            ],
        )
        with self.assertRaises(ValueError):
            sensitivity(dict(self.case["economics"], refund_losses_usd=[-9000, 0]))

    def test_missing_or_unresolved_evidence_fails(self):
        for source in [[], ["R99"], ["R2"]]:
            slide = dict(self.case["slides"][2], source=source)
            with self.assertRaises(ValueError):
                compile_deck(self.case, [slide])

    def test_rendered_marker_disappearance_is_rejected(self):
        xy = variant_fixture("interval")["slides"][0]["xy"]
        doc = pdf.PdfDocument(HERE / "proofs/interval-python.pdf")
        image = doc[0].render(scale=1.25).to_pil()
        ImageDraw.Draw(image).rectangle([585, 312, 612, 346], fill="white")
        with self.assertRaises(ValueError):
            check_marks(image, xy)
        doc.close()

    def test_projection_gridlines_stay_off(self):
        for engine in ["python", "js"]:
            prs = Presentation(HERE / f"proofs/interval-{engine}.pptx")
            chart = next(s.chart for s in prs.slides[0].shapes if s.has_chart)
            for grid in chart._chartSpace.xpath("//c:majorGridlines"):
                self.assertTrue(grid.xpath("./c:spPr/a:ln/a:noFill"))

    def test_disposable_edit_and_reopen(self):
        xy = deepcopy(variant_fixture("interval")["slides"][0]["xy"])
        # Move both zero-line vertices to +0.5 for this edit trial only.
        xy["x"][:2] = [0.5, 0.5]
        for engine in ["python", "js"]:
            prs = Presentation(HERE / f"proofs/interval-{engine}.pptx")
            chart = next(s.chart for s in prs.slides[0].shapes if s.has_chart)
            data = XyChartData()
            for row in xy["series"]:
                series = data.add_series(row["name"])
                for x, y in zip(xy["x"], row["y"]):
                    series.add_data_point(x, y)
            chart.replace_data(data)
            stream = BytesIO()
            prs.save(stream)
            stream.seek(0)
            reopened = Presentation(stream)
            check_series(
                next(s.chart for s in reopened.slides[0].shapes if s.has_chart), xy
            )

    @unittest.skipUnless(
        os.environ.get("EPI_TEST_FONT_DIR"), "requires Arial font pair"
    )
    def test_measured_fit_and_overflow(self):
        fonts = Path(os.environ["EPI_TEST_FONT_DIR"])
        for name in ["reference", "outside", "generic", "skill"]:
            validate_fit(variant_fixture(name), fonts)
        fixture = variant_fixture("reference")
        fixture["slides"][0]["blocks"][0]["text"] = "oversized title " * 80
        with self.assertRaises(ValueError):
            validate_fit(fixture, fonts)

    def test_published_pairs(self):
        self.assertEqual(verify(), json.loads((HERE / "qa.json").read_text()))

    def test_reference_keeps_limitation_and_gate_in_visible_text(self):
        # Golden, source-reviewed messages for this case. This is a wording regression,
        # not a classifier for arbitrary claims or a test of an author's reasoning.
        expected = {
            2: [
                "The trial leaves both loss and meaningful gain plausible",
                "The interval includes zero. No equivalence margin was specified.",
                "+2.00 pp observed",
                "+2 pp · Business threshold",
            ],
            3: [
                "Use the dashboard to investigate retries. Keep the ledger as the trial denominator."
            ],
            5: [
                "Age of the oldest trial purchase. Neither arm has a mature refund rate."
            ],
            6: [
                "Keep the current flow if downside persists. Consider a separately powered trial if warranted."
            ],
        }
        for engine in ("python", "js"):
            slides = Presentation(HERE / f"proofs/reference-{engine}.pptx").slides
            for index, required in expected.items():
                text = {s.text for s in slides[index].shapes if s.has_text_frame}
                self.assertTrue(set(required) <= text)
