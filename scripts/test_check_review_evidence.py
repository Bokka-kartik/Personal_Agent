import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

CHECKER = (
    Path(__file__).resolve().parents[1]
    / ".agents/skills/review-judge/scripts/check_review_evidence.py"
)
sys.path.insert(0, str(CHECKER.parent))
from check_review_evidence import check, changed_lines


PATCH = """diff --git a/checkout.py b/checkout.py
--- a/checkout.py
+++ b/checkout.py
@@ -13,3 +13,3 @@
 def total():
-    return subtotal
+    return subtotal + 1
 # unchanged
"""


class EvidenceTest(unittest.TestCase):
    def test_changed_line_passes_out_of_diff_and_context_fail(self):
        self.assertEqual(check(PATCH, [{"path": "checkout.py", "line": 14, "side": "new"}]), [])
        errors = check(PATCH, [
            {"path": "checkout.py", "line": 500, "side": "new"},
            {"path": "checkout.py", "line": 15, "side": "new"},
        ])
        self.assertEqual(len(errors), 2)

    def test_deletion_anchors_to_old_file_only(self):
        removed = "--- a/obsolete.py\n+++ /dev/null\n@@ -8 +0,0 @@\n-return 0\n"
        self.assertEqual(changed_lines(removed), {("obsolete.py", 8, "old")})

    def test_renamed_paths_follow_old_and_new_sides(self):
        renamed = '--- "a/old file.js"\n+++ "b/new file.js"\n@@ -2 +7 @@\n-old\n+new\n'
        self.assertEqual(changed_lines(renamed), {("old file.js", 2, "old"), ("new file.js", 7, "new")})

    def test_quoted_paths_with_utf8_and_git_c_escapes(self):
        patch = (
            '--- "a/caf\\303\\251\\t\\"x\\".py"\n'
            '+++ "b/caf\\303\\251\\t\\"x\\".py"\n'
            "@@ -1 +1 @@\n-before\n+after\n"
        )
        path = 'café\t"x".py'
        self.assertEqual(changed_lines(patch), {(path, 1, "old"), (path, 1, "new")})

    def test_documented_git_diff_overrides_noprefix_and_accepts_unicode(self):
        with tempfile.TemporaryDirectory() as tmp:
            def git(*args):
                return subprocess.check_output(
                    ["git", *args],
                    cwd=tmp,
                    env={**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"},
                    encoding="utf-8",
                )

            git("init", "-q")
            path = Path(tmp) / "café.py"
            path.write_text("before\n", encoding="utf-8")
            git("add", "--", path.name)
            path.write_text("after\n", encoding="utf-8")
            for quoting in ("false", "true"):
                with self.subTest(quoting=quoting):
                    patch = git(
                        "-c", "diff.noprefix=true", "-c", f"core.quotePath={quoting}",
                        "diff", "--default-prefix", "--no-color", "--no-ext-diff", "--no-textconv",
                    )
                    header = r'+++ "b/caf\303\251.py"' if quoting == "true" else "+++ b/café.py"
                    self.assertIn(header, patch)
                    self.assertEqual(check(patch, [{"path": path.name, "line": 1, "side": "new"}]), [])

    def test_bundled_cli_from_unrelated_working_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            installed = root / "skills" / "review-judge"
            shutil.copytree(CHECKER.parent.parent, installed)
            project = root / "unrelated"
            project.mkdir()
            patch = root / "review.patch"
            patch.write_text(PATCH, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(installed / "scripts" / CHECKER.name), str(patch), "-"],
                cwd=project,
                input='[{"path":"checkout.py","line":14,"side":"new"}]',
                text=True,
                capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Validated 1 finding anchor(s).", result.stdout)

    def test_changed_content_that_looks_like_file_headers(self):
        plus = "--- a/x\n+++ b/x\n@@ -1 +1 @@\n--- a/not-a-path\n+++ b/not-a-path\n"
        self.assertEqual(changed_lines(plus), {("x", 1, "old"), ("x", 1, "new")})

    def test_bad_inputs_fail_closed(self):
        with self.assertRaises(ValueError):
            changed_lines("\n".join(PATCH.splitlines()[:-1]))
        with self.assertRaises(ValueError):
            check(PATCH, {})
        self.assertEqual(len(check(PATCH, [{"path": "checkout.py", "line": True, "side": "new"}])), 1)
        self.assertEqual(check(PATCH, []), [])


if __name__ == "__main__":
    unittest.main()
