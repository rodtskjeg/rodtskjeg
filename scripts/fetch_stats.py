#!/usr/bin/env python3
"""Fetch the public repos of the profile owner into data/stats.json.

Needs the GitHub CLI (`gh`) to be logged in or GH_TOKEN to be set.
The profile repo itself is left out on purpose: its own pushes would change
the file on every run and make the workflow commit in a loop.
There is no timestamp in the output, so an unchanged GitHub state gives
an unchanged file and no commit.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "stats.json"
FIELDS = "name,description,primaryLanguage,pushedAt,isFork,isArchived,url"


def main():
    owner = os.environ.get("GITHUB_REPOSITORY_OWNER") or (sys.argv[1] if len(sys.argv) > 1 else "rodtskjeg")
    raw = subprocess.run(
        ["gh", "repo", "list", owner, "--visibility", "public", "--limit", "200", "--json", FIELDS],
        check=True, capture_output=True, text=True,
    ).stdout
    repos = []
    for r in json.loads(raw):
        if r["name"] == owner:  # the profile repo
            continue
        repos.append({
            "name": r["name"],
            "description": r["description"] or "",
            "language": (r["primaryLanguage"] or {}).get("name"),
            "pushedAt": r["pushedAt"],
            "isFork": r["isFork"],
            "isArchived": r["isArchived"],
            "url": r["url"],
        })
    repos.sort(key=lambda r: r["name"])
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"owner": owner, "repos": repos}, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {len(repos)} repos to {OUT.relative_to(OUT.parent.parent)}")


if __name__ == "__main__":
    main()
