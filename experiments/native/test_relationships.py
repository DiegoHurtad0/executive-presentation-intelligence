from io import BytesIO
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from chart_relationships import C, P, check_relationships

DECK = Path(__file__).resolve().parents[2] / "examples/native-study/python-pptx.pptx"


class PackageRelationshipTests(unittest.TestCase):
    def mutate(self, part, edit):
        stream = BytesIO()
        with ZipFile(DECK) as original, ZipFile(stream, "w") as output:
            for name in original.namelist():
                data = original.read(name)
                if name == part:
                    root = ET.fromstring(data)
                    edit(root)
                    data = ET.tostring(root)
                output.writestr(name, data)
        return stream

    def test_missing_workbook_reference_with_intact_cache(self):
        damaged = self.mutate(
            "ppt/charts/chart1.xml",
            lambda root: root.remove(root.find(C + "externalData")),
        )
        with self.assertRaisesRegex(ValueError, "embedded workbook"):
            check_relationships(damaged)
        check_relationships(damaged, require_workbook=False)

    def test_missing_workbook_target(self):
        damaged = self.mutate(
            "ppt/charts/_rels/chart1.xml.rels",
            lambda root: root[0].set("Target", "missing.xlsx"),
        )
        with self.assertRaisesRegex(ValueError, "missing package target"):
            check_relationships(damaged)

    def test_broken_slide_chart_relation(self):
        def corrupt(root):
            link = next(
                r
                for r in root.findall(P + "Relationship")
                if r.get("Type").endswith("/chart")
            )
            link.set("Id", "unreferenced")

        damaged = self.mutate("ppt/slides/_rels/slide1.xml.rels", corrupt)
        with self.assertRaisesRegex(ValueError, "broken chart relationship"):
            check_relationships(damaged)
