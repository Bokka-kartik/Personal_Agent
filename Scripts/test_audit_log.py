"""A skill change that alters selection needs an audit record."""

import unittest

import test_skill_overlap  # module import, so its tests are not collected twice


class AuditLogTests(unittest.TestCase):
    def setUp(self):
        self.repo = test_skill_overlap.OverlapTests("setUp")
        self.repo.setUp()
        self.addCleanup(self.repo.doCleanups)
        log = self.repo.repo / "Docs/Audit/README.md"
        log.parent.mkdir(parents=True)
        log.write_text("# Log\n")
        self.repo.commit()

    def record(self, text):
        (self.repo.repo / "Docs/Audit/2026-01-01-change.md").write_text(text)

    def test_added_skill_needs_a_record_naming_it(self):
        self.repo.skill("deploy", "Deploy a release", "ship", "release", "Tag it")
        self.assertIn("deploy", self.repo.check(expected=1))
        self.record("Added `deploy`.\n")
        self.repo.check()

    def test_body_edit_needs_no_record_but_new_description_does(self):
        entry = self.repo.root / "review/SKILL.md"
        entry.write_text(entry.read_text() + "One more line.\n")
        self.repo.check()
        entry.write_text(entry.read_text().replace("Review code changes", "Review anything"))
        self.assertIn("review", self.repo.check(expected=1))


if __name__ == "__main__":
    unittest.main()
