"""Rewrite the "Upstream work" table in README.md from live GitHub data.

Finds pull requests the profile owner opened in other people's repositories,
keeps the ones that were merged or are still open in repos with enough stars,
and replaces everything between the upstream markers in README.md.

Run:  python3 tools/update_upstream.py
Uses GITHUB_TOKEN from the environment when present (higher API rate limit).
Pure standard library.
"""
import json
import os
import pathlib
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

USERNAME = "anirudhh206"
MIN_STARS = 50          # filters out tutorial and challenge repos
MAX_ROWS = 8
IGNORED_REPOS = set()   # "owner/name" entries to hide even if they pass the star filter

README = pathlib.Path(__file__).resolve().parent.parent / "README.md"
START_MARKER = "<!-- upstream:start -->"
END_MARKER = "<!-- upstream:end -->"
API = "https://api.github.com"


def github_get(path, token):
    request = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-readme-upstream-feed",
        **({"Authorization": f"Bearer {token}"} if token else {}),
    })
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def fetch_pull_requests(token):
    query = urllib.parse.quote(f"type:pr author:{USERNAME} -user:{USERNAME}")
    result = github_get(f"/search/issues?q={query}&sort=created&order=desc&per_page=100", token)
    return result["items"]


def fetch_stars(repos, token):
    return {repo: github_get(f"/repos/{repo}", token)["stargazers_count"] for repo in repos}


def repo_name(item):
    return item["repository_url"].split("/repos/", 1)[1]


def select_rows(items, stars):
    """Merged PRs first (newest merge first), then open PRs (newest first). Closed-unmerged PRs are dropped."""
    rows = []
    for item in items:
        repo = repo_name(item)
        if repo in IGNORED_REPOS or stars.get(repo, 0) < MIN_STARS:
            continue
        merged_at = (item.get("pull_request") or {}).get("merged_at")
        if merged_at:
            rows.append(dict(item=item, repo=repo, status="merged", sort_key=merged_at))
        elif item["state"] == "open":
            rows.append(dict(item=item, repo=repo, status="open", sort_key=item["created_at"]))
    merged = sorted((r for r in rows if r["status"] == "merged"), key=lambda r: r["sort_key"], reverse=True)
    opened = sorted((r for r in rows if r["status"] == "open"), key=lambda r: r["sort_key"], reverse=True)
    return (merged + opened)[:MAX_ROWS]


def escape_cell(text):
    return text.replace("|", "\\|").replace("\n", " ").strip()


def render_table(rows):
    if not rows:
        return "No upstream pull requests yet."
    lines = ["| Project | Change | Status |", "|---|---|---|"]
    for row in rows:
        item = row["item"]
        if row["status"] == "merged":
            merged = datetime.fromisoformat(item["pull_request"]["merged_at"].replace("Z", "+00:00"))
            status = f"Merged {merged:%b %Y}"
        else:
            status = "In review"
        lines.append(
            f"| [{row['repo']}](https://github.com/{row['repo']}) "
            f"| [#{item['number']}]({item['html_url']}): {escape_cell(item['title'])} "
            f"| {status} |")
    return "\n".join(lines)


def replace_section(readme_text, table):
    start = readme_text.index(START_MARKER) + len(START_MARKER)
    end = readme_text.index(END_MARKER)
    return readme_text[:start] + "\n" + table + "\n" + readme_text[end:]


def main():
    token = os.environ.get("GITHUB_TOKEN")
    try:
        items = fetch_pull_requests(token)
        stars = fetch_stars({repo_name(item) for item in items}, token)
    except urllib.error.HTTPError as error:
        print(f"GitHub API error {error.code}: {error.reason}. README left unchanged.", file=sys.stderr)
        return 1
    except urllib.error.URLError as error:
        print(f"Could not reach GitHub: {error.reason}. README left unchanged.", file=sys.stderr)
        return 1

    rows = select_rows(items, stars)
    current = README.read_text(encoding="utf-8")
    updated = replace_section(current, render_table(rows))
    if updated == current:
        print(f"Upstream table unchanged ({len(rows)} rows).")
        return 0
    README.write_text(updated, encoding="utf-8")
    print(f"Upstream table updated ({len(rows)} rows from {len(items)} pull requests).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
