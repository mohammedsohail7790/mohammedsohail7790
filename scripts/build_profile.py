"""Builds the profile page: every SVG in assets/ plus README.md.

Setup (once, anywhere):
    npm i --ignore-scripts @fontsource/geist-sans @fontsource/geist-mono \
        @fontsource/ibm-plex-sans-arabic lucide-static simple-icons@13 si11@npm:simple-icons@11
    pip install fonttools brotli uharfbuzz
Run:
    python scripts/build_profile.py <path to that node_modules>

The page is a stack of light panels with no gaps, drawn at true size: 846px wide on
desktop, with separate 340px artwork for phones and tablets. Text is drawn as outlines so it
looks the same everywhere; the full CV is repeated as real text at the end.
"""
import io, math, os, random, re, shutil, sys
from html import escape
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

NM = sys.argv[1] if len(sys.argv) > 1 else "node_modules"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
FULL, PHONE, HALF, PAD = 846, 340, 423, 6
INK, TEXT, MUTE, HAIR, SOFT, WHITE = "#0A1222", "#465066", "#6E788D", "#E5E9F0", "#F6F8FB", "#FFFFFF"
BLUE, BLUE_S = "#2B59FF", "#ECF1FF"
TONES = {"blue": (BLUE, BLUE_S), "green": ("#0F7F5B", "#E5F6EF"), "amber": ("#A05F00", "#FFF3DC"), "red": ("#C73737", "#FDECEC"), "gray": ("#566076", "#EFF2F6")}
BAD = []

# ================================================================== text
class Face:
    def __init__(s, path):
        s.f = TTFont(path); s.f.flavor = None; b = io.BytesIO(); s.f.save(b)
        s.hb = hb.Font(hb.Face(b.getvalue())); s.gs = s.f.getGlyphSet(); s.upm = s.f["head"].unitsPerEm; s.order = s.f.getGlyphOrder(); s.cache = {}
    def shape(s, t):
        if t not in s.cache:
            b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(s.hb, b)
            s.cache[t] = [(s.order[i.codepoint], p.x_advance, p.x_offset, p.y_offset) for i, p in zip(b.glyph_infos, b.glyph_positions)]
        return s.cache[t]
FACES = {}
def face(k):
    if k not in FACES:
        fam, sub, w = {"ar": ("ibm-plex-sans-arabic", "arabic", 500), "mono": ("geist-mono", "latin", 400)}.get(k, ("geist-sans", "latin", k))
        FACES[k] = Face(f"{NM}/@fontsource/{fam}/files/{fam}-{sub}-{w}-normal.woff2")
    return FACES[k]
def tr(size): return -.04 if size >= 40 else -.03 if size >= 26 else -.018 if size >= 18 else -.006
def width(t, size, k=400, track=None):
    f = face(k); g = f.shape(t); track = tr(size) if track is None else track
    return (sum(a for _, a, _, _ in g) + track * f.upm * (len(g) - 1)) * size / f.upm
def wrap(t, size, room, k=400):
    out, cur = [], ""
    for w in t.split():
        c = f"{cur} {w}".strip()
        if cur and width(c, size, k) > room: out.append(cur); cur = w
        else: cur = c
    return out + [cur]

# ================================================================== drawing
def mix(a, b, t):
    p = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(p(a), p(b)))
class Svg:
    def __init__(s, w, h, title, bg=WHITE):
        s.w, s.h, s.title, s.b, s.g, s.defs, s.css, s.n = w, h, title, [], {}, [], [], 0
        if bg: s.add(f'<rect x="-3" y="-3" width="{w+6}" height="{h+6}" fill="{bg}"/>')
    def add(s, x): s.b.append(x)
    def uid(s): s.n += 1; return f"u{s.n}"
    def t(s, t, x, y, size, k=400, fill=INK, anchor="start", room=None, track=None):
        f = face(k); track = tr(size) if track is None else track; sc = size / f.upm; w = width(t, size, k, track); u = []; cx = 0
        if room and w > room + .5: BAD.append(f"{s.title[:28]}: {t!r} {w:.0f}>{room:.0f}")
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        for g, a, ox, oy in f.shape(t):
            if (k, g) not in s.g:
                p = SVGPathPen(f.gs, ntos=lambda v: str(round(v))); f.gs[g].draw(p); d = p.getCommands(); s.g[k, g] = f"g{len(s.g)}" if d else None
                if d: s.defs.append(f'<path id="{s.g[k, g]}" d="{d}"/>')
            if s.g[k, g]: u.append(f'<use href="#{s.g[k, g]}" x="{cx + ox:.0f}"' + (f' y="{oy:.0f}"' if oy else "") + "/>")
            cx += a + track * f.upm
        s.add(f'<g fill="{fill}" transform="translate({x:.2f} {y:.2f}) scale({sc:.5f} {-sc:.5f})">{"".join(u)}</g>'); return w
    def para(s, t, x, y, size, lh, room, k=400, fill=TEXT):
        for l in wrap(t, size, room, k): s.t(l, x, y, size, k, fill); y += lh
        return y
    def box(s, x, y, w, h, r=10, fill=WHITE, stroke=HAIR, sw=1, extra=""):
        s.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{sw}"' if stroke else "") + f' {extra}/>')
    def path(s, d, stroke=INK, sw=1.5, extra=""): s.add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')
    def dot(s, x, y, r, fill=BLUE, extra=""): s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" {extra}/>')
    def icon(s, n, x, y, size=16, c=INK, sw=1.8):
        d = re.search(r"<svg[^>]*>(.*)</svg>", open(f"{NM}/lucide-static/icons/{n}.svg").read(), re.S).group(1).strip()
        s.add(f'<g fill="none" stroke="{c}" stroke-width="{sw * 24 / size * .75:.2f}" stroke-linecap="round" stroke-linejoin="round" transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})">{re.sub(chr(10) + " *", "", d)}</g>')
    def logo(s, n, x, y, size=18, c=None):
        for v in ("simple-icons", "si11"):
            p = f"{NM}/{v}/icons/{n}.svg"
            if os.path.exists(p): break
        s.add(f'<path fill="{c or LOGO.get(n, INK)}" transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})" d="{re.search(chr(32) + "d=" + chr(34) + "([^" + chr(34) + "]+)", open(p).read()).group(1)}"/>')
    def shadow(s):
        if not any('id="sh"' in d for d in s.defs):
            s.defs.append('<filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="1" stdDeviation="1.2" flood-color="#0A1A3F" flood-opacity=".07"/><feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#0A1A3F" flood-opacity=".11"/></filter>')
        return 'filter="url(#sh)"'
    def win(s, x, y, w, h, r=12): s.box(x, y, w, h, r, WHITE, "#DFE5EE", 1, s.shadow())
    def pill(s, t, x, y, tone="gray", size=10.5, anchor="start", dot=False):
        fg, bg = TONES[tone]; w = width(t, size, 500) + 14 + (9 if dot else 0); x -= w if anchor == "end" else 0
        s.box(x, y, w, size + 8.5, (size + 8.5) / 2, bg, None)
        if dot: s.dot(x + 10, y + (size + 8.5) / 2, 2.6, fg)
        s.t(t, x + 7 + (9 if dot else 0), y + size + 2.8, size, 500, fg); return w
    def button(s, t, x, y, primary=True, size=11.5, h=26):
        w = width(t, size, 500) + 22; s.box(x, y, w, h, 7, BLUE if primary else WHITE, None if primary else "#D5DCE8"); s.t(t, x + 11, y + h / 2 + size * .36, size, 500, WHITE if primary else INK); return w
    def grad(s, a, b, x2=1, y2=1):
        i = s.uid(); s.defs.append(f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'); return f"url(#{i})"
    def link(s, t, x, y, size=14, c=BLUE, icon="arrow-up-right"): w = s.t(t, x, y, size, 500, c); s.icon(icon, x + w + 3, y - size * .86, size + 1, c, 2)
    def anim(s, css): 
        if css not in s.css: s.css.append(css)
    def save(s, name):
        p = os.path.join(OUT, name); os.makedirs(os.path.dirname(p), exist_ok=True); t = escape(s.title, quote=True)
        css = f'<style>{"".join(s.css)}@media (prefers-reduced-motion:reduce){{.mo{{animation:none!important}}.hide{{display:none}}}}</style>' if s.css else ""
        w = f"{s.w:.2f}".rstrip("0").rstrip("."); h = f"{s.h:.2f}".rstrip("0").rstrip(".")
        open(p, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" preserveAspectRatio="none" role="img" aria-label="{t}"><title>{t}</title>{css}<defs>{"".join(s.defs)}</defs>\n' + "\n".join(s.b) + "\n</svg>\n")
LOGO = {"openai": "#0A1222", "claude": "#D97757", "microsoftazure": "#0078D4", "twilio": "#F22F46", "deepgram": "#0BA968", "elevenlabs": "#0A1222", "python": "#3776AB", "fastapi": "#009688", "flask": "#0A1222", "openjdk": "#0A1222", "javascript": "#C9A800", "nodedotjs": "#5FA04E", "react": "#149ECA", "postgresql": "#4169E1", "mysql": "#4479A1", "mongodb": "#47A248", "redis": "#FF4438", "googlecloud": "#4285F4", "amazonwebservices": "#232F3E", "docker": "#2496ED", "kubernetes": "#326CE5", "linux": "#0A1222", "git": "#F05032", "github": "#181717", "githubactions": "#2088FF", "jenkins": "#D24939", "terraform": "#844FBA", "google": "#4285F4", "microsoft": "#0A1222", "ibm": "#0F62FE", "cisco": "#1BA0D7", "linkedin": "#FFFFFF"}

def wave(s, x, y, w, h, n, c=BLUE, seed=.6, live=True):
    if live: s.anim(".w{transform-box:fill-box;transform-origin:center;animation:w 1.8s ease-in-out infinite}@keyframes w{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.45)}}")
    st = w / n
    for i in range(n):
        u = i / (n - 1); v = max(3, h * (.28 + .72 * math.sin(math.pi * (u * .84 + .08))) * (.3 + .7 * abs(math.sin(i * 1.9 + seed) * math.cos(i * .73 + seed / 2)) ** .6))
        s.add(f'<rect class="w mo" style="animation-delay:{-(i * .23) % 1.8:.2f}s" x="{x + i * st:.1f}" y="{y - v / 2:.1f}" width="{st * .52:.1f}" height="{v:.1f}" rx="{st * .26:.1f}" fill="{c}"/>')
def silk(s, y0, amp, spread, n, seed=0, fade=True, colors=("#2B59FF", "#1FA2E8", "#22C2A0", "#FFB038"), op=.62, x0=0, x1=None):
    """Fine coloured lines: a voice signal drawn as silk."""
    x1 = x1 or s.w; m = s.uid()
    if fade: s.defs.append(f'<linearGradient id="{m}g"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".16" stop-color="#fff"/><stop offset=".84" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="{m}" maskUnits="userSpaceOnUse" x="0" y="0" width="{s.w}" height="{s.h}"><rect x="{x0}" width="{x1-x0}" height="{s.h}" fill="url(#{m}g)"/></mask>')
    s.add(f'<g fill="none" stroke-width="1.1" opacity="{op}"' + (f' mask="url(#{m})"' if fade else "") + ">")
    for j in range(n):
        t = j / (n - 1); pts = []; k = t * (len(colors) - 1); i = min(int(k), len(colors) - 2); c = mix(colors[i], colors[i + 1], k - i); x = x0
        while x <= x1:
            u = (x - x0) / (x1 - x0)
            y = y0 + (t - .5) * spread * (.35 + .65 * math.sin(math.pi * (u * 1.1 + .1)) ** 2) + amp * (math.sin(u * 6.4 + t * 1.9 + seed) * .6 + math.sin(u * 11.5 - t * 2.4 + seed) * .3)
            pts.append(f"{x:.0f} {y:.1f}"); x += 14 if s.w > 400 else 5
        s.add(f'<path stroke="{c}" d="M{"L".join(pts)}"/>')
    s.add("</g>")

HP = lambda W: (PAD, PAD) if W != PHONE else (2, 2)
PAGE = []   # (link, desktop file, phone file or None, share of the row, alt)
def put(name, alt, W=100, phone=False, link=None): PAGE.append((link, name, phone, W, alt))
def both(name, alt, draw, link=None):
    for w, sfx in ((FULL, ""), (PHONE, "-phone")): draw(w, name + sfx + ".svg")
    put(name, alt, 100, True, link)

def duo(name, alt, draw, link=None):
    for w, sfx in ((HALF, ""), (PHONE, "-phone")): draw(w, name + sfx + ".svg")
    put(name, alt, 50, True, link)

# ================================================================== navigation
NAV = [("Projects", "#project-showcase", 13, 24), ("Architecture", "#system-architecture", 16, 30), ("Experience", "#work-experience", 14.5, 27), ("Skills", "#skill-set", 10.5, 19)]
s = Svg(FULL * .46, 60, "Mohammed Sohail"); s.box(PAD, 16, 28, 28, 8, INK, None); s.path(f"M{PAD+7} 33.500V27l3.500 3.500 3.500-3.500v6.500M{PAD+17.500} 33.500v-6.500", WHITE, 1.9); s.t("Mohammed Sohail", PAD + 38, 35.5, 16, 600); s.save("nav/brand.svg"); put("nav/brand", "Mohammed Sohail", 46, "nav/brand-phone")
s = Svg(PHONE, 60, "Mohammed Sohail"); s.box(4, 16, 28, 28, 8, INK, None); s.path("M11 33.500V27l3.500 3.500 3.500-3.500v6.500M21.500 33.500v-6.500", WHITE, 1.9); s.t("Mohammed Sohail", 42, 35.5, 17, 600); s.save("nav/brand-phone.svg")
for t, u, w, pw in NAV:
    k = t.lower(); s = Svg(FULL * w / 100, 60, t); s.t(t, s.w / 2, 35, 14.5, 500, TEXT, "middle"); s.save(f"nav/{k}.svg")
    s = Svg(PHONE * pw / 100, 34, t); s.t(t, s.w / 2, 21, 13, 500, TEXT, "middle"); s.save(f"nav/{k}-phone.svg"); put(f"nav/{k}", t, w, f"nav/{k}-phone@{pw}", u)

# ================================================================== hero
def hero_text(W, f):
    ph = W == PHONE; s = Svg(W, 316 if not ph else 330, "AI that answers, reasons and gets work done")
    lines = ["AI that answers, reasons", "and gets work done."] if not ph else ["AI that answers,", "reasons and gets", "work done."]
    y = 92 if not ph else 66
    for l in lines: s.t(l, PAD if not ph else 4, y, 70 if not ph else 42.5, 600, INK, room=W - 8); y += 72 if not ph else 45
    s.para("I'm Mohammed Sohail, a Senior Artificial Intelligence Engineer at Irisstar Technologies in Dubai. I design and deliver LLM applications, agentic workflows, voice automation and enterprise platforms.", PAD + 1 if not ph else 4, y - (18 if not ph else 8), 18.5 if not ph else 16.5, 28 if not ph else 25, 690 if not ph else 330); s.save(f)
both("hero/text", "AI that answers, reasons and gets work done. I'm Mohammed Sohail, a Senior Artificial Intelligence Engineer at Irisstar Technologies in Dubai.", hero_text)
def cta(name, label, w, primary, ic, phone_w):
    for W, sfx in ((FULL * w / 100, ""), (phone_w, "-phone")):
        s = Svg(W, 64 if not sfx else 60, label); x = PAD if (primary or not sfx) and name == "linkedin" else 5; bw = W - x - 5
        s.box(x, 6, bw, 46, 11, BLUE if primary else WHITE, None if primary else "#D3DAE6", 1.2); tw = width(label, 15.5, 500); x0 = x + (bw - tw - 26) / 2
        if ic == "linkedin": s.logo("linkedin", x0, 20.500, 17, WHITE if primary else "#0A66C2")
        else: s.icon(ic, x0, 20, 18, WHITE if primary else INK)
        s.t(label, x0 + 26, 34.6, 15.5, 500, WHITE if primary else INK); s.save(f"hero/{name}{sfx}.svg")
cta("linkedin", "Connect on LinkedIn", 25, True, "linkedin", PHONE * .61); cta("email", "Email me", 15.5, False, "mail", PHONE * .39)
put("hero/linkedin", "Connect on LinkedIn", 25, "hero/linkedin-phone@61", "https://www.linkedin.com/in/mohammed-sohail-000254201"); put("hero/email", "Email me", 15.5, "hero/email-phone@39", "mailto:md.sohail.8618@gmail.com")
s = Svg(FULL * .595, 64, ""); s.save("hero/space.svg"); s = Svg(PHONE, 8, ""); s.save("hero/space-phone.svg"); put("hero/space", "", 59.5, "hero/space-phone")

def ui_call(s, x, y, w=252):
    s.win(x, y, w, 222); s.box(x + 14, y + 14, 30, 30, 9, "#E7F7F0", None); s.icon("phone-call", x + 21, y + 21, 16, "#0F7F5B")
    s.t("Inbound call", x + 54, y + 27, 13, 600); s.t("AI receptionist", x + 54, y + 42, 11, 400, MUTE); s.pill("Live", x + w - 14, y + 19, "green", anchor="end", dot=True)
    wave(s, x + 16, y + 76, w - 32, 36, 38)
    s.box(x + 14, y + 104, w - 66, 42, 10, "#F1F4F8", None); s.t("My AC stopped working.", x + 25, y + 122, 11.5); s.t("Can someone come today?", x + 25, y + 137, 11.5)
    s.box(x + 48, y + 154, w - 62, 52, 10, BLUE, None); s.t("Yes. I can book a technician", x + 59, y + 176, 11.5, 400, WHITE); s.t("for 4 pm. Shall I confirm?", x + 59, y + 192, 11.5, 400, WHITE)
def ui_answer(s, x, y, w=268):
    s.win(x, y, w, 236); s.icon("search", x + 15, y + 17, 15, MUTE); s.t("Which contracts renew this quarter?", x + 37, y + 29, 12, 500, room=w - 46); s.path(f"M{x} {y+44}h{w}", HAIR, 1)
    yy = y + 68
    for l in ["Three agreements renew before the", "end of the quarter. One needs a", "decision from finance first."]: s.t(l, x + 16, yy, 12.5, 400, TEXT); yy += 19
    s.t("Evidence", x + 16, y + 140, 11, 600)
    for i, (ic, a, b) in enumerate([("file-text", "Supplier agreement", "clause 4"), ("database", "Finance records", "matched")]):
        q = y + 150 + i * 37; s.box(x + 14, q, w - 28, 31, 8, WHITE); s.icon(ic, x + 23, q + 8, 15, BLUE); s.t(a, x + 46, q + 20, 11.5, 500); s.t(b, x + w - 24, q + 20, 11, 400, MUTE, "end")
def ui_flow(s, x, y, w=252):
    s.win(x, y, w, 222); s.t("Booking workflow", x + 16, y + 29, 13, 600); s.pill("Running", x + w - 14, y + 15, "blue", anchor="end")
    for i, (a, b, d) in enumerate([("Create appointment", "Calendar", 1), ("Update customer record", "CRM", 1), ("Send confirmation", "Waiting for approval", 0)]):
        q = y + 62 + i * 38
        if i < 2: s.path(f"M{x+26} {q+12}v14", "#CBD4E3", 1.4)
        s.dot(x + 26, q, 9, "#0F7F5B" if d else "#FFF3DC", "" if d else 'stroke="#E5B560"')
        s.path(f"M{x+22} {q+.3}l2.900 2.900 5.200-5.700" if d else f"M{x+26} {q-4}v4.300l2.600 1.600", WHITE if d else "#A05F00", 1.7); s.t(a, x + 44, q - 1, 12.5, 500); s.t(b, x + 44, q + 13, 11, 400, MUTE if d else "#A05F00")
    bw = s.button("Approve", x + 16, y + 180, h=28); s.button("Edit", x + 24 + bw, y + 180, False, h=28)
def hero_art(W, f):
    alt = "Three product views: a live AI phone call, an answer with evidence, and a workflow waiting for approval"
    if W == FULL: s = Svg(W, 456, alt); silk(s, 226, 92, 330, 104, .15, op=.8); ui_call(s, 14, 84); ui_answer(s, 289, 124); ui_flow(s, 580, 62)
    else: s = Svg(W, 700, alt); silk(s, 350, 70, 620, 110, .15, False, op=.7); ui_call(s, 10, 30); ui_answer(s, 62, 228); ui_flow(s, 14, 440)
    s.save(f)
both("hero/art", "Three illustrated product views: a live AI phone call, an answer with evidence, and a workflow waiting for approval", hero_art)

STACK = [("openai", "OpenAI"), ("claude", "Claude"), ("microsoftazure", "Azure"), ("googlecloud", "Google Cloud"), ("twilio", "Twilio"), ("deepgram", "Deepgram"), ("elevenlabs", "ElevenLabs"), ("fastapi", "FastAPI")]
def stack(W, f):
    ph = W == PHONE; per = 4 if not ph else 2; n = len(STACK); s = Svg(W, 146 if not ph else 208, "Tools I build with: " + ", ".join(x for _, x in STACK)); s.t("Tools I build with", W / 2, 32, 14, 500, MUTE, "middle")
    if not ph:
        ws = [width(t, 16, 600) + 28 for _, t in STACK]
        for r in range(2):
            row = STACK[r * 4:r * 4 + 4]
            for i, (l, t) in enumerate(row): x = 80 + i * 180; s.logo(l, x, 58 + r * 40, 20, "#7B869B"); s.t(t, x + 29, 74 + r * 40, 16.5, 600, "#667086")
    else:
        for i, (l, t) in enumerate(STACK): x = 40 + i % 2 * 150; y = 58 + i // 2 * 37; s.logo(l, x, y, 19, "#7B869B"); s.t(t, x + 28, y + 15, 15.5, 600, "#667086")
    s.save(f)
both("hero/stack", "Tools I build with: OpenAI, Claude, Azure, Google Cloud, Twilio, Deepgram, ElevenLabs, FastAPI", stack)
for i, pair in enumerate([[("11", "projects"), ("7", "live websites")], [("2022", "career start"), ("4", "languages spoken")]]):
    s = Svg(HALF, 118, ", ".join(f"{a} {b}" for a, b in pair)); s.path(f"M{0 if i else PAD} 8H{HALF - PAD if i else HALF}M{0 if i else PAD} 112H{HALF - PAD if i else HALF}", HAIR, 1)
    for j, (a, b) in enumerate(pair): x = PAD + 6 + j * 208; s.t(a, x, 62, 42, 600); s.t(b, x + 1, 90, 15, 400, MUTE)
    s.save(f"hero/facts-{i+1}.svg"); p = Svg(PHONE, 104 if i == 0 else 98, s.title); p.path(f"M4 {98 if i == 0 else 92}H336" + ("M4 8H336" if i == 0 else ""), HAIR, 1)
    for j, (a, b) in enumerate(pair): x = 6 + j * 172; p.t(a, x, 52 - i * 6, 36, 600); p.t(b, x + 1, 78 - i * 6, 15, 400, MUTE)
    p.save(f"hero/facts-{i+1}-phone.svg"); put(f"hero/facts-{i+1}", s.title, 50, True)

# ================================================================== section headings
def section(key, title, text):
    lines = title.split("|"); ls = wrap(text, 16.5, HALF - 26); h = max(98 + 44 * len(lines), 82 + 26 * len(ls))
    s = Svg(HALF, h, " ".join(lines)); y = 100
    for l in lines: s.t(l, PAD, y, 40, 600, room=HALF - 8); y += 44
    s.save(f"{key}/title.svg"); p = Svg(PHONE, 62 + 40 * len(lines), " ".join(lines)); y = 72
    for l in lines: p.t(l, 4, y, 36, 600, room=PHONE - 8); y += 40
    p.save(f"{key}/title-phone.svg"); put(f"{key}/title", " ".join(lines), 50, True)
    s = Svg(HALF, h, text); s.para(text, 12, 88, 16.5, 26, HALF - 24); s.save(f"{key}/intro.svg")
    s = Svg(PHONE, 16 + 24 * len(wrap(text, 16, PHONE - 8)), text); s.para(text, 4, 16, 16, 24, PHONE - 8); s.save(f"{key}/intro-phone.svg"); put(f"{key}/intro", text, 50, f"{key}/intro-phone")

# ================================================================== projects
PAGE.append("project-showcase"); section("projects", "Projects built|for real work", "Eleven projects across voice AI, healthcare, executive intelligence, operations and commerce. The screens are illustrations of each idea.")
def callapp(s, x, y, w, h, side):
    s.win(x, y, w, h, 14); cx = x
    if side:
        s.path(f"M{x+150} {y}v{h}", HAIR, 1); s.t("Calls", x + 16, y + 30, 14, 600)
        for i, (a, b, tn) in enumerate([("AC repair", "Booked", "green"), ("Water leak", "Emergency", "red"), ("New enquiry", "Qualified", "blue"), ("Service plan", "Handed off", "amber")]):
            q = y + 48 + i * 62
            if i == 0: s.box(x + 8, q, 134, 54, 9, "#F3F6FB", None)
            s.t(a, x + 18, q + 21, 12.5, 500); s.pill(b, x + 17, q + 29, tn, 10)
        cx = x + 150
    iw = x + w - cx; s.t("AC repair", cx + 18, y + 30, 15, 600); s.pill("Live", x + w - 16, y + 16, "green", anchor="end", dot=True); wave(s, cx + 18, y + 66, iw - 36, 34, 40 if iw > 290 else 34)
    s.box(cx + 18, y + 94, iw * .66, 30, 9, "#F1F4F8", None); s.t("Can someone come today?", cx + 29, y + 113, 12); q = "Yes. A technician can come at 4 pm."
    bw = width(q, 12) + 24; s.box(x + w - 18 - bw, y + 132, bw, 30, 9, BLUE, None); s.t(q, x + w - 6 - bw, y + 151, 12, 400, WHITE)
    s.path(f"M{cx} {y+180}H{x+w}", HAIR, 1); s.t("Captured from the call", cx + 18, y + 204, 12, 600)
    for i, (ic, a, b) in enumerate([("clipboard-list", "Service", "AC repair"), ("bell", "Priority", "High"), ("calendar-check", "Booking", "Today, 4 pm"), ("headphones", "Handoff", "Not needed")]):
        gx = cx + 18 + i % 2 * ((iw - 28) / 2); gy = y + 216 + i // 2 * 50; s.box(gx, gy, (iw - 46) / 2, 42, 9, WHITE); s.icon(ic, gx + 10, gy + 13, 16, BLUE); s.t(a, gx + 34, gy + 17, 10.5, 400, MUTE); s.t(b, gx + 34, gy + 32, 12, 500)
def feature(W, f):
    ph = W == PHONE; s = Svg(W, 410 if not ph else 640, "Call IQ, multi-tenant AI voice agent platform"); x0 = PAD if not ph else 2; s.box(x0, 10, W - x0 * 2, s.h - 16, 20, s.grad("#EDF2FF", "#E2F1FB"), None)
    tx = x0 + (34 if not ph else 20); s.t("Call IQ", tx, 82 if not ph else 62, 38, 600); y = s.para("A multi-tenant AI voice receptionist that answers inbound calls, qualifies leads, books appointments and spots emergencies.", tx, 116 if not ph else 92, 15.5, 24, 268 if not ph else 296)
    for ic, t in [("phone", "Real-time voice pipeline"), ("workflow", "CRM workflows and human handoff"), ("activity", "Transcripts, summaries, analytics")] if not ph else []: s.icon(ic, tx, y - 2, 17, BLUE); s.t(t, tx + 27, y + 12, 14, 500); y += 29
    s.link("calliqlabs.com", tx, (y + 26) if not ph else y + 8, 15.5)
    if ph: callapp(s, x0 + 16, 262, W - x0 * 2 - 32, 330, False)
    else: callapp(s, 350, 46, 462, 328, True)
    s.save(f)
both("projects/call-iq", "Call IQ, multi-tenant AI voice agent platform. Visit calliqlabs.com", feature, "https://calliqlabs.com/")

def m_klaros(s):
    P = [(40, 40), (96, 78), (52, 128), (118, 164), (30, 196), (88, 14), (372, 44), (392, 118), (368, 188), (330, 26)]
    for a, b in [(0, 1), (1, 2), (2, 3), (2, 4), (0, 5), (1, 5), (6, 7), (7, 8), (6, 9), (1, 3)]: s.path(f"M{P[a][0]} {P[a][1]}L{P[b][0]} {P[b][1]}", "#A9BBF5", 1.2)
    for i, p in enumerate(P): s.dot(*p, 5 + i % 3, WHITE, f'stroke="{BLUE}" stroke-width="1.8"')
    x, y = 108, 34; s.win(x, y, 232, 172); s.t("Executive brief", x + 16, y + 27, 13, 600); s.pill("Draft", x + 218, y + 14, "gray", anchor="end")
    for i, w in enumerate([198, 184, 126]): s.box(x + 16, y + 44 + i * 13, w, 6, 3, "#E6EBF3", None)
    for i, (ic, t) in enumerate([("file-text", "Board memo"), ("database", "Operations data")]): q = x + 14 + i * 94; s.box(q, y + 90, 90 if i == 0 else 114, 25, 7, BLUE_S, None); s.icon(ic, q + 7, y + 96, 13, BLUE); s.t(t, q + 24, y + 106.5, 10.5, 500, BLUE)
    b = s.button("Approve", x + 16, y + 130); s.button("Ask for evidence", x + 24 + b, y + 130, False)
def m_hospital(s):
    x, y = 48, 30; s.win(x, y, 316, 190); s.box(x + 14, y + 14, 32, 32, 16, "#E3F4F2", None); s.icon("user-round", x + 21, y + 21, 18, "#0B7C78"); s.t("Patient record", x + 56, y + 28, 13, 600); s.t("One record, every department", x + 56, y + 43, 11, 400, MUTE); s.icon("lock", x + 286, y + 22, 15, MUTE)
    s.path(f"M{x+16} {y+78}h70q5-10 10 0h8l5 8 8-34 9 46 6-20h10q7-14 14 0h72q5-10 10 0h8l5 8 8-34 9 46 6-20h12", "#0B9A94", 2)
    for i, (a, b, tn) in enumerate([("Consultation", "Signed", "green"), ("Laboratory", "Validated", "blue"), ("Pharmacy", "Dispensed", "gray")]): q = y + 106 + i * 27; s.path(f"M{x} {q-1}h316", HAIR, 1); s.t(a, x + 16, q + 17, 12, 500); s.pill(b, x + 302, q + 4, tn, 10, "end")
def m_aviation(s):
    s.path("M30 176Q190-40 386 96", "#7FA6E8", 1.8, 'stroke-dasharray="1 7"'); s.dot(30, 176, 5, "#2C6BD8"); s.dot(386, 96, 5, "#2C6BD8"); s.add('<g transform="translate(330 38) rotate(68)">'); s.icon("plane", -13, -13, 26, INK, 1.7); s.add("</g>")
    x, y = 62, 70; s.win(x, y, 288, 150); s.t("Triage queue", x + 16, y + 27, 13, 600); s.pill("Clinician on duty", x + 274, y + 13, "blue", anchor="end")
    for i, (a, b, c, tn) in enumerate([("Chest discomfort", "In flight", "Urgent", "red"), ("Medication query", "At gate", "Review", "amber"), ("Follow-up", "Landed", "Handed off", "green")]): q = y + 42 + i * 35; s.path(f"M{x} {q}h288", HAIR, 1); s.t(a, x + 16, q + 22, 12, 500); s.t(b, x + 134, q + 22, 11.5, 400, MUTE); s.pill(c, x + 274, q + 8, tn, 10, "end")
def m_halla(s):
    x, y = 78, 24; s.win(x, y, 256, 200, 16); s.dot(x + 30, y + 30, 13, "#FFE9D6"); s.icon("languages", x + 22.500, y + 22.500, 15, "#C2571A"); s.t("Halla receptionist", x + 52, y + 28, 12.5, 600); s.t("Arabic and English", x + 52, y + 42, 10.5, 400, MUTE); s.path(f"M{x} {y+56}h256", HAIR, 1)
    ar = "هلا، كيف أقدر أساعدك؟"; w = width(ar, 13, "ar", 0) + 26; s.box(x + 14, y + 70, w, 34, 11, "#F1F4F8", None); s.t(ar, x + 27, y + 92, 13, "ar", INK, track=0)
    s.box(x + 82, y + 113, 160, 32, 11, "#D9622B", None); s.t("Can I book for Sunday?", x + 94, y + 133, 12, 400, WHITE); s.box(x + 14, y + 154, 172, 32, 11, "#F1F4F8", None); s.t("Yes. Morning or evening?", x + 26, y + 174, 12)
def m_gco(s):
    x, y = 36, 28; s.win(x, y, 340, 194); s.path(f"M{x+128} {y}v194", HAIR, 1); s.t("Queue", x + 14, y + 26, 13, 600)
    for i, (a, tn) in enumerate([("Support", "#7A5AF0"), ("Moderation", "#D9468B"), ("Community", "#E28A1C"), ("Support", "#7A5AF0")]):
        q = y + 38 + i * 37
        if i == 0: s.box(x + 7, q, 114, 33, 8, "#F4F2FE", None)
        s.dot(x + 25, q + 16.500, 8.500, tn, 'opacity=".9"'); s.t(a, x + 41, q + 20.500, 11.5, 500)
    s.t("Operator", x + 144, y + 26, 13, 600); s.pill("Assigned", x + 326, y + 12, "green", anchor="end"); s.box(x + 144, y + 46, 136, 28, 9, "#F1F4F8", None); s.box(x + 154, y + 57, 100, 6, 3, "#CCD5E3", None); s.box(x + 176, y + 82, 150, 42, 9, "#6A49E6", None)
    for i, w in enumerate((124, 84)): s.box(x + 188, y + 94 + i * 12, w, 6, 3, "#C9BCFA", None)
    s.box(x + 144, y + 144, 182, 36, 9, WHITE); s.icon("badge-check", x + 154, y + 154, 16, "#0F7F5B"); s.t("Reviewed by team lead", x + 178, y + 166.500, 11.5, 500)
def m_medluxe(s):
    for (a, b, c, d), k in zip([(58, 170, 206, 40), (58, 170, 300, 92), (58, 170, 384, 38)], (0, 1, 2)): s.path(f"M{a} {b}Q{(a+c)//2} {d-62} {c} {d}", "#86C7D2", 1.8); s.dot(c, d, 5, "#0E8CA8")
    s.dot(58, 170, 12, "#0E8CA8", 'opacity=".18"'); s.dot(58, 170, 6, "#0E8CA8"); x, y = 92, 92; s.win(x, y, 284, 124); s.t("Your treatment journey", x + 16, y + 27, 13, 600); s.path(f"M{x+38} {y+62}h208", "#D6E0EA", 2); s.path(f"M{x+38} {y+62}h139", "#0E8CA8", 2)
    for i, t in enumerate(["Enquire", "Shortlist", "Book", "Travel"]):
        cx = x + 38 + i * 69.300; on = i < 2; s.dot(cx, y + 62, 9, "#0E8CA8" if on else WHITE, 'stroke="#0E8CA8" stroke-width="1.8"')
        if on: s.path(f"M{cx-3.800} {y+62.300}l2.700 2.700 4.900-5.300", WHITE, 1.7)
        elif i == 2: s.dot(cx, y + 62, 3.500, "#0E8CA8")
        s.t(t, cx, y + 89, 11.5, 500, INK if i < 3 else MUTE, "middle")
    s.t("One coordinator, start to finish", x + 142, y + 110, 10.5, 400, MUTE, "middle")
def m_beauty(s):
    x, y = 40, 28; s.win(x, y, 332, 194); s.t("New arrivals", x + 16, y + 28, 13, 600); s.icon("shopping-bag", x + 300, y + 14, 17, INK)
    for i, (t, bg, c) in enumerate([("Face oil", "#FBEBDD", "#C98A4B"), ("Day cream", "#EAF3E4", "#6E9B5B"), ("Body balm", "#F8E8EC", "#C4738A")]):
        q = x + 16 + i * 102; s.box(q, y + 44, 96, 104, 10, bg, None); cx = q + 48
        if i == 0: s.box(cx - 15, y + 82, 30, 48, 7, c, None); s.box(cx - 6, y + 70, 12, 13, 2, mix(c, "#FFFFFF", .35), None); s.box(cx - 3.500, y + 58, 7, 13, 3.500, "#5B4632", None); s.box(cx - 9, y + 98, 18, 14, 2, "#FFF6EC", None)
        if i == 1: s.box(cx - 25, y + 94, 50, 34, 8, c, None); s.box(cx - 27, y + 80, 54, 16, 5, mix(c, "#FFFFFF", .5), None); s.box(cx - 13, y + 104, 26, 12, 2, "#F4FAF0", None)
        if i == 2: s.box(cx - 14, y + 68, 28, 50, 6, c, None); s.box(cx - 10, y + 117, 20, 13, 3, mix(c, "#FFFFFF", .45), None); s.box(cx - 8, y + 82, 16, 18, 2, "#FDF1F4", None)
        s.t(t, q + 2, y + 167, 12, 500); s.t("Natural", q + 2, y + 182, 10.5, 400, MUTE)
def m_kith(s):
    x, y = 36, 32; s.win(x, y, 156, 184); s.t("Current platform", x + 14, y + 26, 12.5, 600)
    for i, w in enumerate((128, 128, 128)): s.box(x + 14, y + 42 + i * 43, w, 36, 7, "#EFF2F6", "#DDE3EC"); s.box(x + 24, y + 57 + i * 43, 70 - i * 12, 6, 3, "#BFC8D8", None)
    s.dot(206, 124, 15, BLUE); s.path("M199.500 124h12.500m-5-5 5 5-5 5", WHITE, 1.9); x = 220; s.win(x, y, 156, 184); s.t("Migration plan", x + 14, y + 26, 12.5, 600)
    for i, (t, d) in enumerate([("Architecture review", 1), ("Technical audit", 1), ("Migration path", 0), ("Rollout steps", 0)]):
        q = y + 52 + i * 33; s.box(x + 14, q - 8, 16, 16, 5, BLUE if d else WHITE, None if d else "#C4CEDD", 1.4)
        if d: s.path(f"M{x+18.200} {q+.2}l2.600 2.600 4.800-5.200", WHITE, 1.7)
        s.t(t, x + 38, q + 4, 11.5, 500, INK if d else TEXT)
def m_brandora(s):
    x, y = 30, 40; s.win(x, y, 142, 168); s.t("Brand kit", x + 14, y + 27, 12.5, 600); s.t("Aa", x + 13, y + 80, 44, 600, "#B0306F")
    for i, c in enumerate(("#B0306F", "#F0A3C4", "#2B1B3D", "#F6E7D8")): s.box(x + 14 + i * 29, y + 100, 24, 24, 7, c, None)
    s.box(x + 14, y + 138, 86, 6, 3, "#E6EBF3", None); s.box(x + 14, y + 150, 58, 6, 3, "#E6EBF3", None); x, y = 156, 24; s.win(x, y, 226, 196); s.t("Sales assistant", x + 16, y + 28, 13, 600); s.pill("On brand", x + 212, y + 14, "green", anchor="end")
    s.box(x + 16, y + 46, 194, 96, 10, "#FCF3F8", None); s.t("Hello, thanks for reaching out.", x + 28, y + 68, 12, 400)
    for i, w in enumerate((168, 160, 104)): s.box(x + 28, y + 84 + i * 15, w, 6, 3, "#EBCBDB", None)
    b = s.button("Send", x + 16, y + 154); s.button("Change tone", x + 24 + b, y + 154, False)
def m_construction(s):
    s.path("M24 220H388", "#D9C08A", 2)
    for c, (h, d) in enumerate([(4, 4), (6, 5), (5, 3)]):
        for r in range(h): on = r < d; s.box(34 + c * 46, 196 - r * 26, 40, 21, 3, "#F2B63C" if on else "#FFFDF6", "#E0A22A" if on else "#E3CD97", 1.2); [s.box(40 + c * 46 + k * 11, 201 - r * 26, 6, 11, 1, "#FFF3D2" if on else "#F6EBCB", None) for k in range(3)]
    s.path("M182 220V34M182 42H64M182 34l-46 8M182 34l22 8h-22M78 42v10", "#8A6412", 2.2); x, y = 212, 48; s.win(x, y, 166, 158); s.t("Site progress", x + 14, y + 27, 13, 600)
    for i, (t, v) in enumerate([("Structure", 1), ("Facade", .62), ("Interiors", .3)]): q = y + 52 + i * 33; s.t(t, x + 14, q, 11.5, 500); s.box(x + 14, q + 7, 138, 7, 3.500, "#EFF2F6", None); s.box(x + 14, q + 7, 138 * v, 7, 3.500, "#E0982B", None)

PROJECTS = [
    ("klaros", "Klaros AI", "Executive operating system that connects company knowledge, evidence and approvals.", "meetklaros.com", ("#EEF1FF", "#E3E9FF"), m_klaros, "Executive operating system"),
    ("hospital", "Hospital Management System", "IST Health: every department of a hospital working from one patient record.", "ist.irisstar.tech", ("#E8F8F5", "#DDF1F3"), m_hospital, "IST Health, for hospitals and clinics"),
    ("aviation", "Aviation Tele Triage", "Clinical triage for aviation, with governed queues, handoff and incident handling.", "aviationtriage.irisstar.tech", ("#EAF3FF", "#DDEBFB"), m_aviation, "Clinical workflow platform"),
    ("halla", "Halla AI", "An AI product initiative for the Middle East, in Arabic and English.", "hallaai.com", ("#FFF3EA", "#FFE7D6"), m_halla, "AI product initiative for the Middle East"),
    ("gco", "GCO", "Global Conversation Operations: chat support and moderation run by people.", "globalconversationoperations.com", ("#F3F0FF", "#E9E3FF"), m_gco, "Global Conversation Operations"),
    ("medluxe", "MedLuxe Travels", "Medical travel, from exploring options to coordinated enquiries and trips.", "medluxetravel.com", ("#E9F8FA", "#D9F0F4"), m_medluxe, "Medical travel platform"),
    ("clean-beauty", "Clean Beauty Room", "E-commerce for natural and organic beauty and personal care.", "", ("#FFF6EF", "#FBEDE6"), m_beauty, "Clean beauty e-commerce platform"),
    ("kith", "Kith", "Engineering audit and migration planning for an Indian social platform.", "", ("#EFF3FA", "#E3EAF6"), m_kith, "Social platform engineering audit and migration"),
    ("brandora", "Brandora", "AI brand assistant and sales MVP: scope, architecture and workflows.", "", ("#FDF0F6", "#F9E3EE"), m_brandora, "AI brand assistant and sales MVP"),
    ("construction", "AI Construction Monitoring", "An initiative exploring site capture, progress visibility and reporting.", "", ("#FFF9E9", "#FFF0CC"), m_construction, "Site monitoring and reporting"),
]
for key, name, desc, site, (c1, c2), mock, kind in PROJECTS:
    def card(W, f):
        ph = W == PHONE; x, k = (PAD, 1) if not ph else (2, 336 / 411); cw = W - x * 2; ah = 238 * k; m = 22 if not ph else 18; ls = wrap(desc, 15 if not ph else 15.5, cw - m * 2)
        H = 414 if not ph else 8 + ah + 72 + len(ls) * 23 + 44; s = Svg(W, H, f"{name}. {desc}"); s.box(x, 8, cw, H - 16, 18, WHITE, HAIR, 1)
        s.defs.append(f'<clipPath id="v"><path d="M{x+.5} {8+ah:.1f}V26q0-17.500 17.500-17.500h{cw-36}q17.500 0 17.500 17.500V{8+ah:.1f}z"/></clipPath>')
        s.add(f'<g clip-path="url(#v)"><rect width="{W}" height="{8+ah:.1f}" fill="{s.grad(c1, c2)}"/><g transform="translate({x} 8) scale({k:.4f})">'); mock(s); s.add("</g></g>"); y = 8 + ah + 38; s.t(name, x + m, y, 20, 600, room=cw - m * 2)
        y = s.para(desc, x + m, y + 26, 15 if not ph else 15.5, 22.5 if not ph else 23, cw - m * 2); s.link(site or "See the architecture", x + m, 378 if not ph else y + 14, 14.5 if not ph else 15, icon="arrow-up-right" if site else "arrow-down"); s.save(f)
    duo(f"projects/{key}", f"{name}, {kind}. " + (f"Visit {site}" if site else "See the architecture"), card, f"https://{site}/" if site else "#system-architecture")

# ================================================================== architecture
PAGE.append("system-architecture"); section("architecture", "Architecture you|can follow", "How each system fits together, from the first input to the final action, with the services and controls behind it.")
def arch(key, title, sub, layers, alt):
    def draw(W, f):
        ph = W == PHONE; x0 = PAD if not ph else 2; inner = W - x0 * 2; lab = 122 if not ph else 0; m = 34 if not ph else 24; plan = []; y = 112 if not ph else 100 + 19 * (len(wrap(sub, 14, inner - m * 2)) - 1)
        for label, nodes, mode in layers:
            per = (len(nodes) if len(nodes) <= 6 else math.ceil(len(nodes) / 2)) if not ph else (1 if len(nodes) == 1 else 2)
            two = any(b for _, b, _ in nodes); per = 1 if ph and two and len(nodes) == 3 else per; nh = (60 if two else 46) if not (mode == "hero") else 58; rows = math.ceil(len(nodes) / per); top = y + (34 if ph else 0); plan.append((label, nodes, mode, per, nh, rows, y, top)); y = top + rows * (nh + 8) - 8 + 46
        y -= 10; s = Svg(W, y + 8, f"{title} architecture"); s.box(x0, 10, inner, y - 12, 18, WHITE, HAIR, 1); s.t(title, x0 + m - 6, 52, 21, 600); yy = 76
        for l in wrap(sub, 14, inner - m * 2): s.t(l, x0 + m - 6, yy, 14, 400, MUTE); yy += 19
        for i, (label, nodes, mode, per, nh, rows, ly, top) in enumerate(plan):
            ax = x0 + m + lab; aw = inner - m * 2 - lab; g = ((14 if len(nodes) == 5 else 22) if mode == "flow" else 10) if not ph else (18 if mode == "flow" else 8); s.t(label, x0 + m - 6, (top + (rows * (nh + 8) - 8) / 2 + 4.500) if not ph else ly + 14, 13.5, 600, INK, room=lab - 8 if lab else None)
            bh = rows * (nh + 8) - 8; s.box(ax - 10, top - 10, aw + 20, bh + 20, 14, "#F2F5FA" if mode != "hero" else BLUE_S, None)
            if i: cx = (ax + aw / 2) if not ph else W - x0 - m - 14; e = top - 10; b = e - (26 if not ph else 24); s.path(f"M{cx:.1f} {b+3:.1f}V{e-3:.1f}M{cx-4:.1f} {e-7:.1f}l4 4 4-4", BLUE, 1.8)
            for r in range(rows):
                row = nodes[r * per:(r + 1) * per]; k = len(row); nw = (aw - (k - 1) * g) / k; ny = top + r * (nh + 8)
                for j, (a, b, ic) in enumerate(row):
                    nx = ax + j * (nw + g); hi = mode == "hero"; s.box(nx, ny, nw, nh, 10, BLUE if hi else WHITE, None if hi else "#DEE4ED", 1, "" if hi else 'filter="url(#n)"'); c = nx + (9 if len(nodes) == 5 and not ph else 12); col = WHITE if hi else INK
                    if ic:
                        isz = 18 if nw > 100 or ph else 16
                        s.logo(ic[1:], c, ny + (nh - isz) / 2, isz, WHITE if hi else None) if ic[0] == "@" else s.icon(ic, c, ny + (nh - isz) / 2, isz, WHITE if hi else BLUE); c += isz + 8
                    fs = 13 if nw > 104 else 12.5; ls = wrap(a, fs, nx + nw - 6 - c, 500)
                    if b: s.t(a, c, ny + nh / 2 - 3, fs, 500, col, room=nx + nw - 4 - c); s.t(b, c, ny + nh / 2 + 14, 11.5, 400, "#D8E2FF" if hi else MUTE, room=nx + nw - 4 - c)
                    else: [s.t(l, c, ny + nh / 2 + 4.600 - (len(ls) - 1) * 7.500 + q * 15, fs, 500, col, room=nx + nw - 4 - c) for q, l in enumerate(ls)]
                    if mode == "flow" and j < len(row) - 1: s.path(f"M{nx+nw+g/2-2.500:.1f} {ny+nh/2-4.500}l4.500 4.500-4.500 4.500", "#8FA0BC", 1.7)
        s.defs.append('<filter id="n" x="-10%" y="-10%" width="120%" height="140%"><feDropShadow dx="0" dy="1" stdDeviation="1.4" flood-color="#0A1A3F" flood-opacity=".07"/></filter>'); s.save(f)
    both(f"architecture/{key}", alt, draw)
arch("call-iq", "Call IQ", "Audio streams over WebSockets, orchestrated with Vapi", [
    ("During the call", [("Caller", "inbound call", "phone"), ("Twilio", "telephony", "@twilio"), ("Deepgram", "speech to text", "@deepgram"), ("OpenAI", "dialogue", "@openai"), ("ElevenLabs", "voice reply", "@elevenlabs")], "flow"),
    ("Services", [("Call sessions", "Python", "@python"), ("Tenant settings", "FastAPI", "@fastapi"), ("Business rules", "event-driven", "settings-2"), ("Integrations", "REST APIs", "workflow")], ""),
    ("Data", [("PostgreSQL", "", "@postgresql"), ("Redis", "", "@redis"), ("Docker", "", "@docker")], ""),
    ("After the call", [("Structured extraction", "details, priority, summary", "scan-line"), ("CRM workflows", "customer records", "users"), ("Human handoff", "when a person is needed", "headphones")], "")],
    "Call IQ architecture. A caller reaches Twilio telephony, Deepgram speech to text, OpenAI dialogue and ElevenLabs voice, streamed over WebSockets and orchestrated with Vapi. Python and FastAPI services run call sessions, tenant settings, business rules and integrations on PostgreSQL, Redis and Docker. After the call, structured extraction feeds CRM workflows, dashboards and human handoff.")
arch("klaros", "Klaros AI", "From scattered company knowledge to an approved decision", [
    ("Sources", [("Company knowledge", "", "file-text"), ("External information", "", "globe"), ("Internal workflows", "", "workflow")], ""),
    ("Knowledge", [("RAG pipeline", "embeddings, vector search", "search"), ("Evidence extraction", "structured knowledge", "scan-line"), ("Company graph", "people, facts, links", "network")], "flow"),
    ("Decision", [("Executive reasoning", "LLMs", "message-square"), ("Approval", "a person decides", "badge-check"), ("Action", "business workflows", "check")], "flow"),
    ("Platform", [("Python backend APIs", "", "@python"), ("Integrations", "", "layers")], "")],
    "Klaros AI architecture. Company knowledge, external information and internal workflows feed a RAG pipeline, evidence extraction and a company graph, which support executive reasoning with LLMs, an approval step and action, on Python backend APIs and integrations.")
arch("hospital", "Hospital Management System", "Every step and every department writes to one patient record", [
    ("Patient journey", [("Register", "", ""), ("Triage", "", ""), ("Consult", "", ""), ("Treat", "", ""), ("Results", "", ""), ("Discharge", "", "")], "flow"),
    ("Core", [("Unified patient record", "shared by every department", "database")], "hero"),
    ("Departments", [("Outpatient", "", ""), ("Emergency", "", ""), ("Inpatient", "", ""), ("Nursing", "", ""), ("Theatre", "", ""), ("Laboratory", "", ""), ("Radiology", "", ""), ("Blood bank", "", ""), ("Pharmacy", "", ""), ("Billing", "", ""), ("Insurance", "", "")], ""),
    ("Controls", [("Role-based access", "", "key-round"), ("Audit trails", "", "clipboard-list"), ("Signed records", "", "lock"), ("English, Arabic", "", "languages")], "")],
    "Hospital Management System architecture. The patient journey from registration through triage, consultation, treatment, results and discharge writes to one unified patient record shared by outpatient, emergency, inpatient, nursing, theatre, laboratory, radiology, blood bank, pharmacy, billing and insurance, with role-based access, audit trails, signed-record controls, and English and Arabic.")
arch("aviation", "Aviation Tele Triage", "Governed clinical workflows behind an authenticated API", [
    ("Access", [("Signed-in users", "", "user-round"), ("Authentication", "", "key-round"), ("Secure API", "", "shield-check")], "flow"),
    ("Workflows", [("Governance", "", "landmark"), ("Queue management", "", "clipboard-list"), ("Clinical handoff", "", "stethoscope"), ("Incident handling", "", "bell")], ""),
    ("Platform", [("Google Cloud Run", "", "@googlecloud"), ("Runtime configuration", "", "settings-2"), ("Security verification", "", "lock")], "")],
    "Aviation Tele Triage architecture. Signed-in users pass authentication to a secure API that serves governance, queue management, clinical handoff and incident handling, on Google Cloud Run with runtime configuration and security verification.")
FLOWS = [("Halla AI", "Product website|Backend workflows|AI integration|Implementation"), ("GCO", "Conversations|Queues|Operator|Team lead|Reporting"), ("MedLuxe Travels", "Explore|Enquire|Shortlist|Book|Travel"), ("Clean Beauty Room", "Product catalogue|Product discovery|Online retail"),
         ("Kith", "Existing platform|Architecture review|Assessment|Migration plan"), ("Brandora", "Product scoping|Architecture|AI workflows|Proposal"), ("AI Construction Monitoring", "Site information|AI workflow|Progress|Reporting")]
def flows(W, f):
    ph = W == PHONE; x0 = PAD if not ph else 2; m = 28 if not ph else 16; rows = []; y = 84
    for n, st in FLOWS:
        st = st.split("|"); x = x0 + m + (196 if not ph else 0); xs = x; cy = y + (0 if not ph else 28); pos = []
        for t in st:
            w = width(t, 12.5, 500) + 20
            if ph and x + w > W - x0 - m: x = xs; cy += 36
            pos.append((x, cy, w, t)); x += w + 18
        rows.append((n, y, pos)); y = cy + (58 if not ph else 54)
    s = Svg(W, y + 4, "Workflows for seven more projects"); s.box(x0, 10, W - x0 * 2, y - 8, 18, WHITE, HAIR, 1); s.t("Seven more, step by step", x0 + m, 52, 21, 600)
    for i, (n, ry, pos) in enumerate(rows):
        s.path(f"M{x0+m} {ry-10}H{W-x0-m}", HAIR, 1); s.t(n, x0 + m, ry + (24 if not ph else 14), 14, 600)
        for j, (x, cy, w, t) in enumerate(pos):
            s.box(x, cy + 5, w, 29, 8, "#F2F5FA", None); s.t(t, x + 10, cy + 24, 12.5, 500)
            if j < len(pos) - 1 and pos[j + 1][1] == cy: s.path(f"M{x+w+7} {cy+15.500}l4 4-4 4", "#8FA0BC", 1.6)
    s.save(f)
both("architecture/more", "Workflows. " + " ".join(f"{n}: {t.replace('|', ', ')}." for n, t in FLOWS), flows)

# ================================================================== experience
PAGE.append("work-experience"); section("experience", "Experience", "From infrastructure and production support to senior AI engineering, across the UAE and India.")
ROLES = [
    ("irisstar", "Oct 2026 – Present", "Irisstar Technologies L.L.C-FZ", "Dubai, UAE", "Senior Artificial Intelligence Engineer", ["Build LLM-powered features and business-process automation on Python backends and REST APIs", "Contribute to solution architecture for security, scale and reliability", "Engineer prompts, context and orchestration, and evaluate outputs"]),
    ("call-iq", "Mar 2026 – Sep 2026", "Call IQ Labs", "UAE / Remote", "Artificial Intelligence Engineer", ["Architected and developed a multi-tenant AI voice receptionist", "Engineered real-time voice pipelines over WebSocket audio", "Built post-call extraction, CRM workflows and human handoff"]),
    ("isan", "Sep 2025 – Jan 2026", "ISAN Data Systems Pvt. Ltd.", "Bengaluru, India", "Generative AI Applications Engineer", ["Integrated OpenAI and Microsoft Azure AI into enterprise workflows", "Implemented RAG and vector search over enterprise knowledge", "Built pipelines for classification and information extraction"]),
    ("rakuten", "Aug 2022 – Jul 2025", "Rakuten India Enterprise Pvt. Ltd.", "Bengaluru, India", "Associate Software Engineer", ["Supported enterprise applications, availability and stability", "Led troubleshooting and root-cause analysis for incidents", "Automated operations with Python, SQL and health checks"]),
    ("coss", "Jan 2022 – Jul 2022", "COSS (with Prodevans / Red Hat)", "Bengaluru, India", "IT Infrastructure & Automation Intern", ["Wrote Python automation for Linux administration", "Worked with foundational AWS, Docker, Kubernetes and CI/CD concepts"]),
]
ROLES[3][5][1] = "Investigated incidents through troubleshooting and root-cause analysis"
for i, (key, when, org, place, role, pts) in enumerate(ROLES):
    room = lambda W: W - (46 if W == HALF else 26); fs = lambda W: 14.5 if W == HALF else 15.5; lh = lambda W: 21 if W == HALF else 23
    def org_side(W, f):
        ph = W == PHONE; x = HP(W)[0] + (2 if ph else 0); s = Svg(W, 104 if ph else 68 + sum(len(wrap(p, 14.5, room(W))) * 21 + 7 for p in pts) + 12, f"{when}, {org}, {place}"); s.path(f"M{x} 8H{W if not ph else W-4}", HAIR, 1)
        s.t(when, x, 44, 15, 500, BLUE if i == 0 else MUTE); s.t(org, x, 71, 18 if not ph else 19, 600, room=W - 12); s.t(place, x, 94, 14.5 if not ph else 15, 400, MUTE); s.save(f)
    def role_side(W, f):
        ph = W == PHONE; x = 12 if not ph else 4; h = (68 if not ph else 50) + sum(len(wrap(p, fs(W), room(W))) * lh(W) + 7 for p in pts) + (12 if not ph else 16); s = Svg(W, h, f"{role}. " + ". ".join(pts))
        if not ph: s.path(f"M0 8H{W-PAD}", HAIR, 1)
        s.t(role, x, 45 if not ph else 24, 18 if not ph else 17, 600, room=W - x - 4); y = 73 if not ph else 53
        for q in pts: s.dot(x + 3.500, y - 5, 2.200, "#9AA6BB"); y = s.para(q, x + 16, y, fs(W), lh(W), room(W)) + 7
        s.save(f)
    duo(f"experience/{key}-company", f"{when}, {org}, {place}", org_side); duo(f"experience/{key}-role", f"{role}. " + ". ".join(pts), role_side)

# ================================================================== skills
PAGE.append("skill-set"); section("skills", "Technical skills", "The full toolkit, from model APIs and voice to cloud, data and security.")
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
SKILLS = [next(k for k in SKILLS if k[0] == n) for n in ("ai", "voice", "agents", "rag", "backend", "data", "cloud", "security")]
def skill_plan(items, W):
    pad = HP(W)[0]; m = 22 if W == HALF else 18; x, y, out = pad + m, 72, []; L = [i for i in items.split("|") if "@" in i]; P = [i for i in items.split("|") if "@" not in i]
    for it in L:
        t, lg = it.split("@"); w = width(t, 13.5, 500) + 40
        if x + w > W - pad - 14: x = pad + m; y += 40
        out.append((x, y, w, t, lg)); x += w + 7
    y = y + 62 if L else 86; fs = 14.5 if W == HALF else 15.5; ls = wrap(", ".join([P[0]] + P[1:]), fs, W - pad * 2 - m * 2); return out, ls, y, y + len(ls) * 23 + 14, fs, pad, m
for i, (key, title, items) in enumerate(SKILLS):
    def skill(W, f):
        chips, ls, y, h, fs, pad, m = skill_plan(items, W); h = max(h, skill_plan(SKILLS[i ^ 1][2], W)[3]) if W == HALF else h; s = Svg(W, h, title); s.box(pad, 8, W - pad * 2, h - 16, 18, WHITE, HAIR, 1); s.t(title, pad + m, 48, 18, 600)
        for x, cy, w, t, lg in chips: s.box(x, cy, w, 32, 9, "#F2F5FA", None); s.logo(lg, x + 10, cy + 8, 16); s.t(t, x + 32, cy + 21, 13.5, 500)
        for l in ls: s.t(l, pad + m, y, fs, 400, TEXT); y += 23
        s.save(f)
    duo(f"skills/{key}", f"{title}. The full list is in the text version at the end.", skill)

# ================================================================== education and languages
section("education", "Education and|learning", "A computer science degree, followed by learning programmes from AWS, Microsoft, Google, IBM and Cisco.")
LEARN = [("amazonwebservices", "AWS", "Academy Graduate, Cloud Foundations. Cloud Practitioner Essentials. Foundations / Essentials of Prompt Engineering."), ("microsoft", "Microsoft", "Microsoft Foundry, Generative AI Fundamentals. Azure AI learning modules."), ("google", "Google", "Introduction to Generative AI. Responsible AI."),
         ("ibm", "IBM", "Data Analysis Using Python. Deep Learning Essentials. Python for Data Science. Monitoring / Logging / Alerting."), ("cisco", "Cisco", "Networking Basics.")]
def edu_h(W): return 74 + sum(len(wrap(t, 14 if W == HALF else 15, W - HP(W)[0] * 2 - 88)) * (20 if W == HALF else 22) + 38 for *_, t in LEARN)
def degree(W, f):
    pad = HP(W)[0]; H = edu_h(W) if W == HALF else 452; x = pad + (22 if W == HALF else 18); s = Svg(W, H, "B.Tech, Computer Science & Engineering, Sharnbasva University, Kalaburagi, 2018 to 2022. Languages: English, Hindi, Urdu, Kannada."); s.box(pad, 8, W - pad * 2, 196, 18, s.grad("#EDF2FF", "#E2F1FB"), None); s.icon("graduation-cap", x, 28, 28, BLUE, 1.9)
    s.t("B.Tech, Computer Science", x, 96, 22, 600); s.t("& Engineering", x, 123, 22, 600); s.t("Sharnbasva University, Kalaburagi", x, 156, 15, 400, TEXT); s.t("2018 – 2022", x, 179, 15, 400, TEXT)
    s.box(pad, 216, W - pad * 2, H - 224, 18, WHITE, HAIR, 1); s.t("Languages", x, 252, 18, 600); gap = (H - 224 - 58) / 4
    for i, (l, lv, n) in enumerate([("English", "Full professional", 4), ("Hindi", "Native / bilingual", 5), ("Urdu", "Full professional", 4), ("Kannada", "Limited working", 2)]):
        y = 268 + gap * (i + .5); st = 23 if W == HALF else 16; s.t(l, x, y + 4, 15, 500); s.t(lv, x + (96 if W == HALF else 80), y + 4, 14, 400, MUTE); [s.box(W - x - (5 - j) * st + 3, y - 4, st - 3, 6, 3, BLUE if j < n else "#E3E8F0", None) for j in range(5)]
    s.save(f)
def learning(W, f):
    pad = HP(W)[0]; H = edu_h(W); x = pad + (22 if W == HALF else 18); fs = 14 if W == HALF else 15; s = Svg(W, H, "Professional learning"); s.box(pad, 8, W - pad * 2, H - 16, 18, WHITE, HAIR, 1); s.t("Professional learning", x, 48, 18, 600); y = 84
    for lg, n, t in LEARN: s.logo(lg, x, y - 10, 24); s.t(n, x + 40, y, 15, 600); y = s.para(t, x + 40, y + 21, fs, 20 if W == HALF else 22, W - pad * 2 - 88) + 17
    s.save(f)
duo("education/degree", "B.Tech, Computer Science & Engineering, Sharnbasva University, Kalaburagi, 2018 to 2022. Languages: English, Hindi, Urdu, Kannada.", degree)
duo("education/learning", "Professional learning. " + " ".join(f"{n}: {t}" for _, n, t in LEARN), learning)

# ================================================================== closing panel
def closing(W, f):
    ph = W == PHONE; x0 = PAD if not ph else 2; H = 306 if not ph else 330; s = Svg(W, H, "Get in touch"); s.defs.append(f'<clipPath id="k"><rect x="{x0}" y="30" width="{W-x0*2}" height="{H-46}" rx="22"/></clipPath>'); s.add(f'<g clip-path="url(#k)"><rect width="{W}" height="{H}" fill="{s.grad("#2450F5", "#1B3FD0")}"/>')
    silk(s, 158 if not ph else 292, 46 if not ph else 26, 210 if not ph else 110, 56 if not ph else 40, .15, not ph, ("#FFFFFF", "#9FE3FF", "#A8F5DC", "#FFD98A"), .7, 410 if not ph else 0, W + (60 if not ph else 0)); s.add("</g>"); tx = x0 + (40 if not ph else 22)
    s.t("Get in touch", tx, 100 if not ph else 88, 46 if not ph else 36, 600, WHITE); y = s.para("Email me about AI engineering, voice systems or automation.", tx + 1, 134 if not ph else 118, 17 if not ph else 16, 25, 340 if not ph else 280, 400, "#DCE6FF"); t = "md.sohail.8618@gmail.com"; w = width(t, 15, 500) + 58; s.box(tx, y + 2, w, 46, 11, WHITE, None); s.icon("mail", tx + 17, y + 16, 18, BLUE); s.t(t, tx + 43, y + 30.500, 15, 500, INK); s.save(f)
both("closing/contact", "Get in touch: email md.sohail.8618@gmail.com about AI engineering, voice systems or automation", closing, "mailto:md.sohail.8618@gmail.com")

# ================================================================== README
def img(name, phone, W, alt):
    src = f'<img src="assets/{name}.svg" width="{W}%" align="top" alt="{escape(alt, quote=True)}">'
    if not phone: return f"<picture>{src}</picture>"
    p, _, pw = (f"{name}-phone" if phone is True else phone).partition("@"); return f'<picture><source media="(max-width: 1150px)" srcset="assets/{p or name}.svg" width="{pw or 100}%">{src}</picture>'
html, mark = "", ""
for it in PAGE:
    if isinstance(it, str): mark = it; continue
    link, name, phone, W, alt = it; i = img(name, phone, W, alt); html += f'<a href="{link}">{i}</a>' if link else f'<a name="{mark}">{i}</a>' if mark else i; mark = ""  # the menu target wraps its heading
text = open(os.path.join(ROOT, "scripts", "cv_text.md")).read().strip()
open(os.path.join(ROOT, "README.md"), "w").write(f"<p>{html}</p>\n\n<details>\n<summary>Read the full CV as text</summary>\n\n{text}\n\n</details>\n")
print("OVERFLOW\n  " + "\n  ".join(BAD) if BAD else "all text fits")
