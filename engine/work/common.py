"""Helpers for this batch: skia vector drawing, digit captions, build entry point."""
import sys, os, re, json, math
import numpy as np, skia
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import lib
from lib import *
OUT = "/home/claude/out"; os.makedirs(OUT, exist_ok=True)
YEL, AFT, INK, DEEP, WHITE = (255, 210, 63), (255, 178, 30), (20, 18, 58), (11, 14, 36), (255, 255, 255)
SOFT = (170, 185, 235)
_FP = {"Bold": "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf", "SemiBold": "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf",
       "Medium": "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf", "Black": "/home/claude/Poppins-Black.ttf"}
if not os.path.exists(_FP["Black"]):
    from fontTools.ttLib import TTFont
    _f = TTFont(os.path.join(os.path.dirname(HERE), "assets/fonts/poppins-latin-900-normal.woff2")); _f.flavor = None; _f.save(_FP["Black"])
_tf = {w: skia.Typeface.MakeFromFile(p) for w, p in _FP.items()}
_fcache = {}
def font(sz, w="Bold"):
    k = (round(sz, 1), w)
    if k not in _fcache:
        f = skia.Font(_tf[w], k[0]); f.setEdging(skia.Font.Edging.kAntiAlias); f.setSubpixel(True); _fcache[k] = f
    return _fcache[k]
def col(c, a=1.0):
    return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(max(0, min(1, a)) * 255))
def fill(c, a=1.0, blur=0, shader=None):
    p = skia.Paint(AntiAlias=True, Color=col(c, a))
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if shader: p.setShader(shader)
    return p
def line(c, w, a=1.0, blur=0, dash=None):
    p = fill(c, a, blur); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w)
    p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if dash: p.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
    return p
def lin(x0, y0, x1, y1, cs, pos=None):
    return skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [c if isinstance(c, int) else col(c[:3], c[3] if len(c) > 3 else 1) for c in cs], pos)
def rad(x, y, r, cs, pos=None):
    return skia.GradientShader.MakeRadial((x, y), r, [col(c[:3], c[3] if len(c) > 3 else 1) for c in cs], pos)
def poly(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p
def txt(c, x, y, s, size, color=WHITE, a=1.0, w="Bold", anchor="m", stroke=None, maxw=1000):
    """y is the vertical middle of the capitals"""
    f = font(size, w); tw = f.measureText(s)
    if tw > maxw: size *= maxw / tw; f = font(size, w); tw = f.measureText(s)
    x0 = x - tw / 2 if anchor == "m" else x - tw if anchor == "r" else x
    y0 = y + size * 0.35
    st = size * 0.13 if stroke is None else stroke
    if st: c.drawString(s, x0, y0, f, line((0, 0, 0), st, a))
    c.drawString(s, x0, y0, f, fill(color, a))
    return tw
def pop(t, t0, d=0.35): return 0 if t < t0 else eob((t - t0) / d)
def fade(t, a, b, d=0.35): return ease((t - a) / d) * (1 - ease((t - b) / d))
def to_skia(im): return skia.Image.fromarray(np.ascontiguousarray(np.asarray(im.convert("RGBA"))), colorType=skia.kRGBA_8888_ColorType)
_so = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
_mips = {}
def img_at(c, im, cx, cy, w, h=None, a=1.0, rot=0):
    h = h or w * im.height() / im.width()
    if id(im) not in _mips: _mips[id(im)] = im.withDefaultMipmaps()
    c.save(); c.translate(cx, cy); c.rotate(rot)
    c.drawImageRect(_mips[id(im)], skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), _so, skia.Paint(AntiAlias=True, Alphaf=max(0, min(1, a))))
    c.restore()
def glow(c, x, y, r, color, a=0.6):
    c.drawCircle(x, y, r, fill(color, 1, shader=rad(x, y, r, [(*color, a), (*color, a * .35), (*color, 0)], [0, .4, 1])))

class Video:
    """LINES use {spoken|CAPTION} where the caption should show digits."""
    def __init__(s, num, title, lines, gaps, hl, seed, tint, cap_y=1390, bg=None):
        s.n, s.title, s.P = num, title, f"{HERE}/v{num:03d}"
        s.raw = lines + [CTA]; s.gaps = gaps + [0.6]
        s.spoken = [re.sub(r"\{([^|]*)\|[^}]*\}", r"\1", l) for l in s.raw]
        s.hl = {w.upper() for w in hl.split()} | {"FOLLOW", "BRAINQUAKE", "BREAK"}
        s.cap_y = cap_y
        if len(sys.argv) > 1 and sys.argv[1] == "voice":
            info, T = tts(s.spoken, s.gaps, s.P); print(num, round(T, 2), [round(d["start"], 2) for d in info]); sys.exit()
        s.tim = json.load(open(s.P + "_timing.json")); s.N = len(s.tim)
        s.cta = s.Ts(s.N - 1); s.DUR = s.cta + s.tim[-1]["dur"] + 1.0
        s.caps = s._caps()
        BG, st = make_bg(seed=seed, tint=tint); s.bg = to_skia(BG); s.stars = st[:260]
    def Ts(s, i): return s.tim[i]["start"]
    def Te(s, i): return s.tim[i]["start"] + s.tim[i]["dur"]
    def _caps(s):
        out = []
        for i, l in enumerate(s.raw[:-1]):
            toks = []
            for m in re.finditer(r"\{([^|]*)\|([^}]*)\}([.,?!]*)|(\S+)", l):
                if m.group(4): toks.append((m.group(4), len(m.group(4)) + 1, 1))
                else: toks.append((m.group(2) + m.group(3), len(m.group(1)) + 1, len(m.group(2).split())))
            gs, cur = [], []
            for tk in toks:
                if cur and sum(x[2] for x in cur) + tk[2] > 3: gs.append(cur); cur = []
                cur.append(tk)
                if tk[0][-1] in ".,?!": gs.append(cur); cur = []
            if cur: gs.append(cur)
            # an ending single short word joins the previous group
            tot = sum(x[1] for g in gs for x in g); t0 = s.Ts(i)
            for g in gs:
                d = s.tim[i]["dur"] * sum(x[1] for x in g) / tot
                w = " ".join(x[0] for x in g).upper().replace("...", "")
                out.append([t0, t0 + d, re.sub(r"[.,](?=\s|$)", "", w)]); t0 += d
        return out
    def caption(s, c, t):
        for a, b, w in s.caps:
            if a <= t < b + 0.06:
                size = 94; k = 0.75 + 0.25 * eob((t - a) / 0.16)
                rows, cur = [], ""
                for x in w.split():
                    tr = (cur + " " + x).strip()
                    if font(size).measureText(tr) > 900 and cur: rows.append(cur); cur = x
                    else: cur = tr
                rows.append(cur)
                c.save(); c.translate(540, s.cap_y); c.scale(k, k)
                for i, r in enumerate(rows):
                    f = font(size); y = (i - (len(rows) - 1) / 2) * 108 + size * .35; x0 = -f.measureText(r) / 2
                    c.drawString(r, x0, y, f, line((0, 0, 0), 22))
                    for x in r.split():
                        hot = x.strip("?!,.") in s.hl or any(ch.isdigit() for ch in x)
                        c.drawString(x, x0, y, f, fill(YEL if hot else WHITE)); x0 += f.measureText(x + " ")
                c.restore(); return
    def frame(s, t):
        surf = skia.Surface(W, H); c = surf.getCanvas()
        c.drawImage(s.bg, 0, 0)
        if getattr(s, "show_stars", lambda t: 1)(t) > 0:
            al = getattr(s, "show_stars", lambda t: 1)(t)
            for x, y, r, ph, sp in s.stars:
                c.drawCircle(x, y, r, fill((225, 230, 255), al * (.3 + .3 * math.sin(t * sp + ph) + .15)))
        s.draw(c, t); s.caption(c, t)
        a = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        return Image.fromarray(a[..., :3], "RGB")
    def run(s, draw, quakes, pops=(), whooshes=(), chords=None, seed=3, extra_fx=None):
        s.draw = draw; Q = [(0.35, 12)] + list(quakes)
        f = brand(s.frame, s.cta, Q)
        if sys.argv[1] == "stills":
            ts = [float(x) for x in sys.argv[2:]] or list(np.linspace(0.6, s.cta - .1, 11)) + [s.DUR - .5]
            print(s.n, "DUR", round(s.DUR, 2), [round(x, 1) for x in ts]); stills(f, ts, s.P); return
        music(s.P, s.DUR + .5, pops=pops, whooshes=(0.2,) + tuple(whooshes), chords=chords, seed=seed)
        rumble(s.P + "_fx.wav", [x if not isinstance(x, tuple) else x[0] for x in Q] + [s.cta], s.DUR)
        if extra_fx:
            d, sr = sf.read(s.P + "_fx.wav"); extra_fx(d, sr); sf.write(s.P + "_fx.wav", np.clip(d, -1, 1), sr)
        render(f, s.DUR, s.P, f"{OUT}/BQ {s.n:03d} {s.title}.mp4"); print("done", s.n, round(s.DUR, 2))
