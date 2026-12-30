"""Offline coverage of the validator's read-only, change-based overlap screen."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CHECK = Path(__file__).with_name("check_skills.py").resolve()


class OverlapTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.root = self.repo / ".agents/skills"
        self.git("init", "-q")
        self.skill("review", "Review code changes", "review a patch", "findings", "Trace callers")
        (self.root / "review/LICENSE").write_text("preserve this notice")
        self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.repo, text=True)

    def commit(self):
        self.git("add", ".")
        self.git("-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                 "commit", "-qm", "fixture", "--no-gpg-sign")

    def skill(self, name, description, trigger, output, method):
        path = self.root / name / "SKILL.md"
        path.parent.mkdir(parents=True)
        path.write_text(f"---\nname: {name}\ndescription: {description}\n---\n"
                        f"Trigger: {trigger}\nOutput: {output}\nMethod: {method}\n")
        return path

    def check(self, base="HEAD", expected=0):
        def snapshot():
            return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

        before = snapshot()
        result = subprocess.run([sys.executable, CHECK, "--overlap-base", base],
                                cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(snapshot(), before)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_duplicate_under_new_name_and_near_intent_in_one_batch(self):
        self.skill("copy", "Review code changes", "review a patch", "findings", "Trace callers")
        self.git("add", ".")
        self.skill("extra", "Inspect code changes", "review a patch", "findings", "Replay retries")
        report = self.check()
        self.assertEqual(report.count("Semantic review required"), 2)
        for phrase in ("added copy", "added extra", "same description and instructions",
                       "no new method", "Semantic review pending", "Replay retries",
                       ".agents/skills/review/SKILL.md", "review a patch", "findings"):
            self.assertIn(phrase, report)

    def test_trigger_collision_even_without_shared_description_words(self):
        self.skill("apply", "Implement fixes", "review a patch", "edited files", "Write patch")
        report = self.check()
        self.assertIn("same trigger, different outputs", report)
        self.assertIn("edited files", report)
        self.assertIn("Semantic review pending", report)

    def test_complementary_and_novel_committed_together(self):
        self.skill("trace", "Trace code changes", "map affected callers", "call graph", "Map edges")
        self.skill("stars", "Identify constellations", "locate Orion", "star chart", "Plot sky")
        self.commit()
        report = self.check("HEAD^")
        self.assertIn("added trace", report)
        self.assertEqual(report.count("Semantic review pending"), 2)
        self.assertIn("Map edges", report)
        self.assertIn("Method to compare (review): Trace callers", report)
        self.assertIn("added stars", report)
        self.assertNotRegex(report, r"\b(retain|compose|extend)\b")
        self.assertIn("no strong text match", report)
        self.assertEqual(report.count("Semantic review required"), 2)

    def test_new_peers_are_compared_and_self_is_excluded(self):
        for name in ("sky", "stars"):
            self.skill(name, "Identify constellations", "locate Orion", "star chart", "Plot sky")
        report = self.check()
        self.assertEqual(report.count("same description and instructions"), 2)
        for name in ("sky", "stars"):
            self.assertIn(f"Closest: {name} (added)", report)

    def test_modified_entry_and_support_only_change(self):
        self.assertIn("No changed skills", self.check())
        path = self.root / "review/SKILL.md"
        path.write_text(path.read_text() + "Check retries.\n")
        report = self.check()
        self.assertIn("modified review", report)
        self.assertNotIn("Closest: review", report)
        self.commit()
        metadata = path.parent / "agents/host.yaml"
        metadata.parent.mkdir()
        metadata.write_text("enabled: true\n")
        report = self.check()
        self.assertIn("review/agents/host.yaml", report)
        self.assertIn("inspect changed support files", report)

    def test_near_intent_with_different_triggers_and_wrapped_method(self):
        path = self.skill("inspect", "Inspect code changes", "check a diff", "findings",
                          "Reproduce the regression\nbefore reporting it.")
        report = self.check()
        self.assertIn("shared terms changes, code", report)
        self.assertIn("Semantic review pending", report)
        self.assertIn("Reproduce the regression before reporting it.", report)
        self.assertIn(path.relative_to(self.repo).as_posix(), report)

    def test_ordinary_prose_and_direct_reference_are_review_leads(self):
        path = self.root / "notes/SKILL.md"
        path.parent.mkdir()
        path.write_text("---\nname: notes\ndescription: Summarize meetings\n---\n"
                        "# Notes\nGroup action items. See [handoff](../review/SKILL.md).\n")
        report = self.check()
        for phrase in ("Closest: review (existing)", "direct reference only", "Group action items",
                       "Semantic audit not run", "Semantic review required"):
            self.assertIn(phrase, report)

    def test_batch_keeps_existing_owner_and_conflict_in_every_block(self):
        for name in ("zed", "zeta", "zinc", "zulu"):
            self.skill(name, "Rewrite the patch", "review a patch", "edited files", "Apply changes")
        blocks = self.check().split("Semantic review required")[1:]
        self.assertEqual(len(blocks), 4)
        for block in blocks:
            with self.subTest(skill=block.splitlines()[0]):
                self.assertIn("Closest: review (existing)", block)
                self.assertIn("same trigger, different outputs", block)
                self.assertIn(".agents/skills/review/SKILL.md", block)
                self.assertLess(block.index("same trigger, different outputs"),
                                block.index("same description and instructions"))

    def test_batch_reserves_existing_match_without_conflict(self):
        for name in ("zed", "zeta", "zinc", "zulu"):
            self.skill(name, "Inspect code changes", "check a diff", "findings", "Replay retries")
        blocks = self.check().split("Semantic review required")[1:]
        self.assertEqual(len(blocks), 4)
        for block in blocks:
            self.assertIn("Closest: review (existing)", block)
            self.assertIn("(added)", block)

    def test_all_explicit_conflicts_survive_shortlist_limit(self):
        for name in ("one", "two", "three"):
            self.skill(name, "Inspect patch", "review a patch", "findings", "Trace callers")
        self.commit()
        self.skill("apply", "Rewrite patch", "review a patch", "edited files", "Write patch")
        self.assertEqual(self.check().count("same trigger, different outputs"), 4)

    def test_misleading_shared_terms_stay_pending(self):
        self.skill("dress", "Review dress code changes", "approve attire", "uniform policy",
                   "Assess garment fit")
        report = self.check()
        self.assertIn("Closest: review (existing)", report)
        self.assertIn("Semantic review pending", report)
        self.assertNotRegex(report, r"\b(retain|compose|extend)\b")

    def test_paraphrased_duplicate_without_shared_terms_stays_pending(self):
        self.skill("synonym", "Find defects introduced by a proposed diff", "inspect new regressions",
                   "annotated concerns", "Flag broken behavior")
        report = self.check()
        self.assertIn("no strong text match", report)
        self.assertIn("Semantic review pending", report)
        self.assertNotRegex(report, r"\b(retain|compose|extend)\b")

    def test_both_validator_entry_points(self):
        self.skill("copy", "Review code changes", "review a patch", "findings", "Trace callers")
        outputs = []
        for command in ([CHECK], ["-m", "Scripts.check_skills"]):
            result = subprocess.run([sys.executable, "-B", *command, self.root, "--overlap-base", "HEAD"],
                                    cwd=CHECK.parents[1], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("added copy", result.stdout)
            self.assertIn("Semantic audit not run", result.stdout)
            outputs.append(result.stdout)
        self.assertEqual(*outputs)

    def test_unavailable_and_invalid_are_not_success(self):
        self.assertIn("Overlap screen unavailable", self.check("", expected=1))
        report = self.check("missing-revision", expected=1)
        self.assertIn("Overlap screen unavailable", report)
        self.assertNotIn("No changed skills", report)
        (self.root / "review/SKILL.md").write_text("invalid")
        self.assertIn("Overlap screen unavailable", self.check(expected=1))
