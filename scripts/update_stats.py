#!/usr/bin/env python3
"""Generate a static SVG using GitHub's public account and repository data."""
import argparse
import html
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

API = "https://api.github.com"


def get_json(path):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-readme-stats",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urlopen(Request(API + path, headers=headers), timeout=30) as response:
        return json.load(response)


def fetch_metrics(username):
    user = quote(username, safe="")
    profile = get_json(f"/users/{user}")
    stars = 0
    page = 1
    while True:
        repos = get_json(f"/users/{user}/repos?type=owner&per_page=100&page={page}")
        stars += sum(
            int(repo["stargazers_count"])
            for repo in repos
            if not repo.get("fork") and not repo.get("private")
        )
        if len(repos) < 100:
            break
        page += 1
    return int(profile["public_repos"]), int(profile["followers"]), stars


def render(metrics, date):
    repo_count, followers, stars = metrics
    panels = [
        (48, "Public repositories", repo_count),
        (448, "Followers", followers),
        (848, "Stars on original repos", stars),
    ]
    content = []
    for x, label, value in panels:
        content.append(
            f'<text x="{x}" y="103" font-size="26" fill="#A9BACC">{html.escape(label)}</text>'
            f'<text x="{x}" y="156" font-size="46" font-weight="700" fill="#8CE7F2">{value:,}</text>'
        )
    description = html.escape(
        f"{repo_count} public repositories, {followers} followers, and {stars} stars on original public repositories. Updated {date} UTC."
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="204" viewBox="0 0 1200 204" role="img" aria-labelledby="title desc">
  <title id="title">Public GitHub activity</title>
  <desc id="desc">{description}</desc>
  <rect width="1200" height="204" rx="20" fill="#0E1826"/>
  <g font-family="Arial, Helvetica, sans-serif">
    <text x="48" y="40" fill="#E2E8F0" font-size="22" font-weight="700">PUBLIC GITHUB ACTIVITY</text>
    <text x="1152" y="40" text-anchor="end" fill="#A9BACC" font-size="18">Updated {html.escape(date)} UTC</text>
    <path d="M48 58H1152M400 77V174M800 77V174" stroke="#304152" fill="none"/>
    {''.join(content)}
  </g>
</svg>
'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--username", default="MohIdrees-Mohammadi")
    parser.add_argument("--output", default="assets/stats.svg", type=Path)
    args = parser.parse_args()
    metrics = fetch_metrics(args.username)
    date = datetime.now(timezone.utc).date().isoformat()
    artwork = render(metrics, date)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(artwork, encoding="utf-8")


if __name__ == "__main__":
    main()
