"""Source-to-output regression tests for the quantitative v1 profile."""

from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
import os
import math
from pathlib import Path
import random
import sys
import tempfile
import unittest
from zipfile import ZipFile

from lxml import etree
from openpyxl import load_workbook
from pptx import Presentation

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from quantitative import compute, inspect
from quantitative_release import (
    audit_release,
    prepare,
    reviewed_copy_hash,
    verify_inputs,
    write_presentation,
)
from validate_deck import read_json


def inputs(case):
    folder = HERE / case
    source = (
        HERE.parent / "checkout/source.md"
        if case == "checkout"
        else folder / "source.md"
    )
    return (
        read_json(folder / "manifest.json"),
        read_json(folder / "reviewed-inputs.json"),
        source.read_bytes(),
    )


class QuantitativeRelease(unittest.TestCase):
    def test_known_results_and_finance_domain(self):
        for case, intervals, nets in [
            (
                "checkout",
                [("trial", "+2.00 pp", "1.3986 pp", "−0.74 pp", "+4.74 pp")],
                [-6000, -15000, 3000, -6000, 12000, 3000],
            ),
            (
                "holdout",
                [
                    ("trial", "+3.00 pp", "1.1432 pp", "+0.76 pp", "+5.24 pp"),
                    ("routing", "+2.31 pp", "0.7130 pp", "+0.91 pp", "+3.71 pp"),
                ],
                [
                    -12000,
                    -20000,
                    -28000,
                    3000,
                    -5000,
                    -13000,
                    18000,
                    10000,
                    2000,
                    38000,
                    30000,
                    22000,
                ],
            ),
        ]:
            fixture, results = prepare(*inputs(case))
            for ident, *expected in intervals:
                self.assertEqual(
                    [
                        results[ident]["values"][key]["display"]
                        for key in ("effect", "se", "lower", "upper")
                    ],
                    expected,
                )
            if case == "holdout":
                per_request = results["net"]["values"]["lift_0_loss_16000_per_eligible"]
                self.assertEqual(per_request["display"], "USD −0.70 per request")
                self.assertEqual(Fraction(per_request["raw"]), Fraction(-28000, 40000))
            cells = results["net"]["scenarios"]
            self.assertEqual(
                [Fraction(results["net"]["values"][c["id"]]["raw"]) for c in cells],
                nets,
            )
            self.assertTrue(
                all(c["placement"] == "main" for c, n in zip(cells, nets) if n <= 0)
            )
            for engine in ("js", "python"):
                folder = HERE / case / engine
                self.assertEqual(
                    audit_release(
                        fixture,
                        results,
                        folder / "presentation.pptx",
                        folder / "presentation.pdf",
                    ),
                    read_json(folder / "qa.json"),
                )

    def test_randomized_se_and_reversed_effect(self):
        a = inputs("checkout")[0]["analyses"][0]
        rng = random.Random(40917)
        for _ in range(80):
            n, m = [rng.randint(40, 12000) for _ in range(2)]
            k, l = rng.randint(10, n - 10), rng.randint(10, m - 10)
            x = a["operands"]
            x.update(
                control=dict(successes=k, assigned=n),
                treatment=dict(successes=l, assigned=m),
                total_assigned=n + m,
            )
            values = compute(a)["values"]
            delta = 100 * (Fraction(l, m) - Fraction(k, n))
            se = 100 * math.sqrt(
                Fraction(k * (n - k), n**3) + Fraction(l * (m - l), m**3)
            )
            self.assertAlmostEqual(float(values["se"]["raw"]), se, places=12)
            self.assertAlmostEqual(
                float(values["upper"]["raw"]), float(delta) + 1.96 * se, places=12
            )
            x["control"], x["treatment"] = x["treatment"], x["control"]
            reverse = compute(a)["values"]
            self.assertEqual(
                Fraction(reverse["lower"]["raw"]), -Fraction(values["upper"]["raw"])
            )

    def test_signed_half_dollar_ties_and_sparse_arms(self):
        a = inputs("checkout")[0]["analyses"][-1]
        a["operands"].update(eligible=100, per_order_usd="1", fixed_usd="0.5")
        v = compute(a)["values"]
        self.assertEqual(v["lift_0_loss_0"]["display"], "USD −1")
        self.assertEqual(v["lift_1_loss_0"]["display"], "USD +1")
        a = inputs("checkout")[0]["analyses"][0]
        a["operands"]["control"]["successes"] = 9
        with self.assertRaisesRegex(ValueError, "ten successes"):
            compute(a)

    def test_source_copy_and_structure_mutations(self):
        scenarios = [
            (
                "missing denominator",
                lambda d: d["analyses"][0]["operands"]["control"].pop("assigned"),
            ),
            (
                "total",
                lambda d: d["analyses"][0]["operands"].update(total_assigned=1900),
            ),
            (
                "operand provenance",
                lambda d: d["analyses"][0]["operand_evidence"].pop("threshold_pp"),
            ),
            ("wrong source locator", lambda d: d["evidence"][1].update(locator="R3")),
            (
                "changed source passage",
                lambda d: d["evidence"][1].update(summary="Different ledger"),
            ),
            (
                "wrong method in prose",
                lambda d: d["slides"][1].update(speaker_notes="SE {{trial.effect}}."),
            ),
            (
                "literal pp conversion",
                lambda d: d["slides"][1].update(speaker_notes="Observed 0.02 pp."),
            ),
            (
                "copied notes rounding",
                lambda d: d["slides"][-1].update(speaker_notes="SE 1.38 pp."),
            ),
            (
                "cross-slide conflict",
                lambda d: d["slides"][-1].update(
                    speaker_notes="Observed {{trial.lower}}."
                ),
            ),
            (
                "unsupported causality",
                lambda d: d["claims"][0].update(causal_status="identified-effect"),
            ),
            ("missing caveat", lambda d: d["slides"][1].update(material_caveats=[])),
            ("invalid layout", lambda d: d["slides"][1].update(layout="L03")),
            ("missing baseline", lambda d: d["analyses"][-1]["coverage"].pop(0)),
            (
                "downside hidden",
                lambda d: d["analyses"][-1]["coverage"][0].update(placement="excluded"),
            ),
            (
                "missing loss dimension",
                lambda d: d["analyses"][-1]["operands"]["losses_usd"].pop(),
            ),
            (
                "duplicate scenario",
                lambda d: d["analyses"][-1]["coverage"].append(
                    deepcopy(d["analyses"][-1]["coverage"][0])
                ),
            ),
            (
                "wrong trial scale",
                lambda d: d["exhibits"][0]["chart"].update(axis_pp=["0", "5"]),
            ),
            (
                "unsupported population",
                lambda d: d["analyses"][0].update(population="Guests"),
            ),
        ]
        for label, change in scenarios:
            with self.subTest(label):
                d, r, p = inputs("checkout")
                change(d)
                with self.assertRaises(ValueError):
                    prepare(d, r, p)
        d, r, p = inputs("holdout")
        d["slides"].pop()
        d["storyline"].pop()
        with self.assertRaisesRegex(ValueError, "missing or repeated"):
            prepare(d, r, p)
        d, r, p = inputs("checkout")
        with self.assertRaisesRegex(ValueError, "wrong source packet"):
            prepare(d, r, p + b" ")

    def test_independent_rejection_of_incorrect_results(self):
        for field, part, value in [
            ("se", "raw", "1.38"),
            ("lower", "raw", "-0.47"),
            ("effect", "unit", "%"),
            ("upper", "display", "+4.75 pp"),
            ("control_rate", "raw", "0.1"),
        ]:
            with self.subTest(field=field):
                d, r, p = inputs("checkout")
                ledger = inspect(d)
                ledger["trial"]["values"][field][part] = value
                with self.assertRaises(ValueError):
                    verify_inputs(d, ledger, r, p)
        d, r, p = inputs("checkout")
        ledger = inspect(d)
        ledger["net"]["scenarios"].pop()
        with self.assertRaisesRegex(ValueError, "financial reconciliation"):
            verify_inputs(d, ledger, r, p)

        d, r, p = inputs("checkout")
        ledger = inspect(d)
        ledger["net"]["scenarios"][0]["placement"] = "excluded"
        with self.assertRaisesRegex(ValueError, "wrong scenario placement"):
            verify_inputs(d, ledger, r, p)
        ledger = inspect(d)
        ledger["net"]["values"]["lift_0_loss_0_per_eligible"]["raw"] = "12"
        with self.assertRaisesRegex(
            ValueError, "per-eligible financial reconciliation"
        ):
            verify_inputs(d, ledger, r, p)

    def test_source_correction_propagates(self):
        d, r, p = inputs("checkout")
        for old, new in [
            ("treatment recorded 120", "treatment recorded 130"),
            ("USD 6,000 monthly infrastructure", "USD 7,000 monthly infrastructure"),
        ]:
            self.assertIn(old.encode(), p)
            p = p.replace(old.encode(), new.encode())
            for evidence in d["evidence"]:
                evidence["summary"] = evidence["summary"].replace(old, new)
        r["packet_sha256"] = sha256(p).hexdigest()
        for analyses in (d["analyses"], list(r["analyses"].values())):
            analyses[0]["operands"]["treatment"]["successes"] = 130
            analyses[1]["operands"]["fixed_usd"] = "7000"
        with self.assertRaisesRegex(ValueError, "interpretation changed"):
            prepare(d, r, p)
        # With 130 events the interval now excludes zero. Review the new decision wording.
        slide = d["slides"][1]
        slide["title"] = (
            "The {{trial.effect}} conversion gain has an interval above zero"
        )
        next(c for c in d["claims"] if c["id"] == slide["claim_ids"][0])[
            "statement"
        ] = slide["title"]
        r["interpretations"]["trial"].update(
            interval_vs_zero="above", estimate_vs_threshold="above"
        )
        r["copy_sha256"] = reviewed_copy_hash(d)
        fixture, ledger = prepare(d, r, p)
        interval = fixture["slides"][1]
        self.assertIn("+3.00 pp", interval["blocks"][0]["text"])
        self.assertIn("130 / 1,000", interval["notes"])
        self.assertIn(3.0, interval["xy"]["x"])
        finance = fixture["slides"][3]
        self.assertIn("−7,000", finance["blocks"][0]["text"])
        self.assertEqual(finance["matrix"]["rows"][1][1], "−7,000")
        self.assertIn("USD 7,000", finance["notes"])
        self.assertIn("+3.00 pp", fixture["slides"][-1]["notes"])

        if fonts := os.environ.get("EPI_TEST_FONT_DIR"):
            sys.path.insert(0, str(HERE.parents[1] / "experiments/native"))
            from analytical_audit import check_series

            with tempfile.TemporaryDirectory() as tmp:
                for engine in ("python", "js"):
                    out = Path(tmp) / engine
                    write_presentation(
                        fixture, ledger, out, engine, font_dir=Path(fonts)
                    )
                    prs = Presentation(out / "presentation.pptx")
                    chart = next(
                        sh.chart for sh in prs.slides[1].shapes if sh.has_chart
                    )
                    check_series(chart, interval["xy"])
                    self.assertIn(
                        "130 / 1,000", prs.slides[1].notes_slide.notes_text_frame.text
                    )
                    table = next(
                        sh.table for sh in prs.slides[3].shapes if sh.has_table
                    )
                    self.assertEqual(table.cell(1, 1).text, "−7,000")
                    self.assertIn(
                        "+3.00 pp", prs.slides[-1].notes_slide.notes_text_frame.text
                    )

    def test_literal_reference_repair_preserves_unreviewed_text(self):
        sys.path.insert(0, str(HERE / "evaluation"))
        from repair_bindings import repair

        _, ledger = prepare(*inputs("holdout"))
        original = [{"notes": "Unreviewed 9%. SE {{analysis.trial.se}}."}]
        draft = repair(original, ledger)
        self.assertEqual(draft["slides"][0]["notes"], "Unreviewed 9%. SE 1.1432 pp.")
        self.assertEqual(
            original[0]["notes"], "Unreviewed 9%. SE {{analysis.trial.se}}."
        )
        with self.assertRaisesRegex(ValueError, "unknown quantity"):
            repair([{"notes": "{{analysis.trial.not_a_field}}"}], ledger)

    def test_damaged_powerpoints_and_stale_ledger(self):
        fixture, ledger = prepare(*inputs("checkout"))
        baseline = HERE / "checkout/python"
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            dest = folder / "presentation.pptx"
            sidecar = folder / "calculations.json"
            sidecar.write_text("{}")
            pdf = baseline / "presentation.pdf"
            with self.assertRaisesRegex(ValueError, "calculation artifact"):
                audit_release(fixture, ledger, dest, pdf)
            sidecar.write_bytes((baseline / "calculations.json").read_bytes())
            for damage, error in [
                ("notes", "notes mismatch"),
                ("table", "native table mismatch"),
                ("workbook", "worksheet or cache mismatch"),
                ("cache", "worksheet or cache mismatch"),
                ("scale", "native chart scale mismatch"),
            ]:
                with self.subTest(damage=damage):
                    with ZipFile(baseline / "presentation.pptx") as src, ZipFile(
                        dest, "w"
                    ) as out:
                        touched = False
                        for item in src.infolist():
                            blob = src.read(item.filename)
                            if (
                                damage == "notes"
                                and item.filename == "ppt/notesSlides/notesSlide2.xml"
                            ):
                                assert b"1.3986" in blob
                                blob = blob.replace(b"1.3986", b"1.3800")
                                touched = True
                            if (
                                damage == "table"
                                and item.filename == "ppt/slides/slide4.xml"
                            ):
                                assert b"15,000" in blob
                                blob = blob.replace(b"15,000", b"12,000")
                                touched = True
                            if (
                                damage == "workbook"
                                and item.filename.startswith("ppt/embeddings/")
                                and item.filename.endswith(".xlsx")
                            ):
                                wb = load_workbook(BytesIO(blob))
                                wb.active["A2"] = 9.0
                                stream = BytesIO()
                                wb.save(stream)
                                wb.close()
                                blob = stream.getvalue()
                                touched = True
                            if (
                                damage == "cache"
                                and item.filename == "ppt/charts/chart1.xml"
                            ):
                                tree = etree.fromstring(blob)
                                tree.find(
                                    ".//{*}xVal/{*}numRef/{*}numCache/{*}pt/{*}v"
                                ).text = "9"
                                blob = etree.tostring(tree)
                                touched = True
                            if (
                                damage == "scale"
                                and item.filename == "ppt/charts/chart1.xml"
                            ):
                                tree = etree.fromstring(blob)
                                tree.find(".//{*}valAx/{*}scaling/{*}min").set(
                                    "val", "-50"
                                )
                                blob = etree.tostring(tree)
                                touched = True
                            out.writestr(item, blob)
                        self.assertTrue(touched)
                    with self.assertRaisesRegex(ValueError, error):
                        audit_release(fixture, ledger, dest, pdf)


if __name__ == "__main__":
    unittest.main()
