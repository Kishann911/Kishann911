"""The small animated drawings beside the stations.

Station art is drawn in a 170 x 112 frame, flagship art in a 280 x 250 frame.
Everything has to stay inside its frame at every moment of the animation.
"""


def _still(d, css):
    d.css.append(f"@media(prefers-reduced-motion:reduce){{{css}}}")


# ---------------------------------------------------------------- flagships, 280 x 250


def tree(d, face):
    """15 leaves, one for each shelf of cards. The errors and fixes are real cards."""
    ink, gold, red = d.c["ink"], d.c["J"], d.c["R"]
    half = ["M140 176L92 128V92", "M110 146H26", "M62 146L38 122V96", "M92 112L64 84V62",
            "M140 132L104 96V52", "M104 76L84 56V36", "M140 88L118 66V24"]
    d.add(f'<path d="M140 204V13" stroke="{ink}" stroke-width="6"/>')
    for flip in ("", ' transform="matrix(-1 0 0 1 280 0)"'):
        d.add(f'<path{flip} d="{"".join(half)}" stroke="{ink}" stroke-width="5" stroke-linejoin="round"/>')
    left = [(26, 146), (38, 96), (92, 92), (64, 62), (104, 52), (84, 36), (118, 24)]
    for x, y in left + [(280 - x, y) for x, y in left] + [(140, 13)]:
        d.add(f'<circle cx="{x}" cy="{y}" r="9" fill="{gold}" stroke="{d.c["paper"]}" stroke-width="2"/>')
    cards = [("npm error ERESOLVE", "Align the versions", "M140 204V176L92 128V112L64 84V62", (64, 62), 191),
             ("listen EADDRINUSE :::3000", "Stop the process holding the port", "M140 204V132L176 96V76L196 56V36", (196, 36), 191),
             ("ERR_MODULE_NOT_FOUND", "Add the file extension", "M140 204V176L170 146H254", (254, 146), 155)]
    for k, (error, fix, path, (x, y), length) in enumerate(cards):
        o = k * 33.33
        d.css.append(
            f"@keyframes e{k}{{0%,{o:.2f}%{{opacity:{int(k == 0)}}}{o + .5:.2f}%,{o + 14:.2f}%{{opacity:1}}{o + 14.5:.2f}%,100%{{opacity:0}}}}"
            f"@keyframes f{k}{{0%,{o + 14:.2f}%{{opacity:0}}{o + 14.5:.2f}%,{o + 32.8:.2f}%{{opacity:1}}{min(o + 33.3, 100):.2f}%,100%{{opacity:0}}}}"
            f"@keyframes p{k}{{0%,{o + 3:.2f}%{{stroke-dashoffset:24}}{o + 12:.2f}%,100%{{stroke-dashoffset:-{length + 4}}}}}"
            f"@keyframes r{k}{{0%,{o + 11.5:.2f}%{{opacity:0}}{o + 12.5:.2f}%,{o + 31:.2f}%{{opacity:1}}{o + 33:.2f}%,100%{{opacity:0}}}}"
            f".e{k}{{opacity:{int(k == 0)};animation:e{k} 12s infinite}}.f{k}{{opacity:0;animation:f{k} 12s infinite}}"
            f".p{k}{{animation:p{k} 12s infinite linear}}.r{k}{{opacity:0;animation:r{k} 12s infinite}}")
        d.add(f'<path class="p{k}" d="{path}" stroke="{gold}" stroke-width="5" stroke-dasharray="20 400" stroke-dashoffset="24"/>'
              f'<circle class="r{k}" cx="{x}" cy="{y}" r="13" fill="{gold}" stroke="{ink}" stroke-width="4"/>')
        d.add(f'<g class="e{k}"><rect x="2" y="206" width="276" height="40" fill="{d.c["paper"]}" stroke="{red}" stroke-width="4"/>')
        d.text(face, error, 140, 232, 17, red, "middle")
        d.add(f'</g><g class="f{k}"><rect x="2" y="206" width="276" height="40" fill="{gold}" stroke="{gold}" stroke-width="4"/>')
        d.text(face, fix, 140, 232, 17, d.c["on"]["J"], "middle")
        d.add("</g>")


def phone(d, face):
    """A model moves into the phone and answers with no internet. Sizes are the real downloads."""
    ink, me, ai = d.c["ink"], d.c["T"], d.c["K"]
    d.add(f'<rect x="157" y="3" width="118" height="244" rx="16" stroke="{ink}" stroke-width="5"/>'
          f'<path d="M171 23a11 11 0 0 1 15 0M174.5 27a6 6 0 0 1 8 0M171 32L186 16" stroke="{ink}" stroke-width="2.4"/>'
          f'<rect x="165" y="186" width="102" height="54" stroke="{d.c["faint"]}" stroke-width="2" stroke-dasharray="5 4"/>')
    d.text(face, "No internet", 192, 29, 12.5, ink)
    d.css.append("@keyframes slide{0%,8%{transform:none}20%,90%{transform:translate(164px,88px)}98%,100%{transform:none}}"
                 ".slide{animation:slide 10s infinite ease-in-out}")
    _still(d, ".slide{transform:translate(164px,88px)}")
    models = [("SmolLM2 135M", "101 MB", 18), ("Llama 3.2 1B", "770 MB", 98), ("Gemma 2 2B", "1.6 GB", 178)]
    for i, (name, size, y) in enumerate(models):
        if i == 1:
            d.add(f'<rect x="1" y="{y}" width="102" height="54" stroke="{d.c["faint"]}" stroke-width="2" stroke-dasharray="5 4"/>')
        fill, on = (ai, d.c["on"]["K"]) if i == 1 else (d.c["paper"], ink)
        d.add(f'<g{" class=slide".replace("slide", chr(34) + "slide" + chr(34)) if i == 1 else ""}>'
              f'<rect x="2" y="{y + 1}" width="100" height="52" fill="{fill}" stroke="{ai if i == 1 else ink}" stroke-width="3"/>')
        d.text(face, name, 11, y + 23, 12.5, on)
        d.text(face, size, 11, y + 41, 12.5, on)
        d.add("</g>")
    chat = [(205, 44, 58, 20, me), (169, 76, 86, 9, ai), (169, 91, 94, 9, ai), (169, 106, 60, 9, ai),
            (219, 127, 44, 20, me), (169, 159, 90, 9, ai)]
    for i, (x, y, w, h, fill) in enumerate(chat):
        a = 24 + i * 7
        d.css.append(f"@keyframes b{i}{{0%,{a}%{{opacity:0}}{a + 2}%,88%{{opacity:1}}92%,100%{{opacity:0}}}}.b{i}{{animation:b{i} 10s infinite}}")
        d.add(f'<rect class="b{i}" x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')


# ---------------------------------------------------------------- stations, 170 x 112


def leads(d, face):
    """Companies are scored one after another. Only the good fits are kept."""
    ink, hit = d.c["ink"], d.c["R"]
    d.css.append("@keyframes grow{0%{transform:scaleX(0)}10%,88%{transform:scaleX(1)}96%,100%{transform:scaleX(0)}}"
                 "@keyframes tick{0%,10%{opacity:0}14%,88%{opacity:1}92%,100%{opacity:0}}"
                 ".grow{transform-box:fill-box;transform-origin:left;animation:grow 9s infinite both}.tick{animation:tick 9s infinite both}")
    for i, score in enumerate((92, 38, 74, 22, 81)):
        y, good, delay = 10 + i * 23, score >= 70, f'style="animation-delay:{i * .7:.1f}s"'
        d.add(f'<circle cx="9" cy="{y}" r="6.5" stroke="{ink}" stroke-width="3"/>'
              f'<path d="M26 {y}h110" stroke="{d.c["faint"]}" stroke-width="9"/>'
              f'<rect class="grow" {delay} x="26" y="{y - 4.5}" width="{score * 1.1:g}" height="9" fill="{hit if good else d.c["soft"]}"/>')
        if good:
            d.add(f'<path class="tick" {delay} d="M148 {y}l6 6 11-13" stroke="{hit}" stroke-width="4"/>')


def outreach(d, face):
    """One message at a time, with a pause between, until a call is booked."""
    ink, go = d.c["ink"], d.c["P"]
    d.add(f'<path d="M14 78H132" stroke="{ink}" stroke-width="4"/>')
    for x in (14, 58, 102):
        d.add(f'<circle cx="{x}" cy="78" r="7" fill="{d.c["paper"]}" stroke="{ink}" stroke-width="3.5"/>')
    calendar = '<rect x="132" y="60" width="35" height="36" {}/><path d="M132 71h35M141 55v9M158 55v9" stroke="{}" stroke-width="4"/>'
    d.add(calendar.format(f'fill="{d.c["paper"]}" stroke="{ink}" stroke-width="4"', ink))
    d.css.append("@keyframes hop{0%,16%{transform:none}22%,38%{transform:translateX(44px)}44%,60%{transform:translateX(88px)}"
                 "66%,94%{transform:translateX(135.5px)}95%{opacity:1}97%{opacity:0;transform:translateX(135.5px)}98%{opacity:0;transform:none}100%{opacity:1}}"
                 "@keyframes won{0%,66%{opacity:0}69%,95%{opacity:1}98%,100%{opacity:0}}"
                 ".hop{animation:hop 9s infinite ease-in-out}.won{opacity:0;animation:won 9s infinite}")
    d.add(f'<g class="won"><rect x="132" y="60" width="35" height="36" fill="{go}" stroke="{ink}" stroke-width="4"/>'
          f'<path d="M132 71h35M141 55v9M158 55v9" stroke="{ink}" stroke-width="4"/>'
          f'<path d="M142 83l6 6 10-11" stroke="{d.c["on"]["P"]}" stroke-width="3.5"/></g>'
          f'<g class="hop"><rect x="1" y="24" width="26" height="19" fill="{go}"/>'
          f'<path d="M2 25.5l12 9 12-9" stroke="{d.c["on"]["P"]}" stroke-width="2.4"/></g>')


def ore(d, face):
    """A block model of the ground: a scan passes and the ore seam shows up."""
    seam = {0: "3", 1: "23", 2: "234", 3: "123", 4: "12", 5: "123", 6: "234", 7: "34", 8: "345", 9: "45"}
    d.css.append("@keyframes find{0%{opacity:0}4%,76%{opacity:1}84%,100%{opacity:0}}.find{animation:find 9s infinite both}"
                 "@keyframes scan{0%{transform:none}30%{transform:translateX(166px)}31%,100%{transform:translateX(166px);opacity:0}}"
                 ".scan{animation:scan 9s infinite linear}")
    _still(d, ".scan{opacity:0}")
    for col in range(10):
        plain = "".join(f"M{1 + col * 17} {5 + row * 17}h15v15h-15z" for row in range(6))
        found = "".join(f"M{1 + col * 17} {5 + int(row) * 17}h15v15h-15z" for row in seam[col])
        d.add(f'<path d="{plain}" fill="{d.c["faint"]}"/>'
              f'<path class="find" style="animation-delay:{.15 + col * .27:.2f}s" d="{found}" fill="{d.c["P"]}"/>')
    d.add(f'<path class="scan" d="M2 0V112" stroke="{d.c["ink"]}" stroke-width="3"/>')


def slabs(d, face):
    """New-regime slabs for FY 2025-26: 0, 5, 10, 15, 20, 25 and 30 percent."""
    d.css.append("@keyframes up{0%{opacity:0}4%,74%{opacity:1}82%,100%{opacity:0}}.u{animation:up 8s infinite both}")
    for i in range(7):
        x, h = i * 25, 5 + i * 13
        shape = f'x="{x}" y="{111 - h}" width="20" height="{h}"'
        d.add(f'<rect {shape} fill="{d.c["faint"]}"/>'
              f'<rect class="u" style="animation-delay:{i * .5}s" {shape} fill="{d.c["T"]}"/>')
    d.text(face, "0%", 10, 99, 13, d.c["ink"], "middle")
    d.text(face, "30%", 170, 20, 13, d.c["ink"], "end")


def sabotage(d, face):
    rows = [(0, 74), (16, 96), (32, 70), (32, 104), (16, 58), (0, 30)]
    for i, (x, w) in enumerate(rows):
        bar = f'<path d="M{x} {10 + i * 18}h{w}" stroke="{d.c["ink"]}" stroke-width="8"/>'
        d.add(f'<g class="fine">{bar}</g>' if i == 3 else bar)
    d.css.append("@keyframes fine{0%,28%{opacity:1}29%,74%{opacity:0}75%,100%{opacity:1}}"
                 "@keyframes cut{0%,28%{opacity:0}29%,74%{opacity:1}75%,100%{opacity:0}}"
                 "@keyframes spy{0%{transform:translate(34px,20px)}22%,34%{transform:none}52%,100%{transform:translate(34px,20px)}}"
                 "@keyframes dev{0%,48%{transform:translate(30px,-44px)}68%,80%{transform:none}100%{transform:translate(30px,-44px)}}"
                 ".fine{animation:fine 8s infinite}.cut{opacity:0;animation:cut 8s infinite}"
                 ".spy{animation:spy 8s infinite ease-in-out}.dev{animation:dev 8s infinite ease-in-out}")
    _still(d, ".spy{transform:translate(34px,20px)}.dev{transform:translate(30px,-44px)}")
    d.add(f'<path class="cut" d="M32 64h30M70 64h26M104 64h32" stroke="{d.c["R"]}" stroke-width="8"/>')
    arrow = "M0 0l5 19 5-7 8-2z"
    for who, x, y, fill in (("spy", 108, 66, "R"), ("dev", 120, 62, "T")):
        d.add(f'<g class="{who}"><path transform="translate({x} {y})" d="{arrow}" fill="{d.c[fill]}" '
              f'stroke="{d.c["paper"]}" stroke-width="2"/></g>')


def morph(d, face):
    ink, t = d.c["ink"], d.c["T"]
    d.add(f'<rect x="2" y="4" width="166" height="104" stroke="{ink}" stroke-width="4"/>'
          f'<path d="M4 106V94L34 82 62 94 104 80 166 98V106Z" fill="{d.c["faint"]}"/>'
          f'<rect x="20" y="20" width="130" height="50" stroke="{t}" stroke-width="2" stroke-dasharray="6 4"/>')
    for x, y in ((20, 20), (150, 20), (20, 70), (150, 70)):
        d.add(f'<rect x="{x - 4}" y="{y - 4}" width="8" height="8" fill="{d.c["paper"]}" stroke="{t}" stroke-width="2.4"/>')
    d.css.append("@keyframes wa{0%,45%{opacity:1}46%,95%{opacity:0}96%,100%{opacity:1}}"
                 "@keyframes wb{0%,45%{opacity:0}46%,95%{opacity:1}96%,100%{opacity:0}}"
                 ".wa{animation:wa 6s infinite}.wb{opacity:0;animation:wb 6s infinite}")
    for cls, word in (("wa", "HELLO"), ("wb", "HOLA")):
        d.add(f'<g class="{cls}">')
        d.text(face, word, 85, 56, 31, ink, "middle")
        d.add("</g>")


def calendar(d, face):
    """A second request for a taken slot is refused, then accepted in a free one."""
    ink, busy = d.c["ink"], {(0, 0), (1, 2), (3, 0), (0, 3), (4, 2), (3, 3)}
    for col in range(6):
        for row in range(4):
            fill = ink if (col, row) in busy else d.c["J"] if (col, row) == (2, 1) else d.c["paper"]
            d.add(f'<rect x="{2 + col * 28.4:g}" y="{3 + row * 27.5:g}" width="24" height="23" fill="{fill}" stroke="{ink}" stroke-width="3"/>')
    d.css.append("@keyframes ask{0%,8%{transform:none}24%{transform:translateX(-56.8px)}28%{transform:translateX(-50px)}"
                 "32%{transform:translateX(-56.8px)}36%{transform:translateX(-50px)}54%,100%{transform:none}}"
                 "@keyframes yes{0%,56%{opacity:0}60%,94%{opacity:1}98%,100%{opacity:0}}"
                 ".ask{animation:ask 7s infinite ease-in-out}.yes{opacity:0;animation:yes 7s infinite}")
    x, y = 2 + 5 * 28.4, 30.5
    d.add(f'<g class="ask"><rect x="{x:g}" y="{y}" width="24" height="23" fill="{d.c["paper"]}" stroke="{d.c["R"]}" stroke-width="3"/>'
          f'<path d="M{x + 7:g} {y + 6.5}l10 10m0-10l-10 10" stroke="{d.c["R"]}" stroke-width="3"/></g>'
          f'<g class="yes"><rect x="{x:g}" y="{y}" width="24" height="23" fill="{d.c["J"]}" stroke="{ink}" stroke-width="3"/>'
          f'<path d="M{x + 6:g} {y + 12}l4.5 4.5 8-9" stroke="{d.c["on"]["J"]}" stroke-width="3"/></g>')


ART = {"tree-of-knowledge": tree, "slm-studio": phone, "lead-automation": leads, "leadcom": outreach, "mantra": ore,
       "taxpilot": slabs, "codelafda": sabotage, "textmorph": morph, "bookfast": calendar}
