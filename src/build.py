#!/usr/bin/env python3
"""Draws every image used by the profile README. Python standard library only.

    python3 src/build.py              redraw everything (after editing the text below)
    python3 src/build.py --activity   fetch the last year of contributions, redraw the activity trace

The page is one drawing. Each image is a window onto it, so the cable lines up
from one image to the next. Type is stored as outlines in glyphs.json, which is
why the page looks the same on every machine.

Outlines: Funnel Display, Funnel Sans and Geist Mono, all SIL Open Font License.
"""
import datetime
import json
import math
import os
import pathlib
import re
import sys
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "assets"
CACHE = HERE / "activity.json"
USER = os.environ.get("PROFILE_USER", "Vasanthan-2005")

# ───────────────────────────── text you may want to edit ─────────────────────────────

TAGLINE = "I do it by hand once. Then I wire it up."
ROLE = ("Software Engineer", "TechOps & Automation at JMAN Group")
ABOUT_LEAD = "I like the parts between systems."
ABOUT = [
    "I’m a software engineer at JMAN Group, in TechOps & Automation. I’ve worked "
    "across data engineering, cloud, DevOps and full-stack, so I tend to follow a "
    "problem from the source table to the screen instead of stopping at my layer.",
    "Lately I’m curious about AI, automation, and engineering systems that still "
    "make sense once they scale.",
]
HOPS = [  # full name, short name for phones, what happens there
    ("azure data factory", "data factory", "ingest"),
    ("databricks", "databricks", "transform"),
    ("postgresql", "postgresql", "store"),
    ("fastapi", "fastapi", "serve"),
    ("react", "react", "render"),
]
LANES = [
    ("prog", "Programming", ["Python", "JavaScript", "TypeScript", "Dart", "SQL"]),
    ("data", "Data engineering", ["Azure Data Factory", "Databricks", "Power BI", "PostgreSQL"]),
    ("cloud", "Cloud & DevOps", ["Azure", "Docker", "Jenkins", "Terraform", "Linux", "Git", "GitHub Actions"]),
    ("dev", "Development", ["React", "Next.js", "Node.js", "FastAPI", "Flutter", "MongoDB"]),
    ("ai", "AI", ["Machine Learning", "Scikit-learn", "LLMs"]),
]
RECIPE = {
    "title": ["AI Cooking", "Recipe Assistant"],
    "text": "Recommends recipes with a Scikit-learn model and an LLM wired in alongside it.",
    "stack": [("prog", "Python"), ("dev", "FastAPI"), ("dev", "React"), ("ai", "Scikit-learn"), ("ai", "LLM")],
}
IRON = {
    "title": ["IronLogs"],
    "text": "Workout tracker: sessions, exercise history and fitness analytics.",
    "stack": [("dev", "Flutter")],
}
FOOD = {
    "title": ["FoodBillX"],
    "text": "Food spending and nutrition, itemised on the same receipt.",
    "stack": [("dev", "React"), ("dev", "Node.js"), ("dev", "MongoDB")],
}
EXPENSE = {
    "title": ["Expense Tracker"],
    "text": "Personal expense management, mostly the slope between one payday and the next.",
    "stack": [("dev", "Flutter"), ("dev", "Node.js"), ("dev", "MongoDB")],
}

# ───────────────────────────── colour ─────────────────────────────

BG, PANEL, TEXT, GREY, CYAN = "#080D12", "#10172A", "#E8EDF5", "#8996A8", "#36E6D1"
WIRE = {"prog": "#E8EDF5", "data": "#F2CC60", "cloud": "#4FB3FF", "dev": "#9B7BFF", "ai": "#FF8F73"}
# image widths in percent; at GitHub's 846px column they land on whole pixels
WIDE, SLIM, LINK, MAIL = 57.92, 42.08, 71.04, 74.94
ORDER = ["ai", "dev", "cloud", "data", "prog"]  # left to right inside the ribbon
DIM = "#2A3550"

# ───────────────────────────── type ─────────────────────────────

FONTS = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))


def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def advances(s, font):
    f, x, xs = FONTS[font], 0, []
    for i, c in enumerate(s):
        xs.append(x)
        x += f["g"][c][0] + (f["k"].get(s[i:i + 2], 0) if i + 1 < len(s) else 0)
    return xs, x


def width(s, font, size):
    return advances(s, font)[1] * size / 1000


def wrap(s, font, size, room):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if cur and width(trial, font, size) > room:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


# ───────────────────────────── drawing ─────────────────────────────

class Tile:
    """One image: a window (x, y, w, h) onto the page drawing."""

    def __init__(self, name, x, w, h, title, corners=""):
        self.name, self.x, self.w, self.h, self.title = name, x, w, h, title
        self.body, self.used, self.css = [], {}, []
        self.back(corners)

    def back(self, corners):
        r, x0, x1, h = 14, self.x, self.x + self.w, self.h
        tl, tr, bl, br = (r if c in corners.split() else 0 for c in ("tl", "tr", "bl", "br"))
        self.add(f'<path fill="{BG}" d="M{n(x0 + tl)} 0H{n(x1 - tr)}' + (f"a{r} {r} 0 0 1 {r} {r}" if tr else "")
                 + f"V{n(h - br)}" + (f"a{r} {r} 0 0 1 -{r} {r}" if br else "") + f"H{n(x0 + bl)}"
                 + (f"a{r} {r} 0 0 1 -{r} -{r}" if bl else "") + f"V{n(tl)}"
                 + (f"a{r} {r} 0 0 1 {r} -{r}" if tl else "") + 'z"/>')

    def add(self, s):
        self.body.append(s)

    def text(self, x, y, s, font="sans", size=15, fill=TEXT, anchor="start"):
        xs, total = advances(s, font)
        k = size / 1000
        x -= {"start": 0, "middle": total * k / 2, "end": total * k}[anchor]
        uses = []
        for c, gx in zip(s, xs):
            d = FONTS[font]["g"][c][1]
            if d:
                gid = f"{font[0]}{ord(c):x}"
                self.used[gid] = d
                uses.append(f'<use href="#{gid}" x="{gx}"/>')
        self.add(f'<g fill="{fill}" transform="translate({n(x)} {n(y)}) scale({k:.5f})">{"".join(uses)}</g>')
        return total * k

    def para(self, x, y, s, room, font="sans", size=15, lead=23, fill=TEXT):
        for line in wrap(s, font, size, room):
            self.text(x, y, line, font, size, fill)
            y += lead
        return y

    def rect(self, x, y, w, h, fill, r=0, extra=""):
        self.add(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{n(r)}" fill="{fill}"{extra}/>')

    def line(self, d, stroke, w, extra=""):
        self.add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{n(w)}"{extra}/>')

    def dot(self, x, y, r, fill, stroke=None, sw=0):
        s = f' stroke="{stroke}" stroke-width="{n(sw)}"' if stroke else ""
        self.add(f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{fill}"{s}/>')

    def pulse(self, d, w, start, end, period=9, color="#FFFFFF", size=5):
        """A light travelling along path d, between start% and end% of each period."""
        k = f"p{len(self.css)}"
        self.css.append(
            f"@keyframes {k}{{0%,{n(start)}%{{stroke-dashoffset:{size};opacity:1}}"
            f"{n(end)}%{{stroke-dashoffset:-100;opacity:1}}{n(end + .1)}%,to{{stroke-dashoffset:-100;opacity:0}}}}"
            f".{k}{{animation:{k} {period}s linear infinite}}")
        self.add(f'<path class="p {k}" pathLength="100" d="{d}" fill="none" stroke="{color}" stroke-width="{n(w)}" '
                 f'stroke-linecap="round" stroke-dasharray="{size} 300" stroke-dashoffset="{size}"/>')

    def arrow(self, x, y, s, color=GREY, w=1.6):
        self.line(f"M{n(x)} {n(y)}L{n(x + s)} {n(y - s)}M{n(x + s * .25)} {n(y - s)}H{n(x + s)}V{n(y - s * .25)}", color, w)

    def tag(self, x, y, num, label, size=14):
        """Cable tag: how the sections are numbered."""
        pad, h = size * .62, size * 1.72
        wn = width(num, "disp", size)
        w = wn + width(label, "disp", size) + pad * 2.7
        self.rect(x, y - h / 2, w, h, TEXT, 4)
        base = y + size * .675 / 2
        self.text(x + pad, base, num, "disp", size, "#5B47B8")
        self.text(x + pad * 1.7 + wn, base, label, "disp", size, BG)
        return w

    def save(self):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(self.used.items()))
        css = ""
        if self.css:
            css = f'<style>{"".join(self.css)}@media (prefers-reduced-motion:reduce){{.p{{animation:none;opacity:0}}}}</style>'
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{n(self.w)}" height="{n(self.h)}" '
               f'viewBox="{n(self.x)} 0 {n(self.w)} {n(self.h)}" preserveAspectRatio="none" role="img">'
               f'<title>{self.title.replace("&", "&amp;")}</title>{css}<defs>{defs}</defs>{"".join(self.body)}</svg>\n')
        (OUT / f"{self.name}.svg").write_text(svg, encoding="utf-8")


def route(pts, r):
    """Polyline with rounded corners. r is one radius, or one per corner."""
    rs = r if isinstance(r, (list, tuple)) else [r] * (len(pts) - 2)
    d = f"M{n(pts[0][0])} {n(pts[0][1])}"
    for i, rad in enumerate(rs, 1):
        (ax, ay), (bx, by), (cx, cy) = pts[i - 1], pts[i], pts[i + 1]
        la, lc = math.hypot(ax - bx, ay - by), math.hypot(cx - bx, cy - by)
        sx, sy = bx + (ax - bx) / la * rad, by + (ay - by) / la * rad
        ex, ey = bx + (cx - bx) / lc * rad, by + (cy - by) / lc * rad
        sweep = 1 if (bx - ax) * (cy - by) - (by - ay) * (cx - bx) > 0 else 0
        d += f"L{n(sx)} {n(sy)}A{n(rad)} {n(rad)} 0 0 {sweep} {n(ex)} {n(ey)}"
    return d + f"L{n(pts[-1][0])} {n(pts[-1][1])}"


# ───────────────────────────── activity ─────────────────────────────

def fetch_activity():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN is not set")
    query = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{"
             "totalContributions weeks{contributionDays{contributionCount date}}}}}}")
    req = urllib.request.Request(
        os.environ.get("GITHUB_GRAPHQL_URL", "https://api.github.com/graphql"),
        data=json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": USER})
    with urllib.request.urlopen(req, timeout=30) as res:
        reply = json.load(res)
    if reply.get("errors") or not (reply.get("data") or {}).get("user"):
        sys.exit(f"GitHub returned no contribution data: {reply.get('errors')}")
    cal = reply["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    last = cal["weeks"][-1]["contributionDays"][-1]["date"]
    CACHE.write_text(json.dumps({"total": cal["totalContributions"], "weeks": weeks, "to": last}) + "\n")


def activity():
    return json.loads(CACHE.read_text()) if CACHE.exists() else None


def trace_path(weeks, x0, x1, base, peak):
    """Weekly totals as one line. Square-root scale, so quiet weeks still show."""
    top = max(max(weeks), 1)
    step = (x1 - x0) / len(weeks)
    d = f"M{n(x0)} {n(base)}"
    for i, v in enumerate(weeks):
        d += f"L{n(x0 + (i + .5) * step)} {n(base - math.sqrt(v / top) * peak)}"
    return d + f"L{n(x1)} {n(base)}"


# ───────────────────────────── the page ─────────────────────────────

class Page:
    """Geometry that differs between desktop (846 wide) and phone (320 wide)."""

    def __init__(self, phone):
        self.phone = phone
        self.W = 320 if phone else 846
        self.sfx = "-m" if phone else ""
        m = 12 if phone else 30                       # page margin
        self.m = m
        self.name_size = (self.W - 2 * m) / ((advances("Vasanthan T", "name")[1] - 30) / 1000)
        k = self.name_size / 1000
        self.k = k
        self.nx = m - 10 * k
        xs, _ = advances("Vasanthan T", "name")
        self.trunk = 95 * k                           # cable thickness = stem of the T
        self.tx = self.nx + (xs[-1] + 308.5) * k      # centre of the T stem
        self.lx = 20 if phone else 52                 # where the cable runs down the left
        self.pitch, self.wire = (4, 2.1) if phone else (7, 3.2)
        self.a, self.b = WIDE * self.W / 100, SLIM * self.W / 100
        self.rx = self.a + (6 if phone else 12)       # ribbon, first project row
        self.rx2 = self.b + (6 if phone else 12)      # ribbon, second project row

    def tile(self, name, frm, to, h, title, corners=""):
        return Tile(name + self.sfx, frm * self.W / 100, (to - frm) * self.W / 100, h, title, corners)

    def ribbon_x(self, start):
        return {w: start + i * self.pitch for i, w in enumerate(ORDER)}

    # 0 ── name
    def hero(self):
        ph, k = self.phone, self.k
        top = 26 if ph else 54
        base = top + 675 * k
        h = base + (46 if ph else 78)
        t = self.tile("hero", 0, 100, h, "Vasanthan T, software engineer. " + TAGLINE, "tl tr")
        xs, _ = advances("Vasanthan T", "name")
        g = FONTS["name"]["g"]
        for i, c in enumerate("Vasanthan T"):
            if c == " ":
                continue
            on = c in "VT"
            t.add(f'<path fill="{CYAN if on else TEXT}" transform="translate({n(self.nx + xs[i] * k)} {n(base)}) '
                  f'scale({k:.5f})" d="{g[c][1]}"/>')
        bar = 82 * k
        t.rect(0, top, self.nx + 60 * k, bar, CYAN)
        t.rect(self.tx - self.trunk / 2, base - 1, self.trunk, h - base + 1, CYAN)
        y = top + bar / 2
        vx = self.nx
        t.pulse(f"M0 {n(y)}H{n(vx + 62 * k)}L{n(vx + 346 * k)} {n(base - 40 * k)}L{n(vx + 634 * k)} {n(top)}",
                2 if ph else 3.4, 0, 9, size=9)
        t.pulse(f"M{n(self.tx - 288 * k)} {n(y)}H{n(self.tx)}V{n(h)}", 2 if ph else 3.4, 15, 22, size=9)
        t.text(self.m, base + (25 if ph else 44), TAGLINE, "disp", 13.5 if ph else 23, TEXT)
        t.save()

    # role and links
    def strip(self):
        ph = self.phone
        h = 54 if ph else 62
        t = self.tile("role", 0, 50, h, " ".join(ROLE))
        t.text(self.m, 17 if ph else 25, ROLE[0], "disp", 12 if ph else 17, CYAN)
        if ph:
            for i, part in enumerate(ROLE[1].split(" at ")):
                t.text(self.m, 31 + i * 13, part, "sans", 10.4, GREY)
        else:
            t.text(self.m, 47, ROLE[1], "sans", 15, GREY)
        t.save()
        gap, top, box = (3, 6, h - 12) if ph else (6, 8, h - 16)
        for name, frm, to, label in (("link-github", 50, LINK, "GitHub"), ("link-linkedin", LINK, 100, "LinkedIn")):
            t = self.tile(name, frm, to, h, label)
            x0, x1 = t.x + gap, t.x + t.w - gap
            if to == 100:
                x1 = self.W - (8 if ph else 24)
            t.rect(x0, top, x1 - x0, box, PANEL, 6 if ph else 9)
            size = 11 if ph else 16
            by = top + box / 2 + size * .34
            pad = 7 if ph else 18
            wd = t.text(x0 + pad, by, label, "disp", size, TEXT)
            if not ph:
                t.arrow(x0 + pad + wd + 9, by - .5, 8.5, CYAN)
            if to == 100:
                d = f"M{n(self.tx)} 0V{n(h)}"
                t.line(d, CYAN, self.trunk)
                t.pulse(d, 2 if ph else 3.4, 22, 25, size=20)
            t.save()

    # 1 ── about, and the trace
    def about(self):
        ph = self.phone
        h = 322 if ph else 298
        run = 18 if ph else 28
        cut = SLIM
        d = route([(self.tx, 0), (self.tx, run), (self.lx, run), (self.lx, h)], 12 if ph else 18)
        a = self.tile("trace", 0, cut, h, "Trace from table to screen: " + ", ".join(x[0] for x in HOPS))
        b = self.tile("about", cut, 100, h, "About. " + ABOUT_LEAD + " " + " ".join(ABOUT))

        px, py = (8, 38) if ph else (24, 58)
        a.rect(px, py, a.w - px - (4 if ph else 14), h - py - (14 if ph else 12), PANEL, 8 if ph else 12)
        for t in (a, b):
            t.line(d, CYAN, self.trunk)
            t.pulse(d, 2 if ph else 3.4, 25, 47, size=3)
        ms, tx = (9.6, 34) if ph else (12.6, 78)
        if ph:
            y = py + 20
            for s in ("$ trace", "  --from table", "  --to screen"):
                a.text(tx, y, s, "mono", ms, TEXT)
                y += 14
            y, step = y + 14, 36
        else:
            a.text(tx, py + 31, "$ trace --from table --to screen", "mono", ms, TEXT)
            y, step = py + 66, 29
        for i, (full, short, verb) in enumerate(HOPS):
            cy = y - ms * .35
            a.dot(self.lx, cy, 2 if ph else 4, BG)
            if ph:
                a.text(tx, y, short, "mono", ms, TEXT)
                a.text(tx, y + 12, verb, "mono", 8.6, GREY)
            else:
                a.text(tx, y, str(i + 1), "mono", ms, GREY)
                a.text(tx + 20, y, full, "mono", ms, TEXT)
                a.text(a.w - 34, y, verb, "mono", ms, GREY, "end")
            y += step
        done = "5 hops" if ph else "reached screen in 5 hops"
        wd = a.text(tx, y + (0 if ph else 2), done, "mono", ms, CYAN)
        a.css.append("@keyframes bl{0%,50%{opacity:1}50.1%,to{opacity:0}}.bl{animation:bl 1.2s linear infinite}")
        a.add(f'<rect class="bl" x="{n(tx + wd + ms * .5)}" y="{n(y + (0 if ph else 2) - ms * .78)}" width="{n(ms * .55)}" height="{n(ms)}" fill="{CYAN}"/>')

        x = b.x + (10 if ph else 26)
        b.tag(x + (0 if ph else 0), run, "1", "About", 10.5 if ph else 14)
        room = self.W - self.m - x
        size, lead = (17, 20) if ph else (27, 34)
        y = b.para(x, 56 if ph else 92, ABOUT_LEAD, room, "disp", size, lead)
        y += 2 if ph else 4
        for i, p in enumerate(ABOUT):
            y = b.para(x, y, p, room, "sans", 11.3 if ph else 15.5, 15.6 if ph else 23.5, TEXT if i == 0 else GREY)
            y += 6 if ph else 9
        a.save()
        b.save()

    # 2 ── stack
    def stack(self):
        ph = self.phone
        t = self.tile("stack", 0, 100, 372 if ph else 336,
                      "Stack. " + ". ".join(f"{l}: {', '.join(i)}" for _, l, i in LANES))
        lx, T = self.lx, self.trunk
        tag_y, cut_y = (16, 30) if ph else (20, 42)
        first, pitch = (72, 58) if ph else (90, 44)
        fan = 4.6 if ph else 9
        xs = {w: lx + (i - 2) * fan for i, w in enumerate(ORDER)}
        inner = {w: lx + (i - 2) * T * .19 for i, w in enumerate(ORDER)}
        right = self.W - (9 if ph else 24)
        ry = first + 4 * pitch + (24 if ph else 28)
        out = self.ribbon_x(self.rx)
        H = t.h
        rad = 7 if ph else 11
        for i, (w, label, items) in enumerate(LANES):
            y, col = first + i * pitch, WIRE[w]
            xr = right - i * self.pitch
            yr = ry + (4 - i) * self.pitch
            c_out = rad + (4 - i) * self.pitch
            flare = f"M{n(inner[w])} {n(cut_y - 4)}C{n(inner[w])} {n(cut_y + 9)} {n(xs[w])} {n(cut_y + 3)} {n(xs[w])} {n(cut_y + 16)}"
            loop = route([(xs[w], cut_y + 16), (xs[w], y), (xr, y), (xr, yr), (out[w], yr), (out[w], H)],
                         [rad, rad if ph else 14, rad if ph else 14, rad + i * self.pitch])
            d = flare + "L" + loop[1:]
            t.line(d, col, self.wire)
            t.pulse(d, 1.2 if ph else 1.8, 47 + i, 74 + i, size=2, color="#FFFFFF" if w != "prog" else CYAN)
            # stations
            if ph:
                size, sx = 10.4, 46
                t.text(sx, y - 19, label, "disp", 10.4, col)
                few = len(items) < 4
                slot = min(62, (right - 4 * self.pitch - 6 - sx - width(items[-1], "sans", size)) / (len(items) - 1))
                x = sx
                for j, s in enumerate(items):   # names alternate above and below the line
                    t.dot(x + 2.6, y, 2.6, BG, col, 1.5)
                    wd = t.text(x, y + (14 if j % 2 and not few else -6.5), s, "sans", size, TEXT)
                    x += wd + 16 if few else slot
            else:
                size, sx, end = 14.5, 232, right - 4 * self.pitch - 40
                t.text(92, y - 10, label, "disp", 14.5, col)
                ws = [width(s, "sans", size) for s in items]
                gap = min((end - sx - sum(ws)) / max(len(items) - 1, 1), 92)
                x = sx
                for s, sw in zip(items, ws):
                    t.dot(x + 4.5, y, 4.5, BG, col, 2.4)
                    t.text(x, y - 10, s, "sans", size, TEXT)
                    x += sw + gap
        # the jacket, cut back to show the strands
        t.rect(lx - T / 2, 0, T, cut_y, CYAN)
        t.rect(lx - T / 2, cut_y - (2 if ph else 3.5), T, 2 if ph else 3.5, "#1FA899")
        t.tag(lx - T / 2 - (3 if ph else 5), tag_y, "2", "Stack", 10.5 if ph else 14)
        # section 3 announces itself on the ribbon
        mid = ry + 2 * self.pitch
        if ph:
            t.tag(228, mid, "3", "Projects", 10.5)
            for j, s in enumerate(("Each project taps only", "the strands it uses.")):
                t.text(self.m, mid - 1 + j * 13, s, "sans", 10.4, GREY)
        else:
            t.tag(600, mid, "3", "Projects")
            t.text(92, mid + 5, "Each project taps only the strands it uses.", "sans", 15, GREY)
        t.save()

    # shared by the project tiles
    def ribbon(self, t, start, y0, y1, slot, period=(74, 84)):
        for i, (w, x) in enumerate(self.ribbon_x(start).items()):
            d = f"M{n(x)} {n(y0)}V{n(y1)}"
            t.line(d, WIRE[w], self.wire)
            t.pulse(d, 1.2 if self.phone else 1.8, slot + i, slot + 6 + i, size=6, color="#FFFFFF" if w != "prog" else CYAN)

    def tap(self, t, w, start, d_from_x, bg=BG):
        """Branch off one strand. d_from_x(x) returns the branch path starting at the strand."""
        x = self.ribbon_x(start)[w]
        d = d_from_x(x)
        t.line(d, bg, self.wire + (2 if self.phone else 3.4))
        t.line(d, WIRE[w], self.wire)
        return x

    def stack_row(self, t, x, y, items, room, ink=TEXT, size=None):
        size = size or (9.8 if self.phone else 14)
        r = size * .23
        x0 = x
        for w, s in items:
            need = r * 2 + size * .42 + width(s, "sans", size)
            if x + need > x0 + room + .5:
                x, y = x0, y + size * 1.5
            t.dot(x + r, y - size * .32, r, WIRE[w])
            t.text(x + r * 2 + size * .42, y, s, "sans", size, ink)
            x += need + size * (.8 if self.phone else 1.05)
        return y

    # 3 ── projects, first row
    def projects_a(self):
        ph = self.phone
        h = 246 if ph else 268
        a = self.tile("project-recipe", 0, WIDE, h, "AI Cooking Recipe Assistant. " + RECIPE["text"])
        b = self.tile("project-ironlogs", WIDE, 100, h, "IronLogs. " + IRON["text"])
        ax, aw = (8, a.w - 12) if ph else (24, a.w - 36)
        top, box = 4 if ph else 6, h - (12 if ph else 18)
        R = 10 if ph else 14
        a.rect(ax, top, aw, box, PANEL, R)
        bx = self.ribbon_x(self.rx)["prog"] + (7 if ph else 14)
        bw = self.W - bx - (8 if ph else 24)
        b.rect(bx, top, bw, box, PANEL, R)
        self.ribbon(b, self.rx, 0, h, 76)

        # recipe: three strands go into the bowl as noodles
        s = .6 if ph else 1
        cx, rim = (ax + aw - 52, 184) if ph else (ax + aw - 112, 178)
        ins = {"prog": 100, "dev": 108, "ai": 116} if ph else {"prog": 76, "dev": 90, "ai": 104}
        for t in (a, b):
            for j, w in enumerate(("prog", "dev", "ai")):
                yy, fall, q = ins[w], cx + (32 + j * 12) * s, 12 * s

                def path(x, yy=yy, fall=fall, j=j):
                    d = f"M{n(x)} {n(yy)}H{n(fall + q)}A{n(q)} {n(q)} 0 0 0 {n(fall)} {n(yy + q)}V{n(rim + 8 * s)}"
                    for mid, r, lift in ((-9, 26 - j * 8, 16), (-57, 18 - j * 6, 3)):   # loops above the rim
                        m, r, top_y = cx + mid * s, r * s, rim - lift * s
                        d += f"M{n(m + r)} {n(rim + 8 * s)}V{n(top_y)}A{n(r)} {n(r)} 0 0 0 {n(m - r)} {n(top_y)}V{n(rim + 8 * s)}"
                    return d
                x = self.tap(t, w, self.rx, path, PANEL if t is a else BG)
                t.dot(x, yy, 2.4 if ph else 4.2, WIRE[w])
        rad = 80 * s
        a.add(f'<path d="M{n(cx - rad)} {n(rim)}H{n(cx + rad)}C{n(cx + rad)} {n(rim + 34 * s)} {n(cx + 52 * s)} {n(rim + 54 * s)} {n(cx + 34 * s)} {n(rim + 58 * s)}'
              f'H{n(cx - 34 * s)}C{n(cx - 52 * s)} {n(rim + 54 * s)} {n(cx - rad)} {n(rim + 34 * s)} {n(cx - rad)} {n(rim)}z" fill="{TEXT}"/>')
        a.rect(cx - 30 * s, rim + 56 * s, 60 * s, 7 * s, GREY, 2 * s)
        x, pad = ax + (10 if ph else 22), 10 if ph else 22
        size, lead = (18, 21) if ph else (30, 35)
        y = top + (26 if ph else 46)
        for line in RECIPE["title"]:
            a.text(x, y, line, "disp", size)
            y += lead
        if ph:
            a.para(x, y - 3, RECIPE["text"], aw - 2 * pad, "sans", 10.6, 14.4, GREY)
            self.stack_row(a, x, 163, RECIPE["stack"], 58)
        else:
            a.para(x, y + 2, RECIPE["text"], 226, "sans", 15.5, 22.5, GREY)
            self.stack_row(a, x, top + box - 41, RECIPE["stack"], 230)
            a.arrow(ax + aw - 30, top + 30, 10, CYAN, 2)

        # ironlogs: two strands make the bar
        x, pad = bx + (8 if ph else 20), 8 if ph else 20
        y = top + (26 if ph else 46)
        b.text(x, y, IRON["title"][0], "disp", size if not ph else 17)
        b.para(x, y + (18 if ph else 28), IRON["text"], bw - 2 * pad, "sans", 10.4 if ph else 15.5, 14 if ph else 22.5, GREY)
        by = 178 if ph else 184
        g = 3.4 if ph else 5.6
        end = bx + bw - (6 if ph else 20)
        for w, dy in (("prog", -g / 2), ("dev", g / 2)):
            xx = self.tap(b, w, self.rx, lambda x0, dy=dy: f"M{n(x0)} {n(by + dy)}H{n(end)}", BG)
            b.dot(xx, by + dy, 2.4 if ph else 4.2, WIRE[w])
        # redraw the part inside the panel so the halo matches the panel colour
        b.rect(bx, by - g * 1.6, bw, g * 3.2, PANEL)
        for w, dy in (("prog", -g / 2), ("dev", g / 2)):
            b.line(f"M{n(bx - 1)} {n(by + dy)}H{n(end)}", WIRE[w], self.wire)
        mid, u = (bx + end) / 2, .46 if ph else 1
        for off, ht, wd, col in ((44, 76, 13, TEXT), (61, 56, 11, TEXT), (76, 36, 9, GREY)):
            for sg in (-1, 1):
                b.rect(mid + sg * off * u - wd * u / 2, by - ht * u / 2, wd * u, ht * u, col, 3 * u)
        self.stack_row(b, x, top + box - (12 if ph else 20), IRON["stack"], bw - 2 * pad)
        if not ph:
            b.arrow(bx + bw - 30, top + 30, 10, CYAN, 2)
        a.save()
        b.save()

    # 3 ── projects, second row. The ribbon steps left, so the receipt can start higher.
    def projects_b(self):
        ph = self.phone
        h = 268 if ph else 304
        a = self.tile("project-foodbillx", 0, SLIM, h, "FoodBillX. " + FOOD["text"])
        b = self.tile("project-expense", SLIM, 100, h, "Expense Tracker. " + EXPENSE["text"])
        o1, o2 = self.ribbon_x(self.rx), self.ribbon_x(self.rx2)
        r0 = 6 if ph else 9
        jy = 8 if ph else 10
        for i, w in enumerate(ORDER):
            y = jy + i * self.pitch
            d = route([(o1[w], 0), (o1[w], y), (o2[w], y), (o2[w], h)],
                      [min(r0 + i * self.pitch, y - .01), r0 + (4 - i) * self.pitch])
            b.line(d, WIRE[w], self.wire)
            b.pulse(d, 1.2 if ph else 1.8, 82 + i * .6, 92 + i * .6, size=2.5, color="#FFFFFF" if w != "prog" else CYAN)

        # foodbillx: the tile is the receipt
        x0, x1 = (8, a.w - 5) if ph else (24, a.w - 12)
        y0 = 2 if ph else 4
        ink, soft, at = "#10172A", "#56627A", len(a.body)
        pad = 9 if ph else 22
        x, room = x0 + pad, x1 - x0 - 2 * pad
        y = y0 + (25 if ph else 44)
        a.text(x, y, FOOD["title"][0], "disp", 19 if ph else 30, ink)
        y = a.para(x, y + (17 if ph else 27), FOOD["text"], room, "sans", 10.6 if ph else 15.5, 14 if ph else 22.5, soft)
        y += 4 if ph else 8
        dash = f' stroke-dasharray="{"2.5 2.5" if ph else "4 4"}"'
        a.line(f"M{n(x)} {n(y)}H{n(x + room)}", soft, 1, dash)
        ms = 8.4 if ph else 12.5
        y += 13 if ph else 22
        c1, c2 = x + room * (.46 if ph else .5), x + room * (.76 if ph else .78)
        a.text(x, y, "item", "mono", ms, soft)
        a.text(c1, y, "cost", "mono", ms, soft)
        a.text(c2, y, "kcal", "mono", ms, soft)
        bar = 4.4 if ph else 8
        for name_w, cost, kcal in ((.34, .8, .5), (.24, .45, 1), (.38, .62, .3), (.28, .95, .7))[:4 if ph else 3]:
            y += 13 if ph else 21
            a.rect(x, y - bar, room * name_w, bar, "#B9C3D3", 1.5)
            a.rect(c1, y - bar, room * .2 * cost + 2, bar, ink, 1.5)
            a.rect(c2, y - bar, room * .2 * kcal + 2, bar, "#7A57F0", 1.5)
        y += 11 if ph else 18
        a.line(f"M{n(x)} {n(y)}H{n(x + room)}", soft, 1, dash)
        y1 = self.stack_row(a, x, y + (16 if ph else 26), FOOD["stack"], room, ink) + (13 if ph else 22)
        teeth = 9 if ph else 16
        tw, th = (x1 - x0) / teeth, 5 if ph else 9
        d = f"M{n(x0)} {n(y0 + 4)}a4 4 0 0 1 4 -4H{n(x1 - 4)}a4 4 0 0 1 4 4V{n(y1)}"
        for i in range(teeth):
            d += f"L{n(x1 - (i + .5) * tw)} {n(y1 + th)}L{n(x1 - (i + 1) * tw)} {n(y1)}"
        a.body.insert(at, f'<path d="{d}z" fill="{TEXT}"/>')
        if not ph:
            a.arrow(x1 - 30, y0 + 32, 10, "#5B47B8", 2)
        ty = 74 if ph else 86
        for t in (a, b):
            for j, w in enumerate(("prog", "dev")):
                yy = ty + j * (8 if ph else 13)
                edge = x1 - (1 if ph else 2)
                xx = self.tap(t, w, self.rx2, lambda v, yy=yy: f"M{n(v)} {n(yy)}H{n(edge)}")
                t.dot(xx, yy, 2.4 if ph else 4.2, WIRE[w])
        a.rect(x1 - (3 if ph else 5), ty - (5 if ph else 8), 3 if ph else 5, 18 if ph else 29, ink, 1)

        # expense tracker: no box, just the line between paydays
        x = o2["prog"] + (10 if ph else 24)
        end = self.W - (10 if ph else 24)
        y = 52 if ph else 92
        b.text(x, y, EXPENSE["title"][0], "disp", 18 if ph else 30)
        b.para(x, y + (17 if ph else 27), EXPENSE["text"], end - x, "sans", 10.6 if ph else 15.5, 14.4 if ph else 22.5, GREY)
        base = 212 if ph else 252
        hi = base - (66 if ph else 70)
        sx = x + (4 if ph else 10)
        self.tap(b, "prog", self.rx2, lambda v: f"M{n(v)} {n(base)}H{n(end)}")
        b.dot(o2["prog"], base, 2.4 if ph else 4.2, WIRE["prog"])
        cyc = (end - sx) / 3
        drops = (.1, .3, .38, .62, .7, .9)
        d = f"H{n(sx)}"
        peaks = []
        for c in range(3):
            xx = sx + c * cyc
            d += f"V{n(hi + c * (3 if ph else 5) * (1 if c < 2 else -.4))}"
            peaks.append((xx, hi + c * (3 if ph else 5) * (1 if c < 2 else -.4)))
            cur = peaks[-1][1]
            low = base - (10 if ph else 14)
            for i, q in enumerate(drops):
                nx = xx + cyc * (i + 1) / 6
                nx = min(nx, end)
                d += f"H{n(nx)}"
                if i < 5:
                    d += f"V{n(cur + (low - cur) * q)}"
        lead_y = base - (10 if ph else 14)
        xx = self.tap(b, "dev", self.rx2, lambda v: f"M{n(v)} {n(lead_y)}" + d)
        b.dot(xx, lead_y, 2.4 if ph else 4.2, WIRE["dev"])
        for i, (qx, qy) in enumerate(peaks[:1] if ph else peaks):
            b.text(qx + (5 if ph else 6), qy - (5 if ph else 8), "payday", "mono", 8.6 if ph else 12, WIRE["dev"])
        self.stack_row(b, x, h - (32 if ph else 24), EXPENSE["stack"], end - x)
        if not ph:
            b.arrow(end - 10, 82, 10, CYAN, 2)
        a.save()
        b.save()

    # 4 ── activity (redrawn by the workflow)   5 ── contact
    def closing(self, only_activity=False):
        ph = self.phone
        h = 142 if ph else 164
        ty = 62 if ph else 84
        T = self.trunk
        o = self.ribbon_x(self.rx2)
        cx = o["cloud"]
        plug = self.W - (30 if ph else 74)
        bend = 9 if ph else 16
        join = 22 if ph else 34
        d = route([(cx, join), (cx, ty), (plug, ty)], bend)
        data = activity()

        t = self.tile("activity", 0, 50, h, "Activity: " + (f"{data['total']:,} contributions in the last 12 months"
                                                            if data else "waiting for the first workflow run"), "bl")
        t.tag(self.m if ph else 24, 16 if ph else 22, "4", "Activity", 10.5 if ph else 14)
        for i, w in enumerate(ORDER):
            ix = cx + (i - 2) * T * .19
            t.line(f"M{n(o[w])} 0C{n(o[w])} {n(join * .6)} {n(ix)} {n(join * .35)} {n(ix)} {n(join + 3)}", WIRE[w], self.wire)
        x0, peak = (self.m, 26) if ph else (24, 38)
        weeks = data["weeks"] if data else [0]
        wave = trace_path(weeks, x0, cx - T / 2 - (3 if ph else 8), ty, peak) + f"H{n(cx)}"
        t.line(wave, CYAN, 1.5 if ph else 2.4, ' stroke-linejoin="round"')
        t.line(d, CYAN, T)
        t.rect(cx - T / 2, join - 1, T, 2 if ph else 3.5, "#1FA899")
        t.pulse(wave, 1.6 if ph else 2.6, 60, 92, size=4)
        t.pulse(d, 2 if ph else 3.4, 92, 97, size=6)
        if data:
            big, small = f"{data['total']:,}", "contributions, last 12 months"
        else:
            big, small = "No signal yet", "Starts when the workflow runs"
        t.text(x0, ty + (27 if ph else 36), big, "disp", 14 if ph else 21, TEXT)
        t.text(x0, ty + (42 if ph else 57), small, "sans", 9.8 if ph else 14.5, GREY)
        t.save()
        if only_activity:
            return

        for name, frm, to, label in (("contact-github", 50, MAIL, "GitHub"), ("contact-linkedin", MAIL, 100, "LinkedIn")):
            t = self.tile(name, frm, to, h, label, "br" if to == 100 else "")
            t.line(d, CYAN, T)
            t.pulse(d, 2 if ph else 3.4, 92, 97, size=6)
            x = t.x + (8 if ph else 14)
            if frm == 50:
                t.tag(x, ty, "5", "Contact", 10.5 if ph else 14)
            else:
                # the plug: the far end of the cable is free
                s = .5 if ph else 1
                t.rect(plug - 2, ty - 15 * s, 26 * s, 30 * s, TEXT, 5 * s)
                t.rect(plug - 9 * s, ty - 10 * s, 10 * s, 20 * s, GREY, 2 * s)
                for q in (-7, 7):
                    t.rect(plug + 24 * s, ty + q * s - 2 * s, 13 * s, 4 * s, GREY, 1.5 * s)
            size = 13 if ph else 24
            by = ty + (28 if ph else 40)
            wd = t.text(x, by, label, "disp", size, TEXT)
            t.arrow(x + wd + (4 if ph else 9), by - .5, 6 if ph else 11, CYAN, 1.4 if ph else 2)
            t.save()

    def all(self):
        for part in (self.hero, self.strip, self.about, self.stack, self.projects_a, self.projects_b, self.closing):
            part()


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    pages = Page(False), Page(True)
    if "--activity" in sys.argv:
        fetch_activity()
        for p in pages:
            p.closing(only_activity=True)
    else:
        for p in pages:
            p.all()
