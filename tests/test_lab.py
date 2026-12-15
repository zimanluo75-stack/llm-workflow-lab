import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from workflow_lab.grader import InputError, grade, load_lesson, read_json


ROOT = Path(__file__).resolve().parent.parent
FOLDERS = {
    "rewrite": "01-rewrite",
    "handoff": "02-handoff",
    "audit": "03-audit",
}


class GradeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lessons = {
            name: load_lesson(ROOT / "lessons" / folder) for name, folder in FOLDERS.items()
        }

    def fixture(self, lesson, name="reference"):
        path = self.lessons[lesson].directory / "examples" / f"{name}.json"
        return read_json(path)

    def grade(self, lesson, response):
        return grade(self.lessons[lesson], response)

    def codes(self, result):
        return {issue["code"] for issue in result["issues"]}

    def test_references_cover_every_required_claim(self):
        for lesson, expected in (("rewrite", 3), ("handoff", 5), ("audit", 4)):
            with self.subTest(lesson=lesson):
                result = self.grade(lesson, self.fixture(lesson))
                self.assertTrue(result["passed"])
                self.assertEqual(
                    result["evidence_coverage"],
                    {"supported": expected, "required": expected, "percent": 100.0},
                )

    def test_weak_fixtures_fail_for_reproducible_reasons(self):
        examples = (
            ("rewrite", (1, 3), {"evidence_not_allowed", "missing_claim", "missing_unknown"}),
            ("handoff", (2, 5), {"claim_value", "missing_claim", "unknown_value"}),
            ("audit", (2, 4), {"evidence_not_allowed", "incomplete_support", "unexpected_claim"}),
        )
        for lesson, coverage, required_codes in examples:
            with self.subTest(lesson=lesson):
                result = self.grade(lesson, self.fixture(lesson, "weak"))
                self.assertFalse(result["passed"])
                score = result["evidence_coverage"]
                self.assertEqual((score["supported"], score["required"]), coverage)
                self.assertTrue(required_codes <= self.codes(result))

    def test_comparison_needs_both_evidence_spans(self):
        response = self.fixture("audit")
        entry = next(claim for claim in response["claims"] if claim["id"] == "draft_disagrees")
        entry["evidence"].pop()
        result = self.grade("audit", response)
        self.assertEqual(result["evidence_coverage"]["supported"], 3)
        self.assertIn("incomplete_support", self.codes(result))

    def test_alternative_multiline_span_and_crlf_are_accepted(self):
        response = self.fixture("audit")
        entry = next(claim for claim in response["claims"] if claim["id"] == "session_minutes")
        entry["evidence"] = [{
            "source": "V2", "start": 1, "end": 2,
            "quote": "\r\n".join(self.lessons["audit"].sources["V2"][:2]),
        }]
        self.assertTrue(self.grade("audit", response)["passed"])

    def test_exact_quote_rejects_trailing_space(self):
        response = self.fixture("rewrite")
        response["claims"][0]["evidence"][0]["quote"] += " "
        result = self.grade("rewrite", response)
        self.assertIn("quote_mismatch", self.codes(result))
        self.assertEqual(result["evidence_coverage"]["supported"], 2)

    def test_unknown_source_and_reversed_range(self):
        response = self.fixture("rewrite")
        changed = response["claims"][0]["evidence"][0]
        changed["source"] = "MISSING"
        response["claims"][1]["evidence"][0].update(start=3, end=2)
        codes = self.codes(self.grade("rewrite", response))
        self.assertIn("unknown_source", codes)
        self.assertIn("line_range", codes)

    def test_booleans_cannot_pass_as_integers(self):
        response = self.fixture("rewrite")
        entry = next(claim for claim in response["claims"] if claim["id"] == "comparison_group")
        entry["value"] = 0
        self.assertIn("claim_value", self.codes(self.grade("rewrite", response)))

    def test_exact_but_unapproved_evidence_does_not_boost_coverage(self):
        response = self.fixture("rewrite")
        response["claims"][0]["evidence"].append({
            "source": "N", "start": 5, "end": 5,
            "quote": self.lessons["rewrite"].sources["N"][4],
        })
        result = self.grade("rewrite", response)
        self.assertIn("evidence_not_allowed", self.codes(result))
        self.assertEqual(result["evidence_coverage"]["supported"], 2)

    def test_duplicate_evidence_is_rejected(self):
        response = self.fixture("rewrite")
        evidence = response["claims"][0]["evidence"]
        evidence.append(copy.deepcopy(evidence[0]))
        self.assertIn("duplicate_evidence", self.codes(self.grade("rewrite", response)))

    def test_duplicate_claim_ids_are_malformed(self):
        response = self.fixture("rewrite")
        response["claims"].append(copy.deepcopy(response["claims"][0]))
        with self.assertRaisesRegex(InputError, "duplicate claim id"):
            self.grade("rewrite", response)

    def test_wrong_lesson_and_schema_are_malformed(self):
        response = self.fixture("rewrite")
        with self.assertRaisesRegex(InputError, "response.lesson"):
            self.grade("audit", response)
        response["schema_version"] = True
        with self.assertRaisesRegex(InputError, "schema_version"):
            self.grade("rewrite", response)

    def test_missing_unknown_can_fail_at_full_evidence_coverage(self):
        response = self.fixture("rewrite")
        response["unknowns"] = {}
        result = self.grade("rewrite", response)
        self.assertEqual(result["evidence_coverage"]["percent"], 100.0)
        self.assertFalse(result["passed"])
        self.assertIn("missing_unknown", self.codes(result))

    def test_known_claim_cannot_also_be_marked_unknown(self):
        response = self.fixture("rewrite")
        response["unknowns"]["session_count"] = "not_tested"
        self.assertIn("conflicting_status", self.codes(self.grade("rewrite", response)))

    def test_rejects_duplicate_json_keys_and_non_json_numbers(self):
        for value, reason in (
            ('{"fields": {"x": "old", "x": "new"}}', "duplicate JSON key"),
            ('{"number": NaN}', "not a JSON value"),
        ):
            with self.subTest(value=value), patch("workflow_lab.grader.read_text", return_value=value):
                with self.assertRaisesRegex(InputError, reason):
                    read_json(Path("synthetic.json"))


class CommandTests(unittest.TestCase):
    def call(self, *args):
        return subprocess.run(
            [sys.executable, "-B", "-m", "workflow_lab", *args],
            capture_output=True, encoding="utf-8", cwd=ROOT, timeout=10,
        )

    def test_catalog_lists_the_three_lessons(self):
        result = self.call("lessons")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([line.split()[0] for line in result.stdout.splitlines()], list(FOLDERS))

    def test_demo_checks_both_outcomes_for_all_lessons(self):
        result = self.call("demo", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        records = json.loads(result.stdout)
        self.assertEqual(len(records), 6)
        self.assertTrue(all(record["matches_expected_status"] for record in records))
        self.assertEqual([record["passed"] for record in records], [False, True] * 3)

    def test_grade_exit_codes_distinguish_fail_and_input_error(self):
        path = "lessons/01-rewrite/examples/weak.json"
        failed = self.call("grade", "rewrite", path, "--json")
        self.assertEqual(failed.returncode, 1, failed.stderr)
        self.assertFalse(json.loads(failed.stdout)["passed"])
        malformed = self.call("grade", "audit", path)
        self.assertEqual(malformed.returncode, 2)
        self.assertIn("response.lesson", malformed.stderr)

    def test_grade_valid_user_entry_point(self):
        result = self.call("grade", "audit", "lessons/03-audit/examples/reference.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PASS; evidence coverage 4/4 (100%)", result.stdout)

    def test_packet_includes_prompt_contract_sources_and_stable_line_numbers(self):
        result = self.call("packet", "audit")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Response format", result.stdout)
        self.assertIn("Source V2", result.stdout)
        self.assertIn("  2 | The released allowance is 20 minutes per session.", result.stdout)


if __name__ == "__main__":
    unittest.main()
