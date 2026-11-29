"""Generate assets/network.svg: an animated neural-network map of a GitHub user's repos and languages.

Fully automatic, nothing to edit:
  * language neurons are sized by how many bytes of code you have in each language (all repos combined)
  * repos hang off the languages they use, sized by stars
  * repos that share topics are joined by extra curves
  * canvas height and spacing adapt to how many repos/languages you have
Pure standard library. Run by the GitHub Action, or locally: GH_USER=KyawLinnKhant python scripts/generate_network.py
"""
import base64
import hashlib
import json
import math
import os
import random
import urllib.request
from collections import Counter
from html import escape

from icons import ICONS

USER = os.environ.get("GH_USER", "KyawLinnKhant")
TOKEN = os.environ.get("GITHUB_TOKEN")
OUT = os.environ.get("OUT", "assets/network.svg")
SPIN = 120              # seconds for one full turn of the map
MAX_LANGS = 12          # languages beyond this are merged into "Other"
W, H, BOTTOM = 1000, 760, 80
AVATAR = None  # data: URI of the profile picture, set in main()

LANG_COLORS = {
    "Python": "#3776ab", "Jupyter Notebook": "#f37626", "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6", "C++": "#f34b7d", "C": "#8b8b8b", "HTML": "#e34c26",
    "CSS": "#8e5bd9", "Java": "#b07219", "Shell": "#89e051", "Go": "#00add8",
    "Rust": "#dea584", "Lua": "#4f6fd8", "TeX": "#3d6117", "CMake": "#da3434",
    "Makefile": "#427819", "Dockerfile": "#384d54", "Other": "#6e7681",
}


def lang_color(lang):
    if lang in LANG_COLORS:
        return LANG_COLORS[lang]
    h = int(hashlib.md5(lang.encode()).hexdigest()[:6], 16)
    return f"#{h:06x}"


def api(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "network-gen"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as r:
        return json.load(r)


def fetch_repos():
    repos, page = [], 1
    while True:
        batch = api(f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}&type=owner")
        if not batch:
            break
        repos += batch
        page += 1
    return [r for r in repos if not r["fork"] and r["name"].lower() != USER.lower()]


def fetch_avatar():
    """Profile picture as a base64 data URI so it works inside an SVG shown in a README."""
    try:
        path = os.environ.get("AVATAR_FILE")
        if path:
            with open(path, "rb") as f:
                data, mime = f.read(), "image/png"
        else:
            url = api(f"https://api.github.com/users/{USER}")["avatar_url"]
            url += ("&" if "?" in url else "?") + "s=120"
            req = urllib.request.Request(url, headers={"User-Agent": "network-gen"})
            with urllib.request.urlopen(req) as r:
                data, mime = r.read(), r.headers.get_content_type()
        return f"data:{mime};base64,{base64.b64encode(data).decode()}"
    except Exception:
        return None


def fetch_languages(name):
    try:
        return api(f"https://api.github.com/repos/{USER}/{name}/languages")
    except Exception:
        return {}


# ---------------------------------------------------------------- graph
def build_graph(repos):
    totals = Counter()
    for r in repos:
        totals.update(r["langs"])
    ranked = totals.most_common()
    keep = [l for l, _ in ranked[:MAX_LANGS]]
    hub_of = {l: (l if l in keep else "Other") for l, _ in ranked}
    hub_bytes = Counter()
    for l, b in ranked:
        hub_bytes[hub_of[l]] += b
    total = sum(hub_bytes.values()) or 1
    top = max(hub_bytes.values()) if hub_bytes else 1

    nodes = [{"id": "me", "kind": "me", "label": USER, "r": 30, "color": "#58a6ff"}]
    shares = []
    for lang, b in hub_bytes.most_common():
        share = b / total
        shares.append((lang, share, lang_color(lang)))
        nodes.append({"id": f"L:{lang}", "kind": "lang", "label": f"{lang} · {share * 100:.1f}%",
                      "r": 12 + 31 * math.sqrt(b / top), "color": lang_color(lang), "lang": lang})
    idx = {n["id"]: i for i, n in enumerate(nodes)}

    links = {}  # repo name -> list of hub names it connects to
    best = {}   # hub -> (bytes, repo) so every hub gets at least one repo
    for r in repos:
        per = Counter()
        for l, b in r["langs"].items():
            per[hub_of[l]] += b
            h = hub_of[l]
            if b > best.get(h, (0, None))[0]:
                best[h] = (b, r["name"])
        tot = sum(per.values())
        chosen = [h for h, b in per.most_common() if tot and b / tot >= 0.05][:3]
        links[r["name"]] = chosen
    for h, (_, name) in best.items():
        if h not in links[name]:
            links[name].append(h)

    for r in repos:
        chosen = links[r["name"]]
        color = lang_color(chosen[0]) if chosen else "#6e7681"
        nodes.append({"id": r["name"], "kind": "repo", "label": r["name"], "color": color,
                      "r": 4 + min(9, math.sqrt(r["stargazers_count"]) * 2.5),
                      "topics": set(r.get("topics") or [])})
    idx = {n["id"]: i for i, n in enumerate(nodes)}

    edges = []  # (a, b, rest_length, kind)
    for n in nodes:
        if n["kind"] == "lang":
            edges.append((0, idx[n["id"]], 170 + n["r"], "hub"))
    for r in repos:
        chosen = links[r["name"]]
        if not chosen:
            edges.append((0, idx[r["name"]], 190, "repo"))
        for h in chosen:
            hub = nodes[idx[f"L:{h}"]]
            edges.append((idx[f"L:{h}"], idx[r["name"]], 60 + 0.8 * hub["r"], "repo"))
    repo_nodes = [n for n in nodes if n["kind"] == "repo"]
    for i, a in enumerate(repo_nodes):
        for b in repo_nodes[i + 1:]:
            if a["topics"] & b["topics"]:
                edges.append((idx[a["id"]], idx[b["id"]], 120, "topic"))
    return nodes, edges, shares


# ---------------------------------------------------------------- layout
def box(n):
    """Bounding box of a node including its label."""
    ch = 3.1 if n["kind"] == "repo" else 3.7
    hw = max(n["r"], len(n["label"]) * ch) + 6
    return n["x"] - hw, n["x"] + hw, n["y"] - n["r"] - 4, n["y"] + n["r"] + 20


def overlaps(nodes):
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            l1, r1, t1, b1 = box(nodes[i])
            l2, r2, t2, b2 = box(nodes[j])
            if min(r1, r2) - max(l1, l2) > 0 and min(b1, b2) - max(t1, t2) > 0:
                return True
    return False


def separate(nodes, passes=800):
    for _ in range(passes):
        moved = False
        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                a, b = nodes[i], nodes[j]
                l1, r1, t1, b1 = box(a)
                l2, r2, t2, b2 = box(b)
                ox = min(r1, r2) - max(l1, l2)
                oy = min(b1, b2) - max(t1, t2)
                if ox <= 0 or oy <= 0:
                    continue
                moved = True
                wa = 0 if a["kind"] == "me" else 1
                wb = 0 if b["kind"] == "me" else 1
                tot = (wa + wb) or 1
                if oy < ox:
                    d = oy + 1 if a["y"] <= b["y"] else -(oy + 1)
                    a["y"] -= d * wa / tot; b["y"] += d * wb / tot
                else:
                    d = ox + 1 if a["x"] <= b["x"] else -(ox + 1)
                    a["x"] -= d * wa / tot; b["x"] += d * wb / tot
        for n in nodes:
            if n["kind"] != "me":
                l, r, t, bt = box(n)
                n["x"] += max(0, 20 - l) - max(0, r - (W - 20))
                n["y"] += max(0, 95 - t) - max(0, bt - (H - BOTTOM))
        if not moved:
            break


def layout(nodes, edges):
    random.seed(7)
    cx, cy = W / 2, 95 + (H - BOTTOM - 95) / 2
    hubs = [n for n in nodes if n["kind"] == "lang"]
    home = {}
    for a, b, _, kind in edges:
        if kind == "repo" and nodes[a]["kind"] == "lang":
            home.setdefault(b, a)
    for i, n in enumerate(nodes):
        if n["kind"] == "me":
            n["x"], n["y"] = cx, cy
        elif n["kind"] == "lang":
            k = hubs.index(n)
            ang = k / max(1, len(hubs)) * math.tau + 0.4
            n["x"], n["y"] = cx + math.cos(ang) * 230, cy + math.sin(ang) * 190
        else:
            hx, hy = (nodes[home[i]]["x"], nodes[home[i]]["y"]) if i in home else (cx, cy)
            ang = random.random() * math.tau
            n["x"], n["y"] = hx + math.cos(ang) * 90, hy + math.sin(ang) * 90
    iters = 500
    for step in range(iters):
        t = 1 - step / iters
        fx = [0.0] * len(nodes)
        fy = [0.0] * len(nodes)
        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                dx, dy = nodes[i]["x"] - nodes[j]["x"], nodes[i]["y"] - nodes[j]["y"]
                d2 = max(dx * dx + dy * dy, 25)
                d = math.sqrt(d2)
                f = (12000 + 30 * (nodes[i]["r"] + nodes[j]["r"]) ** 2) / d2
                fx[i] += dx / d * f; fy[i] += dy / d * f
                fx[j] -= dx / d * f; fy[j] -= dy / d * f
        for a, b, rest, _ in edges:
            dx, dy = nodes[b]["x"] - nodes[a]["x"], nodes[b]["y"] - nodes[a]["y"]
            d = max(math.hypot(dx, dy), 1)
            f = (d - rest) * 0.04
            fx[a] += dx / d * f; fy[a] += dy / d * f
            fx[b] -= dx / d * f; fy[b] -= dy / d * f
        for i, n in enumerate(nodes):
            fx[i] += (cx - n["x"]) * 0.008
            fy[i] += (cy - n["y"]) * 0.012
            if n["kind"] == "me":
                n["x"], n["y"] = cx, cy
                continue
            n["x"] += max(-12, min(12, fx[i])) * t
            n["y"] += max(-12, min(12, fy[i])) * t
            n["x"] = max(60, min(W - 60, n["x"]))
            n["y"] = max(100, min(H - BOTTOM, n["y"]))
    separate(nodes)


# ---------------------------------------------------------------- keep lines clear of nodes
CLEAR = 14  # minimum gap between a line and any node (or label) it does not connect


def curve(nodes, a, b, bend, steps=32):
    """Control point and sample points of the quadratic curve from node a to node b."""
    na, nb = nodes[a], nodes[b]
    dx, dy = nb["x"] - na["x"], nb["y"] - na["y"]
    d = math.hypot(dx, dy) or 1
    cx = (na["x"] + nb["x"]) / 2 - dy * bend
    cy = (na["y"] + nb["y"]) / 2 + dx * bend
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        pts.append((u * u * na["x"] + 2 * u * t * cx + t * t * nb["x"],
                    u * u * na["y"] + 2 * u * t * cy + t * t * nb["y"]))
    return (cx, cy), pts


def gap(n, px, py):
    """Distance from a point to a node's circle or label, and the direction away from it."""
    dx, dy = n["x"] - px, n["y"] - py
    d = math.hypot(dx, dy) or 0.01
    best = (d - n["r"], dx / d, dy / d)
    hw = len(n["label"]) * (3.1 if n["kind"] == "repo" else 3.7)
    qx = min(max(px, n["x"] - hw), n["x"] + hw)
    qy = min(max(py, n["y"] + n["r"] + 3), n["y"] + n["r"] + 17)
    ld = math.hypot(qx - px, qy - py)
    if ld < best[0]:
        best = (ld, dx / d, dy / d)
    return best


def nearest(n, pts):
    """Closest approach of a line to a node; far-away nodes are skipped cheaply."""
    reach = max(n["r"], len(n["label"]) * 3.7) + n["r"] + 20 + CLEAR
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    if n["x"] < min(xs) - reach or n["x"] > max(xs) + reach or n["y"] < min(ys) - reach or n["y"] > max(ys) + reach:
        return (CLEAR, 0, 0)
    return min(gap(n, x, y) for x, y in pts)


def choose_bends(nodes, edges):
    """Give each line the curvature that stays furthest from unrelated nodes."""
    bends = []
    for k, (a, b, _, kind) in enumerate(edges):
        base = (0.3 if kind == "topic" else 0.22) * (1 if k % 2 == 0 else -1)

        def cost(bend):
            _, pts = curve(nodes, a, b, bend)
            c = abs(bend - base) * 4
            for i, n in enumerate(nodes):
                if i in (a, b):
                    continue
                g = nearest(n, pts)[0]
                c += max(0, CLEAR - g) ** 2
            c += sum(100 for x, y in pts if not (10 < x < W - 10 and 90 < y < H - BOTTOM + 15))
            return c

        bends.append(min([base] + [j / 50 for j in range(-22, 23)], key=cost))
    return bends


def clear_lines(nodes, edges, rounds=60):
    """Nudge nodes off lines they don't belong to, re-curving the lines as they move."""
    for _ in range(rounds):
        bends = choose_bends(nodes, edges)
        moved = False
        for (a, b, _, _), bend in zip(edges, bends):
            _, pts = curve(nodes, a, b, bend)
            for i, n in enumerate(nodes):
                if i in (a, b) or n["kind"] == "me":
                    continue
                g, ux, uy = nearest(n, pts)
                if g < CLEAR:
                    step = min(6, (CLEAR - g) * 0.5)
                    n["x"] = max(60, min(W - 60, n["x"] + ux * step))
                    n["y"] = max(100, min(H - BOTTOM - 20, n["y"] + uy * step))
                    moved = True
        separate(nodes, 100)
        if not moved:
            break
    return choose_bends(nodes, edges)


# ---------------------------------------------------------------- render
def legend_rows(shares):
    items, x, row = [], 40, 0
    for lang, share, color in shares:
        txt = f"{lang} {share * 100:.1f}%"
        w = 26 + len(txt) * 6.8
        if x + w > W - 30:
            x, row = 40, row + 1
        items.append((x, row, txt, color))
        x += w + 10
    return items


def glyph(n):
    """Language icon (or its first letters) drawn on top of the circle, light or dark for contrast."""
    x, y, r, col = n["x"], n["y"], n["r"], n["color"]
    rr, gg, bb = (int(col[i:i + 2], 16) for i in (1, 3, 5))
    ink = "#0a0e14" if (0.299 * rr + 0.587 * gg + 0.114 * bb) > 150 else "#ffffff"
    path = ICONS.get(n["lang"])
    if path:
        size = r * 1.2
        return (f'<g transform="translate({x - size / 2:.1f},{y - size / 2:.1f}) scale({size / 24:.3f})">'
                f'<path d="{path}" fill="{ink}"/></g>')
    txt = "..." if n["lang"] == "Other" else n["lang"][:2]
    return f'<text x="{x:.1f}" y="{y + r * 0.18:.1f}" text-anchor="middle" fill="{ink}" font-size="{r * 0.7:.1f}" font-weight="800">{escape(txt)}</text>'


def render(nodes, edges, shares, bends):
    global H
    # The map turns around the avatar: size the canvas so every angle stays in frame.
    me = nodes[0]
    reach = max(math.hypot(n["x"] - me["x"], n["y"] - me["y"])
                + max(n["r"] + 20, len(n["label"]) * (3.1 if n["kind"] == "repo" else 3.7)) for n in nodes)
    scale = min(1.0, (W / 2 - 12) / reach)
    mid = 100 + reach * scale
    H = int(mid + reach * scale + BOTTOM + 10)

    def turn(x, y, start, end):
        return (f'<animateTransform attributeName="transform" type="rotate" from="{start} {x:.1f} {y:.1f}" '
                f'to="{end} {x:.1f} {y:.1f}" dur="{SPIN}s" repeatCount="indefinite"/>')

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">']
    o.append("""<defs>
<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<radialGradient id="bg" cx="50%" cy="50%" r="75%"><stop offset="0" stop-color="#101827"/><stop offset="1" stop-color="#0a0e14"/></radialGradient>
</defs>
<style>
g g text{paint-order:stroke;stroke:#0d1420;stroke-width:3px;stroke-linejoin:round}
@keyframes pulse{0%,100%{opacity:.75}50%{opacity:1}}
.pulse{animation:pulse 3s ease-in-out infinite}
</style>""")
    o.append(f'<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>')
    o.append('<text x="40" y="48" fill="#58a6ff" font-size="12" letter-spacing="3">PROJECT MAP</text>')
    o.append('<text x="40" y="76" fill="#e6edf3" font-size="26" font-weight="700" font-family="system-ui,sans-serif">Everything I build, and how it connects</text>')
    o.append(f'<g transform="translate({W / 2},{mid:.1f}) scale({scale:.3f}) translate({-me["x"]:.1f},{-me["y"]:.1f})"><g>')
    o.append(turn(me["x"], me["y"], 0, 360))
    for k, (a, b, _, kind) in enumerate(edges):
        na, nb = nodes[a], nodes[b]
        color = nb["color"] if kind == "hub" else na["color"]
        op = {"hub": 0.6, "repo": 0.45, "topic": 0.5}[kind]
        sw = 1.8 if kind == "hub" else 1.1
        (cxp, cyp), _ = curve(nodes, a, b, bends[k])
        path = f"M{na['x']:.1f},{na['y']:.1f} Q{cxp:.1f},{cyp:.1f} {nb['x']:.1f},{nb['y']:.1f}"
        o.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-opacity="{op}" stroke-width="{sw}" stroke-linecap="round"/>')
        dur = 2.6 + (k * 0.37) % 2.4
        begin = (k * 0.53) % 3
        o.append(f'<circle r="{2.6 if kind == "hub" else 2}" fill="#ffffff" filter="url(#glow)" opacity="0"><animateMotion dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path}"/><animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.15;0.85;1" dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite"/></circle>')
    for n in nodes:
        x, y, r = n["x"], n["y"], n["r"]
        o.append("<g>" + turn(x, y, 360, 0))  # counter-turn so icons and labels stay upright
        o.append(f'<circle class="pulse" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{n["color"]}" filter="url(#glow)" style="animation-delay:{random.random() * 3:.1f}s"/>')
        if n["kind"] == "me":
            if AVATAR:
                o.append(f'<clipPath id="av"><circle cx="{x:.1f}" cy="{y:.1f}" r="{r - 2:.1f}"/></clipPath>')
                o.append(f'<image href="{AVATAR}" x="{x - r:.1f}" y="{y - r:.1f}" width="{r * 2:.1f}" height="{r * 2:.1f}" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>')
                o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r - 1:.1f}" fill="none" stroke="#58a6ff" stroke-width="2.5"/>')
            else:
                o.append(f'<text x="{x:.1f}" y="{y + 5:.1f}" text-anchor="middle" fill="#0a0e14" font-size="14" font-weight="800">{escape(USER[:2].upper())}</text>')
            o.append(f'<text x="{x:.1f}" y="{y + r + 16:.1f}" text-anchor="middle" fill="#e6edf3" font-size="12" font-weight="700">{escape(n["label"])}</text>')
        elif n["kind"] == "lang":
            o.append(glyph(n))
            o.append(f'<text x="{x:.1f}" y="{y + r + 14:.1f}" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="700">{escape(n["label"])}</text>')
        else:
            o.append(f'<text x="{x:.1f}" y="{y + r + 12:.1f}" text-anchor="middle" fill="#9fb0c3" font-size="10">{escape(n["label"])}</text>')
        o.append("</g>")
    o.append("</g></g>")
    for x, row, txt, color in legend_rows(shares):
        y = H - BOTTOM + 38 + row * 22
        o.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{color}"/>')
        o.append(f'<text x="{x + 12}" y="{y + 4}" fill="#c9d1d9" font-size="11">{escape(txt)}</text>')
    o.append("</svg>")
    return "\n".join(o)


def main():
    global H, BOTTOM, AVATAR
    AVATAR = fetch_avatar()
    repos = fetch_repos()
    for r in repos:
        if "langs" not in r:
            r["langs"] = fetch_languages(r["name"])
    nodes, edges, shares = build_graph(repos)
    rows = max(it[1] for it in legend_rows(shares)) + 1 if shares else 1
    BOTTOM = 60 + rows * 22
    H = int(max(700, 380 + 12 * len(nodes) + BOTTOM))
    for _ in range(8):  # grow the canvas until nothing overlaps
        layout(nodes, edges)
        if not overlaps(nodes):
            break
        H += 70
    bends = clear_lines(nodes, edges)
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(render(nodes, edges, shares, bends))
    print(f"Wrote {OUT}: {len(repos)} repos, {len(shares)} languages, canvas {W}x{H}")


if __name__ == "__main__":
    main()
