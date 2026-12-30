"""Installer behavior against a small fake library. Never touches the user profile."""
import hashlib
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

    def test_invalid_manifest_stops_before_copy_even_with_force(self):
        for text in ("local notes\n", "A" * 64 + " ../other.txt\n",
                     "A" * 64 + " alpha/SKILL.md\n" + "B" * 64 + " alpha/SKILL.md\n"):
            with self.subTest(text=text):
                self.write(self.target / ".sync-manifest", text)
                self.assertIn("Invalid .sync-manifest", self.sync("-Force", ok=False))
                self.assertEqual(self.installed(".sync-manifest"), text)
                self.assertFalse((self.target / "alpha").exists())

    def test_manifest_name_is_reserved(self):
        self.write(self.library / ".sync-manifest", "foreign manifest")
        self.assertIn("reserved", self.sync(ok=False))
        self.assertFalse(self.target.exists())

    def test_legacy_extra_entry_is_visible_without_a_manifest(self):
        self.write(self.target / "retired/SKILL.md", "keep this")
        self.write(self.target / "local/notes.txt", "mine")
        for args in (("-WhatIf",), ()):
            output = self.sync(*args)
            self.assertIn("Extra entry (not deleted): retired/SKILL.md", output)
            self.assertNotIn("local/notes.txt", output)
            self.assertEqual(self.installed("retired/SKILL.md"), "keep this")

    def test_selected_skills_include_shared_notices_without_other_entries(self):
        for path in ("beta/LICENSE", "beta/NOTICE.md", "beta/licenses/MIT-example.txt",
                     "beta/TRADEMARK.md", "beta/LICENSING.md"):
            self.write(self.library / path, path)
        self.sync("-Skill", "alpha")
        self.assertEqual(self.installed("beta/LICENSE"), "beta/LICENSE")
        self.assertEqual(self.installed("beta/NOTICE.md"), "beta/NOTICE.md")
        self.assertTrue((self.target / "beta/licenses/MIT-example.txt").is_file())
        self.assertTrue((self.target / "beta/TRADEMARK.md").is_file())
        self.assertTrue((self.target / "beta/LICENSING.md").is_file())
        self.assertFalse((self.target / "beta/SKILL.md").exists())

    def test_hard_linked_destination_stops_before_copy(self):
        self.sync()
        alias = self.root / "other.txt"
        try:
            os.link(self.target / "beta/SKILL.md", alias)
        except OSError as error:
            self.skipTest(f"Hard links unavailable: {error}")
        self.write(self.library / "alpha/SKILL.md", "new alpha")
        self.write(self.library / "beta/SKILL.md", "new beta")
        self.assertIn("linked entry", self.sync("-Force", ok=False))
        self.assertEqual(alias.read_text(encoding="utf-8"), "beta/SKILL.md")
        self.assertEqual(self.installed("alpha/SKILL.md"), "alpha/SKILL.md")

    def test_manifest_hard_link_is_preserved(self):
        self.sync()
        alias = self.root / "other.txt"
        try:
            os.link(self.target / ".sync-manifest", alias)
        except OSError as error:
            self.skipTest(f"Hard links unavailable: {error}")
        before = alias.read_bytes()
        self.write(self.library / "alpha/SKILL.md", "update")
        self.assertIn("linked entry", self.sync(ok=False))
        self.assertEqual(alias.read_bytes(), before)
        self.assertEqual(self.installed("alpha/SKILL.md"), "alpha/SKILL.md")

    def reject_late_change(self, change, *, force=False):
        self.sync()
        manifest = (self.target / ".sync-manifest").read_bytes()
        self.write(self.library / "alpha/SKILL.md", "update")
        self.write(self.library / "beta/SKILL.md", "update")
        self.write(self.library / "alpha/probe.pyc", "skip")
        # The first skipped-file message occurs after planning and before confirmation.
        result = subprocess.run(
            [SHELL, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command",
             "& ./repo/sync-skills.ps1 -Target ./target " + ("-Force " if force else "") +
             "| ForEach-Object { if ($_ -eq 'Skipped: alpha/probe.pyc') { " + change + " } }"],
            cwd=self.root, capture_output=True, text=True, errors="replace",
        )
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.installed("alpha/SKILL.md"), "alpha/SKILL.md")
        self.assertEqual((self.target / ".sync-manifest").read_bytes(), manifest)
        return result.stderr

    def test_save_after_planning_does_not_get_overwritten(self):
        error = self.reject_late_change(
            "[IO.File]::WriteAllText((Join-Path $PWD 'target/beta/SKILL.md'), 'late edit')")
        self.assertIn("changed during sync", error)
        self.assertEqual(self.installed("beta/SKILL.md"), "late edit")

    def test_source_save_after_planning_stops_before_any_copy(self):
        error = self.reject_late_change(
            "[IO.File]::WriteAllText((Join-Path $PWD 'repo/.agents/skills/beta/SKILL.md'), 'edited')")
        self.assertIn("changed during sync", error)
        self.assertEqual(self.installed("beta/SKILL.md"), "beta/SKILL.md")

    def test_source_replaced_by_same_content_hard_link_stops_even_with_force(self):
        self.write(self.root / "other.txt", "update")
        try:
            os.link(self.root / "other.txt", self.root / "replacement")
        except OSError as error:
            self.skipTest(f"Hard links unavailable: {error}")
        error = self.reject_late_change(
            "[IO.File]::Replace((Join-Path $PWD 'replacement'), "
            "(Join-Path $PWD 'repo/.agents/skills/beta/SKILL.md'), [NullString]::Value)", force=True)
        self.assertIn("linked entry", error)
        self.assertEqual(self.installed("beta/SKILL.md"), "beta/SKILL.md")

    def test_source_parent_redirected_after_planning_stops_before_any_copy(self):
        self.write(self.root / "other/SKILL.md", "update")
        try:
            (self.root / "redirect").symlink_to(self.root / "other", target_is_directory=True)
        except OSError as error:
            self.skipTest(f"Directory links unavailable: {error}")
        error = self.reject_late_change(
            "$beta = Join-Path $PWD 'repo/.agents/skills/beta'; "
            "[IO.Directory]::Move($beta, (Join-Path $PWD 'original')); "
            "[IO.Directory]::Move((Join-Path $PWD 'redirect'), $beta)")
        self.assertIn("ordinary directory", error)
        self.assertEqual(self.installed("beta/SKILL.md"), "beta/SKILL.md")

    def test_unchanged_install_refreshes(self):
        self.sync()
        self.sync()
        self.write(self.library / "alpha/SKILL.md", "new version")
        self.write(self.target / "local-only.txt", "mine")
        self.sync()
        self.assertEqual(self.installed("alpha/SKILL.md"), "new version")
        digest = hashlib.sha256((self.target / "alpha/SKILL.md").read_bytes()).hexdigest().upper()
        self.assertIn(f"{digest} alpha/SKILL.md", self.installed(".sync-manifest").splitlines())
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
