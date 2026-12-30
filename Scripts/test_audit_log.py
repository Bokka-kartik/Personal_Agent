"""Each changed skill folder needs a new record relative to the Git baseline."""

import unittest

import test_skill_overlap  # module import, so its tests are not collected twice


class AuditLogTests(unittest.TestCase):
    def setUp(self):
        self.repo = test_skill_overlap.OverlapTests("setUp")
        self.repo.setUp()
        self.addCleanup(self.repo.doCleanups)
        self.audit = self.repo.repo / "Docs/Audit"
        self.audit.mkdir(parents=True)
        self.readme = self.audit / "README.md"
        self.readme.write_text("# Log\n")
        self.log = self.audit / "Review.md"
        self.history = "## Original\n2026-01-01 · `review`\n\nInitial review.\n"
        self.log.write_text(self.history, encoding="utf-8")
        self.repo.commit()

    def record(self, names):
        self.log.write_text(f"## Update\n2026-01-02 · {names}\n\nUpdated routing.\n\n"
                            + self.history, encoding="utf-8")

    def edit_body(self):
        entry = self.repo.root / "review/SKILL.md"
        entry.write_text(entry.read_text() + "One more line.\n")

    def test_added_skill_needs_a_record_naming_it(self):
        self.repo.skill("deploy", "Deploy a release", "ship", "release", "Tag it")
        self.assertIn("No new audit record in Docs/Audit/ for: deploy", self.repo.check(expected=1))
        self.record("`deploy`")
        self.repo.check()

    def test_body_and_support_edits_need_a_record(self):
        self.edit_body()
        self.repo.check(expected=1)
        self.record("`review`")
        self.repo.check()
        self.repo.commit()
        (self.repo.root / "review/method.md").write_text("Check evidence.\n")
        self.repo.check(expected=1)

    def test_historical_mention_and_unrelated_edit_do_not_count(self):
        entry = self.repo.root / "review/SKILL.md"
        entry.write_text(entry.read_text().replace("Review code changes", "Review anything"))
        self.log.write_text(self.history + "Unrelated edit to `review`.\n", encoding="utf-8")
        self.repo.check(expected=1)
        self.record("`another-skill`")
        self.repo.check(expected=1)
        self.record("`review`")
        self.repo.check()

    def test_moving_history_does_not_create_a_new_record(self):
        self.edit_body()
        self.log.rename(self.audit / "Other.md")
        self.repo.check(expected=1)

    def test_removing_metadata_fails_even_without_skill_edits(self):
        self.readme.rename(self.audit / "Guide.md")
        self.assertIn("Docs/Audit/README.md", self.repo.check(expected=1))

    def test_rename_needs_both_names(self):
        (self.repo.root / "review").rename(self.repo.root / "inspect")
        path = self.repo.root / "inspect/SKILL.md"
        path.write_text(path.read_text().replace("name: review", "name: inspect"))
        self.record("`inspect`")
        self.assertIn("No new audit record in Docs/Audit/ for: review", self.repo.check(expected=1))
        self.record("`review` → `inspect`")
        self.repo.check()


if __name__ == "__main__":
    unittest.main()
