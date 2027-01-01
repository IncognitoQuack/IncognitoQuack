"""Draws the four figures in the profile README, in light and dark versions.

Nothing here is decorative data. The squaring graph is computed from scratch, the bit
patterns come from real integer arithmetic, and the accuracies are read from the raw
results of github.com/IncognitoQuack/missing-words. The assertions are the claims made
in the captions: if one is false, no figure is written.

    pip install fonttools
    python3 figures/build.py --font STIXTwoText.ttf --italic STIXTwoText-Italic.ttf \
        --math STIXTwoMath.otf

STIX Two is the open typeface made for scientific publishing. Text is stored as outlines
because an SVG inside an <img> cannot load a web font.
"""
import argparse
import json
import math
import re
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
THEMES = {
    "dark": dict(ink="#e6edf3", muted="#9aa4af", faint="#3a424c", node="#7f93ad", accent="#ff8f5a", warm="#ffd9c2", cool="#dbe9ff", aura=.34,
                 violet="#c79bd6", blue="#79a8f0", page="#0d1117"),
    "light": dict(ink="#1f2328", muted="#59636e", faint="#cdd5dd", node="#62789a", accent="#c43e0c", warm="#8f2f0c", cool="#17345f", aura=.13,
                  violet="#85459b", blue="#2f62b5", page="#ffffff"),
}


class Type:
    """Sets text as outlines. `^{..}` raises, `*..*` is italic."""

    def __init__(self, roman, italic, math_):
        self.faces = {}
        for key, path in (("r", roman), ("i", italic), ("m", math_)):
            font = TTFont(path)
            self.faces[key] = (font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm)

    def __call__(self, s, x, y, size, fill, anchor="start", extra=""):
        runs, pos = [], 0
        for m in re.finditer(r"\^\{(.+?)\}|\*(.+?)\*", s):
            runs += [("r", 0, s[pos:m.start()])]
            runs += [("r", 1, m[1])] if m[1] else [("i", 0, m[2])]
            pos = m.end()
        runs += [("r", 0, s[pos:])]
        width, placed = 0, []
        for face, sup, text in runs:
            glyphs, cmap, upm = self.faces[face]
            scale = size * (0.66 if sup else 1) / upm
            for ch in text:
                use, table, k = glyphs, cmap, scale
                if ord(ch) not in table:  # symbols such as ≡ live in STIX Two Math
                    use, table, k = self.faces["m"][0], self.faces["m"][1], scale * upm / self.faces["m"][2]
                g = use[table[ord(ch)]]
                placed.append((g, use, k, width, -0.36 * size if sup else 0))
                width += g.width * k
        x0 = x - {"start": 0, "middle": width / 2, "end": width}[anchor]
        d = ""
        for g, glyphs, scale, dx, dy in placed:
            pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
            g.draw(TransformPen(pen, (scale, 0, 0, -scale, x0 + dx, y + dy)))
            d += pen.getCommands()
        return f'<path fill="{fill}" {extra} d="{d}"/>'


def svg(w, h, title, desc, css, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">'
        f'<title id="t">{title}</title><desc id="d">{desc}</desc><style>{css}'
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
        f"{body}</svg>\n"
    )


def frames(name, stops, loop):
    """Keyframes from (second, css) pairs."""
    return f"@keyframes {name}{{" + "".join(f"{100 * t / loop:.2f}%{{{c}}}" for t, c in stops) + "}"


# ---------------------------------------------------------------- 1. squaring modulo 641

def squaring(theme, type_):
    p = 641
    nodes = range(1, p)
    roots = {x: [] for x in nodes}
    for x in nodes:
        roots[x * x % p].append(x)

    # x is periodic when squaring returns to it; everything else hangs off a cycle as a tree.
    def periodic(x):
        y = x * x % p
        for _ in range(p):
            if y == x:
                return True
            y = y * y % p
        return False

    cyc = [x for x in nodes if periodic(x)]
    assert 1 in cyc and len(cyc) == 5
    ring = [min(c for c in cyc if c != 1)]
    while len(ring) < 4:
        ring.append(ring[-1] ** 2 % p)
    assert ring[-1] ** 2 % p == ring[0]

    orbit = [2]
    while orbit[-1] != p - 1:
        orbit.append(orbit[-1] ** 2 % p)
    assert orbit == [2, 4, 16, 256, 154, 640]
    assert all(v == pow(2, 2**k, p) for k, v in enumerate(orbit))
    assert 2**32 + 1 == 641 * 6700417

    W, H, R, cy = 960, 592, 214, 226
    ax, bx = 232, 728
    at, rim, edges = {}, {}, {}

    def grow(x, lo, hi, depth, radius, cx):
        """Place x in the sector [lo, hi], then its square roots one ring further out."""
        th = (lo + hi) / 2
        rim[x] = (th, radius(depth), cx)
        at[x] = (cx + radius(depth) * math.cos(th), cy + radius(depth) * math.sin(th))
        kids = sorted(y for y in roots[x] if y not in cyc)
        for i, y in enumerate(kids):
            step = (hi - lo) / len(kids)
            grow(y, lo + i * step, lo + (i + 1) * step, depth + 1, radius, cx)
            edges.setdefault((cx, depth + 1), []).append((y, x))

    grow(p - 1, -math.pi / 2, 1.5 * math.pi, 0, lambda k: R * k / 6, ax)
    for i, c in enumerate(ring):
        mid = -math.pi / 4 + i * math.pi / 2
        grow(c, mid - math.pi / 4, mid + math.pi / 4, 0, lambda k: 42 + (R - 42) * k / 7, bx)
    at[1] = (ax, cy - 24)
    assert len(at) == 640

    def link(a, b):
        (ta, ra, cx), (tb, rb, _) = rim[a], rim[b]
        q = lambda r, t: f"{cx + r * math.cos(t):.1f} {cy + r * math.sin(t):.1f}"
        if rb == 0:
            return f"M{q(ra, ta)}L{cx} {cy}"
        m = (ra + rb) / 2
        return f"M{q(ra, ta)}C{q(m, ta)} {q(m, tb)} {q(rb, tb)}"

    c, loop = theme, 18
    hit = [5.4 + i * 1.1 for i in range(6)]
    css, body = "", ""
    grow_in = lambda k: f'class="in" style="animation-delay:{.12 + k * .16:.2f}s"'
    css += ".in{animation:in .7s ease-out backwards}@keyframes in{from{opacity:.25}}"
    mix = lambda a, b, t: "#" + "".join(
        f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}" for i in (1, 3, 5))
    core = {"a": c["warm"], "b": c["cool"]}
    defs, glow = "", {"a": (ax, c["accent"]), "b": (bx, c["node"])}
    css += (f".aura{{animation:aura {loop / 2}s ease-in-out infinite}}"
            "@keyframes aura{0%,100%{opacity:.7}50%{opacity:1}}")
    for side, (cx, hue) in glow.items():
        defs += f'<radialGradient id="g{side}">' + "".join(
            f'<stop offset="{o}" stop-color="{hue}" stop-opacity="{c["aura"] * f:.3f}"/>'
            for o, f in ((0, 1), (.18, .62), (.45, .22), (.75, .06), (1, 0))) + "</radialGradient>"
        body += f'<circle class="aura" cx="{cx}" cy="{cy}" r="{R + 12}" fill="url(#g{side})"/>'
    for (cx, k), es in edges.items():
        side = "a" if cx == ax else "b"
        defs += f'<path id="{side}{k}" d="{"".join(link(a, b) for a, b in es)}"/>'
        hue = mix(mix(c["faint"], core[side], .55), c["faint"], min(1, k / 5))
        body += (f'<g {grow_in(k)}><use href="#{side}{k}" fill="none" stroke="{hue}" '
                 f'stroke-width="{1.5 - .1 * k:.1f}"/></g>')
    body += f'<circle cx="{bx}" cy="{cy}" r="42" fill="none" stroke="{c["muted"]}" stroke-width="1.4"/>'
    body += f'<path d="M{ax} {cy}V{cy - 24}" stroke="{c["muted"]}" stroke-width="1.2"/>'
    body += f'<circle cx="{ax}" cy="{cy - 30}" r="6" fill="none" stroke="{c["muted"]}" stroke-width="1.2"/>'

    # Every residue is squared at once, seven times over: a pulse per ring, then the dots it lands on.
    for (cx, k), es in edges.items():
        depth = 6 if cx == ax else 7
        t0 = 1.4 + (depth - k) * 0.5
        side = "a" if cx == ax else "b"
        n = f"w{side}{k}"
        hide = "opacity:0;stroke-dashoffset:"
        css += f".{n}{{opacity:0;stroke-dasharray:11 400;animation:{n} {loop}s linear infinite}}"
        css += frames(n, [(0, hide + "11"), (t0, hide + "11"), (t0 + .02, "opacity:1;stroke-dashoffset:11"),
                          (t0 + .55, "opacity:1;stroke-dashoffset:-58"), (t0 + .57, hide + "-58"),
                          (loop, hide + "-58")], loop)
        body += f'<use href="#{side}{k}" class="{n}" fill="none" stroke="{core[side]}" stroke-width="1.9"/>'

    shells = {}
    for x, (px, py) in at.items():
        side = "a" if px < 480 else "b"
        k = 0 if x == 1 else round(rim[x][1] / (R / 6)) if side == "a" else round((rim[x][1] - 42) / ((R - 42) / 7))
        if x not in ring:
            shells.setdefault((side, k), []).append(f"M{px:.1f} {py:.1f}h0")
    for (side, k), ds in shells.items():
        depth = 6 if side == "a" else 7
        r = max(3.6 - .28 * k, 1.9) if side == "a" else max(3.6 - .34 * k, 1.45)
        defs += f'<path id="n{side}{k}" d="{"".join(ds)}" stroke-linecap="round"/>'
        hue = mix(core[side], c["node"], min(1, k / 4))
        body += f'<g {grow_in(k)}><use href="#n{side}{k}" stroke="{hue}" stroke-width="{2 * r:.1f}"/></g>'
        if k < depth:
            n, t0 = f"f{side}{k}", 1.4 + (depth - k - 1) * .5 + .5
            css += f".{n}{{opacity:0;animation:{n} {loop}s linear infinite}}"
            css += frames(n, [(0, "opacity:0"), (t0 - .08, "opacity:0"), (t0, "opacity:1"), (t0 + .8, "opacity:0"),
                              (loop, "opacity:0")], loop)
            body += f'<use href="#n{side}{k}" class="{n}" stroke="{core[side]}" stroke-width="{2 * r + 2.4:.1f}"/>'
        if side == "a" and k:  # when the orbit lands on -1, the news travels back out
            n, t0 = f"z{k}", hit[5] + .1 + .13 * k
            css += f".{n}{{opacity:0;animation:{n} {loop}s linear infinite}}"
            css += frames(n, [(0, "opacity:0"), (t0 - .1, "opacity:0"), (t0, "opacity:1"), (t0 + .9, "opacity:0"),
                              (loop, "opacity:0")], loop)
            body += (f'<g class="{n}"><use href="#{side}{k}" fill="none" stroke="{c["accent"]}" stroke-width="1.6"/>'
                     f'<use href="#n{side}{k}" stroke="{c["accent"]}" stroke-width="{2 * r + 2.6:.1f}"/></g>')

    # What is left circulates for ever: four residues, each the square of the one before.
    css += (f".ring{{transform-origin:{bx}px {cy}px;animation:ring 6s cubic-bezier(.6,0,.4,1) infinite}}"
            "@keyframes ring{0%{transform:rotate(0)}25%{transform:rotate(90deg)}50%{transform:rotate(180deg)}"
            "75%{transform:rotate(270deg)}100%{transform:rotate(360deg)}}")
    body += '<g class="ring">'
    for x in ring:
        th = rim[x][0]
        for span, op in ((.95, .28), (.6, .4), (.3, .7)):
            u = th - span
            body += (f'<path d="M{bx + 42 * math.cos(u):.1f} {cy + 42 * math.sin(u):.1f}A42 42 0 0 1 '
                     f'{at[x][0]:.1f} {at[x][1]:.1f}" fill="none" stroke="{core['b']}" stroke-width="3.4" opacity="{op}"/>')
        body += f'<circle cx="{at[x][0]:.1f}" cy="{at[x][1]:.1f}" r="6" fill="{core['b']}"/>'
    body += "</g>"

    # The orbit of 2, drawn in step with the row of numbers below.
    xs = [70 + i * 164 for i in range(6)]
    end = loop - .9
    ty = 504
    for i, v in enumerate(orbit):
        px, py = at[v]
        css += f".h{i}{{animation:h{i} {loop}s linear infinite}}"
        css += frames(f"h{i}", [(0, "opacity:0"), (hit[i] - .12, "opacity:0"), (hit[i] + .12, "opacity:1"),
                                (end, "opacity:1"), (loop, "opacity:0")], loop)
        if i:
            css += f".e{i}{{stroke-dasharray:100;animation:e{i} {loop}s ease-in-out infinite}}"
            css += frames(f"e{i}", [(0, "stroke-dashoffset:100;opacity:1"), (hit[i - 1] + .1, "stroke-dashoffset:100"),
                                    (hit[i], "stroke-dashoffset:0"), (end, "stroke-dashoffset:0;opacity:1"),
                                    (loop, "stroke-dashoffset:0;opacity:0")], loop)
            for wide, op in ((13, .13), (7.5, .2), (3.2, 1)):  # a glow without a filter
                body += (f'<g opacity="{op}"><path class="e{i}" pathLength="100" d="{link(orbit[i - 1], v)}" '
                         f'fill="none" stroke="{c["accent"]}" stroke-width="{wide}"/></g>')
            arrow = f"M{xs[i] - 100} {ty - 10}h34m-9 -7l9 7l-9 7"
            body += f'<path d="{arrow}" fill="none" stroke="{c["muted"]}" stroke-width="1.8"/>'
        css += f".p{i}{{transform-origin:{px:.1f}px {py:.1f}px;opacity:0;animation:p{i} {loop}s ease-out infinite}}"
        css += frames(f"p{i}", [(0, "opacity:0;transform:scale(.3)"), (hit[i], "opacity:0;transform:scale(.3)"),
                                (hit[i] + .05, "opacity:.9;transform:scale(.3)"),
                                (hit[i] + 1, "opacity:0;transform:scale(1)"), (loop, "opacity:0;transform:scale(1)")], loop)
        body += (f'<circle class="p{i}" cx="{px:.1f}" cy="{py:.1f}" r="{46 if i == 5 else 24}" fill="none" '
                 f'stroke="{c["accent"]}" stroke-width="2"/>')
        body += f'<circle class="h{i}" cx="{px:.1f}" cy="{py:.1f}" r="{8 if i == 5 else 5.5}" fill="{c["accent"]}"/>'
        body += type_(str(v), xs[i], ty, 34, c["muted"], "middle")
        body += type_(str(v), xs[i], ty, 34, c["accent"], "middle", f'class="h{i}"')
    css += f".q{{animation:q {loop}s linear infinite}}"
    css += frames("q", [(0, "opacity:0"), (hit[5] + .6, "opacity:0"), (hit[5] + 1.1, "opacity:1"),
                        (end, "opacity:1"), (loop, "opacity:0")], loop)
    line = "640 ≡ −1,  so  641  divides  2^{32} + 1"
    body += type_(line, W / 2, 568, 32, c["muted"], "middle")
    body += type_(line, W / 2, 568, 32, c["ink"], "middle", 'class="q"')
    return svg(W, H, "Repeated squaring modulo 641",
               "All 640 non-zero residues, each joined to its square. Following 2 gives 4, 16, 256, 154 and 640, "
               "which is minus one, so 641 divides 2 to the 32 plus 1.", css, f"<defs>{defs}</defs>{body}")


# ---------------------------------------------------------------- 2. the MuJoCo sign extension

def signbit(theme, type_):
    high, low = 32768, 5
    word = (high << 16) | low
    signed = word - (1 << 32) if word >> 31 else word
    before, after = signed >> 16, word >> 16  # Python's >> on a negative int is arithmetic
    assert (before, after) == (-32768, 32768)
    bits = lambda v: [(v >> (31 - i)) & 1 for i in range(32)]

    c, loop, W, H = theme, 9, 960, 384
    cell, x0 = 27, 48
    X = lambda i: x0 + i * cell
    css, body = "", ""

    def row(y, vals, label, value, hue, kind):
        nonlocal css, body
        body += type_(label, x0, y - 14, 30, c["ink"])
        body += type_(value, X(32) - 5, y - 14, 30, hue, "end")
        body += "".join(f'<rect x="{X(i) + .8}" y="{y + .8}" width="20.4" height="26.4" rx="2" fill="none" '
                        f'stroke="{c["faint"]}" stroke-width="1.6"/>' for i in range(32))
        for i, b in enumerate(vals):
            if not b:
                continue
            fill = c["accent"] if kind == "before" and i < 16 else c["ink"]
            cls = ""
            if kind == "before" and i < 16:
                n, t = f"s{i}", 2.6 + (15 - i) * .11
                css += f".{n}{{animation:{n} {loop}s linear infinite}}"
                css += frames(n, [(0, "opacity:0"), (t, "opacity:0"), (t + .1, "opacity:1"),
                                  (loop - .6, "opacity:1"), (loop, "opacity:0")], loop)
                cls = f'class="{n}"'
            elif kind != "input":
                cls = 'class="mv"'
            body += f'<rect {cls} x="{X(i)}" y="{y}" width="22" height="28" rx="2.6" fill="{fill}"/>'

    css += f".mv{{animation:mv {loop}s cubic-bezier(.5,0,.3,1) infinite}}"
    css += frames("mv", [(0, f"transform:translateX({-16 * cell}px);opacity:0"),
                         (.7, f"transform:translateX({-16 * cell}px);opacity:1"),
                         (2.4, "transform:none;opacity:1"), (loop - .6, "transform:none;opacity:1"),
                         (loop, "transform:none;opacity:0")], loop)
    css += f".hz{{animation:hz {loop}s linear infinite}}"
    css += frames("hz", [(0, "opacity:0"), (2.6, "opacity:0"), (4.4, "opacity:1"), (loop - .6, "opacity:1"),
                         (loop, "opacity:0")], loop)
    for g, op in ((16, .07), (10, .09), (5, .12)):
        body += (f'<g opacity="{op}"><rect class="hz" x="{x0 - g}" y="{176 - g}" width="{16 * cell - 5 + 2 * g}" '
                 f'height="{28 + 2 * g}" rx="{g + 2}" fill="{c["accent"]}"/></g>')
    row(48, bits(word), "Two body ids packed in one int", "32,768  |  5", c["muted"], "input")
    row(176, bits(before & 0xFFFFFFFF), "Before:  sig >> 16", "−32,768", c["accent"], "before")
    row(304, bits(after), "After:  (unsigned) sig >> 16", "32,768", c["ink"], "after")
    body += f'<path d="M{X(16) - 2.5} 38V344" stroke="{c["muted"]}" stroke-width="1.2" stroke-dasharray="3 5"/>'
    return svg(W, H, "The sign-extension bug fixed in MuJoCo",
               "Shifting a signed 32-bit value right by 16 copies the sign bit into the upper half, turning body id "
               "32768 into minus 32768. An unsigned shift fills with zeros and keeps 32768.", css, body)


# ---------------------------------------------------------------- 3. one token, 24 rules, 5 seeds

def rules(theme, type_):
    data = json.loads((HERE / "data/gemma4_e4b_rules.json").read_text())["accuracy_by_seed"]
    assert all(len(v) == 5 for v in data.values())
    mean = lambda v: sum(v) / len(v)
    tables = {k: v for k, v in data.items() if k.startswith("secret")}
    real = sorted(((k, v) for k, v in data.items() if k not in tables), key=lambda kv: -mean(kv[1]))
    passed = [k for k, v in real if mean(v) >= .8]
    assert (len(real), len(passed), len(tables)) == (24, 19, 2)
    assert all(mean(v) < .01 for v in tables.values())

    c, loop, W, H = theme, 12.5, 960, 430
    top, bottom = 60, 340
    Y = lambda a: bottom - a * (bottom - top)
    css, body = "", ""
    for a, s in ((0, "0"), (.5, "50"), (1, "100")):
        body += f'<path d="M84 {Y(a)}H944" stroke="{c["faint"]}" stroke-width="1"/>'
        body += type_(s, 72, Y(a) + 9, 28, c["muted"], "end")
    body += f'<path d="M84 {Y(.8)}H944" stroke="{c["ink"]}" stroke-width="1.5" stroke-dasharray="7 6"/>'
    body += type_("80%", 944, Y(.8) - 10, 28, c["ink"], "end")

    groups = [(real[:19], c["accent"]), (real[19:], c["node"]), (list(tables.items()), c["muted"])]
    labels = ["19 of 24 rules clear 80%", "5 below", "none"]
    x, j = 106, 0
    for (items, hue), label in zip(groups, labels):
        first = x
        for _, v in items:
            m, n = Y(mean(v)), f"d{j}"
            body += f'<path d="M{x} {Y(max(v)):.1f}V{Y(min(v)):.1f}" stroke="{hue}" stroke-width="2" opacity=".38"/>'
            body += f'<path d="M{x - 9} {m:.1f}h18" stroke="{hue}" stroke-width="2.4"/>'
            stops = []
            for s in range(5):
                css_y = f"transform:translateY({Y(v[s]) - m:.1f}px)"
                stops += [(s * 2.5, css_y), (s * 2.5 + 1.8, css_y)]
            stops.append((loop, stops[0][1]))
            css += f".{n}{{animation:{n} {loop}s ease-in-out infinite}}" + frames(n, stops, loop)
            body += f'<circle class="{n}" cx="{x}" cy="{m:.1f}" r="7" fill="{hue}"/>'
            x, j = x + 31, j + 1
        last = x - 31
        body += f'<path d="M{first - 10} 360v8H{last + 10}v-8" fill="none" stroke="{hue}" stroke-width="1.6"/>'
        body += type_(label, (first + last) / 2, 404, 29, c["ink"], "middle")
        x += 20
    body += type_("training seed", 84, 28, 28, c["muted"])
    for s in range(5):
        n, a, b = f"k{s}", s * 2.5, s * 2.5 + 1.8
        on, off = "opacity:1", "opacity:0"
        stops = [(0, on), (b, on), (b + .4, off), (loop - .4, off), (loop, on)] if s == 0 else \
                [(0, off), (a - .4, off), (a, on), (b, on), (b + .4, off), (loop, off)]
        css += f".{n}{{opacity:0;animation:{n} {loop}s linear infinite}}" + frames(n, stops, loop)
        sx = 274 + s * 38
        body += type_(str(s + 1), sx, 28, 28, c["muted"], "middle")
        body += f'<path class="{n}" d="M{sx - 9} 39h18" stroke="{c["ink"]}" stroke-width="3"/>'
    return svg(W, H, "Accuracy of 24 one-token rules in Gemma 4 E4B, five training seeds",
               "Each column is one rule. 19 of 24 rules average at least 80 percent on unseen numbers and unseen "
               "formats, five do not, and two control tables with no rule stay below one percent.", css, body)


# ---------------------------------------------------------------- 4. the range of the work, as a score

def score(theme, type_):
    data = json.loads((HERE.parent / "docs/projects.json").read_text())
    lanes, work = data["lanes"], data["projects"]
    assert [p["date"] for p in work] == sorted(p["date"] for p in work)
    assert (len(work), sum(p["own"] for p in work), len(lanes)) == (44, 30, 7)
    assert {p["lane"] for p in work} == set(range(7))

    c, loop, W, H = theme, 20, 960, 560
    left, right, top, gap = 332, 932, 52, 70
    X = lambda i: left + i * (right - left) / (len(work) - 1)
    Y = lambda k: top + k * gap
    play = 14.5
    css, body = "", ""
    defs = (f'<linearGradient id="h" gradientUnits="userSpaceOnUse" x1="0" y1="{Y(0)}" x2="0" y2="{Y(6)}">'
            f'<stop offset="0" stop-color="{c["accent"]}"/><stop offset=".5" stop-color="{c["violet"]}"/>'
            f'<stop offset="1" stop-color="{c["blue"]}"/></linearGradient>')

    # One line through every project in the order it began, and the distance along it to each note.
    pts = [(X(i), Y(p["lane"])) for i, p in enumerate(work)]
    d, at = f"M{pts[0][0]:.1f} {pts[0][1]}", [0.0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        m = (x0 + x1) / 2
        d += f"C{m:.1f} {y0} {m:.1f} {y1} {x1:.1f} {y1}"
        q = [((1 - t) ** 3 * x0 + 3 * (1 - t) ** 2 * t * m + 3 * (1 - t) * t * t * m + t ** 3 * x1,
              ((1 - t) ** 3 + 3 * (1 - t) ** 2 * t) * y0 + (3 * (1 - t) * t * t + t ** 3) * y1)
             for t in (j / 40 for j in range(41))]
        at.append(at[-1] + sum(math.dist(a, b) for a, b in zip(q, q[1:])))
    total = at[-1]
    when = [1 + play * a / total for a in at]

    for k, name in enumerate(lanes):
        body += f'<path d="M{left - 14} {Y(k)}H{W - 12}" stroke="{c["faint"]}" stroke-width="1"/>'
        body += type_(name, left - 30, Y(k) + 9, 27, c["ink"], "end")
    years, seen = "", None
    for i, p in enumerate(work):
        if p["date"][:4] != seen:
            seen = p["date"][:4]
            x = X(i) - (7 if i else 0)
            if i:
                years += f'<path d="M{x:.1f} {Y(0) - 26}V{Y(6) + 26}" stroke="{c["faint"]}" stroke-dasharray="2 6" stroke-width="1.4"/>'
            years += type_(seen, x + (4 if i else -6), Y(6) + 62, 25, c["muted"])
    body += years

    defs += f'<path id="l" d="{d}"/>'
    body += '<use href="#l" fill="none" stroke="url(#h)" stroke-width="2" opacity=".35"/>'
    L = f"{total:.0f}"
    css += f".ln{{stroke-dasharray:{L} {L};animation:ln {loop}s linear infinite}}"
    css += frames("ln", [(0, f"stroke-dashoffset:{L};opacity:1"), (1, f"stroke-dashoffset:{L}"),
                         (1 + play, "stroke-dashoffset:0"), (loop - 1, "stroke-dashoffset:0;opacity:1"),
                         (loop, "stroke-dashoffset:0;opacity:0")], loop)
    for wide, op in ((11, .12), (6, .2), (2.6, 1)):
        body += (f'<g opacity="{op}"><use href="#l" class="ln" fill="none" stroke="url(#h)" stroke-width="{wide}" '
                 'stroke-linejoin="round"/></g>')
    # The comet at the head of the line: a short dash that keeps pace with it.
    css += f".co{{stroke-dasharray:26 {L};animation:co {loop}s linear infinite}}"
    css += frames("co", [(0, "stroke-dashoffset:26;opacity:0"), (.95, "stroke-dashoffset:26;opacity:0"),
                         (1, "stroke-dashoffset:26;opacity:1"), (1 + play, f"stroke-dashoffset:{26 - total:.0f};opacity:1"),
                         (1.4 + play, f"stroke-dashoffset:{26 - total:.0f};opacity:0"),
                         (loop, f"stroke-dashoffset:{26 - total:.0f};opacity:0")], loop)
    body += f'<use href="#l" class="co" fill="none" stroke="{c["ink"]}" stroke-width="4.5" stroke-linecap="round"/>'

    # Every note rings once as the line reaches it. Solid: my own. Open: a patch for someone else's project.
    css += (f".r{{opacity:0;transform-box:fill-box;transform-origin:center;animation:r {loop}s ease-out infinite both}}"
            "@keyframes r{0%{opacity:.95;transform:scale(.25)}7%{opacity:0;transform:scale(1)}100%{opacity:0;transform:scale(1)}}")
    for (x, y), p, t in zip(pts, work, when):
        body += (f'<circle class="r" style="animation-delay:{t:.2f}s" cx="{x:.1f}" cy="{y}" r="27" fill="none" '
                 'stroke="url(#h)" stroke-width="3"/>')
        look = 'fill="url(#h)"' if p["own"] else f'fill="{c["page"]}" stroke="url(#h)" stroke-width="2.8"'
        body += f'<circle cx="{x:.1f}" cy="{y}" r="{6.6 if p["own"] else 5.6}" {look}/>'
    return svg(W, H, "Forty-four projects across seven fields, in the order they began",
               "A line runs left to right through 44 projects from 2024 to 2026, moving between " + ", ".join(lanes).lower().replace("&", "and")
               + ". Solid notes are my own projects, open notes are patches for other people's.",
               css, f"<defs>{defs}</defs>{body}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", required=True)
    ap.add_argument("--italic", required=True)
    ap.add_argument("--math", required=True)
    a = ap.parse_args()
    type_ = Type(a.font, a.italic, a.math)
    for name, draw in (("squaring", squaring), ("signbit", signbit), ("rules", rules), ("range", score)):
        for mode, theme in THEMES.items():
            out = HERE / f"{name}-{mode}.svg"
            out.write_text(draw(theme, type_))
            print(out.name, f"{out.stat().st_size / 1024:.0f} KB")
