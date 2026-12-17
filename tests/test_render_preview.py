import os
from pathlib import Path
import unittest

from scripts.validate_deck import ROOT, read_json

FONTS = os.environ.get("EPI_TEST_FONT_DIR", "")


@unittest.skipUnless(FONTS, "set EPI_TEST_FONT_DIR to a directory containing the two Arial font files")
class PreviewRenderTests(unittest.TestCase):
    def setUp(self):
        from scripts.render_preview import render

        self.render = render
        self.deck = read_json(ROOT / "examples/campaign/deck.json")
        self.font = Path(FONTS) / "Arial.ttf"
        self.bold = Path(FONTS) / "Arial Bold.ttf"

    def proof(self):
        return self.render(self.deck, "campaign-comparison", "A", self.font, self.bold)

    def test_threshold_behind_close_bar_label(self):
        proof = self.proof()
        self.assertEqual(proof.size, (1600, 900))

        # Remove the reference from the same fixture. The bar scale is unchanged
        # because the largest bar exceeds the reference value.
        chart = self.deck["exhibits"][0]["chart"]
        del chart["reference_value"]
        del chart["reference_label"]
        control = self.proof()
        label = (952, 469, 1000, 485)
        self.assertEqual(proof.crop(label).tobytes(), control.crop(label).tobytes())
        self.assertNotEqual(proof.tobytes(), control.tobytes())

    def test_overflow_and_missing_fonts_fail_loudly(self):
        self.deck["slides"][0]["title"] = "El rendimiento de las campañas publicitarias " * 10
        with self.assertRaisesRegex(ValueError, "title overflows"):
            self.proof()
        self.font = Path("/nonexistent/typeface.ttf")
        self.bold = self.font
        with self.assertRaises(OSError):
            self.proof()
