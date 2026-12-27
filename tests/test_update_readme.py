import sys
import unittest
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import update_readme as u

DAY = datetime(2026, 12, 27)


def pr(repo):
    return {"repository_url": f"https://api.github.com/repos/{repo}"}


class Tests(unittest.TestCase):
    def test_one_line_per_project_with_its_count(self):
        out = u.render([pr("a/b"), pr("c/d"), pr("a/b")], lambda repo: "Does a thing.", DAY)
        self.assertEqual(out.count("\n- ") + out.startswith("- "), 2)
        self.assertIn("**[b](https://github.com/a/b)**: Does a thing. [2 merged]", out)

    def test_my_own_note_wins_and_missing_description_is_fine(self):
        repo = next(iter(u.NOTES))
        self.assertIn(u.NOTES[repo], u.render([pr(repo)], lambda repo: "other", DAY))
        self.assertIn("**[b](https://github.com/a/b)** [1 merged]", u.render([pr("a/b")], lambda repo: None, DAY))

    def test_description_cannot_inject_markup(self):
        out = u.render([pr("a/b")], lambda repo: "x](http://evil) <img src=x> <!-- OSS:END -->", DAY)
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
