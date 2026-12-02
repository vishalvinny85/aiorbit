"""Generate desktop (horizontal) and mobile (vertical) SVGs of Diagram A, transparent background."""
import sys
from html import escape
from PIL import ImageFont

FD = "/usr/share/fonts/opentype/inter/"
FILES = {400: "Inter-Regular.otf", 500: "Inter-Medium.otf", 600: "Inter-SemiBold.otf",
         700: "Inter-Bold.otf", 800: "Inter-ExtraBold.otf"}
_cache = {}


def tw(text, size, weight=400, ls=0.0):
    key = (size, weight)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(FD + FILES[weight], size=size * 8)
    return _cache[key].getlength(text) / 8 + ls * len(text)


def wrap(text, size, weight, maxw):
    out = []
    for para in text.split("\n"):
        words, line = para.split(" "), ""
        for w in words:
            cand = (line + " " + w).strip()
            if line and tw(cand, size, weight) > maxw:
                out.append(line)
                line = w
            else:
                line = cand
        out.append(line)
    return out


def base(top, lh, fs):
    """Baseline for a line box of height lh starting at top (Inter metrics)."""
    return top + (lh - 1.21 * fs) / 2 + 0.97 * fs


INK, MUTED, LINE, WIRE = "#0f172a", "#5b6478", "#e3e8f0", "#334155"
COL = {"blue": ("#2563eb", "#eaf1ff"), "orange": ("#f97316", "#fff1e6"),
       "purple": ("#7c3aed", "#f1ebff"), "teal": ("#0d9488", "#e3f6f3")}
FONT = "Inter, 'Segoe UI', system-ui, -apple-system, sans-serif"

ICONS = {
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "agents": '<circle cx="12" cy="5" r="2.5"/><circle cx="5" cy="18" r="2.5"/><circle cx="19" cy="18" r="2.5"/><path d="M12 7.5v4M12 11.5L6.5 16M12 11.5l5.5 4.5"/>',
    "doc": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 14l2 2 4-4"/>',
    "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/><path d="M9 10.5v2.5M14 10.5v2.5"/>',
    "thumb": '<path d="M7 10v11H4V10z"/><path d="M7 10l4-7a2 2 0 0 1 3 2l-1 5h6a2 2 0 0 1 2 2.3l-1.3 7A2 2 0 0 1 17.7 21H7"/>',
    "filter": '<path d="M3 4h18l-7 9v6l-4 2v-8z"/>',
    "book": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/>',
    "ticket": '<path d="M3 9V7a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v2a3 3 0 0 0 0 6v2a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-2a3 3 0 0 0 0-6z"/><path d="M13 5v2M13 11v2M13 17v2"/>',
    "bulb": '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',
    "db": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    "layers": '<path d="M12 2l10 5-10 5L2 7z"/><path d="M2 12l10 5 10-5"/><path d="M2 17l10 5 10-5"/>',
}

# ---- content (unchanged from the original diagram) ----
STEPS = {
    "c1": dict(color="blue", icon="user", num="1", title="Dealer / vendor",
               body=[("p", "web app · Entra ID sign-in\nrole-based access (RBAC)")]),
    "c2": dict(color="orange", icon="shield", num="2", title="Scope gate",
               body=[("p", "declines out-of-scope questions up front")]),
    "c3": dict(color="purple", icon="agents", num="3", title="Foundry Agent Service", chip_top="GPT-5.4",
               body=[("p", "3 agents: answer · modern · SME")]),
    "c5": dict(color="orange", icon="doc", num="5", title="Grounded answer",
               body=[("p", "retrieved content only;\n'no results' beats a guess")]),
    "c6": dict(color="teal", icon="chat", num="6", title="Cited response",
               body=[("p", "inline source citations\nsanitised (DOMPurify)")]),
    "c7": dict(color="teal", icon="thumb", num="7", title="Feedback",
               body=[("p", "thumbs up / down\nstored in Azure SQL")]),
    "f": dict(color="blue", icon="filter", title="Scope filters",
              body=[("p", "series · brand · region · source\nsaved 1-click presets")]),
    "q": dict(color="teal", icon="db", title="Azure SQL",
              body=[("p", "conversations · preferences\nfeedback · ingestion jobs"),
                    ("chip", "Managed Identity, no SQL password")]),
    "m": dict(color="blue", icon="book", title="Manuals corpus",
              body=[("stat", "142", "truck series"), ("stat", "14,695", "PDF manuals")]),
    "t": dict(color="blue", icon="ticket", title="Support tickets",
              body=[("stat", "453,958", "cases"), ("sub", "resolution history")]),
    "k": dict(color="blue", icon="bulb", title="KB / FAQ",
              body=[("stat", "5,693", "articles"), ("sub", "FAQ fast-match")]),
}
SEARCH_TITLE = "Step 4 · Azure AI Search"
SEARCH_SUB = "— hybrid (vector + keyword) retrieval with semantic reranking"
PLAT_TITLE = "Platform, per environment (1 codebase, 6 environments across the Evoke demo and client tenants)"
PLAT_PILLS = ["App Service (React 18 + Vite · Python 3.12 FastAPI)", "Azure OpenAI", "AI Search",
              "Document Intelligence", "Key Vault", "Application Insights", "Azure Pipelines"]


class SVG:
    def __init__(self):
        self.parts, self.n = [], 0

    def add(self, s):
        self.parts.append(s)

    def uid(self):
        self.n += 1
        return f"k{self.n}"

    def text(self, x, y, s, size, weight=400, fill=INK, anchor="start", ls=None):
        extra = f' letter-spacing="{ls}"' if ls else ""
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
                 f'text-anchor="{anchor}"{extra}>{escape(s)}</text>')

    def icon(self, name, x, y, size, stroke, sw=2):
        sc = size / 24
        self.add(f'<g transform="translate({x:.1f},{y:.1f}) scale({sc:.4f})" fill="none" stroke="{stroke}" '
                 f'stroke-width="{sw / sc * sc:.2f}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')

    def num(self, cx, cy, n, c, t, r=15, ring=4):
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + ring}" fill="{t}"/>'
                 f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{c}"/>')
        fs = 14 if r >= 15 else 12
        self.text(cx, cy + fs * 0.36, n, fs, 800, "#fff", "middle")

    def chip(self, x, y, s, c, t, fs=11):
        w = tw(s, fs, 700) + 18
        h = fs * 1.21 + 6
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h / 2:.1f}" fill="{t}"/>')
        self.text(x + 9, base(y + 3, fs * 1.21, fs), s, fs, 700, c)
        return w, h

    def label(self, x, y, s, align, fs=12):
        """Pill label; x is the right edge (align='end') or left edge (align='start'); y is vertical centre."""
        w, h = tw(s, fs, 600) + 22, fs * 1.21 + 10
        lx = x - w if align == "end" else x
        self.add(f'<rect x="{lx:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h / 2:.1f}" '
                 f'fill="#fff" stroke="{LINE}" filter="url(#lsh)"/>')
        self.text(lx + 11, base(y - h / 2 + 5, fs * 1.21, fs), s, fs, 600, MUTED)


def card_layout(spec, w, padx=20, pady=18, h3=18):
    """Return (height, draw_fn(svg, x, y, h))."""
    inner = w - 2 * padx
    title_lines = wrap(spec["title"], h3, 700, inner)
    y = pady + 40 + 12 + len(title_lines) * h3 * 1.25 + 6
    blocks = []
    for b in spec["body"]:
        if b[0] == "p":
            lines = wrap(b[1], 13, 400, inner)
            blocks.append(("p", lines, y))
            y += len(lines) * 19.5
        elif b[0] == "stat":
            y += 4
            blocks.append(("stat", b, y))
            y += 22 * 1.21
        elif b[0] == "sub":
            y += 2
            blocks.append(("sub", b[1], y))
            y += 13 * 1.21
        elif b[0] == "chip":
            y += 8
            cl = wrap(b[1], 11, 700, inner - 18)
            blocks.append(("chip", cl, y))
            y += len(cl) * 13.5 + 6
    height = y + pady
    c, t = COL[spec["color"]]

    def draw(svg, x, y0, h):
        cid = svg.uid()
        svg.add(f'<clipPath id="{cid}"><rect x="{x:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" rx="18"/></clipPath>')
        svg.add(f'<rect x="{x:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" rx="18" fill="#fff" stroke="{LINE}" filter="url(#sh)"/>')
        svg.add(f'<rect x="{x:.1f}" y="{y0:.1f}" width="{w:.1f}" height="4" fill="{c}" clip-path="url(#{cid})"/>')
        ix, iy = x + padx, y0 + pady
        svg.add(f'<rect x="{ix:.1f}" y="{iy:.1f}" width="40" height="40" rx="12" fill="{t}"/>')
        svg.icon(spec["icon"], ix + 9, iy + 9, 22, c)
        if "num" in spec:
            ncx = x + w - padx - 15
            svg.num(ncx, iy + 20, spec["num"], c, t)
            if "chip_top" in spec:
                cw = tw(spec["chip_top"], 11, 700) + 18
                svg.chip(ncx - 15 - 10 - cw, iy + 20 - (11 * 1.21 + 6) / 2, spec["chip_top"], c, t)
        ty = y0 + pady + 52
        for i, ln in enumerate(title_lines):
            svg.text(x + padx, base(ty + i * h3 * 1.25, h3 * 1.25, h3), ln, h3, 700, INK)
        for kind, data, by in blocks:
            by += y0
            if kind == "p":
                for i, ln in enumerate(data):
                    svg.text(x + padx, base(by + i * 19.5, 19.5, 13), ln, 13, 400, MUTED)
            elif kind == "stat":
                bl = base(by, 22 * 1.21, 22)
                svg.text(x + padx, bl, data[1], 22, 800, INK)
                svg.text(x + padx + tw(data[1], 22, 800) + 8, bl, data[2], 13, 400, MUTED)
            elif kind == "sub":
                svg.text(x + padx, base(by, 13 * 1.21, 13), data, 13, 400, MUTED)
            elif kind == "chip":
                if len(data) == 1:
                    svg.chip(x + padx, by, data[0], c, t)
                else:
                    cw2 = max(tw(l, 11, 700) for l in data) + 18
                    svg.add(f'<rect x="{x + padx:.1f}" y="{by:.1f}" width="{cw2:.1f}" height="{len(data) * 13.5 + 6:.1f}" rx="9" fill="{t}"/>')
                    for i, l in enumerate(data):
                        svg.text(x + padx + 9, base(by + 3 + i * 13.5, 13.5, 11), l, 11, 700, c)

    return height, draw


def defs():
    return ('<defs>'
            '<filter id="sh" x="-20%" y="-20%" width="140%" height="160%">'
            '<feDropShadow dx="0" dy="10" stdDeviation="10" flood-color="#0f172a" flood-opacity="0.10"/>'
            '<feDropShadow dx="0" dy="1" stdDeviation="1" flood-color="#0f172a" flood-opacity="0.05"/></filter>'
            '<filter id="lsh" x="-20%" y="-50%" width="140%" height="220%">'
            '<feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#0f172a" flood-opacity="0.10"/></filter>'
            '<filter id="psh" x="-5%" y="-30%" width="110%" height="180%">'
            '<feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#0f172a" flood-opacity="0.25"/></filter>'
            '<linearGradient id="eg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2563eb"/><stop offset="1" stop-color="#7c3aed"/></linearGradient>'
            '<linearGradient id="gg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eaf1ff" stop-opacity="0.9"/><stop offset="1" stop-color="#ffffff" stop-opacity="0.75"/></linearGradient>'
            + "".join(f'<marker id="a{n}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                      f'<path d="M1 1 L8 5 L1 9" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></marker>'
                      for n, c in (("w", WIRE), ("p", "#7c3aed"), ("t", "#0d9488")))
            + '</defs>')


def arrow(svg, x1, y1, x2, y2, kind="w", dashed=False):
    stroke = {"w": WIRE, "p": "#7c3aed", "t": "#0d9488"}[kind]
    d = ' stroke-dasharray="5 5"' if dashed else ""
    svg.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="2"{d} marker-end="url(#a{kind})"/>')


def header(svg, x, y, maxw, title_fs):
    ew = tw("DIAGRAM A", 13, 700, 13 * 0.08) + 28
    svg.add(f'<rect x="{x}" y="{y}" width="{ew:.1f}" height="30" rx="15" fill="url(#eg)"/>')
    svg.text(x + 14, y + 20, "DIAGRAM A", 13, 700, "#fff", ls=f"{13 * 0.08:.2f}")
    a, b = "Solution architecture:", "how a question becomes a cited answer"
    tx = x + ew + 14
    if tx + tw(a + " " + b, title_fs, 800) <= x + maxw:
        svg.add(f'<text x="{tx:.1f}" y="{y + 15 + title_fs * 0.36:.1f}" font-size="{title_fs}" fill="{INK}">'
                f'<tspan font-weight="800">{a}</tspan> <tspan font-weight="500" fill="{MUTED}">{b}</tspan></text>')
        return y + 30
    # stacked: badge, then title wrapped under it
    lines = wrap(a + " " + b, title_fs, 700, maxw)
    ty = y + 30 + 12
    first = True
    for i, ln in enumerate(lines):
        bl = base(ty + i * title_fs * 1.25, title_fs * 1.25, title_fs)
        if first and ln.startswith(a):
            rest = ln[len(a):].strip()
            svg.add(f'<text x="{x}" y="{bl:.1f}" font-size="{title_fs}" fill="{INK}"><tspan font-weight="800">{a}</tspan> '
                    f'<tspan font-weight="500" fill="{MUTED}">{escape(rest)}</tspan></text>')
        else:
            svg.add(f'<text x="{x}" y="{bl:.1f}" font-size="{title_fs}" font-weight="500" fill="{MUTED}">{escape(ln)}</text>')
        first = False
    return ty + len(lines) * title_fs * 1.25


def search_group(svg, x, y, w, vertical, gap=20, pad=(18, 24, 24)):
    pt, px, pb = pad
    inner = w - 2 * px
    # header
    hx = x + px
    head_lines = []
    t1w = tw(SEARCH_TITLE, 15, 700)
    if not vertical and 30 + 10 + t1w + 10 + tw(SEARCH_SUB, 13, 500) <= inner:
        head_lines = [(SEARCH_TITLE, SEARCH_SUB)]
        head_h = 30
    else:
        sub_lines = wrap(SEARCH_SUB, 13, 500, inner)
        head_h = 30 + 6 + len(sub_lines) * 13 * 1.35
    cards = [STEPS[k] for k in ("m", "t", "k")]
    if vertical:
        cw = inner
        lay = [card_layout(c, cw) for c in cards]
        total = sum(h for h, _ in lay) + gap * 2
    else:
        cw = (inner - 2 * gap) / 3
        lay = [card_layout(c, cw) for c in cards]
        hmax = max(h for h, _ in lay)
        total = hmax
    h = pt + head_h + 16 + total + pb
    svg.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="22" fill="url(#gg)" stroke="#93b4f5" stroke-width="1.5" stroke-dasharray="6 5"/>')
    cy = y + pt + 15
    svg.num(hx + 15, cy, "4", "#2563eb", "#d6e4ff")
    svg.text(hx + 40, cy + 5.4, SEARCH_TITLE, 15, 700, "#1d4ed8")
    if head_lines:
        svg.text(hx + 40 + t1w + 10, cy + 4.7, SEARCH_SUB, 13, 500, "#3b5bab")
    else:
        for i, ln in enumerate(sub_lines):
            svg.text(hx, y + pt + 36 + base(i * 13 * 1.35, 13 * 1.35, 13), ln, 13, 500, "#3b5bab")
    cy0 = y + pt + head_h + 16
    if vertical:
        for (ch, draw) in lay:
            draw(svg, x + px, cy0, ch)
            cy0 += ch + gap
    else:
        for i, (ch, draw) in enumerate(lay):
            draw(svg, x + px + i * (cw + gap), cy0, hmax)
    return h


def platform(svg, x, y, w, pad=24):
    inner = w - 2 * pad
    tl = wrap(PLAT_TITLE, 15, 700, inner - 30)
    rows, row, rw = [], [], 0
    for p in PLAT_PILLS:
        pw = tw(p, 13, 500) + 26
        if row and rw + 8 + pw > inner:
            rows.append(row)
            row, rw = [], 0
        row.append((p, pw))
        rw += (8 if rw else 0) + pw
    rows.append(row)
    ph = 13 * 1.21 + 14
    h = 20 + len(tl) * 21 + 14 + len(rows) * ph + (len(rows) - 1) * 8 + 20
    svg.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="20" fill="#0f172a" filter="url(#psh)"/>')
    svg.icon("layers", x + pad, y + 20.5, 20, "#93c5fd")
    for i, ln in enumerate(tl):
        svg.text(x + pad + 30, base(y + 20 + i * 21, 21, 15), ln, 15, 700, "#ffffff")
    py = y + 20 + len(tl) * 21 + 14
    for r in rows:
        px = x + pad
        for p, pw in r:
            svg.add(f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="{ph / 2:.1f}" '
                    f'fill="#ffffff" fill-opacity="0.07" stroke="#ffffff" stroke-opacity="0.14"/>')
            svg.text(px + 13, base(py + 7, 13 * 1.21, 13), p, 13, 500, "#e2e8f0")
            px += pw + 8
        py += ph + 8
    return h


def finish(svg, w, h, title):
    body = "\n".join(svg.parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}" '
            f'font-family="{FONT}" role="img" aria-label="{escape(title)}">\n<title>{escape(title)}</title>\n'
            f'{defs()}\n{body}\n</svg>\n')


TITLE = "Diagram A — Solution architecture: how a question becomes a cited answer"


def desktop():
    s, M, W, G = SVG(), 24, 1504, 34
    cw = (W - 5 * G) / 6
    X = lambda i: M + i * (cw + G)
    y = header(s, M, M, W, 26) + 40
    order = ["c1", "c2", "c3", "c5", "c6", "c7"]
    lays = [card_layout(STEPS[k], cw) for k in order]
    rh = max(h for h, _ in lays)
    for i, (_, draw) in enumerate(lays):
        draw(s, X(i), y, rh)
        if i < 5:
            arrow(s, X(i) + cw + 5, y + rh / 2, X(i + 1) - 6, y + rh / 2)
    # connectors row
    ky = y + rh
    cx3, cx6 = X(2) + cw / 2, X(5) + cw / 2
    gy = ky + 76
    arrow(s, cx3 - 12, ky + 4, cx3 - 12, gy - 4, "p", True)
    arrow(s, cx3 + 12, gy - 4, cx3 + 12, ky + 4, "p", True)
    s.label(cx3 - 29, ky + 38, "search tools", "end")
    s.label(cx3 + 29, ky + 38, "top chunks", "start")
    arrow(s, cx6, ky + 4, cx6, gy - 4, "t", True)
    s.label(cx6 - 17, ky + 38, "quality signal", "end")
    # group, filters, sql
    gx, gw = X(1), 4 * cw + 3 * G
    gh = search_group(s, gx, gy, gw, vertical=False)
    fh, fdraw = card_layout(STEPS["f"], cw)
    fy = gy + (gh - fh) / 2
    fdraw(s, X(0), fy, fh)
    arrow(s, X(0) + cw + 5, fy + fh / 2, gx - 6, fy + fh / 2)
    qh, qdraw = card_layout(STEPS["q"], cw)
    qdraw(s, X(5), gy, qh)
    py = gy + max(gh, qh) + 36
    ph = platform(s, M, py, W)
    return finish(s, W + 2 * M, py + ph + M + 12, TITLE)


def mobile():
    s, M, W, G = SVG(), 16, 358, 28
    y = header(s, M, M, W, 20) + 24
    pad = dict(padx=16, pady=16, h3=17)

    def card(key, y):
        h, draw = card_layout(STEPS[key], W, **pad)
        draw(s, M, y, h)
        return y + h

    def down(y):
        arrow(s, M + W / 2, y + 5, M + W / 2, y + G - 6)
        return y + G

    cx = M + W / 2
    for k in ("c1", "c2"):
        y = down(card(k, y))
    y = card("c3", y)
    arrow(s, cx - 12, y + 4, cx - 12, y + 72, "p", True)
    arrow(s, cx + 12, y + 72, cx + 12, y + 4, "p", True)
    s.label(cx - 29, y + 38, "search tools", "end", 11)
    s.label(cx + 29, y + 38, "top chunks", "start", 11)
    y += 76
    y += search_group(s, M, y, W, vertical=True, gap=14, pad=(16, 16, 16))
    arrow(s, cx, y + G - 6, cx, y + 5)  # scope filters feed up into search
    y = card("f", y + G) + G + 21
    for k in ("c5", "c6"):
        y = down(card(k, y))
    y = card("c7", y)
    arrow(s, cx, y + 4, cx, y + 72, "t", True)
    s.label(cx - 17, y + 38, "quality signal", "end", 11)
    y = card("q", y + 76) + 14 + 24
    ph = platform(s, M, y, W, pad=16)
    return finish(s, W + 2 * M, y + ph + M + 12, TITLE)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    open(out + "/solution-architecture-desktop.svg", "w").write(desktop())
    open(out + "/solution-architecture-mobile.svg", "w").write(mobile())
