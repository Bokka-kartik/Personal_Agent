"""Structural regressions only. Observe actual routing in fresh host sessions."""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

from check_skills import FRONTMATTER


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / ".agents" / "skills"


class CatalogueTests(unittest.TestCase):
    def test_plan_helpers_from_target_checkout(self):
        bash = shutil.which("bash")
        if sys.platform == "win32":
            # The system bash launcher may target WSL instead of Git Bash.
            git = Path(shutil.which("git"))
            bash = next((root / "bin" / "bash.exe" for root in git.parents
                         if (root / "bin" / "bash.exe").is_file()), None)
        if not bash or not Path(bash).exists():
            self.skipTest("Bash unavailable")

        helpers = SKILLS / "executing-plans" / "scripts"
        with tempfile.TemporaryDirectory() as directory:
            def run(*args, check=True):
                return subprocess.run(args, cwd=directory, capture_output=True,
                                      text=True, check=check)

            run("git", "init", "-q")
            run("git", "-c", "user.name=Fixture", "-c", "user.email=test@example.invalid",
                "commit", "-qm", "fixture", "--allow-empty", "--no-gpg-sign")
            plan = Path(directory) / "sample plan.md"
            plan.write_text("### Task 1: First\nOnly this.\n### Task 10: Last\nOther.\n")
            result = run(bash, (helpers / "task-start").as_posix(), plan.name, "1")
            info = dict(line.split(": ", 1) for line in result.stdout.splitlines())
            brief = Path(info["brief"])
            self.assertIn("Only this.", brief.read_text())
            self.assertNotIn("Other.", brief.read_text())
            self.assertEqual(info["base"], run("git", "rev-parse", "HEAD").stdout.strip())
            ledger = brief.parent / "progress.md"
            done = [bash, (helpers / "task-done").as_posix(), plan.name, "1", info["base"], "--"]
            self.assertEqual(run(*done, "false", check=False).returncode, 1)
            self.assertFalse(ledger.exists())
            run(*done, "true")
            self.assertIn("Task 1: complete", ledger.read_text(encoding="utf-8"))

    def test_consolidated_entries(self):
        owners = {
            "review-judge": ["code-review", "review", "caveman-review", "ponytail-review"],
            "investigate-first": ["systematic-debugging"],
            "verify-and-stop": ["verification-before-completion", "verification-loop"],
            "test-driven-development": ["tdd-workflow"],
            "add-test": ["e2e-testing"],
            "writing-plans": ["make-plan"],
            "dispatching-parallel-agents": ["task-fit-delegation"],
            "executing-plans": ["do"],
            "writing-skills": ["new-skill"],
            "caveman": ["caveman-talk"],
            "caveman-commit": ["commit-message"],
            "plan-eng-review": [],
        }
        for owner, retired in owners.items():
            with self.subTest(owner=owner):
                entry = SKILLS / owner / "SKILL.md"
                header = FRONTMATTER.match(entry.read_text(encoding="utf-8-sig"))
                self.assertEqual(yaml.safe_load(header[1])["name"], owner)
                metadata = entry.parent / "agents" / "openai.yaml"
                if metadata.exists():
                    policy = yaml.safe_load(metadata.read_text(encoding="utf-8")).get("policy", {})
                    self.assertIsNot(policy.get("allow_implicit_invocation"), False)
                for name in retired:
                    self.assertFalse((SKILLS / name / "SKILL.md").exists(), name)

    def test_routing_links(self):
        for path in [ROOT / "AGENTS.md", ROOT / "docs" / "skill-intents.md",
                     ROOT / "docs" / "project-setup.md"]:
            for link in re.findall(r"\]\(([^)#]+)", path.read_text(encoding="utf-8")):
                if "://" not in link:
                    self.assertTrue((path.parent / link).exists(), f"{path}: {link}")

    def test_overlap_auditor_routes(self):
        owner = SKILLS / "skill-overlap-auditor/SKILL.md"
        for guide in (ROOT / "AGENTS.md", ROOT / "docs/skill-intents.md"):
            links = re.findall(r"\]\(([^)#]+)", guide.read_text(encoding="utf-8"))
            self.assertIn(owner, [(guide.parent / link).resolve() for link in links])
        workflow = yaml.load((ROOT / ".github/workflows/skill-checks.yml").read_text(),
                             Loader=yaml.BaseLoader)
        steps = workflow["jobs"]["validate"]["steps"]
        self.assertEqual(steps[0]["with"]["fetch-depth"], "0")
        check = next(step for step in steps if "scripts/check_skills.py" in step.get("run", ""))
        self.assertIn('--overlap-base "$OVERLAP_BASE"', check["run"])
        self.assertIn("pull_request.base.sha", check["env"]["OVERLAP_BASE"])

    def test_delegation_routes(self):
        owner = SKILLS / "dispatching-parallel-agents" / "SKILL.md"
        for caller in ("writing-plans", "subagent-driven-development", "requesting-code-review"):
            with self.subTest(caller=caller):
                entry = SKILLS / caller / "SKILL.md"
                links = re.findall(r"\]\(([^)#]+)", entry.read_text(encoding="utf-8"))
                self.assertIn(owner, [(entry.parent / link).resolve() for link in links])

        cases = owner.parent / "references" / "task-fit.md"
        self.assertIn("](references/task-fit.md)", owner.read_text(encoding="utf-8"))
        self.assertTrue(cases.is_file())

    def test_shipping_resources(self):
        paths = [SKILLS / "ship" / "SKILL.md", *(SKILLS / "ship" / "sections").glob("*.md")]
        targets = set()
        for path in paths:
            for link in re.findall(r"`([.\/]+review-judge/references/gstack/[^\s`]+\.md)`",
                                   path.read_text(encoding="utf-8")):
                self.assertTrue((path.parent / link).is_file(), f"{path}: {link}")
                targets.add(Path(link).name)
        self.assertTrue({"checklist.md", "greptile-triage.md", "testing.md"} <= targets)


if __name__ == "__main__":
    unittest.main()
