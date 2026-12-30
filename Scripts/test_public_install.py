"""Release checks for the standalone skill library."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / ".agents/skills"


class PublicInstallTests(unittest.TestCase):
    def test_orphan_check_covers_both_document_directory_spellings(self):
        for folder in ("docs", "Docs"):
            with self.subTest(folder=folder), tempfile.TemporaryDirectory() as tmp:
                docs = Path(tmp) / folder
                docs.mkdir()
                (docs / "Unlinked.md").write_text("# Unlinked\n")
                result = subprocess.run(
                    [sys.executable, "-B", LIB / "docs-governance/scripts/audit-docs.py",
                     "--root", tmp, "--scope", "artifacts"],
                    capture_output=True, encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1"),
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn(f"{folder}/Unlinked.md", result.stdout)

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
        learn = (LIB / "caveman-learn/CLAUDE.md").read_text(encoding="utf-8")
        self.assertNotRegex(learn, r"\.\./\.\./(?:cli|mem)/")
        compat = (LIB / "skill-host-compat/SKILL.md").read_text(encoding="utf-8")
        self.assertLess(compat.index("test -f scripts/ci/validate-skill-host-compat.js"),
                        compat.index("node scripts/ci/validate-skill-host-compat.js"))
        self.assertTrue((LIB / "REQUIREMENTS.md").is_file())

    def test_unattended_build_without_a_required_reviewer_blocks(self):
        skill = LIB / "bmad-build-auto"
        workflow = (skill / "workflow.md").read_text(encoding="utf-8")
        policy = workflow.split("## Subagents\n", 1)[1].split("\n## ", 1)[0]
        review = (skill / "step-04-review.md").read_text(encoding="utf-8")

        # The workflow overrides step instructions when no authorized session is available.
        self.assertNotRegex(policy, r"(?i)(do not|never) halt for missing subagents")
        actions = dict(re.findall(r"^\|\s*([^|\n]+?)\s*\|\s*([^|\n]+?)\s*\|$", policy, re.M))
        required = actions["Required independent review"]
        for rule in (required, review.split("### Classify", 1)[0]):
            self.assertIn("HALT", rule)
            self.assertIn("`blocked`", rule)
            self.assertIn("`required independent review unavailable`", rule)
            self.assertRegex(rule, r"(?i)do not finalize or commit")
        self.assertNotIn("inline", required.lower())
        self.assertIn("inline", actions["Other work"].lower())

    def test_graphify_detection_does_not_install_software(self):
        setup = (LIB / "graphify/references/pipeline-setup.md").read_text(encoding="utf-8")
        detect = setup.split("```bash\n", 1)[1].split("```", 1)[0]
        self.assertNotRegex(detect, r"uv tool (run|install)|pip install|--break-system-packages")
        self.assertLess(detect.index("import graphify"), detect.index("mkdir -p graphify-out"))
        self.assertIn("exit 1", detect[:detect.index("mkdir -p graphify-out")])

    def test_shared_notices_and_consolidated_references_resolve(self):
        for doc in [LIB / "THIRD_PARTY_NOTICES.md", LIB / "REQUIREMENTS.md",
                    *LIB.glob("*/references/*.md")]:
            for link in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", doc.read_text(encoding="utf-8")):
                if "://" not in link and (link.endswith("/SKILL.md") or doc.parent == LIB):
                    self.assertTrue((doc.parent / link).is_file(), (doc, link))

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
