"""Check the skill folder is complete and its files agree with each other."""

import re
import unittest

from helpers import ROOT, SKILL

from ledger import STATUSES

SKILL_MD = (SKILL / "SKILL.md").read_text(encoding="utf-8")


def frontmatter():
    match = re.match(r"^---\n(.*?)\n---\n", SKILL_MD, re.S)
    if not match:
        raise AssertionError("SKILL.md must start with a --- frontmatter block")
    fields = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields


class SkillTests(unittest.TestCase):
    def test_name_matches_folder(self):
        name = frontmatter().get("name")
        self.assertEqual(name, SKILL.name)
        self.assertRegex(name, r"^[a-z0-9-]{1,64}$")

    def test_description_length(self):
        description = frontmatter().get("description", "")
        self.assertGreater(len(description), 50)
        self.assertLessEqual(len(description), 1024)

    def test_every_referenced_file_exists(self):
        paths = set(re.findall(r"`((?:references|scripts)/[\w./-]+)`", SKILL_MD))
        paths |= set(re.findall(r"/((?:references|scripts)/[\w.-]+\.\w+)", SKILL_MD))
        self.assertIn("scripts/ledger.py", paths)
        self.assertIn("scripts/render_card.py", paths)
        for path in sorted(paths):
            with self.subTest(path=path):
                self.assertTrue((SKILL / path).is_file(), f"{path} is missing")

    def test_steps_are_numbered_in_order(self):
        steps = [int(n) for n in re.findall(r"^## Step (\d+):", SKILL_MD, re.M)]
        self.assertEqual(steps, list(range(1, len(steps) + 1)))

    def test_guess_catalogue_has_twelve_types(self):
        catalogue = (SKILL / "references" / "guess-types.md").read_text(encoding="utf-8")
        numbers = [int(n) for n in re.findall(r"^## (\d+)\. ", catalogue, re.M)]
        self.assertEqual(numbers, list(range(1, 13)))

    def test_format_and_checker_agree_on_statuses(self):
        spec = (SKILL / "references" / "ledger-format.md").read_text(encoding="utf-8")
        documented = re.findall(r"^\| (OPEN|CONFIRMED|CHANGED|ASSUMED) \|", spec, re.M)
        self.assertEqual(tuple(documented), STATUSES)

    def test_scoring_guide_states_the_asking_rule(self):
        scoring = (SKILL / "references" / "scoring.md").read_text(encoding="utf-8")
        self.assertIn("Risk is 6 or more", scoring)
        self.assertIn("Cost if wrong is 3 and chance wrong is 2 or more", scoring)
        self.assertIn("at most 5 questions", scoring.lower())

    def test_readme_links_resolve(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for link in re.findall(r"\]\(((?!https?:)[^)#]+)\)", readme):
            with self.subTest(link=link):
                self.assertTrue((ROOT / link).exists(), f"README links to missing {link}")


if __name__ == "__main__":
    unittest.main()
