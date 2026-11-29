"""Generate assets/network.svg: an animated neural-network map of a GitHub user's repos and languages.

Fully automatic, nothing to edit:
  * every language used in any repo gets a neuron; main languages (largest in at least one repo) are big and
    show the share of repos whose main language they are, the rest are small and show just their name
  * each repo is a glowing orb split into equal swirled panels, one per language it uses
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
SPIN = 90               # seconds for one full turn of the map
FRAMES = 96             # keyframes per turn for the links (nodes follow their exact ellipse)
CX, CY, RX, RY = 500, 300, 402, 204   # centre and radii of the elliptical orbit
W, H, BOTTOM = 1000, 760, 80
AVATAR = None  # data: URI of the profile picture, set in main()
# Title font: Orbitron ExtraBold (SIL Open Font License), cut down to the letters of "PLANET HOTLINE" and
# embedded, because a README image can't load web fonts. Re-run pyftsubset if the title text changes.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "orbitron-title.woff2"), "rb") as _f:
    TITLE_FONT = base64.b64encode(_f.read()).decode()

LANG_COLORS = {
    "Python": "#3776ab", "Jupyter Notebook": "#f37626", "JavaScript": "#f1e05a",
    "TypeScript": "#3178c6", "C++": "#f34b7d", "C": "#8b8b8b", "HTML": "#e34c26",
    "CSS": "#8e5bd9", "Java": "#b07219", "Shell": "#89e051", "Go": "#00add8",
    "Rust": "#dea584", "Lua": "#8b6cf0", "TeX": "#3d6117", "CMake": "#da3434",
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
# Ball sizes (radius in px): main languages > other languages > repos, whatever the data.
MAIN_R, OTHER_R, REPO_R, REPO_MAX_R = 20, 16, 9, 11
LANG_SCALE = 0.8  # language balls are drawn at this scale, so on screen: main >=16, other 12.8, repos 9 to 11
MIN_SLICE = 0.05  # a language needs this share of a repo's code to count for links and colour


def build_graph(repos):
    # Every language used in any repo gets a circle.
    #   main languages (the largest language of at least one repo): big, labelled with the share of repos
    #     whose main language it is, sized by that share
    #   other languages (only ever a smaller part of a repo): small, labelled with the name only
    # Multi-language repos get an equal blend of their languages' colours.
    mix, main, used = {}, {}, Counter()
    for r in repos:
        tot = sum(r["langs"].values())
        if not tot:
            continue
        used.update(r["langs"])
        parts = sorted(((l, b / tot) for l, b in r["langs"].items()), key=lambda x: -x[1])
        main[r["name"]] = parts[0][0]
        kept = [(l, f) for l, f in parts if f >= MIN_SLICE] or parts[:1]
        s = sum(f for _, f in kept)
        mix[r["name"]] = [(l, f / s) for l, f in kept]
    counts = Counter(main.values())
    total = sum(counts.values()) or 1
    top = max(counts.values()) if counts else 1
    others = sorted((l for l in used if l not in counts), key=lambda l: -used[l])

    nodes = [{"id": "me", "kind": "me", "label": USER, "r": 30, "color": "#58a6ff"}]
    shares = []
    for lang, c in counts.most_common():
        label = f"{lang} {c / total * 100:.1f}%"
        shares.append((label, lang_color(lang)))
        nodes.append({"id": f"L:{lang}", "kind": "lang", "label": label,
                      "r": MAIN_R + 24 * math.sqrt(c / top), "color": lang_color(lang), "lang": lang})
    for lang in others:
        shares.append((lang, lang_color(lang)))
        nodes.append({"id": f"L:{lang}", "kind": "lang", "label": lang,
                      "r": OTHER_R, "color": lang_color(lang), "lang": lang})
    hubs = set(counts) | set(others)

    links = {}  # repo name -> languages it connects to: main first, then the rest of its mix
    for r in repos:
        name = r["name"]
        if name not in main:
            links[name] = []
            continue
        chosen = [main[name]] + [l for l, _ in mix[name] if l != main[name]]
        links[name] = chosen[:4]
    for lang in others:  # a language too small to make any repo's mix still links to the repo that uses it most
        if not any(lang in v for v in links.values()):
            best = max((r for r in repos if lang in r["langs"]), key=lambda r: r["langs"][lang])
            links[best["name"]].append(lang)

    for r in repos:
        name = r["name"]
        slices = [(lang_color(l), f) for l, f in mix.get(name, [])]
        nodes.append({"id": name, "kind": "repo", "label": name,
                      "color": slices[0][0] if slices else "#6e7681", "slices": slices,
                      "r": REPO_R + min(REPO_MAX_R - REPO_R, math.sqrt(r["stargazers_count"]) * 1.0),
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
    for txt, color in shares:
        w = 26 + len(txt) * 6.8
        if x + w > W - 30:
            x, row = 40, row + 1
        items.append((x, row, txt, color))
        x += w + 10
    return items


def blend(colors):
    """Equal mix of several hex colours (each language counts the same, whatever its share)."""
    rgb = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in colors]
    return "#" + "".join(f"{round(sum(x[k] for x in rgb) / len(rgb)):02x}" for k in range(3))


ORB_SLIVERS = 36  # slices per multi-language orb; more = smoother borders, bigger file
ORB_DEFS = """<clipPath id="orb-clip" clipPathUnits="objectBoundingBox"><circle cx="0.5" cy="0.5" r="0.5"/></clipPath>
<radialGradient id="orb-glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#ffffff" stop-opacity="0.45"/><stop offset="0.75" stop-color="#ffffff" stop-opacity="0"/></radialGradient>
<radialGradient id="orb-shade" cx="0.5" cy="0.5" r="0.5"><stop offset="0.55" stop-color="#05080d" stop-opacity="0"/><stop offset="1" stop-color="#05080d" stop-opacity="0.5"/></radialGradient>
<radialGradient id="orb-hl" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#ffffff" stop-opacity="0.85"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>"""


def disc(n, r):
    """A repo is a glowing orb split into equal swirled panels, one per language (two languages, two panels,
    and so on); language balls stay a plain circle. All gradient fills, no blur, so it stays cheap to animate."""
    sl = n.get("slices") or []
    halo_col = blend([c for c, _ in sl]) if sl else n["color"]
    out = [f'<circle r="{r * 1.55:.1f}" fill="{halo_col}" opacity="0.10"/><circle r="{r * 1.25:.1f}" fill="{halo_col}" opacity="0.22"/>']
    if n["kind"] != "repo":
        out.append(f'<circle r="{r:.1f}" fill="{n["color"]}"/>')
        return "".join(out)
    colors = [c for c, _ in sl] or [n["color"]]
    if len(colors) == 1:
        out.append(f'<circle r="{r:.1f}" fill="{colors[0]}"/>')
    else:
        # many thin swirled slivers; colours stay solid in the middle of each language's panel and fade
        # smoothly into the next one at the borders, so the joins melt together without a blur filter
        k, n_sl, fade = len(colors), ORB_SLIVERS, 0.5  # fade: share of each panel spent blending
        rot = int(hashlib.md5(n["id"].encode()).hexdigest()[:4], 16) / 65535 * math.tau  # each orb turned differently
        swirl = 1.1  # how far each sliver bends (radians)
        rgb = [tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)) for c in colors]
        P = lambda ang, rad: (rad * math.cos(ang), rad * math.sin(ang))

        def colour_at(u):  # u: position around the orb in panels, 0..k
            i, f = int(u) % k, u - int(u)
            if f < fade / 2:
                a, b, t = rgb[i - 1], rgb[i], 0.5 + f / fade
            elif f > 1 - fade / 2:
                a, b, t = rgb[i], rgb[(i + 1) % k], (f - (1 - fade / 2)) / fade
            else:
                return "#%02x%02x%02x" % rgb[i]
            t = t * t * (3 - 2 * t)  # smoothstep
            return "#" + "".join(f"{round(a[j] + (b[j] - a[j]) * t):02x}" for j in range(3))

        out.append('<g clip-path="url(#orb-clip)">')
        for i in range(n_sl):
            t0, t1 = rot + i * math.tau / n_sl, rot + (i + 1) * math.tau / n_sl + 0.004  # tiny overlap: no hairline gaps
            (x0, y0), (x1, y1) = P(t0, r), P(t1, r)
            (c0x, c0y), (c1x, c1y) = P(t0 - swirl, 0.6 * r), P(t1 - swirl, 0.6 * r)
            col = colour_at((i + 0.5) / n_sl * k)
            out.append(f'<path d="M0,0 Q{c0x:.2f},{c0y:.2f} {x0:.2f},{y0:.2f} A{r:.2f},{r:.2f} 0 0 1 {x1:.2f},{y1:.2f} '
                       f'Q{c1x:.2f},{c1y:.2f} 0,0 Z" fill="{col}" stroke="{col}" stroke-width="0.5"/>')
        out.append('</g>')
    out.append(f'<circle r="{r:.1f}" fill="url(#orb-glow)"/><circle r="{r:.1f}" fill="url(#orb-shade)"/>'
               f'<ellipse cx="{-0.34 * r:.2f}" cy="{-0.38 * r:.2f}" rx="{0.32 * r:.2f}" ry="{0.22 * r:.2f}" '
               f'transform="rotate(-30 {-0.34 * r:.2f} {-0.38 * r:.2f})" fill="url(#orb-hl)"/>')
    return "".join(out)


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


def orbit_frames(nodes):
    """Positions of every node at each step of one turn around a wide ellipse (16:9 frame)."""
    me = nodes[0]
    far = max(math.hypot(n["x"] - me["x"], n["y"] - me["y"]) for n in nodes) or 1
    polar = []
    for n in nodes[1:]:
        dx, dy = n["x"] - me["x"], n["y"] - me["y"]
        polar.append([math.atan2(dy, dx), 0.2 + 0.8 * math.hypot(dx, dy) / far])
    for n in nodes:
        if n["kind"] == "lang":
            n["r"] *= LANG_SCALE
    me["r"] = 30

    def place(t):
        me["x"], me["y"] = CX, CY
        for n, (a, rho) in zip(nodes[1:], polar):
            n["x"] = CX + RX * rho * math.cos(a + t)
            n["y"] = CY + RY * rho * math.sin(a + t)

    # spread nodes so they collide as little as possible at any angle
    for it in range(500):
        t = (it % 24) / 24 * math.tau
        place(t)
        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                a, b = nodes[i], nodes[j]
                l1, r1, t1, b1 = box(a)
                l2, r2, t2, b2 = box(b)
                if min(r1, r2) <= max(l1, l2) or min(b1, b2) <= max(t1, t2):
                    continue
                dx, dy = (b["x"] - a["x"]) or 0.1, (b["y"] - a["y"]) or 0.1
                d = math.hypot(dx, dy)
                for k, sign in ((i, -1), (j, 1)):
                    if k == 0:
                        continue
                    ang, rho = polar[k - 1]
                    c, sn = math.cos(ang + t), math.sin(ang + t)
                    px, py = sign * dx / d * 2.0, sign * dy / d * 2.0
                    polar[k - 1][1] = max(0.2, min(1.0, rho + px / RX * c + py / RY * sn))
                    polar[k - 1][0] = ang + (-px / RX * sn + py / RY * c) / max(rho, 0.2) * 0.6
    frames = []
    for f in range(FRAMES):
        place(f / FRAMES * math.tau)
        frames.append([(n["x"], n["y"]) for n in nodes])
    return frames


def orbit_motion(loop, timing):
    """Move a node along its exact ellipse (no straight segments between keyframes), passing through
    the same points at the same times as the links' keyframes so lines stay attached."""
    (x0, y0) = loop[0]
    ex, ey = (x0 - CX) / RX, (y0 - CY) / RY
    rho, a = math.hypot(ex, ey), math.atan2(ey, ex)
    if rho < 1e-6:
        return f'<animateTransform attributeName="transform" type="translate" values="{x0:.1f},{y0:.1f}" {timing}/>'
    rx, ry = RX * rho, RY * rho
    pt = lambda t: (CX + rx * math.cos(a + t), CY + ry * math.sin(a + t))
    steps = 2048  # arc length along the ellipse, to place each keyframe at the right point of the path
    acc, cum, prev = 0.0, [0.0], pt(0)
    for k in range(1, steps + 1):
        q = pt(k / steps * math.tau)
        acc += math.hypot(q[0] - prev[0], q[1] - prev[1])
        cum.append(acc)
        prev = q
    keypoints = [cum[round(f / FRAMES * steps)] / acc for f in range(FRAMES)] + [1]
    quarter = [pt(k * math.pi / 2) for k in range(5)]
    d = f"M{quarter[0][0]:.2f},{quarter[0][1]:.2f}" + "".join(
        f" A{rx:.2f},{ry:.2f} 0 0 1 {qx:.2f},{qy:.2f}" for qx, qy in quarter[1:])
    times = ";".join(f"{f / FRAMES:.5f}" for f in range(FRAMES)) + ";1"
    return (f'<animateMotion path="{d}" keyPoints="{";".join(f"{k:.5f}" for k in keypoints)}" keyTimes="{times}" '
            f'calcMode="linear" {timing}/>')


def render(nodes, edges, shares):
    global H, BOTTOM
    H, BOTTOM = 563, 20
    frames = orbit_frames(nodes)
    bends = []
    for frame in frames:
        for n, (x, y) in zip(nodes, frame):
            n["x"], n["y"] = x, y
        bends.append(choose_bends(nodes, edges))
    # average neighbouring frames so lines bend smoothly instead of jumping
    smooth = [[sum(bends[(f + d) % FRAMES][k] for d in range(-3, 4)) / 7 for k in range(len(edges))]
              for f in range(FRAMES)]
    paths = [[] for _ in edges]
    for f, frame in enumerate(frames):
        for n, (x, y) in zip(nodes, frame):
            n["x"], n["y"] = x, y
        for k, (a, b, _, _) in enumerate(edges):
            (qx, qy), _ = curve(nodes, a, b, smooth[f][k], 1)
            na, nb = nodes[a], nodes[b]
            paths[k].append(f'M{na["x"]:.1f},{na["y"]:.1f} Q{qx:.1f},{qy:.1f} {nb["x"]:.1f},{nb["y"]:.1f}')
    for n, (x, y) in zip(nodes, frames[0]):
        n["x"], n["y"] = x, y

    timing = f'dur="{SPIN}s" repeatCount="indefinite"'
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" font-family="ui-monospace,SFMono-Regular,Menlo,monospace">']
    o.append("""<defs>
<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
""" + ORB_DEFS + """
<radialGradient id="bg" cx="50%" cy="50%" r="75%"><stop offset="0" stop-color="#101827"/><stop offset="1" stop-color="#0a0e14"/></radialGradient>
</defs>
<style>
@font-face{font-family:"PH Title";src:url(data:font/woff2;base64,""" + TITLE_FONT + """) format("woff2")}
@keyframes flow{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}
text{paint-order:stroke;stroke:#0d1420;stroke-width:3px;stroke-linejoin:round}
</style>""")
    o.append(f'<rect width="{W}" height="{H}" rx="16" fill="url(#bg)"/>')
    o.append('<text x="28" y="54" fill="#e6edf3" font-size="20" font-weight="800" letter-spacing="2" '
             'font-family="PH Title, system-ui, sans-serif">PLANET HOTLINE</text>')
    for k, (a, b, _, kind) in enumerate(edges):
        color = nodes[b]["color"] if kind == "hub" else nodes[a]["color"]
        op = {"hub": 0.55, "repo": 0.4, "topic": 0.45}[kind]
        sw = 1.5 if kind == "hub" else 0.9
        move = f'<animate attributeName="d" values="{";".join(paths[k] + paths[k][:1])}" {timing}/>'
        o.append(f'<path d="{paths[k][0]}" fill="none" stroke="{color}" stroke-opacity="{op}" stroke-width="{sw}">{move}</path>')
        # travelling pulse: one short dash that follows the moving line
        dur = 2.6 + (k * 0.37) % 2.4
        o.append(f'<path d="{paths[k][0]}" pathLength="100" fill="none" stroke="#ffffff" stroke-width="{3.6 if kind == "hub" else 2.8}" '
                 f'stroke-linecap="round" stroke-dasharray="0.1 99.9" style="animation:flow {dur:.2f}s linear infinite reverse">{move}</path>')
    def planet(i, front):
        """One node, drawn at the origin, that moves and resizes with its depth in the orbit."""
        n = nodes[i]
        loop = [fr[i] for fr in frames + frames[:1]]
        depth = [max(-1.0, min(1.0, (y - CY) / RY)) for _, y in loop]  # -1 far (top), 1 near (bottom)
        shown = ";".join("inline" if (y >= CY) == front else "none" for _, y in loop)
        o.append(f'<g><animate attributeName="display" values="{shown}" calcMode="discrete" {timing}/>')
        o.append(orbit_motion(loop, timing))
        o.append(f'<g><animateTransform attributeName="transform" type="scale" values="{";".join(f"{0.9 + 0.28 * d:.2f}" for d in depth)}" {timing}/>')
        o.append(f'<animate attributeName="opacity" values="{";".join(f"{0.76 + 0.24 * d:.2f}" for d in depth)}" {timing}/>')
        x, y = n["x"], n["y"]
        n["x"] = n["y"] = 0
        r = n["r"]
        o.append(disc(n, r))
        size, fill, weight = 8.5, "#9fb0c3", 400
        if n["kind"] == "lang":
            size, fill, weight = 10, "#ffffff", 700
            o.append(glyph(n))
        o.append(f'<text y="{r + 11:.1f}" text-anchor="middle" fill="{fill}" font-size="{size}" font-weight="{weight}">{escape(n["label"])}</text></g></g>')
        n["x"], n["y"] = x, y

    for i in range(1, len(nodes)):  # far half of the orbit, behind the sun
        planet(i, False)
    me = nodes[0]
    x, y, r = me["x"], me["y"], me["r"]
    o.append(f'<circle cx="{x}" cy="{y}" r="{r + 14}" fill="#ffb347" opacity="0.14"/><circle cx="{x}" cy="{y}" r="{r + 6}" fill="#ffb347" opacity="0.28"/>')
    o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffb347" filter="url(#glow)"/>')
    if AVATAR:
        o.append(f'<clipPath id="av"><circle cx="{x}" cy="{y}" r="{r - 2}"/></clipPath>')
        o.append(f'<image href="{AVATAR}" x="{x - r}" y="{y - r}" width="{r * 2}" height="{r * 2}" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>')
    o.append(f'<text x="{x}" y="{y + r + 14}" text-anchor="middle" fill="#e6edf3" font-size="10" font-weight="700">{escape(me["label"])}</text>')
    for i in range(1, len(nodes)):  # near half, in front of the sun
        planet(i, True)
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
    H = int(max(700, 380 + 12 * len(nodes) + BOTTOM))
    for _ in range(8):  # grow the working canvas until the starting layout has no overlaps
        layout(nodes, edges)
        if not overlaps(nodes):
            break
        H += 70
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(render(nodes, edges, shares))
    print(f"Wrote {OUT}: {len(repos)} repos, {len(shares)} languages, canvas {W}x{H}")


if __name__ == "__main__":
    main()
