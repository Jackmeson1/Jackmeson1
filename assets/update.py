"""Refresh assets/ledger.json from GitHub: every merged PR by AUTHOR in other people's repositories.

Incremental: PRs already in the ledger stay; new ones get their size from the PR's changed lines. Nothing is removed.
Each project's GitHub star count is refreshed on every run ("stars"). Then run build.py to redraw the cards.

    GITHUB_TOKEN=... python assets/update.py

A daily GitHub Actions job (.github/workflows/refresh.yml) runs both and commits only when something changed.
"""
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

AUTHOR = "Jackmeson1"
QUERY = f"author:{AUTHOR} is:pr is:merged -user:{AUTHOR} -repo:The-Last-Math-Competition/The-Last-Math-Competition -repo:RSI-Labs/The-Last-Math-Competition"
MEDIUM_LINES = 100  # "M" = 100+ changed lines (additions + deletions), "S" = fewer
LEDGER = Path(__file__).with_name("ledger.json")

def api(url):
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as resp:
        return json.load(resp)


def merged_prs():
    items, page = [], 1
    while True:
        query = urllib.parse.urlencode({"q": QUERY, "per_page": 100, "page": page})
        batch = api(f"https://api.github.com/search/issues?{query}")
        items += batch["items"]
        if len(batch["items"]) < 100:
            return items
        page += 1


def main():
    data = json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.exists() else {"prs": []}
    known = {(p["repo"], p["number"]) for p in data["prs"]}
    added = []
    for item in merged_prs():
        repo = item["repository_url"].split("/repos/", 1)[1]
        if (repo, item["number"]) in known:
            continue
        pr = api(f"https://api.github.com/repos/{repo}/pulls/{item['number']}")
        if not pr.get("merged_at"):
            continue
        lines = pr["additions"] + pr["deletions"]
        added.append({
            "repo": repo, "number": item["number"], "merged": pr["merged_at"][:10], "title": item["title"],
            "lines": lines, "size": "M" if lines >= MEDIUM_LINES else "S",
        })
    data["prs"] = sorted(data["prs"] + added, key=lambda p: (p["merged"], p["repo"], p["number"]))
    stars = {repo: api(f"https://api.github.com/repos/{repo}")["stargazers_count"]
             for repo in sorted({p["repo"] for p in data["prs"]})}
    if not added and stars == data.get("stars"):
        print("ledger unchanged:", len(data["prs"]), "PRs")
        return 0
    data["stars"] = stars
    with open(LEDGER, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    for p in added:
        print(f"added {p['repo']}#{p['number']} {p['size']} {p['title']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
