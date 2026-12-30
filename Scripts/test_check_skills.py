"""Regression tests for the skill entry-point validator."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_skills import validate


class SkillChecksTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def skill(self, folder, header, body="Instructions.\n", newline="\n"):
        path = self.root / folder / "SKILL.md"
        path.parent.mkdir()
        path.write_text(f"---\n{header}\n---\n{body}", encoding="utf-8", newline=newline)
        return path

    def test_valid_with_multiline_description_crlf(self):
        self.skill("test-skill", "name: test-skill\ndescription: >\n  Explain what and when.", newline="\r\n")
        self.skill("other-skill", "name: other-skill\ndescription: Another example.")
        (self.root / "LICENSE").write_text("license")
        self.assertEqual(validate(self.root), (2, []))

    def test_bad_structure_has_actionable_errors(self):
        self.skill("bad-skill", "name: another-name\ndescription: ''", body="")
        (self.root / "missing-entry").mkdir()
        _, errors = validate(self.root)
        for phrase in ("does not match folder", "nonempty description", "instructions", "regular SKILL.md"):
            self.assertTrue(any(phrase in error for error in errors), errors)

    def test_invalid_yaml_and_duplicate_names(self):
        self.skill("bad-yaml", "name: bad-yaml\ndescription: [")
        self.skill("copied", "name: original\ndescription: Example.")
        self.skill("original", "name: original\ndescription: Other.")
        _, errors = validate(self.root)
        self.assertTrue(any("cannot read front matter" in error for error in errors), errors)
        self.assertTrue(any("duplicate skill name" in error for error in errors), errors)

    def test_unrestricted_bash_preapproval_is_rejected(self):
        self.skill("listed", "name: listed\ndescription: Example.\nallowed-tools:\n  - Read\n  - Bash")
        self.skill("starred", "name: starred\ndescription: Example.\nallowed-tools: Read, Bash(*)")
        self.skill("spaced", "name: spaced\ndescription: Example.\nallowed-tools: Bash( * )")
        self.skill("mixed", "name: mixed\ndescription: Example.\nallowed-tools:\n  - Read, Bash(*)")
        self.skill("narrow", "name: narrow\ndescription: Example.\nallowed-tools: Read, Bash(git log *)")
        errors = validate(self.root)[1]
        self.assertEqual(len(errors), 4, errors)
        self.assertTrue(all("unrestricted Bash" in error for error in errors), errors)

    def test_entry_longer_than_the_limit_is_rejected(self):
        header = "name: {0}\ndescription: Example."  # front matter is 4 lines
        self.skill("at-limit", header.format("at-limit"), body="x\n" * 196)
        self.skill("too-long", header.format("too-long"), body="x\n" * 197)
        errors = validate(self.root)[1]
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("201 lines, limit 200", errors[0])

    def test_no_skills_fails(self):
        self.assertIn("no skills found", validate(self.root)[1][0])

    def test_nested_examples_are_not_discovery_entries(self):
        entry = self.skill("author", "name: author\ndescription: Write a skill.")
        example = entry.parent / "assets" / "sample" / "SKILL.md"
        example.parent.mkdir(parents=True)
        example.write_bytes(entry.read_bytes())
        self.assertIn("nested skill entry point", validate(self.root)[1][0])
        example.rename(example.with_name("example.md"))
        self.assertEqual(validate(self.root), (1, []))

    def test_linked_entry_is_rejected(self):
        real = self.skill("real-skill", "name: real-skill\ndescription: Example.")
        link = self.root / "linked-skill" / "SKILL.md"
        link.parent.mkdir()
        try:
            link.symlink_to(real)
        except OSError as error:
            self.skipTest(f"Symlinks unavailable: {error}")
        self.assertIn("regular SKILL.md", validate(self.root)[1][0])


if __name__ == "__main__":
    unittest.main()
