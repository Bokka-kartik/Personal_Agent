"""Release checks for the standalone skill library."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / ".agents/skills"


class PublicInstallTests(unittest.TestCase):
    def test_documentation_audit(self):
        result = subprocess.run(
            [sys.executable, "-B", LIB / "docs-governance/scripts/audit-docs.py",
             "--root", ROOT, "--scope", "full"],
            cwd=ROOT, capture_output=True, encoding="utf-8",
            env=dict(os.environ, PYTHONUTF8="1"),
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_standalone_routes(self):
        absent = {
            "architecture-decision-records", "living-docs-governance", "contract-first",
            "ai-regression-testing", "loop-design-check", "caveman-discover",
            "continuous-learning-v2", "workspace-surface-audit", "council",
        }
        for entry in LIB.glob("*/SKILL.md"):
            text = entry.read_text(encoding="utf-8")
            for name in absent:
                if f"`{name}`" in text:
                    self.assertTrue((LIB / name / "SKILL.md").is_file(), (entry, name))
            for target in re.findall(r"\]\(([^)#]+\.md)(?:#[^)]*)?\)", text):
                if "://" not in target:
                    self.assertTrue((entry.parent / target).is_file(), (entry, target))
        for name in ("context-and-decisions", "docs-governance", "module-governance",
                     "change-impact", "module-regression", "test-collaboration", "mle-workflow"):
            text = (LIB / name / "SKILL.md").read_text(encoding="utf-8")
            routes = re.findall(r"\]\(([^)]*handoffs\.md)#([\w-]+)\)", text)
            self.assertTrue(routes, name)
            for path, anchor in routes:
                doc = (LIB / name / path).read_text(encoding="utf-8")
                self.assertIn(f"## {anchor.capitalize()}\n", doc, name)

    def test_external_prerequisites_precede_commands(self):
        bash = shutil.which("bash")
        if sys.platform == "win32":
            git = Path(shutil.which("git"))
            bash = next((root / "bin/bash.exe" for root in git.parents
                         if (root / "bin/bash.exe").is_file()), None)
        self.assertTrue(bash)
        for name in ("autoplan", "plan-ceo-review", "office-hours", "ship", "qa"):
            entry = (LIB / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertNotRegex(entry, r"(?m)^!`.*gstack-skill-load")
            self.assertLess(entry.index("../REQUIREMENTS.md"), entry.index("## Shared preamble"))
            check = entry.split("```bash\n", 1)[1].split("```", 1)[0]
            self.assertIn("test -x", check)
            result = subprocess.run([bash, "-c", check], cwd=ROOT,
                                    env=dict(os.environ, HOME=str(ROOT / "absent-home")))
            self.assertNotEqual(result.returncode, 0, name)
        plan = (LIB / "autoplan/SKILL.md").read_text(encoding="utf-8")
        for reviewer in ("plan-design-review", "plan-devex-review"):
            self.assertIn(reviewer, plan)
        self.assertIn("stop and report the blocked phase", plan)
        learn = (LIB / "caveman-learn/CLAUDE.md").read_text(encoding="utf-8")
        self.assertNotRegex(learn, r"\.\./\.\./(?:cli|mem)/")
        compat = (LIB / "skill-host-compat/SKILL.md").read_text(encoding="utf-8")
        self.assertLess(compat.index("test -f scripts/ci/validate-skill-host-compat.js"),
                        compat.index("node scripts/ci/validate-skill-host-compat.js"))
        self.assertTrue((LIB / "REQUIREMENTS.md").is_file())
        self.assertNotIn("../docs/ship-policy.md", (LIB / "ship/DRIVER.md").read_text(encoding="utf-8"))

    def test_section_files(self):
        for manifest in LIB.rglob("sections/manifest.json"):
            for section in json.loads(manifest.read_text(encoding="utf-8"))["sections"]:
                self.assertTrue((manifest.parent / section["file"]).is_file(), (manifest, section))

    def test_shell_launchers(self):
        index = subprocess.check_output(
            ["git", "ls-files", "--stage", "--", ".agents/skills"], cwd=ROOT, text=True)
        modes = {row.split("\t", 1)[1]: row.split()[0] for row in index.splitlines()}
        self.assertIn(".agents/skills/impeccable/scripts/impeccable", modes)
        for path, mode in modes.items():
            script = ROOT / path
            if script.suffix not in ("", ".sh"):
                continue
            data = script.read_bytes()
            if data.startswith((b"#!/bin/sh", b"#!/usr/bin/env bash")):
                with self.subTest(path=path):
                    self.assertEqual(mode, "100755")
                    self.assertNotIn(b"\r\n", data)
                    if os.name == "posix":
                        self.assertTrue(os.access(script, os.X_OK))
