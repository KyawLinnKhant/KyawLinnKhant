#!/usr/bin/env python3
"""Rewrite the projects section of README.md from live GitHub data.

Only the text between these two markers is replaced; everything else in README.md is left alone:
    <!-- PROJECTS:START -->
    <!-- PROJECTS:END -->

What it lists, with nothing to edit by hand:
  * every public, non-fork, non-archived repo you own (the profile repo itself is skipped)
  * a one-line description: the portfolio card text, else the GitHub "About" text, else the
    first paragraph of the repo's own README
  * the main language, and when it was last updated
  * a link to the portfolio page when a card in assets/data.js points at that repo ("code" field)

Repos with a portfolio card are grouped under the card's category, in the portfolio's category
order; everything else goes under "More repositories". Newest activity first inside each group.

Runs daily in GitHub Actions (.github/workflows/readme-projects.yml) with the workflow's own token.
Locally:  python3 tools/readme_projects.py --fixture tools/readme_projects.fixture.json
Standard library only.
"""
import argparse
import base64
import datetime as dt
import json
import os
import re
import sys
import urllib.request

USER = os.environ.get("README_USER", "KyawLinnKhant")
TOKEN = os.environ.get("GITHUB_TOKEN")
SITE = f"https://{USER.lower()}.github.io/{USER}"
README = "README.md"
DATA = "assets/data.js"
START, END = "<!-- PROJECTS:START -->", "<!-- PROJECTS:END -->"
MAX_DESC = 150  # characters; longer descriptions are cut at a word boundary


# ---------------------------------------------------------------- data
def api(path):
    url = path if path.startswith("http") else "https://api.github.com/" + path.lstrip("/")
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "readme-projects"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)


def readme_intro(name):
    """First plain-text paragraph of a repo's README, or '' if there is none."""
    try:
        text = base64.b64decode(api(f"repos/{USER}/{name}/readme")["content"]).decode("utf-8", "replace")
    except Exception:
        return ""
    return first_paragraph(text)


def first_paragraph(md):
    for block in re.split(r"\n\s*\n", md):
        b = block.strip()
        if not b or b.startswith(("#", "!", "<", "|", "```", ">", "---", "-", "*", "[!")):
            continue
        if re.match(r"^\*\*[^*]+:\*\*", b):  # "**Author:** ..." style metadata lines
            continue
        if re.match(r"^(portfolio page|author)\b", b, re.I) or re.fullmatch(r"\S*https?://\S+", b):
            continue
        return re.sub(r"\s+", " ", b)
    return ""


def fetch_live():
    repos, page = [], 1
    while True:
        batch = api(f"users/{USER}/repos?per_page=100&page={page}&type=owner&sort=pushed")
        if not batch:
            break
        repos += batch
        page += 1
    out = []
    for r in repos:
        if r["fork"] or r.get("archived") or r.get("private") or r["name"].lower() == USER.lower():
            continue
        out.append({"name": r["name"], "url": r["html_url"], "description": r.get("description") or "",
                    "language": r.get("language"), "pushed_at": r["pushed_at"],
                    "intro": readme_intro(r["name"]) if not r.get("description") else ""})
    return out


def load_cards():
    """Portfolio cards keyed by lower-case repo name, plus the category order."""
    try:
        raw = open(DATA, encoding="utf-8").read()
        site = json.loads(raw[raw.find("{"):].rstrip().rstrip(";"))
    except Exception as e:
        print(f"warning: could not read {DATA}: {e}", file=sys.stderr)
        return {}, []
    cards = {}
    for p in site.get("projects", []):
        m = re.match(r"https?://github\.com/[^/]+/([^/#?]+)", p.get("code") or "")
        if m:
            cards.setdefault(m.group(1).removesuffix(".git").lower(), p)
    return cards, site.get("categories", [])


# ---------------------------------------------------------------- render
def clip(text, n=MAX_DESC):
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"[*_`]", "", text)          # drop markdown emphasis from READMEs
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    if len(text) <= n:
        return text
    cut = text[:n].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "..."


def cell(text):
    return text.replace("|", "\\|")


def render(repos, cards, categories, today):
    groups = {c: [] for c in categories}
    more = []
    for r in repos:
        card = cards.get(r["name"].lower())
        desc = (card or {}).get("text") or r["description"] or r.get("intro") or ""
        row = {**r, "desc": clip(desc), "card": card}
        if card and card.get("cat") in groups:
            groups[card["cat"]].append(row)
        elif card:
            groups.setdefault(card.get("cat") or "Projects", []).append(row)
        else:
            more.append(row)

    def table(rows):
        rows = sorted(rows, key=lambda x: x["pushed_at"], reverse=True)
        lines = ["| Project | What it is | Language | Updated |", "|---|---|---|---|"]
        for x in rows:
            name = f"[{x['name']}]({x['url']})"
            if x["card"]:
                name += f"<br><sub>[Portfolio page]({SITE}/project.html?id={x['card']['id']})</sub>"
            when = dt.datetime.fromisoformat(x["pushed_at"].replace("Z", "+00:00")).strftime("%b %Y")
            lines.append(f"| {name} | {cell(x['desc']) or ' '} | {x['language'] or ' '} | {when} |")
        return lines

    n_cards = sum(len(v) for v in groups.values())
    out = [START, "<!-- Generated by tools/readme_projects.py. Edits inside these markers are overwritten. -->", "",
           f"<h3 align=\"center\">Projects</h3>", "",
           f"<p align=\"center\">{len(repos)} public repositories, {n_cards} with a page on the "
           f"<a href=\"{SITE}/\">portfolio</a>.</p>", ""]
    for cat, rows in groups.items():
        if rows:
            out += [f"#### {cat}", ""] + table(rows) + [""]
    if more:
        out += ["<details>", f"<summary><b>More repositories</b> ({len(more)})</summary>", ""] + table(more) + ["", "</details>", ""]
    out.append(END)
    return "\n".join(out)


def splice(readme, block):
    if START in readme and END in readme:
        a, b = readme.index(START), readme.index(END) + len(END)
        return readme[:a] + block + readme[b:]
    # first run: put the section right after the opening image block, before Skills
    anchor = readme.find('<h3 align="center">Skills</h3>')
    if anchor == -1:
        return readme.rstrip() + "\n\n" + block + "\n"
    return readme[:anchor] + block + "\n\n" + readme[anchor:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture", help="JSON list of repos to use instead of the GitHub API")
    ap.add_argument("--today", help="YYYY-MM-DD, for reproducible output")
    args = ap.parse_args()
    repos = json.load(open(args.fixture)) if args.fixture else fetch_live()
    cards, categories = load_cards()
    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    old = open(README, encoding="utf-8").read()
    new = splice(old, render(repos, cards, categories, today))
    if new != old:
        open(README, "w", encoding="utf-8").write(new)
        print(f"README.md updated: {len(repos)} repos")
    else:
        print("README.md unchanged")


if __name__ == "__main__":
    main()
