#!/usr/bin/env python3
"""Draw the README widgets (stats strip, project map, active-repos sheet) as SVGs in the site's palette.

Runs daily in GitHub Actions (see .github/workflows/readme-widgets.yml) with the workflow's own token, so it
only ever reads public data. Locally:  python3 tools/readme_widgets.py --fixture tools/fixture.json

Output: assets/readme/stats.svg, assets/readme/map.svg, assets/readme/projects.svg
No third-party packages: standard library only.
"""
import argparse, datetime as dt, json, math, os, random, re, urllib.request
from html import escape

USER = os.environ.get("README_USER", "KyawLinnKhant")
OUT = "assets/readme"

# ── palette: the site's tokens ────────────────────────────────────────────
BG, PAPER2, RULE, RULE2 = "#0e141b", "#1b2430", "#2a3646", "#3b4a5c"
INK, INK2, MUTED, NEON, RED = "#eef3f4", "#c4ccd0", "#8a959c", "#dff7f4", "#e0474c"
GRIDLINE = "#bff4ee"
LANG = {  # language → node colour, kept inside the palette
    "Python": "#c4ccd0", "Jupyter Notebook": "#bff4ee", "C++": "#e0474c", "C": "#e0474c",
    "JavaScript": "#e8c66a", "TypeScript": "#7fb3d5", "HTML": "#d98b6a", "CSS": "#9fb0b8",
    "Shell": "#a7b98a", "CMake": "#8a959c", None: "#5d6b7a",
}
MONO = "'JetBrains Mono', Menlo, Consolas, monospace"
SANS = "Futura, Jost, 'Helvetica Neue', Arial, sans-serif"


# ── data ──────────────────────────────────────────────────────────────────
def api(path, token, data=None):
    url = path if path.startswith("http") else "https://api.github.com/" + path.lstrip("/")
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "readme-widgets",
                                          **({"Authorization": f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch(token):
    user = api(f"users/{USER}", token)
    repos = [r for r in api(f"users/{USER}/repos?per_page=100&type=owner&sort=pushed", token)
             if not r["fork"] and not r.get("archived")]
    for r in repos:
        try:
            r["languages"] = api(f"repos/{USER}/{r['name']}/languages", token)
        except Exception:
            r["languages"] = {r["language"]: 1} if r.get("language") else {}
    contributions = None
    try:  # public contributions in the last year; skipped (not guessed) if the token can't read it
        q = {"query": 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions}}}}',
             "variables": {"u": USER}}
        contributions = api("graphql", token, q)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    except Exception:
        pass
    return {"followers": user["followers"], "public_repos": user["public_repos"], "contributions": contributions,
            "repos": [{"name": r["name"], "stars": r["stargazers_count"], "language": r.get("language"),
                       "topics": r.get("topics") or [], "description": r.get("description") or "",
                       "pushed_at": r["pushed_at"], "url": r["html_url"], "languages": r["languages"]} for r in repos]}


# ── shared drawing bits ───────────────────────────────────────────────────
def frame(w, h, body, title):
    grid = (f'<defs><pattern id="mi" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="{GRIDLINE}" stroke-opacity="0.04"/></pattern>'
            f'<pattern id="ma" width="120" height="120" patternUnits="userSpaceOnUse"><path d="M120 0H0V120" fill="none" stroke="{GRIDLINE}" stroke-opacity="0.08"/></pattern></defs>')
    ticks = (f'<g stroke="{RULE2}" stroke-width="1.5" fill="none"><path d="M16 32V16H32"/><path d="M{w-32} 16H{w-16}V32"/>'
             f'<path d="M16 {h-32}V{h-16}H32"/><path d="M{w-32} {h-16}H{w-16}V{h-32}"/></g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title)}">'
            f'<title>{escape(title)}</title><rect width="{w}" height="{h}" fill="{BG}"/>{grid}'
            f'<rect width="{w}" height="{h}" fill="url(#mi)"/><rect width="{w}" height="{h}" fill="url(#ma)"/>{ticks}{body}</svg>')


def text(x, y, s, size=14, fill=INK, font=MONO, weight=400, anchor="start", ls=0):
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-family="{font}" font-size="{size}" font-weight="{weight}"'
            f' text-anchor="{anchor}" letter-spacing="{ls}">{escape(str(s))}</text>')


def neon_rule(x, y, w):  # the end-of-section line: tick, gap, line, gap, tick
    return (f'<g fill="{NEON}"><rect x="{x}" y="{y}" width="6" height="2"/><rect x="{x+10}" y="{y}" width="{w-20}" height="2"/>'
            f'<rect x="{x+w-6}" y="{y}" width="6" height="2"/></g>')


def ago(iso, now):
    d = (now - dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    return "today" if d < 1 else f"{d}d ago" if d < 31 else f"{d // 30}mo ago" if d < 365 else f"{d // 365}y ago"


def fmt(n):
    return f"{n:,}"


# ── 1. stats strip, laid out like the site's title block ─────────────────
def stats_svg(d, now):
    cells = [("Stars", sum(r["stars"] for r in d["repos"])), ("Contributions, last year", d["contributions"]),
             ("Public repos", d["public_repos"]), ("Followers", d["followers"])]
    cells = [c for c in cells if c[1] is not None]
    W, H, x0, y0 = 1200, 210, 40, 44
    cw = (W - 2 * x0) / len(cells)
    body = [f'<rect x="{x0}" y="{y0}" width="{W-2*x0}" height="112" fill="{PAPER2}" fill-opacity="0.6" stroke="{RULE2}"/>']
    for i, (label, val) in enumerate(cells):
        x = x0 + i * cw
        if i:
            body.append(f'<line x1="{x:.1f}" y1="{y0}" x2="{x:.1f}" y2="{y0+112}" stroke="{RULE}"/>')
        body.append(text(x + 22, y0 + 32, label.upper(), 12, MUTED, ls=1.2))
        body.append(text(x + 22, y0 + 86, fmt(val), 44, INK, weight=400))
    body.append(neon_rule(x0, y0 + 136, W - 2 * x0))
    body.append(text(W - x0, y0 + 128, f"REV {now:%Y-%m-%d}  /  LIVE FROM GITHUB", 11, MUTED, anchor="end", ls=1.2))
    return frame(W, H, "".join(body), f"GitHub stats for {USER}")


# ── 2. project map: repos as nodes, joined by a shared language or topic ──
def layout(nodes, edges, w, h, seed=7, iters=500, min_gap=118):
    """Force-directed layout with real gravity (so loners stay on the sheet), then a separation pass
    that keeps every pair of nodes at least min_gap px apart so their labels don't collide."""
    rnd = random.Random(seed)
    cx, cy = w / 2, h / 2
    pos = {n: [cx + rnd.uniform(-1, 1) * w * 0.3, cy + rnd.uniform(-1, 1) * h * 0.3] for n in nodes}
    k = math.sqrt(w * h / max(1, len(nodes))) * 0.55
    for it in range(iters):
        t = k * (1 - it / iters) + 0.5
        disp = {n: [0.0, 0.0] for n in nodes}
        for i, a in enumerate(nodes):
            for b in nodes[i + 1:]:
                dx, dy = pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]
                dist = math.hypot(dx, dy) or 0.01
                f = k * k / dist
                disp[a][0] += dx / dist * f; disp[a][1] += dy / dist * f
                disp[b][0] -= dx / dist * f; disp[b][1] -= dy / dist * f
        for a, b, wt in edges:
            dx, dy = pos[a][0] - pos[b][0], pos[a][1] - pos[b][1]
            dist = math.hypot(dx, dy) or 0.01
            f = dist * dist / k * (0.3 + 0.7 * wt)
            disp[a][0] -= dx / dist * f; disp[a][1] -= dy / dist * f
            disp[b][0] += dx / dist * f; disp[b][1] += dy / dist * f
        for n in nodes:
            gx, gy = cx - pos[n][0], cy - pos[n][1]
            g = math.hypot(gx, gy) * 0.9
            disp[n][0] += gx / (math.hypot(gx, gy) or 1) * g; disp[n][1] += gy / (math.hypot(gx, gy) or 1) * g
            dl = math.hypot(*disp[n]) or 0.01
            pos[n][0] += disp[n][0] / dl * min(dl, t); pos[n][1] += disp[n][1] / dl * min(dl, t)
    # fit to the box, keeping the aspect ratio
    xs, ys = [p[0] for p in pos.values()], [p[1] for p in pos.values()]
    sx = w / ((max(xs) - min(xs)) or 1); sy = h / ((max(ys) - min(ys)) or 1)
    P = {n: [(p[0] - min(xs)) * sx, (p[1] - min(ys)) * sy] for n, p in pos.items()}
    for _ in range(200):  # separation pass in pixel space
        moved = False
        for i, a in enumerate(nodes):
            for b in nodes[i + 1:]:
                dx, dy = P[a][0] - P[b][0], (P[a][1] - P[b][1]) * 1.8   # labels are wide, so weigh vertical gaps more
                dist = math.hypot(dx, dy) or 0.01
                if dist < min_gap:
                    push = (min_gap - dist) / 2
                    ux, uy = dx / dist, dy / dist
                    P[a][0] += ux * push; P[a][1] += uy * push / 1.8
                    P[b][0] -= ux * push; P[b][1] -= uy * push / 1.8
                    moved = True
        for n in nodes:
            P[n][0] = min(max(P[n][0], 0), w); P[n][1] = min(max(P[n][1], 0), h)
        if not moved:
            break
    return {n: (p[0] / w, p[1] / h) for n, p in P.items()}


def map_svg(d, now):
    repos = d["repos"]
    names = [r["name"] for r in repos]
    by = {r["name"]: r for r in repos}
    edges = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            ra, rb = by[a], by[b]
            shared_topics = set(ra["topics"]) & set(rb["topics"])
            same_lang = ra["language"] and ra["language"] == rb["language"]
            if shared_topics or same_lang:
                edges.append((a, b, min(1.0, 0.4 * len(shared_topics) + (0.4 if same_lang else 0))))
    W, H = 1200, 680
    L, T, R, B = 110, 70, 110, 150
    # lay out each connected group in its own column, width in proportion to its size
    adj = {n: set() for n in names}
    for a, b, _ in edges:
        adj[a].add(b); adj[b].add(a)
    comps, seen = [], set()
    for n in sorted(names, key=lambda n: (-len(adj[n]), n)):
        if n in seen:
            continue
        stack, comp = [n], []
        while stack:
            m = stack.pop()
            if m in seen:
                continue
            seen.add(m); comp.append(m); stack.extend(sorted(adj[m] - seen))
        comps.append(sorted(comp))
    comps.sort(key=lambda c: (-len(c), c[0]))
    singles = [c[0] for c in comps if len(c) == 1]
    groups = [c for c in comps if len(c) > 1] + ([singles] if singles else [])
    total = sum(len(c) + 1 for c in groups)
    P, x = {}, L
    gw_all, gh = W - L - R, H - T - B
    for c in groups:
        gw = gw_all * (len(c) + 1) / total
        if len(c) == 1:
            P[c[0]] = (x + gw / 2, T + gh / 2)
        else:
            sub = [e for e in edges if e[0] in c and e[1] in c]
            pad = 50
            pos = layout(c, sub, max(gw - 2 * pad, 60), gh, min_gap=min(118, gw * 0.45))
            for n, q in pos.items():
                P[n] = (x + pad + q[0] * max(gw - 2 * pad, 60), T + q[1] * gh)
        x += gw
    # final pass: no two labels overlap (labels are ~7.3 px per character at 12 px mono)
    P = {n: list(v) for n, v in P.items()}
    for _ in range(300):
        moved = False
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                need_x = 7.3 * (len(a) + len(b)) / 2 + 14
                dx, dy = P[a][0] - P[b][0], P[a][1] - P[b][1]
                if abs(dx) < need_x and abs(dy) < 34:
                    push = (need_x - abs(dx)) / 2 + 0.5
                    sgn = 1 if dx >= 0 else -1
                    P[a][0] += sgn * push; P[b][0] -= sgn * push
                    moved = True
        for n in names:
            half = 3.65 * len(n) + 6
            P[n][0] = min(max(P[n][0], L - 60 + half), W - R + 60 - half)
        if not moved:
            break
    rad = {n: 6 + 5 * math.sqrt(by[n]["stars"]) for n in names}
    body = []
    for a, b, wt in edges:
        (x1, y1), (x2, y2) = P[a], P[b]
        topic = bool(set(by[a]["topics"]) & set(by[b]["topics"]))
        body.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{NEON if topic else RULE2}"'
                    f' stroke-opacity="{0.55 if topic else 0.7}" stroke-width="{1.2 if topic else 1}"/>')
    for n in names:
        x, y = P[n]; r = rad[n]; c = LANG.get(by[n]["language"], LANG[None])
        body.append(f'<a href="{escape(by[n]["url"])}"><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{BG}" stroke="{c}" stroke-width="2"/>'
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{max(2.5, r - 5):.1f}" fill="{c}"/></a>')
        above = y > T + 30
        body.append(text(x, y - r - 8 if above else y + r + 16, n, 12, INK, anchor="middle"))
        if by[n]["stars"]:
            body.append(text(x, (y - r - 8 if above else y + r + 16) + (-14 if above else 14), f"★ {by[n]['stars']}", 10, RED, anchor="middle"))
    # legend + title block along the bottom
    langs = [l for l, _ in sorted({(r["language"] or "Other"): 0 for r in repos}.items())]
    counts = {}
    for r in repos:
        counts[r["language"] or "Other"] = counts.get(r["language"] or "Other", 0) + 1
    x = 40; y = H - 104
    body.append(f'<line x1="40" y1="{y-22}" x2="{W-40}" y2="{y-22}" stroke="{RULE}"/>')
    for l in sorted(counts, key=lambda k: -counts[k]):
        c = LANG.get(None if l == "Other" else l, LANG[None])
        body.append(f'<circle cx="{x+6}" cy="{y-4}" r="5" fill="{c}"/>')
        label = f"{l}  {counts[l]}"
        body.append(text(x + 18, y, label, 12, INK2))
        x += 18 + 8.2 * len(label) + 26
    y2 = y + 30
    body.append(text(40, y2, "SIZE = STARS", 11, MUTED, ls=1.2))
    body.append(f'<line x1="190" y1="{y2-4}" x2="230" y2="{y2-4}" stroke="{NEON}" stroke-opacity="0.6" stroke-width="1.2"/>')
    body.append(text(240, y2, "SHARED TOPIC", 11, MUTED, ls=1.2))
    body.append(f'<line x1="380" y1="{y2-4}" x2="420" y2="{y2-4}" stroke="{RULE2}"/>')
    body.append(text(430, y2, "SAME LANGUAGE", 11, MUTED, ls=1.2))
    body.append(text(W - 40, y2, f"{len(names)} REPOS  /  {len(edges)} LINKS  /  REV {now:%Y-%m-%d}", 11, MUTED, anchor="end", ls=1.2))
    body.append(neon_rule(40, H - 40, W - 80))
    return frame(W, H, "".join(body), f"Project map of {USER}'s repositories")


# ── 3. active repos sheet: one row per repo, language bar from real bytes ─
def wrap(s, n):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        if len(cur) + len(wd) + 1 > n:
            lines.append(cur); cur = wd
        else:
            cur = (cur + " " + wd).strip()
    if cur:
        lines.append(cur)
    if len(lines) > 2:
        lines = lines[:2]; lines[1] = lines[1][: n - 1].rstrip() + "…"
    return lines


def projects_svg(d, now, n=6):
    repos = sorted(d["repos"], key=lambda r: (-r["stars"], r["pushed_at"][::-1]))[:n]
    repos = sorted(d["repos"], key=lambda r: (-r["stars"], -dt.datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")).timestamp()))[:n]
    W, x0, row = 1200, 40, 116
    H = 70 + row * len(repos) + 70
    body = [text(x0, 52, "REPOSITORY", 11, MUTED, ls=1.2), text(560, 52, "LANGUAGES, BY BYTES", 11, MUTED, ls=1.2),
            text(W - x0, 52, "STARS  /  UPDATED", 11, MUTED, anchor="end", ls=1.2),
            f'<line x1="{x0}" y1="64" x2="{W-x0}" y2="64" stroke="{RULE2}"/>']
    for i, r in enumerate(repos):
        y = 64 + i * row
        body.append(f'<a href="{escape(r["url"])}">{text(x0, y + 34, r["name"], 18, INK, weight=500)}</a>')
        for j, line in enumerate(wrap(r["description"] or "No description yet.", 58)):
            body.append(text(x0, y + 58 + j * 18, line, 12, INK2))
        if r["topics"]:
            body.append(text(x0, y + 100, "  /  ".join(r["topics"][:4]), 11, MUTED))
        tot = sum(r["languages"].values()) or 1
        bx, bw = 560, 400
        langs = sorted(r["languages"].items(), key=lambda kv: -kv[1])
        body.append(f'<rect x="{bx}" y="{y+26}" width="{bw}" height="10" fill="{PAPER2}"/>')
        cx = bx
        for lang, b in langs:
            wseg = bw * b / tot
            body.append(f'<rect x="{cx:.1f}" y="{y+26}" width="{max(wseg - 1, 0):.1f}" height="10" fill="{LANG.get(lang, LANG[None])}"/>')
            cx += wseg
        lx = bx
        for lang, b in langs[:3]:
            label = f"{lang} {100 * b / tot:.0f}%"
            body.append(f'<circle cx="{lx+4}" cy="{y+56}" r="4" fill="{LANG.get(lang, LANG[None])}"/>')
            body.append(text(lx + 14, y + 60, label, 11, INK2))
            lx += 14 + 7.2 * len(label) + 18
        body.append(text(W - x0, y + 34, f"★ {r['stars']}", 16, RED if r["stars"] else MUTED, anchor="end"))
        body.append(text(W - x0, y + 58, ago(r["pushed_at"], now), 11, MUTED, anchor="end"))
        body.append(f'<line x1="{x0}" y1="{y+row}" x2="{W-x0}" y2="{y+row}" stroke="{RULE}"/>')
    body.append(neon_rule(x0, H - 40, W - 2 * x0))
    body.append(text(W - x0, H - 50, f"TOP {len(repos)} BY STARS, THEN RECENT  /  REV {now:%Y-%m-%d}", 11, MUTED, anchor="end", ls=1.2))
    return frame(W, H, "".join(body), f"Most active repositories of {USER}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture", help="read data from a JSON file instead of the GitHub API")
    a = ap.parse_args()
    d = json.load(open(a.fixture)) if a.fixture else fetch(os.environ.get("GITHUB_TOKEN"))
    now = dt.datetime.now(dt.timezone.utc)
    os.makedirs(OUT, exist_ok=True)
    undated = lambda t: re.sub(r"REV \d{4}-\d{2}-\d{2}", "REV", t)
    for name, svg in (("stats", stats_svg(d, now)), ("map", map_svg(d, now)), ("projects", projects_svg(d, now))):
        path = f"{OUT}/{name}.svg"
        if os.path.exists(path) and undated(open(path).read()) == undated(svg):
            continue  # only the date moved: keep the old file so the daily run doesn't commit
        open(path, "w").write(svg)
    print(f"{len(d['repos'])} repos, contributions={d['contributions']}, wrote stats/map/projects.svg")


if __name__ == "__main__":
    main()
