import sys
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import update_readme as u

DAY = datetime(2026, 12, 27)


def pr(repo, number, title):
    return {"repository_url": f"https://api.github.com/repos/{repo}", "title": title,
            "html_url": f"https://github.com/{repo}/pull/{number}"}


class Tests(unittest.TestCase):
    def test_groups_by_project_and_counts(self):
        out = u.render([pr("a/b", 1, "One"), pr("c/d", 2, "Two"), pr("a/b", 3, "Three")], [], DAY)
        self.assertIn("3 pull requests in 2 projects", out)
        self.assertEqual(out.count("**[a/b]"), 1)
        self.assertNotIn("In review", out)

    def test_title_cannot_inject_markup(self):
        out = u.render([pr("a/b", 1, "x](http://evil) <img src=x> <!-- OSS:END -->\n# hi")], [], DAY)
        self.assertNotIn("x](http://evil)", out)
        self.assertNotIn(" <img", out)
        self.assertNotIn(u.END, out)

    def test_replace_is_repeatable_and_keeps_the_rest(self):
        page = f"top\n{u.START}\nold\n{u.END}\nbottom\n"
        once = u.replace(page, "new")
        self.assertEqual(once, u.replace(once, "new"))
        self.assertTrue(once.startswith("top\n") and once.endswith("\nbottom\n"))
        self.assertNotIn("old", once)

    def test_missing_marker_stops(self):
        with self.assertRaises(RuntimeError):
            u.replace("no markers", "new")


if __name__ == "__main__":
    unittest.main()
