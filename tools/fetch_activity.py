"""Fetch the profile owner's contribution calendar and repository languages into data/activity.json.

The calendar comes from GitHub's public contributions fragment, the same data the profile page
shows, so no token is needed. Languages come from the REST API (own, non-fork repositories, by
bytes of code). If any request fails the existing file is left untouched.

Run:  python3 tools/fetch_activity.py
Uses GITHUB_TOKEN from the environment when present (higher API rate limit).
Pure standard library.
"""
import html
import json
import os
import pathlib
import re
import sys
import urllib.request
from collections import Counter
from datetime import date

USERNAME = "anirudhh206"
OUTPUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "activity.json"
TOP_LANGUAGES = 5
API = "https://api.github.com"
TIMEOUT_SECONDS = 30

CELL = re.compile(r'<td[^>]*data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="(contribution-day-component-[\d-]+)"[^>]*data-level="([0-4])"')
TIP = re.compile(r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>([^<]*)</tool-tip>')
TOTAL = re.compile(r"([\d,]+)\s+contributions\s+in\s+the\s+last\s+year")
TIP_COUNT = re.compile(r"^(\d+) contributions?\b")


def fetch(url, headers=None):
    request = urllib.request.Request(url, headers={"User-Agent": "profile-activity-script", **(headers or {})})
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        return response.read().decode("utf-8")


def parse_calendar(markup):
    """Returns (total, [(iso date, level 0-4, contribution count)]) in date order."""
    tips = {cell_id: html.unescape(text).strip() for cell_id, text in TIP.findall(markup)}
    days = []
    for iso, cell_id, level in CELL.findall(markup):
        match = TIP_COUNT.match(tips.get(cell_id, ""))
        days.append((iso, int(level), int(match.group(1)) if match else 0))
    total = TOTAL.search(re.sub(r"\s+", " ", markup))
    if not days or not total:
        raise ValueError("contribution calendar markup not recognised")
    return int(total.group(1).replace(",", "")), sorted(days)


def top_languages(repositories, auth):
    """Bytes of code per language across own, non-fork repositories, largest first."""
    totals = Counter()
    for repo in repositories:
        if not repo["fork"] and repo["language"]:
            totals.update(json.loads(fetch(f"{API}/repos/{USERNAME}/{repo['name']}/languages", auth)))
    return totals.most_common(TOP_LANGUAGES)


def main():
    token = os.environ.get("GITHUB_TOKEN")
    auth = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        total, days = parse_calendar(fetch(f"https://github.com/users/{USERNAME}/contributions"))
        repositories = json.loads(fetch(f"{API}/users/{USERNAME}/repos?per_page=100&type=owner", auth))
        languages = top_languages(repositories, auth)
    except (OSError, ValueError) as error:
        sys.exit(f"activity not updated: {error}")
    payload = {
        "fetched": date.today().isoformat(),
        "total": total,
        "days": [list(day) for day in days],
        "languages": languages,
    }
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{total} contributions over {len(days)} days; languages: {payload['languages']}")


if __name__ == "__main__":
    main()
