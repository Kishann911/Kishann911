"""Draws the transit map in the profile README.

    pip install fonttools
    python3 map/build.py

To add a project, add a Station to ROUTE (newest first) and run this again.
It redraws map/svg/ and rewrites the part of README.md between the map markers.
"""
from __future__ import annotations

import html
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
OUT = HERE / "svg"
USER = "https://github.com/Kishann911"

# ---------------------------------------------------------------- content

LINES = {  # letter: name, in track order from left to right
    "J": "JavaScript",
    "T": "TypeScript",
    "P": "Python",
    "I": "Infrastructure",
    "D": "Dart",
}


@dataclass
class Station:
    slug: str
    name: str
    lines: str
    date: str
    text: str
    stack: str
    repo: str


@dataclass
class Start:
    """The place where a line begins. Tracks below it no longer carry that line."""
    line: str
    text: str
    date: str
    query: str


ROUTE = [
    Station("tree-of-knowledge", "Tree of Knowledge", "JT", "Dec 2026",
            "A plugin that hands coding agents the known fix for the error they just hit. 1,059 cards, all local.",
            "TypeScript, Node.js, MCP", "tree-of-knowledge"),
    Station("parity", "Parity", "TP", "Oct 2026",
            "An atlas of the gender gap in Indian education, built from public records for 640 districts.",
            "Next.js, Tailwind CSS, Python", "Parity"),
    Station("flight-booking", "Flight Booking", "D", "Oct 2026",
            "Airline app case study: fare search, a 30-row seat map, check-in and a boarding pass.",
            "Flutter, Dart", "IndiGo_Flight_Booking_Case-115"),
    Station("mailsort", "MailSort", "P", "Oct 2026",
            "Sorts messages into six topics. 90.5% accuracy on 7,532 Usenet posts it had never seen.",
            "scikit-learn, Streamlit", "Email-Classification-AI-ML"),
    Station("taxpilot", "TaxPilot", "TP", "Sep 2026",
            "Indian income tax for AY 2026-27. AI reads the documents, plain tested code does the maths.",
            "Next.js, Python, Docker", "TaxPilot"),
    Start("D", "First Dart repository", "Aug 2026", "dart"),
    Station("aeromed", "AeroMed", "PI", "Jun 2026",
            "Kubernetes platform for a simulated air ambulance. Break a service and watch it recover.",
            "Kubernetes, Terraform, Jenkins, Prometheus", "AeroMed_DevOps_Platform"),
    Station("codelafda", "CodeLafda", "T", "Feb 2026",
            "A multiplayer bug hunt where one player is secretly sabotaging the code.",
            "Next.js, PartyKit, Monaco Editor", "CodeLafda"),
    Station("textmorph", "TextMorph", "TP", "Feb 2026",
            "Finds the text inside an image and replaces it without disturbing the picture around it.",
            "Next.js, OpenCV, Redis", "TextMorph"),
    Station("bookfast", "BookFast", "J", "Dec 2025",
            "Shared resource booking. The server refuses double bookings and everyone sees changes live.",
            "MongoDB, Express, React, Socket.IO", "BookFast"),
    Start("J", "First JavaScript repository", "Dec 2025", "javascript"),
    Start("T", "First TypeScript repository", "Oct 2025", "typescript"),
    Start("P", "First Python repository", "Jan 2025", "python"),
]
ENDS_AT_STATION = {"aeromed": "I"}  # the first infrastructure project is a station itself

NAME = "Kishan Ojha"
INTRO = ("Full-stack developer. Tech lead at Noesis Tech & Finance Consulting, "
         "studying computer science at ITM Skills University.")
KEY = ("Each line is something I build with, and each station is a project.",
       "Scroll down to go back in time. A line ends where I picked it up.")
ORIGIN = ("First repository", "Oct 2024")
EXITS = [("portfolio", "Portfolio"), ("email", "Email"), ("linkedin", "LinkedIn"),
         ("x", "X"), ("instagram", "Instagram")]

# ---------------------------------------------------------------- style

THEMES = {
    "light": dict(ink="#15140F", soft="#5C5B54", faint="#CFCDC4", paper="#FFFFFF",
                  J="#F5B700", T="#0B57E0", P="#008A52", I="#DB3A24", D="#7A3FC4",
                  on=dict(J="#15140F", T="#FFFFFF", P="#FFFFFF", I="#FFFFFF", D="#FFFFFF")),
    "dark": dict(ink="#F3F1E8", soft="#A9A79D", faint="#3C414A", paper="#0D1117",
                 J="#FFC629", T="#4F8FFF", P="#22B877", I="#FF6A4D", D="#B68AF2",
                 on=dict.fromkeys("JTPID", "#0D1117")),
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
    art: bool

    def x(self, line: str) -> float:
        return self.first + self.gap * list(LINES).index(line)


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


def tracks(d: Drawing, lay: Layout, height: float, running: str, ending: dict[str, float] = {}):
    for line in running:
        x, stop = lay.x(line), ending.get(line, height)
        d.add(f'<path d="M{x:g} 0V{stop:g}" stroke="{d.c[line]}" stroke-width="{lay.track}"/>')


def marker(d: Drawing, lay: Layout, lines: str, y: float):
    r, stroke = lay.track * .98, lay.track * .4
    left, right = lay.x(lines[0]), lay.x(lines[-1])
    d.add(f'<rect x="{left - r:g}" y="{y - r:g}" width="{right - left + 2 * r:g}" height="{2 * r:g}" '
          f'rx="{r:g}" fill="{d.c["paper"]}" stroke="{d.c["ink"]}" stroke-width="{stroke:g}"/>')


# ---------------------------------------------------------------- pictograms, 170 x 112


def art_tree(d):
    ink, gold = d.c["ink"], d.c["J"]
    d.add(f'<path d="M85 112V16M85 94L49 58V38M85 94L121 58V38M63 72H36L20 56M107 72H134L150 56'
          f'M85 68L67 50V24M85 68L103 50V24" stroke="{ink}" stroke-width="4" stroke-linejoin="round"/>')
    leaves = [(20, 56), (36, 72), (49, 56), (49, 36), (67, 42), (67, 22), (85, 34), (85, 12),
              (103, 22), (103, 42), (121, 36), (121, 56), (134, 72), (150, 56)]
    d.css.append("@keyframes lit{0%,4%{opacity:0}9%,80%{opacity:1}90%,100%{opacity:0}}.l{animation:lit 9s infinite both}")
    for i, (x, y) in enumerate(leaves):
        d.add(f'<circle cx="{x}" cy="{y}" r="6" fill="{d.c["paper"]}" stroke="{ink}" stroke-width="3"/>'
              f'<circle class="l" style="animation-delay:{i * .28:.2f}s" cx="{x}" cy="{y}" r="7.5" fill="{gold}"/>')


def art_parity(d):
    """640 dots. The coloured share is the literacy rate of men (top half) and women
    (bottom half) at each census, from Parity's data/processed/derived/national_trend.json."""
    census = {1951: (27.16, 8.86), 1961: (40.4, 15.35), 1971: (45.96, 21.97), 1981: (56.38, 29.76),
              1991: (64.13, 39.29), 2001: (75.26, 53.67), 2011: (82.14, 65.46)}
    step, half = 5.3, 53
    for key, fill in (("a", d.c["faint"]), ("b", d.c["T"]), ("c", d.c["P"])):
        d.add(f'<pattern id="{key}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
              f'<circle cx="2.65" cy="2.65" r="1.9" fill="{fill}"/></pattern>')
    d.add('<g transform="translate(0 10)">')
    d.add(f'<rect width="{32 * step:g}" height="{2 * half}" fill="url(#a)"/>')
    before = [0, 0]
    for k, (year, rates) in enumerate(census.items()):
        on, off = k * 11, k * 11 + 11
        if k:
            d.css.append(f"@keyframes c{k}{{0%,{on}%{{opacity:0}}{on + 2}%,96%{{opacity:1}}98%,100%{{opacity:0}}}}"
                         f".c{k}{{animation:c{k} 10s infinite}}")
        d.add(f'<g class="c{k}">')
        for n, rate in enumerate(rates):
            columns = round(rate / 100 * 32)
            d.add(f'<rect x="{before[n] * step:g}" y="{n * half}" width="{(columns - before[n]) * step:g}" '
                  f'height="{half}" fill="{d.c["paper"]}"/><rect x="{before[n] * step:g}" y="{n * half}" '
                  f'width="{(columns - before[n]) * step:g}" height="{half}" fill="url(#{"bc"[n]})"/>')
            before[n] = columns
        d.add("</g>")
        last = year == 2011
        start = f"0%,{on - .01:g}%{{opacity:0}}" if k else ""
        stop = f"{on}%,96%{{opacity:1}}98%,100%{{opacity:0}}" if last else f"{on}%,{off - .01:g}%{{opacity:1}}{off}%,100%{{opacity:0}}"
        d.css.append(f"@keyframes y{k}{{{start}{stop}}}.y{k}{{opacity:{int(last)};animation:y{k} 10s infinite}}")
        d.add(f'<g class="y{k}">')
        d.text(BOLD, str(year), 169, -9, 13, d.c["ink"], "end")
        d.add("</g>")
    w = d.text(BOLD, "Literate men", 0, -9, 13, d.c["T"])
    d.text(BOLD, "women", w + 6, -9, 13, d.c["P"])
    d.add("</g>")


def art_seats(d):  # 30 rows of six
    row_y = [24, 33, 42, 62, 71, 80]
    taken, free, hops = "", "", [(6, 1), (13, 4), (19, 0), (25, 3)]
    for r in range(30):
        for s, y in enumerate(row_y):
            seat = f"M{17 + r * 4.95:g} {y}h3.5v6h-3.5z"
            if (r * 7 + s * 11 + r * s) % 5 < 3 and (r, s) not in hops:
                taken += seat
            else:
                free += seat
    d.add(f'<path d="M170 12H34C14 12 2 34 2 55S14 98 34 98H170" stroke="{d.c["ink"]}" stroke-width="4"/>'
          f'<path d="{taken}" fill="{d.c["ink"]}"/><path d="{free}" fill="{d.c["faint"]}"/>')
    d.css.append("@keyframes hop{0%,24%{opacity:1}25%,100%{opacity:0}}.h{animation:hop 8s infinite both}"
                 "@media(prefers-reduced-motion:reduce){.h+.h{opacity:0}}")
    for i, (r, s) in enumerate(hops):
        x, y = 17 + r * 4.95 + 1.75, row_y[s] + 3
        d.add(f'<g class="h" style="animation-delay:{i * 2 - 8}s"><circle cx="{x:g}" cy="{y}" r="9" fill="{d.c["D"]}"/>'
              f'<path d="M{x - 4:g} {y}l3 3 5-6" stroke="{d.c["on"]["D"]}" stroke-width="2.4"/></g>')


def art_mail(d):
    ink = d.c["ink"]
    for i in range(6):
        d.add(f'<path d="M{3 + i * 28.6:g} 84v24h21v-24" stroke="{ink}" stroke-width="4"/>')
    for n, tray in enumerate((1, 4, 2, 5)):
        dx = 13.5 + tray * 28.6 - 85
        d.css.append(f"@keyframes m{n}{{0%{{transform:translate(0,0);opacity:0}}3%,7%{{transform:translate(0,0);opacity:1}}"
                     f"14%{{transform:translate({dx:g}px,0)}}21%{{transform:translate({dx:g}px,68px);opacity:1}}"
                     f"25%,100%{{transform:translate({dx:g}px,68px);opacity:0}}}}"
                     f".m{n}{{animation:m{n} 10s {n * 2.5}s infinite ease-in-out both}}")
        if n:
            d.css.append(f"@media(prefers-reduced-motion:reduce){{.m{n}{{opacity:0}}}}")
        d.add(f'<g class="m{n}"><rect x="75.5" y="18" width="19" height="14" fill="{d.c["P"]}"/>'
              f'<path d="M76 19l9 7 9-7" stroke="{d.c["on"]["P"]}" stroke-width="2"/></g>')
    d.add(f'<path d="M66 6h38" stroke="{ink}" stroke-width="4"/>')


def art_slabs(d):  # new-regime slabs for FY 2025-26: 0, 5, 10, 15, 20, 25, 30 percent
    d.css.append("@keyframes up{0%{opacity:0}4%,74%{opacity:1}82%,100%{opacity:0}}.u{animation:up 8s infinite both}")
    for i in range(7):
        x, h = i * 24.6, 5 + i * 13
        shape = f'x="{x:g}" y="{110 - h}" width="20" height="{h}"'
        d.add(f'<rect {shape} fill="{d.c["faint"]}"/><rect class="u" style="animation-delay:{i * .5}s" {shape} '
              f'fill="{d.c["P"] if i % 2 else d.c["T"]}"/>')
    d.text(BOLD, "0%", 10, 98, 13, d.c["ink"], "middle")
    d.text(BOLD, "30%", 157.6, 20, 13, d.c["ink"], "middle")


def art_pulse(d):  # six services, one of them failing and recovering
    beat, flat = "h8l4-11 7 21 5-10h8", "h32"
    d.css.append("@keyframes ok{0%,30%{opacity:1}34%,66%{opacity:0}70%,100%{opacity:1}}"
                 "@keyframes bad{0%,30%{opacity:0}34%,66%{opacity:1}70%,100%{opacity:0}}"
                 ".ok{animation:ok 7s infinite}.bad{opacity:0;animation:bad 7s infinite}")
    for i in range(6):
        x, y = 3 + (i % 3) * 58, 5 + (i // 3) * 56
        box = f'<rect x="{x}" y="{y}" width="48" height="46" {{}}/>'
        wave = f'<path d="M{x + 8} {y + 23}{{}}" stroke="{{}}" stroke-width="3" stroke-linejoin="round"/>'
        good = box.format(f'stroke="{d.c["ink"]}" stroke-width="4"') + wave.format(beat, d.c["P"])
        if i == 4:
            good = f'<g class="ok">{good}</g><g class="bad">' + box.format(
                f'fill="{d.c["I"]}" stroke="{d.c["I"]}" stroke-width="4"') + wave.format(flat, d.c["on"]["I"]) + "</g>"
        d.add(good)


def art_sabotage(d):
    rows = [(0, 74), (16, 96), (32, 70), (32, 104), (16, 58), (0, 30)]
    for i, (x, w) in enumerate(rows):
        bar = f'<path d="M{x} {10 + i * 18}h{w}" stroke="{d.c["ink"]}" stroke-width="8"/>'
        d.add(f'<g class="fine">{bar}</g>' if i == 3 else bar)
    d.css.append("@keyframes fine{0%,28%{opacity:1}29%,74%{opacity:0}75%,100%{opacity:1}}"
                 "@keyframes cut{0%,28%{opacity:0}29%,74%{opacity:1}75%,100%{opacity:0}}"
                 "@keyframes spy{0%{transform:translate(34px,22px)}22%,34%{transform:none}52%,100%{transform:translate(34px,22px)}}"
                 "@keyframes dev{0%,48%{transform:translate(30px,-44px)}68%,80%{transform:none}100%{transform:translate(30px,-44px)}}"
                 ".fine{animation:fine 8s infinite}.cut{opacity:0;animation:cut 8s infinite}"
                 ".spy{animation:spy 8s infinite ease-in-out}.dev{animation:dev 8s infinite ease-in-out}"
                 "@media(prefers-reduced-motion:reduce){.spy{transform:translate(34px,22px)}.dev{transform:translate(30px,-44px)}}")
    d.add(f'<path class="cut" d="M32 64h34M80 70h22M114 60h22" stroke="{d.c["I"]}" stroke-width="8"/>')
    arrow = "M0 0l5 19 5-7 8-2z"
    d.add(f'<g class="spy"><path transform="translate(108 66)" d="{arrow}" fill="{d.c["I"]}" stroke="{d.c["paper"]}" stroke-width="2"/></g>'
          f'<g class="dev"><path transform="translate(120 62)" d="{arrow}" fill="{d.c["T"]}" stroke="{d.c["paper"]}" stroke-width="2"/></g>')


def art_morph(d):
    ink, t = d.c["ink"], d.c["T"]
    d.add(f'<rect x="2" y="4" width="166" height="104" stroke="{ink}" stroke-width="4"/>'
          f'<path d="M4 106V92L34 78 62 92 104 74 166 98V106Z" fill="{d.c["faint"]}"/>'
          f'<rect x="20" y="22" width="130" height="50" stroke="{t}" stroke-width="2" stroke-dasharray="6 4"/>')
    for x, y in ((20, 22), (150, 22), (20, 72), (150, 72)):
        d.add(f'<rect x="{x - 4}" y="{y - 4}" width="8" height="8" fill="{d.c["paper"]}" stroke="{t}" stroke-width="2.4"/>')
    d.css.append("@keyframes wa{0%,42%{opacity:1}48%,92%{opacity:0}98%,100%{opacity:1}}"
                 "@keyframes wb{0%,42%{opacity:0}48%,92%{opacity:1}98%,100%{opacity:0}}"
                 ".wa{animation:wa 6s infinite}.wb{opacity:0;animation:wb 6s infinite}")
    for cls, word in (("wa", "HELLO"), ("wb", "HOLA")):
        d.add(f'<g class="{cls}">')
        d.text(HEAVY, word, 85, 61, 40, ink, "middle")
        d.add("</g>")


def art_calendar(d):
    ink = d.c["ink"]
    busy = {(0, 0), (1, 2), (3, 1), (0, 3), (4, 0)}
    for col in range(5):
        for row in range(4):
            x, y = 2 + col * 28, 4 + row * 27
            fill = ink if (col, row) in busy else d.c["J"] if (col, row) == (2, 1) else "none"
            d.add(f'<rect x="{x}" y="{y}" width="24" height="23" fill="{fill}" stroke="{ink}" stroke-width="3"/>')
    d.css.append("@keyframes no{0%,12%{transform:none}30%{transform:translateX(-50px)}35%{transform:translateX(-41px)}"
                 "39%{transform:translateX(-46px)}43%{transform:translateX(-42px)}62%,100%{transform:none}}"
                 ".no{animation:no 5s infinite ease-in-out}")
    d.add(f'<g class="no"><rect x="142" y="31" width="24" height="23" fill="{d.c["paper"]}" stroke="{d.c["I"]}" stroke-width="3"/>'
          f'<path d="M149 37.5l10 10m0-10l-10 10" stroke="{d.c["I"]}" stroke-width="3"/></g>')


ART = {"tree-of-knowledge": art_tree, "parity": art_parity, "flight-booking": art_seats, "mailsort": art_mail,
       "taxpilot": art_slabs, "aeromed": art_pulse, "codelafda": art_sabotage, "textmorph": art_morph,
       "bookfast": art_calendar}

# ---------------------------------------------------------------- strips


def hero(lay: Layout, theme: str, name: str):
    d, small = Drawing(lay.width, theme), not lay.art
    ink, soft = d.c["ink"], d.c["soft"]
    left = lay.first - lay.track / 2
    y = 0.0
    for row in NAME.split() if small else [NAME]:
        size = 118 if small else (lay.width - left - 8) / HEAVY.width(row, 1)
        y += size * (.84 if small else .78)
        d.text(HEAVY, row, left - size * .06, y, size, ink)
    size = 17 if small else 23
    y += size * 1.6
    for row in wrap(MEDIUM, INTRO, size, lay.width - left - 8):
        y += size * 1.34
        d.text(MEDIUM, row, left, y, size, ink)
    top = y + (40 if small else 52)
    n, bend = len(LINES), 30 if small else 40
    cx, cy = lay.x("D") + bend, top + (n - 1) * lay.gap + bend
    end_x, r = (252, 8.5) if small else (700, 12)
    key_size = 15 if small else 19
    rows = [r_ for k in KEY for r_ in wrap(MEDIUM, k, key_size, lay.width - lay.text_x - 6)]
    height = math.ceil(top + (n - 1) * lay.gap + 34 + key_size * 1.36 * len(rows) + (26 if small else 34))
    d.css.append("@keyframes go{to{stroke-dashoffset:var(--e)}}.go{animation:go var(--t) linear infinite}")
    for i, (line, label) in enumerate(LINES.items()):
        x, ty = lay.x(line), top + i * lay.gap
        rad = cx - x
        path = f"M{end_x} {ty:g}H{cx:g}A{rad:g} {rad:g} 0 0 0 {x:g} {cy:g}V{height}"
        length = end_x - cx + math.pi / 2 * rad + height - cy
        train = 40 if not small else 24
        d.add(f'<path d="{path}" stroke="{d.c[line]}" stroke-width="{lay.track}"/>'
              f'<path class="go" d="{path}" stroke="{d.c["paper"]}" stroke-width="{lay.track * .36:.1f}" stroke-linecap="round" '
              f'stroke-dasharray="{train} {length + train:.0f}" stroke-dashoffset="{train + 4}" '
              f'style="--e:{-length:.0f}px;--t:{[7, 5.5, 8, 6.5, 9][i]}s;animation-delay:{[0, 1.6, .7, 2.4, 1.1][i]}s"/>')
        d.bullet(line, end_x, ty, r)
        d.text(SEMI, label, end_x + r + (8 if small else 11), ty + r * .5, 15 if small else 20, ink)
    ky = top + (n - 1) * lay.gap + 30
    for row in rows:
        ky += key_size * 1.36
        d.text(MEDIUM, row, lay.text_x, ky, key_size, soft)
    d.save(name, height)


def station(s: Station, lay: Layout, theme: str, name: str, running: str):
    d = Drawing(lay.width, theme)
    limit = (672 if lay.art else lay.width - 4) - lay.text_x
    rows = wrap(MEDIUM, s.text, lay.body, limit)
    base = lay.name * .72 + (30 if lay.art else 20)
    y = base + lay.body * .45
    body_y = [y := y + lay.body * 1.32 for _ in rows]
    stack = wrap(MEDIUM, s.stack, lay.meta, limit - lay.meta * 5)
    meta_y = y + lay.meta * 1.95
    height = math.ceil(max(meta_y + lay.meta * 1.3 * (len(stack) - 1) + (34 if lay.art else 24), 176 if lay.art else 0))
    mid = base - lay.name * .35
    ends = ENDS_AT_STATION.get(s.slug, "")
    tracks(d, lay, height, running, {ends: mid} if ends else {})
    marker(d, lay, s.lines, mid)
    d.text(BOLD, s.name, lay.text_x, base, lay.name, d.c["ink"])
    for row, ry in zip(rows, body_y):
        d.text(MEDIUM, row, lay.text_x, ry, lay.body, d.c["ink"])
    w = d.text(BOLD, s.date, lay.text_x, meta_y, lay.meta, d.c["ink"])
    for i, row in enumerate(stack):
        d.text(MEDIUM, row, lay.text_x + w + lay.meta * .8, meta_y + i * lay.meta * 1.3, lay.meta, d.c["soft"])
    if lay.art:
        d.add(f'<g transform="translate(700 {(height - 112) / 2:g})">')
        ART[s.slug](d)
        d.add("</g>")
    d.save(name, height)


def start(s: Start, lay: Layout, theme: str, name: str, running: str):
    d = Drawing(lay.width, theme)
    height, r = (72, 12) if lay.art else (54, 8.5)
    mid = height / 2 - 4
    tracks(d, lay, height, running, {s.line: mid})
    if running == s.line:  # the oldest line hands over to the plain track to the origin
        d.add(f'<path d="M{lay.x(s.line):g} {mid}V{height}" stroke="{d.c["ink"]}" stroke-width="{lay.track * .34:.1f}"/>')
    d.bullet(s.line, lay.x(s.line), mid, r + 3)
    milestone(d, lay, s.text, s.date, mid)
    d.save(name, height)


def milestone(d, lay, text, date, mid):
    w = d.text(SEMI, text, lay.text_x, mid + lay.body * .36, lay.body, d.c["ink"])
    d.text(MEDIUM, date, lay.text_x + w + lay.body * .6, mid + lay.body * .36, lay.body, d.c["soft"])


def origin(lay: Layout, theme: str, name: str):
    d = Drawing(lay.width, theme)
    height, r = (96, 17) if lay.art else (70, 12)
    x, mid = lay.x("P"), height * .56
    d.add(f'<path d="M{x:g} 0V{mid:g}" stroke="{d.c["ink"]}" stroke-width="{lay.track * .34:.1f}"/>'
          f'<circle cx="{x:g}" cy="{mid:g}" r="{r}" fill="{d.c["ink"]}"/>'
          f'<circle cx="{x:g}" cy="{mid:g}" r="{r * .4:g}" fill="{d.c["paper"]}"/>')
    milestone(d, lay, *ORIGIN, mid)
    d.save(name, height)


def exits():
    for n, (slug, label) in enumerate(EXITS, 1):
        d = Drawing(160, "light")
        d.add(f'<rect width="160" height="56" fill="{d.c["J"]}"/><rect x="8" y="8" width="40" height="40" fill="{d.c["ink"]}"/>')
        d.text(BOLD, str(n), 28, 38, 28, d.c["J"], "middle")
        d.text(BOLD, label, 58, 35, 20, d.c["ink"])
        d.save(f"exit-{slug}", 56)


# ---------------------------------------------------------------- readme


def picture(slug: str, href: str, alt: str) -> str:
    p = f"map/svg/{slug}"
    return (f'<a href="{href}"><picture>'
            f'<source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="{p}-small-dark.svg">'
            f'<source media="(max-width: 600px)" srcset="{p}-small-light.svg">'
            f'<source media="(prefers-color-scheme: dark)" srcset="{p}-wide-dark.svg">'
            f'<img src="{p}-wide-light.svg" width="100%" align="top" alt="{html.escape(alt)}">'
            f'</picture></a>')


def main():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    parts = [picture("hero", "https://kishanojha.vercel.app/", f"{NAME}. {INTRO} {' '.join(KEY)} "
                     f"Lines: {', '.join(LINES.values())}.")]
    variants = [(lay, size, theme) for lay, size in ((WIDE, "wide"), (SMALL, "small")) for theme in THEMES]
    for lay, size, theme in variants:
        hero(lay, theme, f"hero-{size}-{theme}")
        origin(lay, theme, f"origin-{size}-{theme}")
    running = "".join(LINES)
    for stop in ROUTE:
        slug = stop.slug if isinstance(stop, Station) else f"start-{stop.query}"
        for lay, size, theme in variants:
            (station if isinstance(stop, Station) else start)(stop, lay, theme, f"{slug}-{size}-{theme}", running)
        if isinstance(stop, Station):
            running = running.replace(ENDS_AT_STATION.get(slug, "-"), "")
            on = " and ".join(LINES[x] for x in stop.lines)
            parts.append(picture(slug, f"{USER}/{stop.repo}", f"{stop.name}, {stop.date}. {stop.text} Built with {stop.stack}. On the {on} line{'s' * (len(stop.lines) > 1)}."))
        else:
            running = running.replace(stop.line, "")
            parts.append(picture(slug, f"{USER}?tab=repositories&amp;language={stop.query}", f"{stop.text}, {stop.date}. The {LINES[stop.line]} line starts here."))
    parts.append(picture("origin", f"{USER}?tab=repositories", f"{ORIGIN[0]}, {ORIGIN[1]}. The map starts here."))
    exits()
    readme = HERE.parent / "README.md"
    a, b = "<!-- map:start -->", "<!-- map:end -->"
    text = readme.read_text()
    head, rest = text.split(a, 1)
    readme.write_text(f"{head}{a}\n<p>{''.join(parts)}</p>\n{b}{rest.split(b, 1)[1]}")


if __name__ == "__main__":
    main()
