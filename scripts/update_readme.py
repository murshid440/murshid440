"""Rewrite the open source section of README.md from GitHub's own records."""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USER = "murshid440"
OWN = ("murshid440", "murshid-hq")  # work in these accounts is not a contribution
SINCE = "2026-01-01"
MAX_OPEN = 5
START, END = "<!-- OSS:START -->", "<!-- OSS:END -->"


def search(kind):
    query = " ".join([f"author:{USER}", "is:pr", "is:public", kind, *(f"-user:{o}" for o in OWN)])
    url = "https://api.github.com/search/issues?" + urllib.parse.urlencode(
        {"q": query, "sort": "created", "order": "desc", "per_page": 100}
    )
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-readme"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as reply:
        data = json.load(reply)
    if data.get("incomplete_results"):
        raise RuntimeError("GitHub returned incomplete results; README left as it was")
    return data["items"]


def clean(title):
    """Titles can be edited by other people, so nothing in them may become markup."""
    return re.sub(r"([\\`*_\[\]<>|~@#&])", r"\\\1", " ".join(title.split()))


def bullets(items):
    repos = {}
    for item in items:
        repos.setdefault(item["repository_url"].split("/repos/")[1], []).append(item)
    lines = []
    for repo, prs in repos.items():
        lines.append(f"- **[{repo}](https://github.com/{repo})**")
        lines += [f"  - [{clean(pr['title'])}]({pr['html_url']})" for pr in prs]
    return lines


def render(merged, waiting, today):
    lines = []
    if merged:
        projects = len({m["repository_url"] for m in merged})
        lines += [f"**Merged:** {len(merged)} pull request{'s' * (len(merged) != 1)} in "
                  f"{projects} project{'s' * (projects != 1)}", "", *bullets(merged), ""]
    if waiting:
        lines += ["**In review**", "", *bullets(waiting[:MAX_OPEN]), ""]
    # The month also gives a quiet repo one commit a month: GitHub turns off
    # scheduled jobs in public repos after 60 days without activity.
    lines.append(f"<sub>Updated automatically from GitHub. Last checked {today:%B %Y}.</sub>")
    return "\n".join(lines)


def replace(readme, section):
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise RuntimeError("README markers are missing or repeated")
    head, rest = readme.split(START)
    return f"{head}{START}\n{section}\n{END}{rest.split(END)[1]}"


def main():
    path = Path(__file__).resolve().parent.parent / "README.md"
    section = render(search(f"is:merged merged:>={SINCE}"), search(f"is:open created:>={SINCE}"),
                     datetime.now(timezone.utc))
    path.write_text(replace(path.read_text("utf-8"), section), "utf-8")


if __name__ == "__main__":
    sys.exit(main())
