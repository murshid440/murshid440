"""Refresh README.md and OPEN-SOURCE.md from GitHub, and the writing list from Medium."""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USER = "murshid440"
OWN = ("murshid440", "murshid-hq")  # work in these accounts is not a contribution
SINCE = "2026-01-01"  # older pull requests and posts are left out
MEDIUM = "murshid440"  # Medium handle without the @. Empty leaves the writing section out.
MAX_POSTS = 5

# Plain words, by project and by pull request. Anything missing here falls back
# to GitHub's own project description or pull request title.
PROJECTS = {
    "scalingwolf/db-aimirror-mcp": "Lets AI agents query a database safely, read-only by default.",
    "NAMAN-VERMA-02/mcpfuzz": "Tests the servers that give AI agents their tools for bugs and security holes.",
    "pimutils/todoman": "A to-do list for the command line, built on the standard calendar format.",
    "manubot/manubot": "Writes academic papers with automatic citations.",
    "lucc/khard": "An address book for the command line.",
}
CHANGES = {
    "scalingwolf/db-aimirror-mcp#271": "Hide US Social Security numbers written with dashes",
    "scalingwolf/db-aimirror-mcp#277": "Hide Canadian Social Insurance numbers",
    "scalingwolf/db-aimirror-mcp#280": "Hide international phone numbers completely instead of leaving part showing",
    "scalingwolf/db-aimirror-mcp#294": "Stop CSV exports adding an apostrophe to negative numbers",
    "NAMAN-VERMA-02/mcpfuzz#24": "Find leaked secrets even when they are hidden in base64 data",
    "pimutils/todoman#620": "Let people choose the symbol that marks a repeating task",
    "manubot/manubot#392": "Export citations as plain YAML that any safe reader accepts",
    "lucc/khard#367": "Accept a contact that has only a display name",
}


def fetch(url, **headers):
    request = urllib.request.Request(url, headers={"User-Agent": "profile-readme", **headers})
    with urllib.request.urlopen(request, timeout=30) as reply:
        return reply.read()


def github(path):
    headers = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    return json.loads(fetch("https://api.github.com/" + path, **headers))


def clean(text):
    """Titles and descriptions can be written by other people, so none may become markup."""
    return re.sub(r"([\\`*_\[\]<>|~@#&])", r"\\\1", " ".join((text or "").split()))


def pull_requests():
    query = " ".join([f"author:{USER}", "is:pr", "is:public", f"created:>={SINCE}",
                      *(f"-user:{o}" for o in OWN)])
    data = github("search/issues?" + urllib.parse.urlencode(
        {"q": query, "sort": "created", "order": "desc", "per_page": 100}))
    if data.get("incomplete_results"):
        raise RuntimeError("GitHub returned incomplete results; pages left as they were")
    found = []
    for item in data["items"]:
        repo = item["repository_url"].split("/repos/")[1]
        merged = item["pull_request"].get("merged_at")
        if merged or item["state"] == "open":
            found.append({
                "repo": repo, "url": item["html_url"], "merged": merged,
                "text": CHANGES.get(f"{repo}#{item['number']}") or clean(item["title"]),
            })
    return found


def by_project(prs):
    groups = {}
    for pr in prs:
        groups.setdefault(pr["repo"], []).append(pr)
    return groups


def link(repo):
    return f"[{repo.split('/')[1]}](https://github.com/{repo})"


def summary(prs):
    merged = by_project([p for p in prs if p["merged"]])
    if not merged:
        return f"[What I'm contributing to](https://github.com/{USER}/{USER}/blob/main/OPEN-SOURCE.md)"
    names = [link(repo) for repo in list(merged)[:3]]
    if len(merged) > 3:
        names.append("others")
    listed = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
    count = sum(map(len, merged.values()))
    return (f"I contribute to tools for AI agents, with {count} change{'s' * (count != 1)} "
            f"merged into {listed}. [See what I fixed](https://github.com/{USER}/{USER}/blob/main/OPEN-SOURCE.md).")


def full_page(prs, describe):
    lines = ["# Open source contributions", "", f"Changes I've made to other people's projects. [Back to my profile](https://github.com/{USER})."]
    for heading, chosen in (("Merged", [p for p in prs if p["merged"]]),
                            ("Waiting for review", [p for p in prs if not p["merged"]])):
        if not chosen:
            continue
        lines += ["", f"## {heading}"]
        for repo, items in by_project(chosen).items():
            about = PROJECTS.get(repo) or clean(describe(repo))
            lines += ["", f"### {link(repo)}", *([about, ""] if about else [])]
            for pr in items:
                when = f", {datetime.fromisoformat(pr['merged']):%B %Y}" if pr["merged"] else ""
                lines.append(f"- [{pr['text']}]({pr['url']}){when}")
    return "\n".join(lines) + "\n"


def writing(feed):
    lines = []
    for item in ET.fromstring(feed).iter("item"):
        url = (item.findtext("link") or "").split("?")[0]
        # Medium's feed also carries comments; only real posts have categories.
        if item.find("category") is None or not re.fullmatch(r"https://[\w.-]*medium\.com/[\w@%./-]+", url):
            continue
        day = parsedate_to_datetime(item.findtext("pubDate"))
        if f"{day:%Y-%m-%d}" < SINCE:
            continue
        lines.append(f"- [{clean(item.findtext('title'))}]({url}), {day:%b %Y}")
    if not lines:
        raise RuntimeError("no posts in the feed")
    return "\n".join(["### Writing", *lines[:MAX_POSTS], "", f"[More on Medium](https://medium.com/@{MEDIUM})"])


def replace(readme, name, section):
    start, end = f"<!-- {name}:START -->", f"<!-- {name}:END -->"
    if readme.count(start) != 1 or readme.count(end) != 1:
        raise RuntimeError(f"{name} markers are missing or repeated")
    head, rest = readme.split(start)
    return f"{head}{start}\n{section}\n{end}{rest.split(end)[1]}"


def main():
    prs = pull_requests()
    page = full_page(prs, lambda repo: github(f"repos/{repo}")["description"])
    readme = (ROOT / "README.md").read_text("utf-8")
    # Hidden. One commit a month stops GitHub turning the daily job off after 60 quiet days.
    checked = f"<!-- checked {datetime.now(timezone.utc):%Y-%m} -->"
    readme = replace(readme, "OSS", summary(prs) + "\n" + checked)
    if MEDIUM:
        try:
            readme = replace(readme, "WRITING", writing(fetch(f"https://medium.com/feed/@{MEDIUM}")))
        except (OSError, ET.ParseError, RuntimeError) as problem:
            print(f"::warning::Medium list left as it was: {problem}")
    (ROOT / "README.md").write_text(readme, "utf-8")
    (ROOT / "OPEN-SOURCE.md").write_text(page, "utf-8")


if __name__ == "__main__":
    sys.exit(main())
