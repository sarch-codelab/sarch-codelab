#!/usr/bin/env python3
"""Refresh the profile's recent public repositories using the GitHub REST API."""
import html
import json
import os
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

OWNER = "sarch-codelab"
START = "<!-- RECENT-REPOS:START -->"
END = "<!-- RECENT-REPOS:END -->"
README = Path(__file__).resolve().parents[1] / "README.md"


def fetch_repositories():
    repos = []
    for page in range(1, 11):
        request = Request(
            f"https://api.github.com/users/{OWNER}/repos?per_page=100&page={page}&type=owner",
            headers={"Accept": "application/vnd.github+json", "User-Agent": "sarch-profile-updater", **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get("GITHUB_TOKEN") else {})},
        )
        with urlopen(request, timeout=30) as response:
            batch = json.load(response)
        repos.extend(batch)
        if len(batch) < 100:
            return repos
    raise RuntimeError("Repository pagination limit reached; refusing to publish an incomplete list")


def render(repos):
    eligible = [r for r in repos if not r.get("fork") and not r.get("archived") and not r.get("private") and r.get("name", "").lower() != OWNER.lower() and r.get("pushed_at")]
    eligible.sort(key=lambda r: (r["pushed_at"], r["name"].lower()), reverse=True)
    if not eligible:
        return "_Todavía no hay repositorios públicos recientes para mostrar._"
    lines = []
    for repo in eligible[:4]:
        # HTML escaping also prevents repository-controlled text from becoming Markdown or HTML.
        name = html.escape(repo["name"], quote=True)
        language = html.escape(repo.get("language") or "Sin lenguaje principal", quote=True)
        url = f"https://github.com/{OWNER}/{quote(repo['name'], safe='')}"
        lines.append(f'<li><a href="{url}"><strong>{name}</strong></a> <br><sub>{language} · Último push: {repo["pushed_at"][:10]}</sub></li>')
    return "<ul>\n" + "\n".join(lines) + "\n</ul>"


def update(text, repos):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise ValueError("Expected exactly one ordered pair of recent repository markers")
    before, rest = text.split(START)
    _, after = rest.split(END)
    return before + START + "\n" + render(repos) + "\n" + END + after


def main():
    original = README.read_text(encoding="utf-8")
    updated = update(original, fetch_repositories())
    if updated != original:
        README.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
