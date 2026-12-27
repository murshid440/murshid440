import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import update_readme as u

EVIL = "x](http://evil) <img src=x> <!-- OSS:END -->"


def item(repo, number, title="T", merged="2026-12-26T10:00:00Z", state="closed"):
    return {"repository_url": f"https://api.github.com/repos/{repo}", "number": number, "title": title,
            "html_url": f"https://github.com/{repo}/pull/{number}", "state": state,
            "pull_request": {"merged_at": merged}}


def load(*items, incomplete=False):
    with mock.patch.object(u, "github", return_value={"items": list(items), "incomplete_results": incomplete}):
        return u.pull_requests()


class PullRequestTests(unittest.TestCase):
    def test_summary_counts_merged_only(self):
        out = u.summary(load(item("a/b", 1), item("c/d", 2), item("e/f", 3, merged=None, state="open")))
        self.assertIn("2 changes merged into [b](https://github.com/a/b) and [d](https://github.com/c/d).", out)

    def test_rejected_pull_requests_are_left_out(self):
        self.assertEqual(load(item("a/b", 1, merged=None)), [])

    def test_page_separates_merged_from_waiting(self):
        page = u.full_page(load(item("a/b", 1, "Done"), item("a/b", 2, "Soon", None, "open")), lambda repo: "About")
        merged, waiting = page.split("## Waiting for review")
        self.assertIn("[Done](https://github.com/a/b/pull/1), December 2026", merged)
        self.assertIn("[Soon](https://github.com/a/b/pull/2)", waiting)

    def test_other_peoples_text_cannot_inject_markup(self):
        page = u.full_page(load(item("a/b", 1, EVIL)), lambda repo: EVIL)
        self.assertNotIn("x](http://evil)", page)
        self.assertNotRegex(page, r"(?<!\\)[<>]")  # every angle bracket is escaped

    def test_incomplete_answer_stops(self):
        with self.assertRaises(RuntimeError):
            load(incomplete=True)


class WritingTests(unittest.TestCase):
    FEED = """<rss><channel>
    <item><title>Post</title><link>https://medium.com/@me/post-1?source=rss</link><category>ai</category><pubDate>Fri, 25 Dec 2026 10:00:00 GMT</pubDate></item>
    <item><title>A comment</title><link>https://medium.com/@me/c-2</link><pubDate>Fri, 25 Dec 2026 10:00:00 GMT</pubDate></item>
    </channel></rss>"""

    def test_posts_only_with_clean_links(self):
        out = u.writing(self.FEED)
        self.assertIn("- [Post](https://medium.com/@me/post-1), Dec 2026", out)
        self.assertNotIn("A comment", out)

    def test_old_posts_are_left_out(self):
        old = self.FEED.replace("<channel>", "<channel><item><title>Old</title><link>https://medium.com/@me/old-3</link>"
                                "<category>x</category><pubDate>Fri, 25 Feb 2022 10:00:00 GMT</pubDate></item>")
        self.assertNotIn("Old", u.writing(old))

    def test_empty_feed_stops(self):
        with self.assertRaises(RuntimeError):
            u.writing("<rss><channel/></rss>")


class ReplaceTests(unittest.TestCase):
    def test_repeatable_and_keeps_the_rest(self):
        page = "top\n<!-- OSS:START -->\nold\n<!-- OSS:END -->\nbottom\n"
        once = u.replace(page, "OSS", "new")
        self.assertEqual(once, u.replace(once, "OSS", "new"))
        self.assertEqual(once, page.replace("old", "new"))

    def test_missing_marker_stops(self):
        with self.assertRaises(RuntimeError):
            u.replace("no markers", "OSS", "new")


if __name__ == "__main__":
    unittest.main()
