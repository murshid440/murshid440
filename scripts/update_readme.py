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
MAX_PROJECTS = 5
# Plain words for what I did there. Projects not listed show GitHub's description.
NOTES = {
    "scalingwolf/db-aimirror-mcp": "I added masking for US and Canadian ID numbers",
    "NAMAN-VERMA-02/mcpfuzz": "I made it catch leaked secrets hidden in encoded data",
}
START, END = "<!-- OSS:START -->", "<!-- OSS:END -->"


def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-readme"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com/" + path, headers=headers), timeout=30) as reply:
        return json.load(reply)


def merged_prs():
    query = " ".join([f"author:{USER}", "is:pr", "is:public", "is:merged", f"merged:>={SINCE}",
                      *(f"-user:{o}" for o in OWN)])
    data = get("search/issues?" + urllib.parse.urlencode(
        {"q": query, "sort": "created", "order": "desc", "per_page": 100}))
    if data.get("incomplete_results"):
        raise RuntimeError("GitHub returned incomplete results; README left as it was")
    return data["items"]


def clean(text):
    """Descriptions are written by other people, so nothing in them may become markup."""
    return re.sub(r"([\\`*_\[\]<>|~@#&])", r"\\\1", " ".join(text.split()))


def render(merged, describe, today):
    counts = {}
    for item in merged:
        repo = item["repository_url"].split("/repos/")[1]
        counts[repo] = counts.get(repo, 0) + 1
    lines = []
    for repo, count in list(counts.items())[:MAX_PROJECTS]:
        prs = f"https://github.com/{repo}/pulls?q=" + urllib.parse.quote_plus(f"is:pr is:merged author:{USER}")
        about = NOTES.get(repo) or clean(describe(repo) or "")
        lines.append(f"- **[{repo.split('/')[1]}](https://github.com/{repo})**"
                     + (f": {about.rstrip('.')}." if about else "") + f" [{count} merged]({prs})")
    # Hidden. One commit a month stops GitHub turning the daily job off after 60 quiet days.
    lines.append(f"<!-- checked {today:%Y-%m} -->")
    return "\n".join(lines)


def replace(readme, section):
    if readme.count(START) != 1 or readme.count(END) != 1:
        raise RuntimeError("README markers are missing or repeated")
    head, rest = readme.split(START)
    return f"{head}{START}\n{section}\n{END}{rest.split(END)[1]}"


def main():
    path = Path(__file__).resolve().parent.parent / "README.md"
    section = render(merged_prs(), lambda repo: get(f"repos/{repo}")["description"],
                     datetime.now(timezone.utc))
    path.write_text(replace(path.read_text("utf-8"), section), "utf-8")


if __name__ == "__main__":
    sys.exit(main())
