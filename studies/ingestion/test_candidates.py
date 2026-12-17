from copy import deepcopy
from decimal import Decimal as D
import json
import unittest
from jsonschema import validate

from evaluate import HERE, read_json, source, report
from candidate_claims import evaluate, ingest
from claim_contract import context, inference, interval_relation
from design_theme import theme, css


class CandidateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ctx = source("depot")
        cls.clean = {
            "claims": [
                dict(
                    ref=k,
                    text=v["value"],
                    location=v["locations"][0],
                    evidence=v["evidence"],
                )
                for k, v in cls.ctx["requirements"].items()
            ]
        }

    def change(self, target, **kwargs):
        d = deepcopy(self.clean)
        next(c for c in d["claims"] if c["ref"] == target).update(kwargs)
        return evaluate(d, self.ctx)

    def test_control_and_closed_loop(self):
        result = evaluate(self.clean, self.ctx)
        self.assertEqual(
            (result["first"]["status"], result["attempts"]), ("verified", 0)
        )
        corrected = self.change("exchange.se", text="1.22 pp")
        self.assertEqual(corrected["final"]["status"], "verified")
        self.assertEqual(corrected["changes"][0]["before"], "1.22 pp")
        self.assertEqual(corrected["attempts"], 1)
        unit = self.ctx["ledger"]["exchange"]["values"]["se"]["display"]
        self.assertEqual(corrected["changes"][0]["after"], unit)

    def test_boundary_relations(self):
        for lo, hi, target, want in [
            (-2, -1, 0, "below"),
            (1, 2, 0, "above"),
            (-1, 1, 0, "crosses"),
            (0, 1, 0, "touches_lower"),
            (-1, 0, 0, "touches_upper"),
            (0, 0, 0, "equal"),
            (1, 3, 2, "crosses"),
            (2, 3, 2, "touches_lower"),
            (1, 2, 2, "touches_upper"),
        ]:
            self.assertEqual(interval_relation(D(lo), D(hi), D(target)), want)

        def classify(lo, point, hi, ref):
            return inference(
                {
                    k: {"raw": str(v)}
                    for k, v in zip(
                        ("lower", "effect", "upper", "threshold"), (lo, point, hi, ref)
                    )
                }
            )

        boundary = classify(-1, 2, 5, 2)
        self.assertTrue(boundary["point_reaches_threshold"])
        self.assertFalse(boundary["interval_supports_at_least_threshold"])
        equality = classify(2, 3, 4, 2)
        self.assertTrue(equality["interval_supports_at_least_threshold"])
        self.assertFalse(equality["interval_supports_strictly_above_threshold"])

    def test_units_population_and_rule(self):
        for ref, text, code in [
            ("exchange.se", "USD 1.85", "unit_mismatch"),
            ("exchange.effect", "−4%", "unit_mismatch"),
            ("exchange.control_n", "900", "population_changed"),
            ("exchange.threshold", "2 pp", "decision_rule_changed"),
            ("exchange.confidence", "99%", "decision_rule_changed"),
            ("exchange.upper", "1.6 pp", "threshold_attainment_changed"),
            ("exchange.se", "1,2,3 pp", "unmapped_numeric_text"),
        ]:
            with self.subTest(ref=ref, text=text):
                result = self.change(ref, text=text)
                self.assertEqual(result["final"]["status"], "review_required")
                self.assertIn(code, {d["code"] for d in result["final"]["defects"]})
        self.assertEqual(
            self.change("exchange.se", text="1.85 percentage points")["first"][
                "defects"
            ][0]["code"],
            "numeric_format",
        )

    def test_source_policy_and_exclusions(self):
        depot = HERE / "depot"
        packet = (depot / "source.md").read_bytes()
        review = read_json(depot / "reviewed-inputs.json")
        policy = read_json(HERE / "policies/depot.json")
        self.assertEqual(self.ctx["exclusions"][0]["location"], "register")
        bad_clause = deepcopy(policy)
        bad_clause["qualifiers"][0]["text"] = "the current depots."
        with self.assertRaisesRegex(ValueError, "untraceable approved qualifier"):
            context(packet, review, bad_clause)
        holdout = source("holdout")
        self.assertEqual(
            holdout["requirements"]["net.lift_3_loss_16000_per_eligible"]["value"],
            "USD +0.05 per request",
        )
        with self.assertRaisesRegex(ValueError, "wrong source packet"):
            context(packet + b" ", review, policy)
        policy["exclusions"][0]["reason"] = "No stockout occurred."
        with self.assertRaisesRegex(ValueError, "untraceable"):
            context(packet, review, policy)

    def test_cross_format_entry_and_palette_contract(self):
        from cross_format import material, slides

        with self.assertRaisesRegex(ValueError, "open release defects"):
            material(read_json(HERE / "depot/structured-repeat/answer.txt"))
        accepted = material(read_json(HERE / "depot/structured/answer.txt"))
        fixture = slides(accepted)
        for item in fixture["slides"]:
            self.assertEqual(
                item["native_style"]["font"], theme()["typography"]["primary_font"]
            )
        for k in "ABCDEF":
            self.assertIn("--epi-title: " + theme(k)["colors"]["title"], css(theme(k)))

    def test_host_schema_cannot_approve_references_or_meaning(self):
        from registry_prompt import output_schema, prompt

        folder = HERE / "depot/constrained"
        schema = output_schema()
        self.assertEqual(schema, read_json(folder / "output-schema.json"))
        self.assertEqual(prompt(), (folder / "prompt.txt").read_text())
        for path in [folder / "answer.txt", folder / "repeat/answer.txt"]:
            actual = read_json(path)
            validate(actual, schema)
            self.assertEqual(evaluate(actual, self.ctx)["attempts"], 0)
        for ref, override in [
            ("exchange.lower", dict(text="{{exchange.upper}}")),
            ("exchange.interval_vs_zero", dict(text="above")),
            ("exchange.effect", dict(evidence=["R4"])),
            ("policy.risk", dict(location="notes")),
        ]:
            d = deepcopy(actual)
            next(c for c in d["claims"] if c["ref"] == ref).update(override)
            validate(d, schema)
            self.assertEqual(
                evaluate(d, self.ctx)["final"]["status"], "review_required"
            )

    def test_free_depot_scenario_coordinates(self):
        draft = read_json(HERE / "depot/free/answer.txt")
        result = evaluate(draft, self.ctx, correct=False)
        self.assertFalse(
            any(ref.startswith("net.") for ref in result["first"]["missing"])
        )
        self.assertIn("exchange.se", result["first"]["missing"])
        draft[4]["rows"][0][1] = draft[4]["rows"][0][1].replace("6,600", "6,700")
        result = evaluate(draft, self.ctx, correct=False)
        self.assertTrue(
            any(
                d["code"] == "scenario_value" and d["ref"] == "net.lift_m2_loss_0"
                for d in result["first"]["defects"]
            )
        )

    def test_semantic_stops(self):
        for ref, mutation, code in [
            ("exchange.effect", {"text": "+3.00 pp"}, "direction_changed"),
            (
                "exchange.interval_vs_threshold",
                {"text": "above"},
                "interpretation_mismatch",
            ),
            (
                "policy.decision",
                {"text": "Approval granted immediately."},
                "qualifier_mismatch",
            ),
            (
                "policy.alternative",
                {"text": "Self-service proves equivalence."},
                "qualifier_mismatch",
            ),
            ("policy.risk", {"location": "register"}, "wrong_location"),
            ("exchange.se", {"evidence": ["R3"]}, "insufficient_evidence"),
            ("exchange.effect", {"ref": "exchange.unknown"}, "unknown_reference"),
            (
                "exchange.se",
                {"text": "The estimate is the SE."},
                "unmapped_numeric_text",
            ),
            ("policy.authority", {"evidence": ["R0"]}, "unknown_source"),
        ]:
            with self.subTest(code):
                r = self.change(ref, **mutation)
                self.assertEqual(r["final"]["status"], "review_required")
                self.assertIn(code, {d["code"] for d in r["final"]["defects"]})

    def test_missing_numeric_and_downside(self):
        for ref, status in [
            ("net.lift_4_loss_0", "verified"),
            ("exchange.se", "verified"),
            ("net.lift_0_loss_7000", "review_required"),
            ("policy.gate", "review_required"),
        ]:
            d = deepcopy(self.clean)
            d["claims"] = [c for c in d["claims"] if c["ref"] != ref]
            r = evaluate(d, self.ctx)
            self.assertIn(ref, r["first"]["missing"])
            self.assertEqual(r["final"]["status"], status)

    def test_original_holdout_regressions(self):
        folder = HERE.parent / "reliability/evaluation/holdout/verified"
        r = report("holdout", folder / "repeat/answer.txt")
        want = {
            "trial.se",
            "routing.se",
            *(f"net.lift_5_loss_{loss}" for loss in (0, 8000, 16000)),
        }
        self.assertTrue(want <= set(r["first"]["missing"]))
        self.assertTrue(
            want <= {c["ref"] for c in r["changes"] if c["action"] == "supply"}
        )
        self.assertEqual(r["final"]["status"], "review_required")
        r = report("holdout", folder / "answer.txt")
        self.assertTrue(
            any(
                d["claim"] == "/1/notes" and d["code"] == "threshold_interpretation"
                for d in r["final"]["defects"]
            )
        )
        self.assertIn(
            "below the four-point",
            next(c for c in r["final"]["claims"] if c["id"] == "/1/notes")["text"],
        )

    def test_structural_rejection_and_original_preservation(self):
        for d in (
            [],
            {},
            {"claims": []},
            {
                "claims": [
                    dict(
                        ref="exchange.se",
                        text="1 pp",
                        evidence=["R2"],
                        location="notes",
                        status="verified",
                    )
                ]
            },
        ):
            with self.assertRaises(ValueError):
                ingest(d)
        d = deepcopy(self.clean)
        before = json.dumps(d)
        evaluate(d, self.ctx)
        self.assertEqual(before, json.dumps(d))

    def test_independent_depot_oracle(self):
        vals = self.ctx["ledger"]["exchange"]["values"]
        self.assertEqual(
            [vals[k]["display"] for k in ("effect", "lower", "upper")],
            ["−4.00 pp", "−7.63 pp", "−0.37 pp"],
        )
        nets = self.ctx["ledger"]["net"]
        self.assertEqual(
            [int(nets["values"][row["id"]]["raw"]) for row in nets["scenarios"]],
            [-6600, -9100, -13600, -1800, -4300, -8800, 7800, 5300, 800],
        )
