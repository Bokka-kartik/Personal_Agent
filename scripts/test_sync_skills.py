"""Installer behavior against a small fake library. Never touches the user profile."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

INSTALLER = Path(__file__).resolve().parents[1] / "sync-skills.ps1"
SHELL = shutil.which("pwsh") or shutil.which("powershell")


@unittest.skipUnless(SHELL, "PowerShell unavailable")
class SyncSkillsTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.repo = self.root / "repo"
        self.library = self.repo / ".agents" / "skills"
        self.target = self.root / "target"
        for name in ("REQUIREMENTS.md", "NOTICE.md", "alpha/SKILL.md", "beta/SKILL.md"):
            self.write(self.library / name, name)
        shutil.copy(INSTALLER, self.repo)

    def write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def sync(self, *args, target=None, ok=True):
        result = subprocess.run(
            [SHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
             "-File", str(self.repo / "sync-skills.ps1"),
             "-Target", str(target or self.target), *args],
            cwd=self.root, capture_output=True, text=True, errors="replace",
        )
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode == 0, ok, output)
        return output

    def installed(self, name):
        return (self.target / name).read_text(encoding="utf-8")

    def test_unchanged_install_refreshes(self):
        self.sync()
        self.sync()
        self.write(self.library / "alpha/SKILL.md", "new version")
        self.write(self.target / "local-only.txt", "mine")
        self.sync()
        self.assertEqual(self.installed("alpha/SKILL.md"), "new version")
        self.assertEqual(self.installed("local-only.txt"), "mine")

    def test_local_changes_stop_the_whole_sync(self):
        self.sync()
        self.write(self.target / "alpha/SKILL.md", "my edit")
        self.write(self.library / "beta/SKILL.md", "new beta")
        output = self.sync(ok=False)
        self.assertIn("Changed at the target: alpha/SKILL.md", output)
        self.assertEqual(self.installed("alpha/SKILL.md"), "my edit")
        self.assertEqual(self.installed("beta/SKILL.md"), "beta/SKILL.md")
        self.sync("-Force")
        self.assertEqual(self.installed("alpha/SKILL.md"), "alpha/SKILL.md")
        self.assertEqual(self.installed("beta/SKILL.md"), "new beta")

    def test_unrecorded_files(self):
        self.write(self.target / "alpha/SKILL.md", "written by someone else")
        self.sync(ok=False)
        self.assertFalse((self.target / "beta").exists())
        self.write(self.target / "alpha/SKILL.md", "alpha/SKILL.md")
        self.sync()

    def test_removed_source_files_are_reported_not_deleted(self):
        self.write(self.library / "alpha/old.md", "old")
        self.sync()
        (self.library / "alpha/old.md").unlink()
        for _ in range(2):
            self.assertIn("(not deleted): alpha/old.md", self.sync())
        self.assertEqual(self.installed("alpha/old.md"), "old")

    def test_selected_skills(self):
        self.assertIn("Unknown skill: nope", self.sync("-Skill", "alpha,nope", ok=False))
        self.assertFalse(self.target.exists())
        self.sync("-Skill", "alpha")
        self.assertEqual(
            sorted(path.name for path in self.target.iterdir()),
            [".sync-manifest", "NOTICE.md", "REQUIREMENTS.md", "alpha"],
        )
        self.sync("-Skill", "beta")
        self.write(self.library / "alpha/SKILL.md", "new version")
        self.sync()
        self.assertEqual(self.installed("alpha/SKILL.md"), "new version")

    def test_excluded_names_are_skipped(self):
        names = (".npmrc", ".netrc", "id_rsa", "id_ed25519", "client_secret_1.json",
                 "service-account-ci.json", "__pycache__/a.txt", "a.pyc", ".env")
        for name in names:
            self.write(self.library / "alpha" / name, "x")
        output = self.sync()
        for name in names:
            self.assertFalse((self.target / "alpha" / name).exists(), name)
            self.assertIn(f"Skipped: alpha/{name.split('/')[0]}", output)

    @unittest.skipUnless(shutil.which("git"), "git unavailable")
    def test_git_checkout_skips_ignored_files(self):
        def git(*args):
            subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True)

        git("init", "-q")
        self.write(self.repo / ".gitignore", "*.log\n")
        self.write(self.library / "alpha/tracked.log", "tracked")
        git("add", ".")
        git("add", "-f", ".agents/skills/alpha/tracked.log")
        self.write(self.library / "alpha/ignored.log", "ignored")
        self.write(self.library / "alpha/untracked.md", "untracked")
        self.assertIn("Skipped: alpha/ignored.log", self.sync())
        self.assertFalse((self.target / "alpha/ignored.log").exists())
        self.assertTrue((self.target / "alpha/tracked.log").is_file())
        self.assertTrue((self.target / "alpha/untracked.md").is_file())

    def test_target_inside_source_is_refused(self):
        inside = self.library / "install"
        output = self.sync(target=inside, ok=False)
        self.assertIn("outside the source", output)
        self.assertFalse(inside.exists())

    def test_what_if_creates_nothing_and_lists_overwrites(self):
        self.sync("-WhatIf")
        self.assertFalse(self.target.exists())
        self.sync()
        manifest = self.installed(".sync-manifest")
        self.write(self.target / "alpha/SKILL.md", "my edit")
        self.write(self.library / "beta/SKILL.md", "new beta")
        self.write(self.library / "gamma/SKILL.md", "gamma")
        output = self.sync("-WhatIf")
        self.assertIn("Would overwrite local changes (needs -Force): alpha/SKILL.md", output)
        self.assertIn("Would update: beta/SKILL.md", output)
        self.assertEqual(self.installed("beta/SKILL.md"), "beta/SKILL.md")
        self.assertEqual(self.installed(".sync-manifest"), manifest)
        self.assertFalse((self.target / "gamma").exists())


if __name__ == "__main__":
    unittest.main()
