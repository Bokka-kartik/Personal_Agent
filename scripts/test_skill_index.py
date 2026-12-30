import unittest

from build_skill_index import INDEX, render


class SkillIndexTest(unittest.TestCase):
    def test_readme_count_matches_index(self):
        count = render().count("\n- [")
        readme = (INDEX.parents[1] / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"includes {count} skills", readme)

    def test_index_is_current(self):
        self.assertEqual(
            INDEX.read_text(encoding="utf-8"),
            render(),
            "Run: python scripts/build_skill_index.py",
        )


if __name__ == "__main__":
    unittest.main()
