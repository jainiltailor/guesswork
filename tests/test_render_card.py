import tempfile
import unittest
import xml.dom.minidom
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from helpers import EXAMPLE, guess, ledger

from ledger import parse
from render_card import headline, main, render_card


class HeadlineTests(unittest.TestCase):
    def test_example(self):
        self.assertEqual(headline(parse(EXAMPLE), "Claude"),
                         ("Claude made 6 guesses.", "2 needed you. 2 were wrong."))

    def test_single_guess_uses_singular(self):
        text = ledger(guess(1, status="CHANGED", answer="No"))
        self.assertEqual(headline(parse(text), "The AI"),
                         ("The AI made 1 guess.", "1 needed you. 1 was wrong."))

    def test_nothing_asked(self):
        self.assertEqual(headline(parse(ledger(guess(1), guess(2))), "The AI")[1],
                         "None were risky enough to ask about.")

    def test_all_held_up_and_open(self):
        text = ledger(guess(1, status="CONFIRMED"), guess(2, status="OPEN"))
        self.assertEqual(headline(parse(text), "The AI")[1], "2 needed you. All held up. 1 still open.")


class RenderTests(unittest.TestCase):
    def test_example_is_valid_svg(self):
        svg = render_card(parse(EXAMPLE), "Claude")
        xml.dom.minidom.parseString(svg)
        self.assertIn("Caught before it shipped", svg)
        self.assertIn("You said: Use the last 30 days", svg)

    def test_special_characters_are_escaped(self):
        text = ledger(guess(1, status="CHANGED", answer='<script>alert("x")</script> & more'),
                      task="Fix <b>bold</b> & co")
        svg = render_card(parse(text), "The AI")
        xml.dom.minidom.parseString(svg)
        self.assertNotIn("<script>", svg)

    def test_many_guesses_use_an_overflow_tile(self):
        text = ledger(*[guess(n) for n in range(1, 48)])
        svg = render_card(parse(text), "The AI")
        self.assertIn(">+30<", svg)
        self.assertIn(">G17<", svg)
        self.assertNotIn(">G18<", svg)

    def test_long_text_is_shortened(self):
        long_answer = "word " * 100
        svg = render_card(parse(ledger(guess(1, status="CHANGED", answer=long_answer))), "The AI")
        self.assertIn("…", svg)


class CommandLineTests(unittest.TestCase):
    def test_writes_svg(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "ledger.md"
            source.write_text(EXAMPLE, encoding="utf-8")
            output = Path(folder) / "out" / "card.svg"
            with redirect_stdout(StringIO()):
                code = main([str(source), "-o", str(output), "--agent", "Claude"])
            self.assertEqual(code, 0)
            xml.dom.minidom.parse(str(output))

    def test_invalid_ledger_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "ledger.md"
            source.write_text(ledger(guess(1, cost=7)), encoding="utf-8")
            with redirect_stderr(StringIO()) as err:
                code = main([str(source), "-o", str(Path(folder) / "card.svg")])
            self.assertEqual(code, 1)
            self.assertIn("ledger.py check", err.getvalue())


if __name__ == "__main__":
    unittest.main()
