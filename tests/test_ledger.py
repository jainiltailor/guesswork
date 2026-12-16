import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from helpers import EXAMPLE, guess, ledger

from ledger import main, needs_asking, parse, summarise, validate


def problems(text):
    return validate(parse(text))


class ParseTests(unittest.TestCase):
    def test_example_parses(self):
        parsed = parse(EXAMPLE)
        self.assertTrue(parsed["task"].startswith("Add a button"))
        self.assertEqual([g["id"] for g in parsed["guesses"]], ["G1", "G2", "G3", "G4", "G5", "G6"])
        self.assertEqual(parsed["guesses"][0]["fields"]["Status"], "CHANGED")

    def test_example_is_valid(self):
        self.assertEqual(problems(EXAMPLE), [])


class ValidateTests(unittest.TestCase):
    def assertProblem(self, text, fragment):
        found = problems(text)
        self.assertTrue(any(fragment in p for p in found), f"expected {fragment!r} in {found}")

    def test_missing_task(self):
        self.assertProblem(ledger(guess(1), task=None), "Task:")

    def test_no_guesses(self):
        self.assertProblem("# Guesswork ledger\n\nTask: x\n", "No guesses")

    def test_score_out_of_range(self):
        self.assertProblem(ledger(guess(1, cost=5)), "must be 1, 2 or 3")

    def test_unknown_status(self):
        self.assertProblem(ledger(guess(1, status="MAYBE")), "Status must be one of")

    def test_changed_needs_answer(self):
        self.assertProblem(ledger(guess(1, status="CHANGED")), "needs an 'Answer'")

    def test_answer_needs_changed(self):
        self.assertProblem(ledger(guess(1, status="CONFIRMED", answer="No")), "Use CHANGED")

    def test_duplicate_id(self):
        self.assertProblem(ledger(guess(1), guess(1)), "more than once")

    def test_ids_must_go_up(self):
        self.assertProblem(ledger(guess(2), guess(1)), "out of order")

    def test_missing_field(self):
        text = ledger(guess(1)).replace("- Why: Nothing in the request says otherwise.\n", "")
        self.assertProblem(text, "missing 'Why'")


class AskingRuleTests(unittest.TestCase):
    def rule(self, cost, chance):
        return needs_asking(parse(ledger(guess(1, cost=cost, chance=chance)))["guesses"][0])

    def test_rule_matches_scoring_guide(self):
        cases = {(3, 3): True, (3, 2): True, (2, 3): True, (3, 1): False,
                 (2, 2): False, (1, 3): False, (1, 1): False}
        for (cost, chance), expected in cases.items():
            with self.subTest(cost=cost, chance=chance):
                self.assertEqual(self.rule(cost, chance), expected)


class SummaryTests(unittest.TestCase):
    def test_example_summary(self):
        info = summarise(parse(EXAMPLE))
        self.assertEqual(info["total"], 6)
        self.assertEqual(info["asked"], 2)
        self.assertEqual(info["changed"], ["G1", "G4"])
        self.assertEqual(info["open"], [])
        self.assertEqual([item["id"] for item in info["worth_a_look"]], ["G2", "G3"])

    def test_flags_risky_assumed_and_unlinked(self):
        text = ledger(guess(1, cost=3, chance=3, where="a.py:1"), guess(2, status="CONFIRMED"))
        info = summarise(parse(text))
        self.assertEqual(info["should_have_asked"], ["G1"])
        self.assertEqual(info["not_linked"], ["G2"])

    def test_open_guesses_are_not_counted_as_unlinked(self):
        info = summarise(parse(ledger(guess(1, status="OPEN"))))
        self.assertEqual(info["open"], ["G1"])
        self.assertEqual(info["not_linked"], [])


class CommandLineTests(unittest.TestCase):
    def run_cli(self, text, *args):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ledger.md"
            path.write_text(text, encoding="utf-8")
            out, err = StringIO(), StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                code = main([args[0], str(path), *args[1:]])
            return code, out.getvalue(), err.getvalue()

    def test_check_valid(self):
        code, out, _ = self.run_cli(EXAMPLE, "check")
        self.assertEqual(code, 0)
        self.assertIn("6 guesses", out)

    def test_final_fails_when_open(self):
        code, _, err = self.run_cli(ledger(guess(1, status="OPEN")), "check", "--final")
        self.assertEqual(code, 1)
        self.assertIn("G1 still OPEN", err)

    def test_invalid_ledger_fails(self):
        code, _, err = self.run_cli(ledger(guess(1, cost=9)), "check")
        self.assertEqual(code, 1)
        self.assertIn("problems", err)

    def test_summary_json(self):
        code, out, _ = self.run_cli(EXAMPLE, "summary", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["by_status"]["ASSUMED"], 4)

    def test_missing_file(self):
        err = StringIO()
        with redirect_stderr(err):
            code = main(["check", "no/such/ledger.md"])
        self.assertEqual(code, 1)
        self.assertIn("Cannot read", err.getvalue())


if __name__ == "__main__":
    unittest.main()
