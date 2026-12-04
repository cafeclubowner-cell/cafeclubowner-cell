#!/usr/bin/env python3
"""Render the profile's public GitHub counts as a self-contained SVG."""

import json
import os
from html import escape
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen


def github_json(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "mossrelay-profile-stats"}
    token = os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(f"https://api.github.com/{path}", headers=headers)
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def public_projects(owner):
    page = 1
    while True:
        repositories = github_json(f"users/{owner}/repos?type=owner&per_page=100&page={page}")
        yield from (repo for repo in repositories if not repo["private"] and repo["name"].casefold() != owner.casefold())
        if len(repositories) < 100:
            return
        page += 1


def render(metrics):
    summary = escape("; ".join(f"{label}: {value:,}" for label, value in metrics))
    panels = []
    for index, (label, value) in enumerate(metrics):
        x = 26 + index * 220
        panels.append(f'''    <g transform="translate({x} 51)">
      <rect width="208" height="88" rx="10" fill="#1c362f" stroke="#496a5e"/>
      <text x="15" y="48" fill="#f9efd9" font-size="36" font-weight="bold">{value:,}</text>
      <text x="16" y="70" fill="#b6d8a6" font-size="16">{escape(label)}</text>
    </g>''')

    cards = "\n".join(panels)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 179" role="img" aria-labelledby="title description">
  <title id="title">Public GitHub stats</title>
  <desc id="description">{summary}.</desc>
  <rect x="1" y="1" width="918" height="177" rx="18" fill="#142622" stroke="#496a5e" stroke-width="2"/>
  <g font-family="ui-monospace, SFMono-Regular, Consolas, monospace">
    <text x="27" y="32" fill="#f0b187" font-size="16" letter-spacing="1.8">THE TRAIL REPORT</text>
{cards}
    <text x="27" y="162" fill="#adc9bc" font-size="13" letter-spacing=".6">GITHUB PUBLIC DATA</text>
    <text x="894" y="162" text-anchor="end" fill="#adc9bc" font-size="13">PUBLIC REPOSITORIES ONLY</text>
  </g>
</svg>
'''


def main():
    owner = quote(os.environ.get("PROFILE_OWNER", "cafeclubowner-cell"), safe="")
    profile = github_json(f"users/{owner}")
    projects = list(public_projects(owner))
    metrics = [
        ("Public projects", len(projects)),
        ("Followers", profile["followers"]),
        ("Stars received", sum(repo["stargazers_count"] for repo in projects)),
        ("Forks received", sum(repo["forks_count"] for repo in projects)),
    ]
    card = Path(__file__).resolve().parents[1] / "assets" / "stats.svg"
    card.write_text(render(metrics), encoding="utf-8")


if __name__ == "__main__":
    main()
