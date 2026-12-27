"""Draws the transit map in the profile README.

    pip install fonttools
    python3 map/build.py

To add a project, add a Station to ROUTE (newest first) and run this again.
The drawing beside a station lives in art.py, under the same slug.
It redraws map/svg/ and rewrites the marked parts of README.md.
"""
from __future__ import annotations

import html
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

from art import ART

HERE = Path(__file__).parent
OUT = HERE / "svg"
USER = "https://github.com/Kishann911"

# ---------------------------------------------------------------- content

LINES = {  # letter: name, in track order from left to right
    "J": "JavaScript",
    "T": "TypeScript",
    "K": "Kotlin",
    "P": "Python",
    "R": "Rust",
}


@dataclass
class Station:
    slug: str
    name: str
    lines: str
    date: str
    text: str
    stack: str
    href: str
    major: bool = False
    private: bool = False
    ends: str = ""  # a line whose first project this is, so its track stops here


@dataclass
class Start:
    """The place where a line begins. Tracks below it no longer carry that line."""
    line: str
    text: str
    date: str
    query: str


ROUTE = [  # newest first
    Station("tree-of-knowledge", "Tree of Knowledge", "JT", "Dec 2026",
            "A free plugin that hands coding agents the known fix for the error they just hit. 1,059 cards for "
            "Claude Code, Codex, Gemini CLI and Antigravity, all on your own machine.",
            "TypeScript, Node.js", f"{USER}/tree-of-knowledge", major=True),
    Station("lead-automation", "Lead Automation MCP", "R", "Dec 2026",
            "Finds young startups in funding news, SEC filings and hiring posts, checks the facts and scores each one. "
            "AI apps can call it as a tool.",
            "Rust, MCP", "#exits", private=True, ends="R"),
    Station("slm-studio", "SLM Studio", "TK", "Nov 2026",
            "An Android app that runs AI models on the phone itself. Chat, ask about a photo, subtitle a video or "
            "clean up a recording with the internet off.",
            "Kotlin, Swift, TypeScript, llama.cpp", "https://local-slm-marketplace.vercel.app/",
            major=True, private=True, ends="K"),
    Station("leadcom", "LeadCom", "P", "Oct 2026",
            "Email outreach you host yourself. One small service with its own database, paced sending and "
            "one-click unsubscribe.",
            "FastAPI, SQLite, Docker", "#exits", private=True),
    Station("taxpilot", "TaxPilot", "TP", "Sep 2026",
            "Indian income tax for AY 2026-27. Compares both regimes in the browser and shows how it got there.",
            "Next.js, Python, Docker", f"{USER}/TaxPilot"),
    Station("mantra", "MANTRA", "TP", "Sep 2026",
            "Smart India Hackathon entry. Forecasts shortfalls in manganese mining and suggests what to do about them.",
            "FastAPI, Next.js", "#exits", private=True),
    Station("codelafda", "CodeLafda", "T", "Feb 2026",
            "A multiplayer bug hunt where one player is secretly sabotaging the code.",
            "Next.js, PartyKit, Monaco Editor", f"{USER}/CodeLafda"),
    Station("textmorph", "TextMorph", "TP", "Feb 2026",
            "Finds the text inside an image and replaces it without disturbing the picture around it.",
            "Next.js, OpenCV, Redis", f"{USER}/TextMorph"),
    Station("bookfast", "BookFast", "J", "Dec 2025",
            "Shared resource booking. The server refuses double bookings and everyone sees changes live.",
            "MongoDB, Express, React, Socket.IO", f"{USER}/BookFast"),
    Start("J", "First JavaScript repository", "Dec 2025", "javascript"),
    Start("T", "First TypeScript repository", "Oct 2025", "typescript"),
    Start("P", "First Python repository", "Jan 2025", "python"),
]

SKILLS = [  # heading, colour, stops
    ("Languages", "T", "TypeScript, JavaScript, Python, Kotlin, Swift, Rust, Go, Dart, Java, C, C++, Solidity, Liquid, "
                       "Shell, HTML, CSS"),
    ("Frontend and mobile", "J", "React, Next.js, Angular, Vue.js, Flutter, Jetpack Compose, SwiftUI, Redux, "
                                 "Tailwind CSS, Sass, Bootstrap, Material UI, Framer Motion, GSAP, Three.js, WebGL, Vite, "
                                 "WordPress"),
    ("Backend and data", "P", "Node.js, Express, Django, FastAPI, Flask, REST APIs, GraphQL, gRPC, Socket.IO, MongoDB, "
                              "PostgreSQL, MySQL, SQLite, Redis, Firebase, Supabase"),
    ("AI and data science", "R", "MCP, llama.cpp, PyTorch, scikit-learn, OpenCV, pandas, NumPy, Matplotlib, Streamlit, "
                                 "Power BI"),
    ("Cloud and DevOps", "K", "Docker, Kubernetes, Terraform, Jenkins, GitHub Actions, Prometheus, Grafana, AWS, "
                              "Google Cloud, Cloudflare, Vercel, Netlify, Render"),
    ("Tools", "ink", "Git, GitHub, Figma, Canva, Postman, Puppeteer, Selenium, Playwright, npm, Visual Studio, n8n, "
                     "Notion, Arduino, OpenSea"),
]

DEPARTURES = [  # name, lines, what opens, its address, repository (None when it is private)
    ("Tree of Knowledge", "JT", "Website", "https://tree-of-knowledge.vercel.app/", f"{USER}/tree-of-knowledge"),
    ("SLM Studio", "TK", "Website", "https://local-slm-marketplace.vercel.app/", None),
    ("TaxPilot", "TP", "App", "https://taxpilot-eta.vercel.app", f"{USER}/TaxPilot"),
    ("CodeLafda", "T", "Game", "https://codelafda.vercel.app/", f"{USER}/CodeLafda"),
    ("BookFast", "J", "App", "https://book-fast.vercel.app/", f"{USER}/BookFast"),
    ("GitFlex", "T", "App", "https://git-flex-brown.vercel.app/", f"{USER}/GitFlex"),
]

NAME = "Kishan Ojha"
INTRO = "Full-stack developer. I build tools for AI agents, apps that run AI on your phone, and the web products around them."
KEY = ("Each line is a language, and each station is a project.",
       "Scroll down to go back in time. A line ends where I first used it.")
ORIGIN = ("First repository", "Oct 2024")
EXITS = [("portfolio", "Portfolio", "https://kishanojha.vercel.app/"),
         ("email", "Email", "mailto:kishanojha462@gmail.com"),
         ("linkedin", "LinkedIn", "https://www.linkedin.com/in/kishan-ojha-571876330/"),
         ("x", "X", "https://x.com/kishann911"),
         ("instagram", "Instagram", "https://instagram.com/_kishann911")]

# ---------------------------------------------------------------- style

THEMES = {
    "light": dict(ink="#15140F", soft="#5C5B54", faint="#CFCDC4", paper="#FFFFFF",
                  J="#F5B700", T="#0B57E0", P="#008A52", R="#DB3A24", K="#7A3FC4",
                  on=dict(J="#15140F", T="#FFFFFF", P="#FFFFFF", R="#FFFFFF", K="#FFFFFF")),
    "dark": dict(ink="#F3F1E8", soft="#A9A79D", faint="#3C414A", paper="#0D1117",
                 J="#FFC629", T="#4F8FFF", P="#22B877", R="#FF6A4D", K="#B68AF2",
                 on=dict.fromkeys("JTKPR", "#0D1117")),
}


@dataclass
class Layout:
    width: int
    first: float      # x of the leftmost track
    gap: float        # distance between tracks
    track: float      # track thickness
    text_x: float
    name: float       # type sizes
    body: float
    meta: float
    wide: bool

    def x(self, slot: int) -> float:
        return self.first + self.gap * slot


WIDE = Layout(880, 36, 28, 12, 200, 38, 19, 16, True)
SMALL = Layout(400, 14, 18, 8, 110, 27, 16, 13.5, False)

# ---------------------------------------------------------------- type


class Face:
    def __init__(self, weight: str):
        self.id = weight[0].lower() + str(len(weight))
        self.font = TTFont(HERE / "fonts" / f"Barlow-{weight}.ttf")
        self.cmap = self.font.getBestCmap()
        self.glyphs = self.font.getGlyphSet()
        self.upm = self.font["head"].unitsPerEm
        self.pairs = [st for lk in self.font["GPOS"].table.LookupList.Lookup
                      for st in (getattr(s, "ExtSubTable", s) for s in lk.SubTable)
                      if st.LookupType == 2] if "GPOS" in self.font else []

    @lru_cache(None)
    def kern(self, a: str, b: str) -> int:
        for st in self.pairs:
            if a not in st.Coverage.glyphs:
                continue
            if st.Format == 1:
                for rec in st.PairSet[st.Coverage.glyphs.index(a)].PairValueRecord:
                    if rec.SecondGlyph == b:
                        return getattr(rec.Value1, "XAdvance", 0) or 0
            else:
                rec = (st.Class1Record[st.ClassDef1.classDefs.get(a, 0)]
                       .Class2Record[st.ClassDef2.classDefs.get(b, 0)])
                value = getattr(rec.Value1, "XAdvance", 0) or 0
                if value:
                    return value
        return 0

    def place(self, text: str):
        x, prev = 0, None
        for ch in text:
            g = self.cmap[ord(ch)]
            x += self.kern(prev, g) if prev else 0
            yield g, x
            x += self.glyphs[g].width
            prev = g
        self.end = x

    def width(self, text: str, size: float) -> float:
        list(self.place(text))
        return self.end * size / self.upm

    def outline(self, glyph: str) -> str:
        pen = SVGPathPen(self.glyphs, ntos=lambda v: str(round(v)))
        self.glyphs[glyph].draw(pen)
        return pen.getCommands()


MEDIUM, SEMI, BOLD, HEAVY = map(Face, ("Medium", "SemiBold", "Bold", "ExtraBold"))


def wrap(face: Face, text: str, size: float, limit: float) -> list[str]:
    rows, row = [], ""
    for word in text.split():
        trial = f"{row} {word}".strip()
        if row and face.width(trial, size) > limit:
            rows.append(row)
            row = word
        else:
            row = trial
    return rows + [row]


# ---------------------------------------------------------------- drawing


class Drawing:
    def __init__(self, width: float, theme: str):
        self.w, self.c = width, THEMES[theme]
        self.defs, self.body, self.css = {}, [], []

    def add(self, markup: str):
        self.body.append(markup)

    def text(self, face, text, x, y, size, fill, anchor="start") -> float:
        width = face.width(text, size)
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        scale, uses = size / face.upm, []
        for glyph, gx in face.place(text):
            path = face.outline(glyph)
            if path:
                key = self.defs.setdefault((face.id, glyph), (f"g{len(self.defs)}", path))[0]
                uses.append(f'<use href="#{key}" x="{gx}"/>')
        self.add(f'<g fill="{fill}" transform="translate({x:.2f} {y:.2f}) '
                 f'scale({scale:.5f} {-scale:.5f})">{"".join(uses)}</g>')
        return width

    def bullet(self, line, x, y, r):
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{self.c[line]}"/>')
        self.text(BOLD, line, x, y + r * .5, r * 1.42, self.c["on"][line], "middle")

    def save(self, name: str, height: float):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in self.defs.values())
        css = "".join(self.css)
        if css:
            css = f"<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        (OUT / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w:g} {height:g}" '
            f'width="{self.w:g}" height="{height:g}" fill="none">{css}<defs>{defs}</defs>'
            f'{"".join(self.body)}</svg>\n')


def tracks(d: Drawing, lay: Layout, height: float, slots: dict, stop: float, after: dict):
    """Draws every running line. A line missing from `after` stops at `stop`; one with a new slot moves over."""
    for line, slot in slots.items():
        x = lay.x(slot)
        if line not in after:
            path = f"M{x:g} 0V{stop:g}"
        elif after[line] == slot:
            path = f"M{x:g} 0V{height:g}"
        else:
            to, a = lay.x(after[line]), stop + lay.track * 2.2
            b = a + lay.gap * 2.2
            path = f"M{x:g} 0V{a:g}C{x:g} {(a + b) / 2:g} {to:g} {(a + b) / 2:g} {to:g} {b:g}V{height:g}"
        d.add(f'<path d="{path}" stroke="{d.c[line]}" stroke-width="{lay.track}"/>')


def marker(d: Drawing, lay: Layout, slots: list, y: float):
    r, stroke = lay.track * .98, lay.track * .4
    left, right = lay.x(min(slots)), lay.x(max(slots))
    d.add(f'<rect x="{left - r:g}" y="{y - r:g}" width="{right - left + 2 * r:g}" height="{2 * r:g}" '
          f'rx="{r:g}" fill="{d.c["paper"]}" stroke="{d.c["ink"]}" stroke-width="{stroke:g}"/>')


def lock(d: Drawing, x: float, y: float, size: float) -> float:
    w, h = size * .66, size * .48
    d.add(f'<rect x="{x:.1f}" y="{y - h:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{d.c["ink"]}"/>'
          f'<path d="M{x + w * .2:.1f} {y - h:.1f}v{-size * .14:.1f}a{w * .3:.1f} {w * .3:.1f} 0 0 1 {w * .6:.1f} 0v{size * .14:.1f}" '
          f'stroke="{d.c["ink"]}" stroke-width="{size * .12:.1f}"/>')
    return w


# ---------------------------------------------------------------- strips


def hero(lay: Layout, theme: str, name: str):
    d, small = Drawing(lay.width, theme), not lay.wide
    ink, soft = d.c["ink"], d.c["soft"]
    left = lay.first - lay.track / 2
    y = 0.0
    for row in NAME.split() if small else [NAME]:
        size = 118 if small else (lay.width - left - 8) / HEAVY.width(row, 1)
        y += size * (.84 if small else .78)
        d.text(HEAVY, row, left - size * .06, y, size, ink)
    size = 17 if small else 23
    y += size * 1.6
    for row in wrap(MEDIUM, INTRO, size, lay.width - left - 20):
        y += size * 1.34
        d.text(MEDIUM, row, left, y, size, ink)
    top = y + (40 if small else 52)
    n, bend = len(LINES), 30 if small else 40
    cx, cy = lay.x(n - 1) + bend, top + (n - 1) * lay.gap + bend
    end_x, r = (268, 8.5) if small else (700, 12)
    key_size = 15 if small else 19
    rows = [r_ for k in KEY for r_ in wrap(MEDIUM, k, key_size, lay.width - lay.text_x - 6)]
    height = math.ceil(top + (n - 1) * lay.gap + 34 + key_size * 1.36 * len(rows) + (26 if small else 34))
    d.css.append("@keyframes go{to{stroke-dashoffset:var(--e)}}.go{animation:go var(--t) linear infinite}")
    for i, (line, label) in enumerate(LINES.items()):
        x, ty = lay.x(i), top + i * lay.gap
        rad = cx - x
        path = f"M{end_x} {ty:g}H{cx:g}A{rad:g} {rad:g} 0 0 0 {x:g} {cy:g}V{height}"
        length = end_x - cx + math.pi / 2 * rad + height - cy
        d.add(f'<path d="{path}" stroke="{d.c[line]}" stroke-width="{lay.track}"/>')
        train(d, path, length, lay.track, [7, 5.5, 8, 6.5, 9][i], [0, 1.6, .7, 2.4, 1.1][i])
        d.bullet(line, end_x, ty, r)
        d.text(SEMI, label, end_x + r + (8 if small else 11), ty + r * .5, 15 if small else 20, ink)
    ky = top + (n - 1) * lay.gap + 30
    for row in rows:
        ky += key_size * 1.36
        d.text(MEDIUM, row, lay.text_x, ky, key_size, soft)
    d.save(name, height)


def train(d: Drawing, path: str, length: float, track: float, seconds: float, delay: float):
    size = track * 3.2
    d.add(f'<path class="go" d="{path}" stroke="{d.c["paper"]}" stroke-width="{track * .36:.1f}" stroke-linecap="round" '
          f'stroke-dasharray="{size:g} {length + size:.0f}" stroke-dashoffset="{size + 4:g}" '
          f'style="--e:{-length:.0f}px;--t:{seconds}s;animation-delay:{delay}s"/>')


def station(s: Station, lay: Layout, theme: str, name: str, slots: dict, after: dict):
    d = Drawing(lay.width, theme)
    head, body = (lay.name * 1.5, lay.body * 1.1) if s.major else (lay.name, lay.body)
    limit = (560 if s.major else 672) - lay.text_x if lay.wide else lay.width - 8 - lay.text_x
    base = head * .72 + (30 if lay.wide else 20) * (1.3 if s.major else 1)
    mid = base - head * .35
    y = base
    words = []
    for i, row in enumerate(wrap(BOLD, s.name, head, limit)):
        y = base + i * head * .98
        words.append((BOLD, row, y, head))
    y += body * .45
    for row in wrap(MEDIUM, s.text, body, limit):
        y += body * 1.32
        words.append((MEDIUM, row, y, body))
    y += lay.meta * 1.95

    # date, lock and stack, flowing onto a new row when the line is full
    meta, x = [], 0.0
    items = [("date", s.date)] + ([("lock", "Private")] if s.private else [])
    stack = s.stack.split(", ")
    items += [("stack", w + ("," if i < len(stack) - 1 else "")) for i, w in enumerate(stack)]
    for i, (kind, word) in enumerate(items):
        face = MEDIUM if kind == "stack" else BOLD
        width = face.width(word, lay.meta) + (lay.meta * .95 if kind == "lock" else 0)
        if x and x + width > limit:
            x, y = 0.0, y + lay.meta * 1.4
        meta.append((kind, word, face, lay.text_x + x, y))
        gap = .3 if kind == "stack" else .85
        x += width + lay.meta * gap

    bottom = y + (34 if lay.wide else 24) * (1.3 if s.major else 1)
    if s.major:
        art = (592, None, 280, 250) if lay.wide else (lay.text_x, bottom - 8, 280, 250)
    else:
        art = (700, None, 170, 112) if lay.wide else None
    height = math.ceil(max(bottom, art[3] + 64) if lay.wide else bottom + (art[3] + 18 if art else 0))

    tracks(d, lay, height, slots, mid, after)
    marker(d, lay, [slots[line] for line in s.lines], mid)
    for face, row, ry, size in words:
        d.text(face, row, lay.text_x, ry, size, d.c["ink"])
    for kind, word, face, mx, my in meta:
        if kind == "lock":
            lock(d, mx, my, lay.meta)
            mx += lay.meta * .95
        d.text(face, word, mx, my, lay.meta, d.c["soft" if kind == "stack" else "ink"])
    if art:
        ax, ay, w, h = art
        d.add(f'<g data-frame="{w} {h}" transform="translate({ax} {ay if ay is not None else (height - h) / 2:g})">')
        ART[s.slug](d, BOLD)
        d.add("</g>")
    d.save(name, height)


def start(s: Start, lay: Layout, theme: str, name: str, slots: dict, after: dict):
    d = Drawing(lay.width, theme)
    height, r = (72, 12) if lay.wide else (54, 8.5)
    mid, x = height / 2 - 4, lay.x(slots[s.line])
    tracks(d, lay, height, slots, mid, after)
    if not after:  # the oldest line hands over to the plain track to the origin
        d.add(f'<path d="M{x:g} {mid}V{height}" stroke="{d.c["ink"]}" stroke-width="{lay.track * .34:.1f}"/>')
    d.bullet(s.line, x, mid, r + 3)
    milestone(d, lay, s.text, s.date, mid)
    d.save(name, height)


def milestone(d, lay, text, date, mid):
    w = d.text(SEMI, text, lay.text_x, mid + lay.body * .36, lay.body, d.c["ink"])
    d.text(MEDIUM, date, lay.text_x + w + lay.body * .6, mid + lay.body * .36, lay.body, d.c["soft"])


def origin(lay: Layout, theme: str, name: str, slot: int):
    d = Drawing(lay.width, theme)
    height, r = (96, 17) if lay.wide else (70, 12)
    x, mid = lay.x(slot), height * .56
    d.add(f'<path d="M{x:g} 0V{mid:g}" stroke="{d.c["ink"]}" stroke-width="{lay.track * .34:.1f}"/>'
          f'<circle cx="{x:g}" cy="{mid:g}" r="{r}" fill="{d.c["ink"]}"/>'
          f'<circle cx="{x:g}" cy="{mid:g}" r="{r * .4:g}" fill="{d.c["paper"]}"/>')
    milestone(d, lay, *ORIGIN, mid)
    d.save(name, height)


def skills(lay: Layout, theme: str, name: str):
    """Every skill is a stop. A line that runs out of room turns round and carries on below."""
    d = Drawing(lay.width, theme)
    d.css.append("@keyframes go{to{stroke-dashoffset:var(--e)}}.go{animation:go var(--t) linear infinite}")
    size, step, track, gap = (17, 56, 10, 24) if lay.wide else (15, 48, 8, 17)
    left, right = (lay.text_x if lay.wide else 6), lay.width - 8
    a, b = left + step / 2 + track, right - step / 2 - track  # the straight part, clear of the turns
    y = 14.0
    for index, (heading, colour, stops) in enumerate(SKILLS):
        if lay.wide:
            rows = wrap(BOLD, heading, 21, left - 44)
            for i, row in enumerate(rows):
                d.text(BOLD, row, lay.first - lay.track / 2, y + 7 + i * 25, 21, d.c["ink"])
        else:
            d.text(BOLD, heading, 12, y + 10, 19, d.c["ink"])
            y += 38
        lines, line, used = [], [], 0.0
        for stop in stops.split(", "):
            w = MEDIUM.width(stop, size)
            if line and used + gap + w > b - a:
                lines.append(line)
                line, used = [], 0.0
            used += w + (gap if line else 0)
            line.append((stop, w))
        lines.append(line)
        dots, path, length, pen = [], "", 0.0, 0.0
        for r, line in enumerate(lines):
            full = r < len(lines) - 1
            room = (b - a - sum(w for _, w in line)) / max(len(line) - 1, 1) if full else gap
            room, x, back = min(room, gap * 3), a, r % 2
            centres = []
            for stop, w in line:
                centres.append((stop, x + w / 2))
                x += w + room
            if back:
                centres = [(stop, a + b - x) for stop, x in centres]
            dots += [(stop, x, y) for stop, x in centres]
            if r == 0:
                path, pen = f"M{centres[0][1]:.1f} {y:g}", centres[0][1]
            stop_x = (a if back else b) if full else centres[-1][1]
            path += f"H{stop_x:.1f}"
            length += abs(stop_x - pen)
            pen = stop_x
            if full:
                path += f"A{step / 2:g} {step / 2:g} 0 0 {0 if back else 1} {pen:.1f} {y + step:g}"
                length += math.pi * step / 2
                y += step
        fill = d.c[colour]
        d.add(f'<path d="{path}" stroke="{fill}" stroke-width="{track}" stroke-linecap="round"/>')
        train(d, path, length, track, round(length / 95, 1), round(index * .8, 1))
        for stop, x, dy in dots:
            d.add(f'<circle cx="{x:.1f}" cy="{dy:g}" r="{track * .72:.1f}" fill="{d.c["paper"]}" stroke="{d.c["ink"]}" stroke-width="{track * .32:.1f}"/>')
            d.text(MEDIUM, stop, x, dy + track * .8 + size * 1.02, size, d.c["ink"], "middle")
        y += step + (22 if lay.wide else 20)
    d.save(name, math.ceil(y - 26))


def exits():
    """Contact tiles. Five of them always share one row, so the phone version stacks number over label."""
    for n, (slug, label, _) in enumerate(EXITS, 1):
        for size in ("wide", "small"):
            d = Drawing(176 if size == "wide" else 80, "light")
            ink, sign = d.c["ink"], d.c["J"]
            if size == "wide":
                d.add(f'<rect x="3" width="170" height="60" fill="{sign}"/><rect x="11" y="8" width="44" height="44" fill="{ink}"/>')
                d.text(BOLD, str(n), 33, 40, 30, sign, "middle")
                d.text(BOLD, label, 66, 37, 21, ink)
            else:
                d.add(f'<rect x="2" width="76" height="84" fill="{sign}"/><rect x="22" y="9" width="36" height="36" fill="{ink}"/>')
                d.text(BOLD, str(n), 40, 35.5, 25, sign, "middle")
                d.text(BOLD, label, 40, 67, 15, ink, "middle")
            d.save(f"exit-{slug}-{size}", 60 if size == "wide" else 84)


# ---------------------------------------------------------------- departure board

BOARD = dict(panel="#1B1C20", flap="#2C2E35", fold="#3B3E47", text="#F7F4EA", soft="#A9A79D")
FLIPS, PERIOD, FLIP = 5, 10, .9  # letters shown before the right one, seconds per loop, length of a flip in percent


def flaps(d: Drawing, text: str, cells: int, x: float, cy: float, w: float, h: float, size: float,
          fill: str, delay: int):
    """A run of split flaps. Each letter drops through a few others and lands on the right one."""
    scale, tall = size / SEMI.upm, h / (size / SEMI.upm)
    text = text.upper().ljust(cells)
    if not any(".strip" in rule for rule in d.css):
        drops = "".join(f"{k * FLIP:.2f}%{{transform:translateY({-(FLIPS - k) * tall:.0f}px)}}" for k in range(FLIPS))
        falls = "".join(f"{k * FLIP:.2f}%{{opacity:1;transform:none}}{(k + 1) * FLIP - .01:.2f}%{{opacity:1;transform:scaleY(-1)}}"
                        for k in range(FLIPS))
        d.css.append(f"@keyframes strip{{{drops}{FLIPS * FLIP:.2f}%,100%{{transform:none}}}}"
                     f"@keyframes fall{{{falls}{FLIPS * FLIP:.2f}%,100%{{opacity:0;transform:none}}}}"
                     f".strip{{animation:strip {PERIOD}s infinite step-end}}.fall{{opacity:0;animation:fall {PERIOD}s infinite linear}}")
    clip = f"c{len(d.body)}"
    d.add(f'<clipPath id="{clip}"><rect x="{x:g}" y="{cy - h / 2:g}" width="{cells * w:g}" height="{h:g}"/></clipPath>')
    d.add("".join(f'<rect x="{x + i * w + 1:g}" y="{cy - h / 2:g}" width="{w - 2:g}" height="{h:g}" rx="2" fill="{BOARD["flap"]}"/>'
                  for i in range(cells)))
    letters, falling = [], []
    for i, ch in enumerate(text):
        if ch == " ":
            continue
        cx, at = x + (i + .5) * w, f'style="animation-delay:{delay + i * 55}ms"'
        reel = ch + "".join("ETAOINSRHLDCUMFPGWYBVK"[(ord(ch) * 7 + i * 5 + k * 11) % 22] for k in range(FLIPS))
        uses = []
        for k, c in enumerate(reel):
            glyph = SEMI.cmap[ord(c)]
            key = d.defs.setdefault((SEMI.id, glyph), (f"g{len(d.defs)}", SEMI.outline(glyph)))[0]
            uses.append(f'<use href="#{key}" x="{-SEMI.glyphs[glyph].width / 2:.0f}" y="{k * tall - 350:.0f}"/>')
        letters.append(f'<g transform="translate({cx:g} {cy:g}) scale({scale:.5f} {-scale:.5f})"><g class="strip" {at}>{"".join(uses)}</g></g>')
        falling.append(f'<g transform="translate({cx:g} {cy:g})"><rect class="fall" {at} x="{1 - w / 2:g}" y="{-h / 2:g}" '
                       f'width="{w - 2:g}" height="{h / 2:g}" fill="{BOARD["fold"]}"/></g>')
    d.add(f'<g data-clip="{clip}" clip-path="url(#{clip})" fill="{fill}">{"".join(letters)}{"".join(falling)}</g>')
    d.add(f'<path d="M{x:g} {cy:g}h{cells * w:g}" stroke="{BOARD["panel"]}" stroke-width="{h * .028:.2f}"/>')


def board():
    """The departure board. It is a black sign in both themes, so there is no light or dark version.
    Every row is two pictures side by side, 80 and 20 percent wide, because a picture can carry only one link.
    Each picture is a separate slat with a clear edge, so browser rounding can never show as a hairline."""
    c, yellow = THEMES["dark"], THEMES["dark"]["J"]

    def panel(width, height, left=0, right=0):
        d = Drawing(width, "dark")
        d.add(f'<rect x="{left}" width="{width - left - right}" height="{height - 4}" fill="{BOARD["panel"]}"/>')
        return d

    for size in ("wide", "small"):
        wide = size == "wide"
        full, left, right = (880, 704, 176) if wide else (400, 320, 80)
        d = panel(full, 44 if wide else 38)
        labels = ((74, "Project"), (504, "Open it"), (716, "Code")) if wide else ((13, "Project"), (325, "Code"))
        for x, label in labels:
            d.text(SEMI, label, x, 26 if wide else 22, 17 if wide else 15, BOARD["soft"])
        d.save(f"board-head-{size}", 44 if wide else 38)

        for n, (name, lines, kind, _, repo) in enumerate(DEPARTURES):
            slug, wait, height = name.lower().replace(" ", "-"), 300 + n * 170, 58 if wide else 78
            go, code = panel(left, height, right=2), panel(right, height, left=2)
            if wide:
                for i, line in enumerate(lines):
                    go.bullet(line, (38 if len(lines) == 1 else 26) + i * 25, 27, 11)
                flaps(go, name, 17, 72, 27, 24.6, 40, 25, BOARD["text"], wait)
                flaps(go, kind, 7, 502, 27, 24.6, 40, 25, yellow, wait + 17 * 55)
                go.add(f'<path d="M680 32l11-11M682 21h9v9" stroke="{yellow}" stroke-width="2.6"/>')
                flaps(code, "Code" if repo else "Private", 7, 10, 27, 22.6, 40, 23,
                      BOARD["text"] if repo else BOARD["soft"], wait + 24 * 55)
            else:
                flaps(go, name, 17, 11, 21, 17.4, 30, 17, BOARD["text"], wait)
                flaps(go, kind, 7, 11, 55, 14.4, 24, 13.8, yellow, wait + 500)
                go.add(f'<path d="M121 59l9-9M122.500 50h7.500v7.500" stroke="{yellow}" stroke-width="2.2"/>'.replace(".500", ".5"))
                for i, line in enumerate(reversed(lines)):
                    go.bullet(line, 296 - i * 22, 55, 9.5)
                code.add(f'<rect x="8" y="6" width="64" height="62" rx="2" fill="{BOARD["flap"]}"/>')
                if repo:
                    code.add(f'<path d="M31 20l-9 9 9 9M49 20l9 9-9 9M43 17l-6 24" stroke="{BOARD["text"]}" stroke-width="3"/>')
                else:
                    code.add(f'<rect x="30" y="27" width="20" height="15" fill="{BOARD["soft"]}"/>'
                             f'<path d="M34 27v-4a6 6 0 0 1 12 0v4" stroke="{BOARD["soft"]}" stroke-width="3"/>')
                code.text(SEMI, "Code" if repo else "Private", 40, 60, 14, BOARD["text"] if repo else BOARD["soft"], "middle")
            go.save(f"board-{slug}-go-{size}", height)
            code.save(f"board-{slug}-code-{size}", height)


# ---------------------------------------------------------------- readme


def picture(slug: str, href: str, alt: str) -> str:
    p = f"map/svg/{slug}"
    return (f'<a href="{href}"><picture>'
            f'<source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="{p}-small-dark.svg">'
            f'<source media="(max-width: 600px)" srcset="{p}-small-light.svg">'
            f'<source media="(prefers-color-scheme: dark)" srcset="{p}-wide-dark.svg">'
            f'<img src="{p}-wide-light.svg" width="100%" align="top" alt="{html.escape(alt)}">'
            f'</picture></a>')


def exit_tile(n: int, slug: str, label: str, href: str) -> str:
    p = f"map/svg/exit-{slug}"
    return (f'<a href="{href}"><picture><source media="(max-width: 600px)" srcset="{p}-small.svg">'
            f'<img src="{p}-wide.svg" width="19.9%" align="top" alt="Exit {n}: {label}"></picture></a>')


def board_picture(file: str, width: int, href: str, alt: str) -> str:
    p = f"map/svg/board-{file}"
    return (f'<a href="{href}"><picture><source media="(max-width: 600px)" srcset="{p}-small.svg">'
            f'<img src="{p}-wide.svg" width="{width}%" align="top" alt="{html.escape(alt)}"></picture></a>')


def board_rows() -> str:
    parts = [board_picture("head", 100, "#departures", "Departure board: projects you can open now")]
    for name, _, kind, href, repo in DEPARTURES:
        slug = name.lower().replace(" ", "-")
        parts.append(board_picture(f"{slug}-go", 80, href, f"{name}: open the {kind.lower()}"))
        parts.append(board_picture(f"{slug}-code", 20, repo or "#exits",
                                   f"{name}: code on GitHub" if repo else f"{name}: the code is private"))
    return "".join(parts)


def fill(readme: str, block: str, content: str) -> str:
    a, b = f"<!-- {block}:start -->", f"<!-- {block}:end -->"
    head, rest = readme.split(a, 1)
    return f"{head}{a}\n<p>{content}</p>\n{b}{rest.split(b, 1)[1]}"


def main():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    variants = [(lay, f"{size}-{theme}", theme) for lay, size in ((WIDE, "wide"), (SMALL, "small")) for theme in THEMES]
    for lay, tag, theme in variants:
        hero(lay, theme, f"hero-{tag}")
        skills(lay, theme, f"skills-{tag}")
    parts = [picture("hero", "https://kishanojha.vercel.app/",
                     f"{NAME}. {INTRO} {' '.join(KEY)} Lines: {', '.join(LINES.values())}.")]
    slots = {line: i for i, line in enumerate(LINES)}
    for stop in ROUTE:
        if isinstance(stop, Station):
            after = {line: slot for line, slot in slots.items() if line not in stop.ends}
            if stop.ends:  # close the gap the finished line leaves
                after = {line: i for i, line in enumerate(after)}
            slug, href = stop.slug, stop.href
            alt = (f"{stop.name}, {stop.date}. {stop.text} Built with {stop.stack}. "
                   f"{'Private repository. ' if stop.private else ''}On the "
                   f"{' and '.join(LINES[x] for x in stop.lines)} line{'s' * (len(stop.lines) > 1)}.")
        else:
            after = {line: slot for line, slot in slots.items() if line != stop.line}
            slug, href = f"start-{stop.query}", f"{USER}?tab=repositories&amp;language={stop.query}"
            alt = f"{stop.text}, {stop.date}. The {LINES[stop.line]} line starts here."
        for lay, tag, theme in variants:
            (station if isinstance(stop, Station) else start)(stop, lay, theme, f"{slug}-{tag}", slots, after)
        parts.append(picture(slug, href, alt))
        last, slots = slots, after
    for lay, tag, theme in variants:
        origin(lay, theme, f"origin-{tag}", max(last.values()))
    parts.append(picture("origin", f"{USER}?tab=repositories", f"{ORIGIN[0]}, {ORIGIN[1]}. The map starts here."))
    exits()
    board()

    path = HERE.parent / "README.md"
    text = fill(path.read_text(), "map", "".join(parts))
    text = fill(text, "skills", picture("skills", "#skills", " ".join(f"{h}: {s}." for h, _, s in SKILLS)))
    text = fill(text, "departures", board_rows())
    text = fill(text, "exits", "".join(exit_tile(n, *e) for n, e in enumerate(EXITS, 1)))
    path.write_text(text)


if __name__ == "__main__":
    main()
