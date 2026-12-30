import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class SkillFilesTest(unittest.TestCase):
    def test_no_skill_file_is_git_ignored(self):
        # An ignored file works locally but never reaches the repo or the installer.
        ignored = subprocess.run(
            ["git", "ls-files", "--others", "--ignored", "--exclude-standard", "--", ".agents/skills"],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.splitlines()
        self.assertEqual([path for path in ignored if "__pycache__" not in path], [])


if __name__ == "__main__":
    unittest.main()
