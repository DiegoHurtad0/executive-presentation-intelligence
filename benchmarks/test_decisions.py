"""Source-specific benchmark oracles and regressions for the two native layouts."""

from copy import deepcopy
from fractions import Fraction
from math import sqrt
import os
from pathlib import Path
import sys
import unittest

from pptx import Presentation

from check_outputs import check

CASES = Path(__file__).resolve().parent
sys.path.insert(0, str(CASES.parent / "scripts"))
from render_decision import compose, fit_lines
from validate_deck import calculate, read_json, validate_deck

FONT_DIR = os.environ.get("EPI_TEST_FONT_DIR")
CASES_LIST = ["architecture", "commercial", "experiment", "investment", "model-review"]


class DecisionBenchmarks(unittest.TestCase):
    def test_packets_and_delivered_artifacts(self):
        for name in CASES_LIST:
            with self.subTest(case=name):
                case = CASES / name
                self.assertEqual(validate_deck(read_json(case / "manifest.json")), [])
                report = check(case)
                self.assertEqual(report, read_json(case / "proof/qa.json"))
                self.assertEqual(report["editable_and_rendered_regions"], 20)

    def test_source_arithmetic(self):
        expected = {
            "architecture": [240 - 180],
            "commercial": [Fraction(23000, 20000), Fraction(42000, 40000)],
            "experiment": [2, 100 * Fraction(100, 1000), 100 * Fraction(120, 1000)],
            "investment": [600000 // 30, 24000 * 30 - 600000, 16000 * 30 - 600000],
            "model-review": [72 - 64],
        }
        for name, values in expected.items():
            with self.subTest(case=name):
                metrics = read_json(CASES / name / "manifest.json")["metrics"]
                self.assertEqual([calculate(m["calculation"]) for m in metrics], values)
        control, treatment = 100 / 1000, 120 / 1000
        margin = (
            1.96
            * 100
            * sqrt((control * (1 - control) + treatment * (1 - treatment)) / 1000)
        )
        endpoints = [
            round(100 * (treatment - control) + sign * margin, 2) for sign in (-1, 1)
        ]
        self.assertEqual(endpoints, [-0.74, 4.74])
        proof = read_json(CASES / "experiment/manifest.json")["claims"][-1]["statement"]
        self.assertIn("−0.74 to +4.74 percentage points", proof)

    def test_source_denominators_and_units(self):
        deck = read_json(CASES / "experiment/manifest.json")
        deck["metrics"][1]["unit"] = "x"
        self.assertTrue(any("requires unit %" in s for s in validate_deck(deck)))
        for parts, total in [("-1", "100"), ("101", "100"), ("1", "0")]:
            with self.subTest(parts=parts, total=total), self.assertRaises(ValueError):
                calculate(
                    dict(
                        operation="percentage-of-total",
                        numerators=[parts],
                        denominators=[total],
                    )
                )

    def test_reject_missing_or_duplicated_composition_claims(self):
        original = read_json(CASES / "architecture/manifest.json")
        for change in (
            "duplicate",
            "different title",
            "invalid layout",
            "different gate",
            "inform",
        ):
            with self.subTest(change=change):
                deck = deepcopy(original)
                slide = deck["slides"][0]
                if change == "duplicate":
                    slide["composition"]["sections"][0]["claim_id"] = "gate"
                elif change == "different title":
                    slide["title"] = "Unsupported conclusion"
                elif change == "invalid layout":
                    slide["layout"] = "L10"
                elif change == "different gate":
                    deck["decision"]["next_gate"] = "Approve full deployment today."
                else:
                    deck["decision"] = {
                        "purpose": "inform",
                        "question": "How fast is replay?",
                    }
                self.assertTrue(validate_deck(deck))

    def test_source_locators_clear_their_claims(self):
        for name in CASES_LIST:
            slide = Presentation(CASES / name / "proof/presentation.pptx").slides[1]
            shapes = {s.name: s for s in slide.shapes}
            for side in ("left", "right"):
                body, locator = shapes[side], shapes[side + " locators"]
                gap = (locator.top - body.top - body.height) / 914400
                self.assertAlmostEqual(gap, 0.28, places=3)

    def test_currency_units_stay_with_values(self):
        for name in ("commercial", "investment"):
            slide = Presentation(CASES / name / "proof/presentation.pptx").slides[1]
            for s in slide.shapes:
                if s.has_text_frame:
                    self.assertNotRegex(s.text, r"USD[\n\v]")

    @unittest.skipUnless(
        FONT_DIR, "set EPI_TEST_FONT_DIR to a directory containing Arial"
    )
    def test_current_composer_reproduces_saved_regions_and_notes(self):
        fonts = Path(FONT_DIR)
        for name in CASES_LIST:
            case = CASES / name
            deck = read_json(case / "manifest.json")
            prs, ghost, boxes = compose(
                deck, fonts / "Arial.ttf", fonts / "Arial Bold.ttf"
            )
            self.assertEqual(boxes, read_json(case / "proof/regions.json"))
            self.assertEqual(ghost, (case / "proof/ghost-deck.md").read_text())
            for s, model in zip(prs.slides, deck["slides"]):
                self.assertEqual(
                    s.notes_slide.notes_text_frame.text, model["speaker_notes"]
                )

    @unittest.skipUnless(
        FONT_DIR, "set EPI_TEST_FONT_DIR to a directory containing Arial"
    )
    def test_long_english_and_spanish_text(self):
        face = Path(FONT_DIR) / "Arial.ttf"
        for phrase in (
            "Review acquisition costs before reallocating the budget.",
            "Revise los costos de adquisición antes de reasignar el presupuesto.",
        ):
            self.assertGreater(len(fit_lines(phrase, face, 20, 3, 2)), 1)
            with self.assertRaisesRegex(ValueError, "too tall"):
                fit_lines(phrase, face, 20, 3, 0.3)
