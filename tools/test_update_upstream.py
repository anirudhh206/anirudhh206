"""Tests for update_upstream.py.  Run:  python3 -m unittest discover tools"""
import unittest

import update_upstream as feed


def pull_request(repo, number, state="closed", merged_at=None, created_at="2026-08-01T00:00:00Z", title="t"):
    return {
        "repository_url": f"https://api.github.com/repos/{repo}",
        "number": number,
        "state": state,
        "title": title,
        "html_url": f"https://github.com/{repo}/pull/{number}",
        "created_at": created_at,
        "pull_request": {"merged_at": merged_at},
    }


class SelectRowsTest(unittest.TestCase):
    def test_keeps_merged_and_open_drops_closed_unmerged(self):
        items = [
            pull_request("big/repo", 1, merged_at="2026-09-04T19:56:57Z"),
            pull_request("big/repo", 2, state="open"),
            pull_request("big/repo", 3, state="closed"),
        ]
        rows = feed.select_rows(items, {"big/repo": 1000})
        self.assertEqual([r["item"]["number"] for r in rows], [1, 2])

    def test_drops_repos_below_star_threshold(self):
        items = [pull_request("tiny/challenge", 1, state="open")]
        self.assertEqual(feed.select_rows(items, {"tiny/challenge": feed.MIN_STARS - 1}), [])

    def test_keeps_repo_exactly_at_star_threshold(self):
        items = [pull_request("edge/repo", 1, state="open")]
        self.assertEqual(len(feed.select_rows(items, {"edge/repo": feed.MIN_STARS})), 1)

    def test_merged_rows_come_before_open_rows_newest_first(self):
        items = [
            pull_request("big/repo", 1, state="open", created_at="2026-12-01T00:00:00Z"),
            pull_request("big/repo", 2, merged_at="2026-01-01T00:00:00Z"),
            pull_request("big/repo", 3, merged_at="2026-06-01T00:00:00Z"),
        ]
        rows = feed.select_rows(items, {"big/repo": 1000})
        self.assertEqual([r["item"]["number"] for r in rows], [3, 2, 1])

    def test_caps_rows(self):
        items = [pull_request("big/repo", n, state="open") for n in range(feed.MAX_ROWS + 3)]
        self.assertEqual(len(feed.select_rows(items, {"big/repo": 1000})), feed.MAX_ROWS)


class RenderTest(unittest.TestCase):
    def test_renders_status_and_escapes_pipes(self):
        rows = feed.select_rows(
            [pull_request("big/repo", 7, merged_at="2026-09-04T19:56:57Z", title="a | b")],
            {"big/repo": 1000})
        table = feed.render_table(rows)
        self.assertIn("Merged Sep 2026", table)
        self.assertIn("a \\| b", table)
        self.assertIn("[#7](https://github.com/big/repo/pull/7)", table)

    def test_empty_state_message(self):
        self.assertEqual(feed.render_table([]), "No upstream pull requests yet.")

    def test_replace_section_only_touches_marked_region(self):
        text = f"before\n{feed.START_MARKER}\nold\n{feed.END_MARKER}\nafter"
        result = feed.replace_section(text, "new")
        self.assertEqual(result, f"before\n{feed.START_MARKER}\nnew\n{feed.END_MARKER}\nafter")


if __name__ == "__main__":
    unittest.main()
