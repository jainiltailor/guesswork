"""The command-line tool and PROMPT.md, which let Guesswork work without an agent."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT

from ledger import load, validate

CLI = ROOT / "guesswork.py"


def run(*args, cwd):
    return subprocess.run([sys.executable, str(CLI), *map(str, args)], cwd=cwd,
                          capture_output=True, text=True, encoding="utf-8")


class CommandLineTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        self.ledger = self.folder / ".guesswork" / "ledger.md"

    def go(self, *args):
        result = run(*args, cwd=self.folder)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def start(self):
        self.go("new", "Export this month's orders")
        self.go("add", "Which month", "--guess", "Calendar month, UTC",
                "--why", "The request says this month", "--cost", "3", "--chance", "2")
        self.go("add", "Currency", "--guess", "Pounds", "--why", "UK shop",
                "--cost", "1", "--chance", "1")

    def statuses(self):
        return {g["id"]: g["fields"]["Status"] for g in load(self.ledger)["guesses"]}

    def test_a_whole_run_by_hand(self):
        self.start()
        self.assertEqual(self.statuses(), {"G1": "OPEN", "G2": "ASSUMED"})
        self.assertIn("G1. Calendar month, UTC", self.go("ask"))
        self.assertEqual(run("check", "--final", cwd=self.folder).returncode, 1)

        self.go("answer", "G1", "last 30 days")
        self.go("where", "G1", "shop/export.py:18")
        self.go("where", "G1", "shop/views.py:7")
        self.go("where", "G2", "shop/export.py:30")
        self.assertEqual(validate(load(self.ledger)), [])
        self.go("check", "--final")

        guess = load(self.ledger)["guesses"][0]["fields"]
        self.assertEqual(guess["Status"], "CHANGED")
        self.assertEqual(guess["Answer"], "last 30 days")
        self.assertEqual(guess["Where"], "shop/export.py:18, shop/views.py:7")
        self.assertIn("1 asked (1 changed)", self.go("summary"))
        self.go("card")
        self.assertTrue((self.folder / ".guesswork" / "card.svg").exists())

    def test_answer_yes_confirms_and_replaces_an_old_answer(self):
        self.start()
        self.go("answer", "g1", "last 30 days")
        self.go("answer", "G1", "yes")
        fields = load(self.ledger)["guesses"][0]["fields"]
        self.assertEqual(fields["Status"], "CONFIRMED")
        self.assertNotIn("Answer", fields)

    def test_accept_every_open_default(self):
        self.start()
        self.go("add", "Cancelled orders", "--why", "Not said", "--cost", "3", "--chance", "3")
        self.go("answer", "open", "yes")
        self.assertEqual(self.statuses(), {"G1": "CONFIRMED", "G2": "ASSUMED", "G3": "CONFIRMED"})
        self.assertIn("Nothing needs an answer", self.go("ask"))

    def test_mistakes_are_explained(self):
        self.start()
        for args in (("answer", "G9", "yes"), ("add", "X", "--why", "w", "--cost", "4",
                                               "--chance", "1"), ("new", "Another task")):
            result = run(*args, cwd=self.folder)
            self.assertEqual(result.returncode, 1, args)
            self.assertIn("Error", result.stderr)
        self.assertEqual(len(load(self.ledger)["guesses"]), 2)

    def test_commands_need_a_ledger(self):
        result = run("ask", cwd=self.folder)
        self.assertEqual(result.returncode, 1)
        self.assertIn("guesswork.py new", result.stderr)

    def test_types_and_prompt(self):
        types = self.go("types")
        self.assertIn("12. Definition of done", types)
        self.assertIn("Guesswork: instructions for any AI chat", self.go("prompt"))

    def test_example_ledger_passes(self):
        self.go("check", "--final", "--ledger", ROOT / "examples" / "ledger-example.md")


class PromptTests(unittest.TestCase):
    def test_prompt_is_up_to_date(self):
        result = subprocess.run([sys.executable, str(ROOT / "tools" / "build_prompt.py"),
                                 "--check"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_prompt_holds_the_skill_and_every_reference(self):
        prompt = (ROOT / "PROMPT.md").read_text(encoding="utf-8")
        self.assertIn("## Step 8: Finish", prompt)
        for reference in (ROOT / "skills" / "guesswork" / "references").glob("*.md"):
            self.assertIn(f"`references/{reference.name}`", prompt)


if __name__ == "__main__":
    unittest.main()
