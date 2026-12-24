"""Builds every SVG in assets/ for the profile README.

Setup (once, anywhere):
    npm i --ignore-scripts @fontsource/schibsted-grotesk @fontsource/ibm-plex-sans-arabic \
        simple-icons@13 si11@npm:simple-icons@11
    pip install fonttools brotli
Run:
    python scripts/build_assets.py <path to that node_modules>

Text is drawn as outlines, so the images look the same on every device.
Edit the wording in the CONTENT sections below, then run the script again.
"""
import math, os, random, re, shutil, sys
from html import escape
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

NM = sys.argv[1] if len(sys.argv) > 1 else "node_modules"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
BG0, BG1, CARD, LINE = "#070D1A", "#0E1A33", "#13203B", "#2A3C61"
WHITE, MUTE, BLUE, GOLD, ROYAL = "#F5F8FD", "#A9B7D1", "#5B9BFF", "#E6C98F", "#1F5FD6"
BAD = []

# ------------------------------------------------------------------ type
class Face:
    def __init__(s, path):
        s.f = TTFont(path); s.cmap = s.f.getBestCmap(); s.gs = s.f.getGlyphSet(); s.upm = s.f["head"].unitsPerEm
        s.subs = []
        if "GPOS" in s.f:
            for lk in s.f["GPOS"].table.LookupList.Lookup:
                for t in lk.SubTable:
                    t = t.ExtSubTable if t.LookupType == 9 else t
                    if t.LookupType == 2: s.subs.append(t)
        s.kc = {}
    def kern(s, a, b):
        if (a, b) not in s.kc: s.kc[a, b] = s._kern(a, b)
        return s.kc[a, b]
    def _kern(s, a, b):
        for t in s.subs:
            if a not in t.Coverage.glyphs: continue
            if t.Format == 1:
                for r in t.PairSet[t.Coverage.glyphs.index(a)].PairValueRecord:
                    if r.SecondGlyph == b: return getattr(r.Value1, "XAdvance", 0) or 0
            else:
                v = t.Class1Record[t.ClassDef1.classDefs.get(a, 0)].Class2Record[t.ClassDef2.classDefs.get(b, 0)].Value1
                if v and getattr(v, "XAdvance", 0): return v.XAdvance
        return 0

FACES = {}
def face(k):
    if k not in FACES:
        fam, sub = ("ibm-plex-sans-arabic", "arabic") if k == "ar" else ("schibsted-grotesk", "latin")
        w = 500 if k == "ar" else k
        FACES[k] = Face(f"{NM}/@fontsource/{fam}/files/{fam}-{sub}-{w}-normal.woff2")
    return FACES[k]

def runs(t, k, track=0):
    f = face(k); x = 0; prev = None; out = []
    for ch in t:
        g = f.cmap[ord(ch)]
        if prev: x += f.kern(prev, g)
        out.append((g, x)); x += f.gs[g].width + track * f.upm; prev = g
    return out, x - track * f.upm, f

def width(t, size, k=400, track=0):
    _, w, f = runs(t, k, track); return w * size / f.upm

class Svg:
    """One image. Glyph outlines are stored once and reused to keep files small."""
    def __init__(s, w, h, title, r=16, bg=True):
        s.w, s.h, s.title, s.b, s.g, s.defs, s.css = w, h, title, [], {}, [], []
        if bg:
            s.defs.append(f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{BG0}"/><stop offset="1" stop-color="{BG1}"/></linearGradient>'
                          f'<clipPath id="c"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>')
            s.add(f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#bg)"/>')
        s.bg, s.r = bg, r
    def add(s, x): s.b.append(x)
    def text(s, t, x, y, size, k=400, fill=WHITE, anchor="start", track=0, room=None):
        rs, w, f = runs(t, k, track); sc = size / f.upm; w *= sc
        if room and w > room: BAD.append(f"{s.title}: {t!r} {w:.0f} > {room:.0f}")
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]; u = []
        for g, gx in rs:
            if (k, g) not in s.g:
                p = SVGPathPen(f.gs, ntos=lambda v: str(round(v))); f.gs[g].draw(p); d = p.getCommands()
                s.g[k, g] = f"g{len(s.g)}" if d else None
                if d: s.defs.append(f'<path id="{s.g[k, g]}" d="{d}"/>')
            if s.g[k, g]: u.append(f'<use href="#{s.g[k, g]}" x="{gx:.0f}"/>')
        s.add(f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({sc:.5f} {-sc:.5f})">{"".join(u)}</g>')
        return w
    def rect(s, x, y, w, h, r=8, fill=CARD, stroke=LINE, sw=1.5, extra=""):
        s.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
    def path(s, d, stroke=BLUE, sw=2, extra=""): s.add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
    def dot(s, x, y, r, fill=BLUE, extra=""): s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" {extra}/>')
    def logo(s, n, x, y, size, fill=WHITE):
        for v in ("simple-icons", "si11"):
            p = f"{NM}/{v}/icons/{n}.svg"
            if os.path.exists(p): break
        d = re.search(r' d="([^"]+)"', open(p).read()).group(1)
        s.add(f'<path fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({size/24:.4f})" d="{d}"/>')
    def arrow(s, d, flow=True):
        if not any('id="a"' in x for x in s.defs):
            s.defs.append(f'<marker id="a" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M1 1 9 5 1 9" fill="none" stroke="{BLUE}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></marker>')
            s.css.append(".f{stroke-dasharray:5 135;stroke-linecap:round;animation:f 3s linear infinite}@keyframes f{from{stroke-dashoffset:140}to{stroke-dashoffset:0}}@media (prefers-reduced-motion:reduce){.f{display:none}}")
        s.path(d, extra='marker-end="url(#a)"')
        if flow: s.path(d, GOLD, 4, 'class="f"')
    def save(s, name):
        p = os.path.join(OUT, name); os.makedirs(os.path.dirname(p), exist_ok=True)
        body = "\n".join(s.b); body = f'<g clip-path="url(#c)">{body}</g><rect x=".75" y=".75" width="{s.w-1.5}" height="{s.h-1.5}" rx="{s.r}" fill="none" stroke="{LINE}" stroke-width="1.5"/>' if s.bg else body
        t = escape(s.title, quote=True)
        open(p, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" width="{s.w}" height="{s.h}" role="img" aria-label="{t}"><title>{t}</title>'
                           f'{"<style>"+"".join(s.css)+"</style>" if s.css else ""}<defs>{"".join(s.defs)}</defs>\n{body}\n</svg>\n')

def wrap(t, size, k, room):
    out, cur = [], ""
    for w in t.split():
        c = f"{cur} {w}".strip()
        if cur and width(c, size, k) > room: out.append(cur); cur = w
        else: cur = c
    return out + [cur]

# ------------------------------------------------------------------ hero: a voice signal settles into ordered lines
def ribbon(s, y0, spread, amp, n, x0=-20, x1=None, end=(.60, .84), step=9, pulses=9, seed=4):
    x1 = x1 or s.w; rnd = random.Random(seed)
    s.defs.append(f'<linearGradient id="rb" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{s.w}" y2="0"><stop stop-color="{BLUE}" stop-opacity=".10"/><stop offset=".3" stop-color="{BLUE}"/><stop offset=".62" stop-color="#8FB6F5"/><stop offset=".86" stop-color="{GOLD}"/></linearGradient>')
    s.css.append(".p{stroke-dasharray:70 1500;stroke-linecap:round;animation:p 7s linear infinite}@keyframes p{from{stroke-dashoffset:1570}to{stroke-dashoffset:0}}@media (prefers-reduced-motion:reduce){.p{display:none}}")
    ds = []
    for j in range(n):
        t = j / (n - 1) - .5; xe = x1 - 44 - rnd.choice([0, 0, 26, 52, 78]); pts = []; x = x0
        while x < xe + step:
            xx = min(x, xe); u = (xx - x0) / (x1 - x0)
            o = min(1, max(0, (u - end[0]) / (end[1] - end[0]))); o = o * o * (3 - 2 * o)
            env = math.sin(math.pi * min(1, u * 1.15 + .02)) ** .8 if u * 1.15 + .02 < 1 else 0
            wave = amp * env * (math.sin(u * 9.2 + t * 2.6) * .62 + math.sin(u * 21 + t * 5.2) * .30 * (1 - .5 * abs(t)) + math.sin(u * 4 - t * 3) * .35)
            pts.append((xx, y0 + (wave + t * spread * .28) * (1 - o) + t * spread * o)); x += step
        d = "M" + "L".join(f"{a:.0f} {b:.1f}" for a, b in pts); ds.append(d)
        s.path(d, "url(#rb)", 1.15, f'opacity="{.38 + .5 * (1 - abs(t) * 2):.2f}"')
        s.dot(pts[-1][0], pts[-1][1], 2.6, GOLD)
    for i, j in enumerate(rnd.sample(range(n), min(pulses, n))):
        s.path(ds[j], "#FFFFFF", 1.8, f'class="p" opacity=".85" style="animation-delay:{-i * 7 / pulses:.2f}s"')

s = Svg(860, 430, "Mohammed Sohail, Senior Artificial Intelligence Engineer, Dubai, UAE", 18)
s.defs.append(f'<radialGradient id="gl" cx=".5" cy=".5" r=".5"><stop stop-color="{ROYAL}" stop-opacity=".38"/><stop offset="1" stop-color="{ROYAL}" stop-opacity="0"/></radialGradient>')
s.add('<ellipse cx="330" cy="330" rx="520" ry="230" fill="url(#gl)"/>')
ribbon(s, 318, 150, 84, 26)
s.text("Mohammed Sohail", 42, 112, 91, 600, track=-.03, room=776)
s.text("Senior Artificial Intelligence Engineer", 46, 160, 31, 500, GOLD)
s.text("Generative AI, agentic systems, voice AI, RAG and automation", 46, 196, 22, 400, MUTE)
s.save("hero.svg")

# ------------------------------------------------------------------ facts, headings, buttons
FACTS = [("2022", "career start"), ("11", "projects"), ("7", "live websites"), ("4", "languages spoken")]
for n in (0, 1):
    pair = FACTS[n * 2:n * 2 + 2]; s = Svg(620, 150, ", ".join(f"{a} {b}" for a, b in pair), 20)
    for i, (a, b) in enumerate(pair):
        x = 36 + i * 300
        if i: s.path(f"M{x-28} 36V114", LINE, 1.5)
        s.text(a, x, 82, 60, 600, GOLD if (n, i) == (0, 0) else WHITE, track=-.02); s.text(b, x, 118, 25, 400, MUTE, room=250)
    s.save(f"facts-{n + 1}.svg")

for key, t in [("projects", "Projects"), ("architecture", "Architecture"), ("experience", "Experience"), ("skills", "Technical skills"), ("education", "Education and learning"), ("languages", "Languages")]:
    s = Svg(420, 60, t, bg=False); w = s.text(t, 1, 42, 35, 600, "#3F7FE8", track=-.015)
    s.path(f"M{w+18:.0f} 31H408", "#7D8FB0", 1.5, 'opacity=".55"'); s.dot(412, 31, 5, "#C79A4B"); s.save(f"headings/{key}.svg")

def button(name, label, logo=None, primary=False, mail=False):
    tw = width(label, 18, 600); pad = 46 if logo or mail else 20; w = round(pad + tw + 20)
    s = Svg(w, 46, label, 10, bg=False)
    s.rect(.75, .75, w - 1.5, 44.5, 10, ROYAL if primary else BG1, ROYAL if primary else "#3B527F")
    if logo: s.logo(logo, 18, 14, 18)
    if mail: s.path("M18.5 16.5h18v13h-18zM18.5 17l9 7 9-7", "#fff", 1.8, 'stroke-linejoin="round" stroke-linecap="round"')
    s.text(label, pad, 29.5, 18, 600); s.save(f"buttons/{name}.svg")
button("linkedin", "LinkedIn", logo="linkedin", primary=True); button("email", "Email", mail=True)
for k, l in [("projects", "Projects"), ("architecture", "Architecture"), ("experience", "Experience"), ("skills", "Skills")]: button(k, l)

# ------------------------------------------------------------------ project covers
W, MH = 620, 226
def m_klaros(s):
    r = random.Random(11); P = [(310, 112)] + [(48 + i * 75 + r.uniform(-16, 16), y + r.uniform(-20, 20)) for y in (42, 112, 184) for i in range(8)]
    P = [p for i, p in enumerate(P) if i == 0 or math.dist(p, P[0]) > 52]
    for i, p in enumerate(P):
        for q in sorted(P[i + 1:], key=lambda q: math.dist(p, q))[:3]: s.path(f"M{p[0]:.0f} {p[1]:.0f}L{q[0]:.0f} {q[1]:.0f}", BLUE, 1.3, 'opacity=".5"')
    for i, p in enumerate(P[1:]):
        if math.dist(p, P[0]) < 150: s.path(f"M{P[0][0]} {P[0][1]}L{p[0]:.0f} {p[1]:.0f}", GOLD, 1.2, 'opacity=".55"')
        s.dot(*p, 4 + i % 3 * 1.8, BLUE)
    s.dot(310, 112, 30, GOLD, 'opacity=".16"'); s.dot(310, 112, 15, GOLD)
def m_hospital(s):
    for x in range(20, 620, 30): s.path(f"M{x} 0V{MH}", LINE, 1, 'opacity=".45"')
    for y in range(23, MH, 30): s.path(f"M0 {y}H620", LINE, 1, 'opacity=".45"')
    d = "M0 124"
    for i in range(3): d += f"h{58 if i else 40}q10 -20 20 0h16l9 14 15 -92 17 124 11 -46h14q14 -30 28 0"
    s.path(d + "H566", BLUE, 3.5, 'stroke-linejoin="round" stroke-linecap="round"'); s.dot(568, 124, 16, GOLD, 'opacity=".2"'); s.dot(568, 124, 7, GOLD)
def m_aviation(s):
    for i, r in enumerate([60, 110, 160, 210, 260, 310]): s.add(f'<circle cx="310" cy="250" r="{r}" fill="none" stroke="{BLUE}" stroke-width="1.3" opacity="{.62 - i * .08:.2f}"/>')
    s.path("M40 196Q300 -60 560 118", GOLD, 2.5, 'stroke-dasharray="2 9" stroke-linecap="round"')
    s.add(f'<path fill="{WHITE}" transform="translate(391 48) rotate(107) scale(1.9)" d="M0 -17c1.8 0 2.8 2 2.8 5v6.5L16 4v3.6L2.8 3.6v7L7 14v2.8L0 14.8-7 16.8V14l4.2-3.4v-7L-16 7.600V4L-2.800-5.500V-12c0-3 1-5 2.800-5z"/>')
    s.dot(40, 196, 7, GOLD); s.dot(560, 118, 7, GOLD)
    for x, y in [(222, 158), (404, 172), (300, 142)]: s.dot(x, y, 5, BLUE)
def m_halla(s):
    s.add(f'<path fill="{ROYAL}" d="M118 44h170a20 20 0 0 1 20 20v84a20 20 0 0 1-20 20h-112l-36 30v-30h-22a20 20 0 0 1-20-20v-84a20 20 0 0 1 20-20z"/>')
    s.add(f'<path fill="{CARD}" stroke="{GOLD}" stroke-width="2" d="M352 62h150a20 20 0 0 1 20 20v76a20 20 0 0 1-20 20h-14v28l-34-28h-102a20 20 0 0 1-20-20v-76a20 20 0 0 1 20-20z"/>')
    s.text("Hi", 203, 131, 72, 600, WHITE, "middle"); s.text("\ufefc\ufeeb", 427, 136, 66, "ar", GOLD, "middle")  # "hala" (hi), joined forms in visual order
def m_gco(s):
    r = random.Random(5)
    for row in range(5):
        x = 34 - row % 2 * 40; y = 22 + row * 39
        while x < 600:
            w = r.choice([64, 92, 128, 156]); g = row == 2 and 240 < x < 380
            s.rect(x, y, w, 27, 13, GOLD if g else (ROYAL if r.random() < .34 else CARD), GOLD if g else LINE); x += w + 13
def m_medluxe(s):
    for i in range(9):
        for j in range(24): s.dot(34 + j * 24, 18 + i * 24, 1.7, "#40557F")
    O = (112, 150)
    for (x, y), b in [((290, 84), -70), ((420, 146), -96), ((540, 60), -120)]:
        s.path(f"M{O[0]} {O[1]}Q{(O[0]+x)/2:.0f} {min(O[1],y)+b} {x} {y}", BLUE, 2.4); s.dot(x, y, 13, BLUE, 'opacity=".22"'); s.dot(x, y, 6.5, BLUE)
    s.dot(*O, 20, GOLD, 'opacity=".2"'); s.dot(*O, 9, GOLD)
def m_beauty(s):
    for cx, sc, n in [(310, 1, 12), (108, .5, 10), (512, .5, 10)]:
        for i in range(n):
            s.add(f'<path transform="translate({cx} 113) rotate({360 / n * i:.1f}) scale({sc})" d="M0 -16C30 -46 26 -84 0 -104C-26 -84 -30 -46 0 -16z" fill="{BLUE}" fill-opacity=".13" stroke="{BLUE}" stroke-width="{1.8 / sc ** .5:.1f}"/>')
        s.dot(cx, 113, 11 * sc, GOLD)
def m_kith(s):
    for i in range(7):
        for j in range(3):
            x = 58 + i * 84 + (42 if j % 2 else 0); y = 40 + j * 73
            s.add(f'<circle cx="{x}" cy="{y}" r="50" fill="none" stroke="{GOLD if (i, j) == (3, 1) else BLUE}" stroke-width="{3 if (i, j) == (3, 1) else 1.6}" opacity="{1 if (i, j) == (3, 1) else .6}"/>')
def m_brandora(s):
    for i in range(15):
        a = 104 - i * 6.2; s.add(f'<rect x="{-a}" y="{-a}" width="{2*a}" height="{2*a}" rx="10" fill="none" stroke="{GOLD if i > 11 else BLUE}" stroke-width="1.7" opacity="{.35 + i * .045:.2f}" transform="translate(310 113) scale(2.1 .95) rotate({45 + i * 6})"/>')
def m_construction(s):
    H = [3, 5, 7, 6, 8, 5, 4]; done = [3, 5, 6, 4, 3, 2, 1]
    for i, h in enumerate(H):
        for j in range(h):
            on = j < done[i]; s.rect(86 + i * 58, 194 - j * 24, 50, 18, 3, ROYAL if on else "none", ROYAL if on else "#3D5486")
    s.path("M532 214V22M532 34H300M532 22L470 34M532 22L570 34H532", GOLD, 2.6, 'stroke-linejoin="round"'); s.path("M345 34V56", GOLD, 1.8); s.path("M30 214H590", LINE, 2)

PROJECTS = [  # key, name, type, line of technologies, website, drawing
    ("klaros", "Klaros AI", "Executive operating system", "Python, LLMs, RAG, vector search", "meetklaros.com", m_klaros),
    ("hospital", "Hospital Management System", "IST Health, one unified patient record", "Clinical workflows, RBAC, audit logging", "ist.irisstar.tech", m_hospital),
    ("aviation", "Aviation Tele Triage", "Clinical workflow platform", "Google Cloud Run, authenticated APIs", "aviationtriage.irisstar.tech", m_aviation),
    ("halla", "Halla AI", "AI product initiative, Middle East", "Web development, AI integration", "hallaai.com", m_halla),
    ("gco", "GCO", "Global Conversation Operations", "Backend, integrations, automation", "globalconversationoperations.com", m_gco),
    ("medluxe", "MedLuxe Travels", "Medical travel platform", "Web platform, lead and enquiry journeys", "medluxetravel.com", m_medluxe),
    ("clean-beauty", "Clean Beauty Room", "Clean beauty e-commerce platform", "Product catalogue, online retail", "", m_beauty),
    ("kith", "Kith", "Social platform audit and migration", "Architecture review, migration planning", "", m_kith),
    ("brandora", "Brandora", "AI brand assistant and sales MVP", "LLM applications, API integrations", "", m_brandora),
    ("construction", "AI Construction Monitoring", "Site progress and reporting", "AI workflow design, data processing", "", m_construction),
]
def link_line(s, site, x, y, size, room):
    t = site or "See the architecture"; w = s.text(t, x, y, size, 500, BLUE if site else GOLD, room=room); a = x + w + 12; c = BLUE if site else GOLD
    s.path(f"M{a:.0f} {y-1}l{size*.5:.0f} -{size*.5:.0f}m-{size*.36:.0f} 0h{size*.36:.0f}v{size*.36:.0f}" if site else f"M{a:.0f} {y-size*.62:.0f}l{size*.28:.0f} {size*.3:.0f} {size*.28:.0f} -{size*.3:.0f}", c, 2.4, 'stroke-linecap="round" stroke-linejoin="round"')
for key, name, kind, tech, site, draw in PROJECTS:
    s = Svg(W, 430, f"{name}: {kind}. {tech}." + (f" {site}" if site else ""), 20)
    draw(s); s.add(f'<rect y="{MH}" width="{W}" height="{430-MH}" fill="{BG0}" fill-opacity=".96"/>'); s.path(f"M0 {MH}H{W}", LINE, 1.5)
    s.text(name, 34, 278, 38, 600, track=-.015, room=552); s.text(kind, 34, 315, 25, 400, "#D5DEEE", room=552); s.text(tech, 34, 350, 23, 400, MUTE, room=552); link_line(s, site, 34, 397, 24, 520)
    s.save(f"projects/{key}.svg")

s = Svg(860, 330, "Call IQ: multi-tenant AI voice agent platform. Python, FastAPI, OpenAI, Vapi, Twilio, Deepgram, ElevenLabs. calliqlabs.com", 18)
s.defs.append(f'<radialGradient id="gl" cx=".5" cy=".5" r=".5"><stop stop-color="{ROYAL}" stop-opacity=".45"/><stop offset="1" stop-color="{ROYAL}" stop-opacity="0"/></radialGradient>'); s.add('<ellipse cx="660" cy="165" rx="330" ry="220" fill="url(#gl)"/>')
s.css.append(".v{transform-box:fill-box;transform-origin:center;animation:v 2.4s ease-in-out infinite}@keyframes v{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.5)}}@media (prefers-reduced-motion:reduce){.v{animation:none}}")
for i in range(27):
    u = i / 26; h = max(10, 236 * math.sin(math.pi * (u * .9 + .05)) ** 1.3 * (.34 + .66 * abs(math.sin(i * 1.9 + .6) * math.cos(i * .73 + .3)) ** .6))
    s.add(f'<rect class="v" style="animation-delay:{-(i * .31) % 2.4:.2f}s" x="{500 + u * 312:.1f}" y="{165 - h / 2:.1f}" width="6" height="{h:.1f}" rx="3" fill="{GOLD if i in (12, 13, 14) else BLUE}"/>')
s.text("Call IQ", 42, 106, 70, 600, track=-.025); s.text("Multi-tenant AI voice agent platform", 44, 146, 25, 500, GOLD, room=430)
for i, l in enumerate(["Answers calls, qualifies leads, books", "appointments and flags emergencies"]): s.text(l, 44, 186 + i * 29, 22, 400, "#D5DEEE", room=430)
s.text("Python, FastAPI, OpenAI, Vapi, Twilio", 44, 250, 20, 400, MUTE, room=430); link_line(s, "calliqlabs.com", 44, 292, 23, 400)
s.save("projects/call-iq.svg")

# ------------------------------------------------------------------ architecture
def node(s, x, y, w, h, t, sub=(), ts=21, ss=18, fill=CARD, stroke=LINE):
    sub = [sub] if isinstance(sub, str) else list(sub); s.rect(x, y, w, h, 9, fill, stroke)
    lh = ss * 1.28; y0 = y + (h - ts * .72 - len(sub) * lh) / 2 + ts * .72 - (1 if sub else 0)
    s.text(t, x + w / 2, y0, ts, 600, WHITE, "middle", room=w - 14)
    for i, u in enumerate(sub): s.text(u, x + w / 2, y0 + (i + 1) * lh + 1, ss, 400, "#E3ECFD" if fill == ROYAL else MUTE, "middle", room=w - 12)
def head(s, t, x, y): s.text(t, x, y, 22, 600, GOLD)

s = Svg(1000, 600, "Call IQ architecture")
head(s, "During the call", 40, 54); s.text("Audio streams over WebSockets, orchestrated with Vapi", 960, 54, 19, 400, MUTE, "end")
bw, g = 160, 30
for i, (t, u) in enumerate([("Caller", "inbound call"), ("Twilio", "telephony"), ("Deepgram", "speech to text"), ("OpenAI", "dialogue"), ("ElevenLabs", "text to speech")]):
    x = 40 + i * (bw + g); node(s, x, 78, bw, 84, t, u)
    if i: s.arrow(f"M{x-g+2} 120H{x-2}")
s.arrow("M880 164V194Q880 204 870 204H130Q120 204 120 194V166")
lw = width("spoken reply", 18, 500); s.add(f'<rect x="{310-lw/2-10:.0f}" y="190" width="{lw+20:.0f}" height="28" fill="#0A1325"/>'); s.text("spoken reply", 310, 210, 18, 500, MUTE, "middle")
s.path("M690 194V214", "#0B1428", 16); s.arrow("M690 164V262")
s.rect(40, 264, 920, 112, 9, ROYAL, "#4C84EA"); s.text("Python and FastAPI services", 64, 306, 25, 600); s.text("Call sessions, tenant configuration, business rules, event-driven integrations", 64, 346, 20, 400, "#E3ECFD")
s.text("PostgreSQL, Redis, Docker", 936, 306, 19, 500, "#E3ECFD", "end"); s.arrow("M270 378V446")
head(s, "After the call", 40, 432); s.rect(40, 448, 560, 112, 9); s.text("Structured extraction", 64, 482, 21, 600)
s.text("Caller details, service required, issue category,", 64, 512, 19, 400, MUTE); s.text("priority, emergency flags, transcript, summary", 64, 537, 19, 400, MUTE)
for i, t in enumerate(["Human handoff", "CRM workflows", "Operations dashboard"]):
    y = 418 + i * 50; node(s, 700, y, 260, 42, t, ts=20); s.arrow(f"M602 504C650 504 650 {y+21} 698 {y+21}" if i else "M830 378V416")
s.save("architecture/call-iq.svg")

s = Svg(1000, 424, "Klaros AI architecture")
head(s, "Connected sources", 40, 52); head(s, "Knowledge pipeline", 330, 52); head(s, "Decision layer", 670, 52)
for i, t in enumerate(["Company knowledge", "External information", "Internal workflows"]): y = 74 + i * 84; node(s, 40, y, 220, 64, t, ts=20); s.arrow(f"M262 {y+32}H328")
s.rect(330, 74, 270, 232, 9, "none"); node(s, 346, 90, 238, 92, "RAG pipeline", ["embeddings and", "vector search"]); node(s, 346, 198, 238, 92, "Evidence extraction", "structured knowledge"); s.arrow("M602 106H668")
for i, t in enumerate(["Company graph", "Executive reasoning with LLMs", "Approval before action"]):
    y = 74 + i * 84; node(s, 670, y, 290, 64, t, ts=18.5, fill=ROYAL if i == 0 else CARD, stroke="#4C84EA" if i == 0 else LINE)
    if i: s.arrow(f"M815 {y-18}V{y-2}", False)
node(s, 40, 340, 920, 52, "Python backend APIs and integrations", ts=20); s.arrow("M815 308V338", False); s.save("architecture/klaros.svg")

s = Svg(1000, 600, "Hospital Management System architecture"); head(s, "Patient journey", 40, 52); w, g = 132, 25.6
for i, (t, u) in enumerate([("Register", "patient"), ("Triage", "or queue"), ("Consult", "and order"), ("Treat", "ward, theatre"), ("Results", "and dispense"), ("Discharge", "and billing")]):
    x = 40 + i * (w + g); node(s, x, 74, w, 80, t, u)
    if i: s.arrow(f"M{x-g+2:.1f} 114H{x-2:.1f}", False)
    s.arrow(f"M{x+w/2:.1f} 156V188")
s.rect(40, 190, 920, 76, 9, ROYAL, "#4C84EA"); s.text("Unified patient record", 64, 237, 26, 600); s.text("one record shared by every department", 936, 235, 20, 500, "#E3ECFD", "end"); s.arrow("M500 316V268")
def row(s, ts, y, g=14):
    w = (920 - (len(ts) - 1) * g) / len(ts)
    for i, t in enumerate(ts): node(s, 40 + i * (w + g), y, w, 54, t, ts=19)
head(s, "Departments", 40, 312); row(s, ["Outpatient", "Emergency", "Inpatient", "Nursing", "Theatre", "Laboratory"], 332); row(s, ["Radiology", "Blood bank", "Pharmacy", "Billing", "Insurance"], 400)
head(s, "Platform controls", 40, 498); row(s, ["Role-based access", "Audit trails", "Signed-record locks", "English and Arabic"], 514); s.save("architecture/hospital.svg")

s = Svg(1000, 424, "Aviation Tele Triage architecture"); s.rect(250, 32, 710, 360, 12, "none", BLUE, 1.5, 'stroke-dasharray="6 6"'); head(s, "Google Cloud Run", 274, 70)
node(s, 40, 150, 150, 92, "Users", "signed in"); s.arrow("M192 196H272"); node(s, 274, 92, 190, 208, "Secure API", ["authenticated", "workflows"], fill=ROYAL, stroke="#4C84EA", ts=22)
for i, t in enumerate(["Governance", "Queue management", "Clinical handoff", "Incident handling"]): y = 92 + i * 54; node(s, 560, y, 376, 46, t, ts=20); s.arrow(f"M466 196C520 196 504 {y+23} 558 {y+23}")
node(s, 274, 322, 322, 48, "Runtime configuration", ts=20); node(s, 614, 322, 322, 48, "Security verification", ts=20); s.save("architecture/aviation.svg")

FLOWS = {
    "halla": ("Halla AI", [("Product website", "Arabic and English/frontend"), ("Backend workflows", "services behind/the product"), ("AI integration", "receptionist/and automation"), ("Implementation", "rollout support/for customers")]),
    "gco": ("GCO", [("Conversations", "chat support/and moderation"), ("Queues", "routing and/assignment"), ("Operator", "a person writes/every reply"), ("Team lead", "review and/escalation"), ("Reporting", "visible to/the client")]),
    "medluxe": ("MedLuxe Travels", [("Explore", "treatments/and hospitals"), ("Enquire", "consultation/request"), ("Shortlist", "vetted options/compared"), ("Book", "provider and/written quote"), ("Travel", "trip support/and follow-up")]),
    "clean-beauty": ("Clean Beauty Room", [("Product catalogue", "natural and organic/beauty products"), ("Product discovery", "browse and find/the right product"), ("Online retail", "order and purchase/workflows")]),
    "kith": ("Kith", [("Existing platform", "Indian social/platform"), ("Architecture review", "application/structure"), ("Assessment", "technical audit/and findings"), ("Migration plan", "implementation/planning")]),
    "brandora": ("Brandora", [("Product scoping", "brand assistant/and sales MVP"), ("Architecture", "LLM application/and APIs"), ("AI workflows", "planned end/to end"), ("Proposal", "commercial/preparation")]),
    "construction": ("AI Construction Monitoring", [("Site information", "captured/on site"), ("AI workflow", "data/processing"), ("Progress", "visibility across/the site"), ("Reporting", "operational/monitoring")]),
}
for key, (name, nodes) in FLOWS.items():
    s = Svg(1000, 168, f"{name} architecture"); n = len(nodes); g = 30; w = (920 - (n - 1) * g) / n
    for i, (t, u) in enumerate(nodes):
        x = 40 + i * (w + g); node(s, x, 32, w, 104, t, u.split("/"), ts=20)
        if i: s.arrow(f"M{x-g+2:.1f} 84H{x-2:.1f}")
    s.save(f"architecture/{key}.svg")

# ------------------------------------------------------------------ experience
ROLES = [
    ("irisstar", "Oct 2026", "Present", "Senior Artificial Intelligence Engineer", "Irisstar Technologies L.L.C-FZ, Dubai", "LLM applications, automation and solution architecture"),
    ("call-iq", "Mar 2026", "Sep 2026", "Artificial Intelligence Engineer", "Call IQ Labs, UAE / Remote", "Real-time voice pipelines and FastAPI services"),
    ("isan", "Sep 2025", "Jan 2026", "Generative AI Applications Engineer", "ISAN Data Systems Pvt. Ltd., Bengaluru", "OpenAI, Azure AI, RAG and vector search"),
    ("rakuten", "Aug 2022", "Jul 2025", "Associate Software Engineer", "Rakuten India Enterprise Pvt. Ltd., Bengaluru", "Production support, Python automation and SQL"),
    ("coss", "Jan 2022", "Jul 2022", "IT Infrastructure & Automation Intern", "COSS (with Prodevans / Red Hat), Bengaluru", "Linux automation, AWS, Docker and Kubernetes"),
]
for i, (key, a, b, role, org, focus) in enumerate(ROLES):
    s = Svg(820, 148, f"{role}, {org}, {a} to {b}. {focus}."); now = i == 0
    s.add(f'<rect width="6" height="148" fill="{GOLD if now else ROYAL}"/>')
    s.text(a, 36, 62, 27, 600, GOLD if now else WHITE); s.text(f"to {b}", 36, 94, 21, 400, MUTE); s.path("M190 30V118", LINE, 1.5)
    s.text(role, 218, 53, 28, 600, track=-.01, room=580); s.text(org, 218, 86, 22, 500, BLUE, room=580); s.text(focus, 218, 117, 21, 400, MUTE, room=580); s.save(f"experience/{key}.svg")

# ------------------------------------------------------------------ skills (every term in the CV)
SKILLS = [
    ("ai", "AI, LLM and generative AI", "OpenAI@openai|Anthropic Claude@claude|Azure OpenAI@microsoftazure|Microsoft Azure AI@microsoftazure|Generative AI|LLM application development|Prompt engineering|Context engineering|Structured outputs|Model evaluation|Error analysis"),
    ("agents", "AI agents and orchestration", "AI agents|Agentic systems|Multi-agent systems|Tool/function calling|Workflow orchestration|Task routing|Decision-support workflows|Human-in-the-loop approvals|Business-process automation"),
    ("rag", "RAG and document intelligence", "Retrieval-Augmented Generation|Embeddings|Vector databases|Vector search|Semantic retrieval|Document ingestion|Knowledge extraction|Information extraction|Classification|Validation|Structured data processing"),
    ("voice", "Voice and conversational AI", "Twilio@twilio|Deepgram@deepgram|ElevenLabs@elevenlabs|Vapi|Voice AI|Conversational AI|Speech-to-text|Text-to-speech|WebSocket audio streaming|Call routing|Lead qualification|Appointment booking|Call summaries"),
    ("backend", "Backend, APIs and integration", "Python@python|FastAPI@fastapi|Flask@flask|Java@openjdk|JavaScript@javascript|Node.js@nodedotjs|REST APIs|WebSockets|Webhooks|Event-driven services|Third-party integrations|CRM integrations|Authentication|Session management"),
    ("data", "Frontend, data and databases", "React.js@react|PostgreSQL@postgresql|MySQL@mysql|MongoDB@mongodb|Redis@redis|SQL|Frontend/backend workflows|Data extraction|Data pipelines|Analytics|Dashboards|Reporting|Structured records"),
    ("cloud", "Cloud, DevOps and infrastructure", "Google Cloud@googlecloud|Cloud Run@googlecloud|AWS@amazonwebservices|Microsoft Azure@microsoftazure|Docker@docker|Kubernetes@kubernetes|Linux@linux|Git@git|GitHub@github|GitHub Actions@githubactions|Jenkins@jenkins|Terraform@terraform|CloudFormation@amazonwebservices|CI/CD|Monitoring|Zabbix"),
    ("security", "Architecture, security and quality", "Application architecture|Solution architecture|Multi-tenant systems|Role-based access control|API security|Security headers|CORS|CSP|Audit logging|Incident triage|Troubleshooting|Root-cause analysis|Testing|Deployment validation"),
]
def chips(items):
    x, y, out = 32, 92, []
    for it in items.split("|"):
        t, _, lg = it.partition("@"); w = width(t, 22, 500) + (62 if lg else 32)
        if x + w > 620 - 28: x = 32; y += 56
        out.append((x, y, w, t, lg)); x += w + 10
    return out, y + 44 + 32
lay = [chips(k[2]) for k in SKILLS]
for i, (key, title, _) in enumerate(SKILLS):
    h = max(lay[i][1], lay[i ^ 1][1]); s = Svg(620, h, title, 20); s.text(title, 32, 60, 31, 600, track=-.01, room=556)
    for x, y, w, t, lg in lay[i][0]:
        s.rect(x, y, w, 44, 10, "#1B2D52" if lg else "#0D1730", "#3B5488" if lg else LINE)
        if lg: s.logo(lg, x + 16, y + 11, 22)
        s.text(t, x + (46 if lg else 16), y + 30, 22, 500, WHITE if lg else "#C9D4E8")
    s.save(f"skills/{key}.svg")

# ------------------------------------------------------------------ education, languages, contact
LEARN = [
    ("degree", None, "B.Tech", "Computer Science & Engineering", ["Sharnbasva University, Kalaburagi", "2018 to 2022"]),
    ("aws", "amazonwebservices", "Amazon Web Services", None, ["Academy Graduate, Cloud Foundations", "Cloud Practitioner Essentials", "Foundations / Essentials of Prompt Engineering"]),
    ("microsoft", "microsoft", "Microsoft", None, ["Microsoft Foundry, Generative AI Fundamentals", "Azure AI learning modules"]),
    ("google", "google", "Google", None, ["Introduction to Generative AI", "Responsible AI"]),
    ("ibm", "ibm", "IBM", None, ["Data Analysis Using Python", "Deep Learning Essentials", "Python for Data Science", "Monitoring / Logging / Alerting"]),
    ("cisco", "cisco", "Cisco", None, ["Networking Basics"]),
]
hs = [0] * 6
for i, l in enumerate(LEARN): hs[i] = 118 + (34 if l[3] else 0) + len(l[4]) * 34
for i, (key, lg, title, sub, lines) in enumerate(LEARN):
    s = Svg(620, max(hs[i], hs[i ^ 1]), f"{title}: " + ", ".join(([sub] if sub else []) + lines), 20)
    if lg: s.logo(lg, 34, 34, 42, WHITE)
    else: s.add(f'<path fill="{GOLD}" transform="translate(10 0)" d="M56 36 88 50 56 64 24 50zM36 60v10c0 6 9 11 20 11s20-5 20-11V60l-20 9z"/>')
    s.text(title, 98 if lg else 116, 66, 32, 600, track=-.01, room=490); y = 118
    if sub: s.text(sub, 34, y, 24, 500, GOLD, room=552); y += 36
    for l in lines: s.text(l, 34, y, 23, 400, "#C9D4E8", room=552); y += 34
    s.save(f"education/{key}.svg")

LANGS = [("English", "Full professional", 4), ("Hindi", "Native / bilingual", 5), ("Urdu", "Full professional", 4), ("Kannada", "Limited working", 2)]
for n in (0, 1):
    pair = LANGS[n * 2:n * 2 + 2]; s = Svg(620, 164, ", ".join(f"{a}: {b}" for a, b, _ in pair), 20)
    for i, (l, lv, k) in enumerate(pair):
        x = 36 + i * 300; s.text(l, x, 64, 36, 600); s.text(lv, x, 100, 25, 400, MUTE, room=250)
        for j in range(5): s.rect(x + j * 38, 122, 31, 8, 4, GOLD if j < k else LINE, "none", 0)
    s.save(f"languages-{n + 1}.svg")

s = Svg(860, 200, "Talk to me about AI engineering, voice systems or automation. md.sohail.8618@gmail.com", 18); ribbon(s, 148, 74, 30, 14, pulses=5, seed=9)
s.text("Get in touch", 42, 66, 42, 600, track=-.02); s.text("Email me about AI engineering, voice systems or automation", 44, 100, 22, 400, "#D5DEEE"); s.save("contact.svg")

print("OVERFLOW " + "; ".join(BAD) if BAD else "all text fits")
