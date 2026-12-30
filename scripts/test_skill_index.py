import unittest

from build_skill_index import INDEX, render


class SkillIndexTest(unittest.TestCase):
    def test_index_is_current(self):
        self.assertEqual(
            INDEX.read_text(encoding="utf-8"),
            render(),
            "Run: python scripts/build_skill_index.py",
        )


if __name__ == "__main__":
    unittest.main()
