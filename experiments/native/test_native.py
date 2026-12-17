"""Optional experiment suite. Run using the study's Python environment."""
from copy import deepcopy
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from openpyxl import load_workbook
from pptx import Presentation
from pptx.chart.data import CategoryChartData

from audit import check_chart, inspect_package, inspect_pdf
from fixture import ROOT, fixture

HERE = Path(__file__).resolve().parent
SAMPLE = ROOT / "examples/native-study"


class NativeStudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.f = fixture()
        folder = Path(cls.tmp.name)
        manifest = folder / "fixture.json"
        manifest.write_text(json.dumps(cls.f))
        cls.files = []
        for engine, command in [
            ("python-pptx", [sys.executable, str(HERE / "render_python.py")]),
            ("pptxgenjs", ["node", str(HERE / "render_js.cjs")]),
        ]:
            output = folder / (engine + ".pptx")
            subprocess.run([*command, str(manifest), str(output)], check=True)
            cls.files.append(output)

    def test_source_and_interval_reconciliation(self):
        self.assertEqual(self.f, json.loads((SAMPLE / "fixture.json").read_text()))
        self.assertEqual(self.f["slides"][1]["table"][-1], ["Total", "3,000", "3,000", "0"])
        self.assertEqual(self.f["slides"][3]["table"][-1], ["95% interval", "-0.74 to +4.74 pp"])

    def test_authored_outputs_and_delivered_exports(self):
        for path in self.files:
            with self.subTest(engine=path.stem):
                counts = inspect_package(self.f, path)
                self.assertEqual(counts["workbooks"], 2)
                self.assertEqual(inspect_package(self.f, SAMPLE / path.name), counts)
                self.assertEqual(inspect_pdf(self.f, SAMPLE / path.with_suffix(".pdf").name), 71)

    def test_real_edit_and_reopen(self):
        for path in self.files:
            with self.subTest(engine=path.stem):
                doc = Presentation(path)
                slide = doc.slides[0]
                chart = next(s.chart for s in slide.shapes if s.has_chart)
                spec = deepcopy(self.f["slides"][0]["chart"])
                spec["values"][0] = 1.15
                data = CategoryChartData()
                data.categories = spec["labels"]
                data.add_series(spec["name"], spec["values"])
                chart.replace_data(data)
                slide.shapes[0].text = "Synthetic edit trial"
                slide.notes_slide.notes_text_frame.text = "Only the test copy was edited."
                stream = BytesIO()
                doc.save(stream)
                edited = Presentation(stream).slides[0]
                self.assertEqual(edited.shapes[0].text, "Synthetic edit trial")
                self.assertEqual(edited.notes_slide.notes_text_frame.text, "Only the test copy was edited.")
                self.assertTrue(check_chart(next(s.chart for s in edited.shapes if s.has_chart), spec, True))

    def test_workbook_mismatch_fails_with_intact_chart_cache(self):
        for path in self.files:
            with self.subTest(engine=path.stem):
                slide = Presentation(path).slides[0]
                chart = next(s.chart for s in slide.shapes if s.has_chart)
                part = chart.part.chart_workbook.xlsx_part
                book = load_workbook(BytesIO(part.blob))
                book.active["B2"] = 99
                stream = BytesIO()
                book.save(stream)
                part.blob = stream.getvalue()
                with self.assertRaisesRegex(ValueError, "workbook val differs"):
                    check_chart(chart, self.f["slides"][0]["chart"], True)

    def test_initial_geometry_and_bar_width_defects_fail(self):
        doc = Presentation(self.files[1])
        chart = next(s.chart for s in doc.slides[0].shapes if s.has_chart)
        chart.plots[0].gap_width = 150
        with self.assertRaisesRegex(ValueError, "bar geometry"):
            check_chart(chart, self.f["slides"][0]["chart"], True)
        chart.plots[0].gap_width = 80
        shape = next(s for s in doc.slides[1].shapes if s.has_table)
        shape.width = 12 * 914400
        stream = BytesIO()
        doc.save(stream)
        with self.assertRaisesRegex(ValueError, "exhibit bounds"):
            inspect_package(self.f, stream)
