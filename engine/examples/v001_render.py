import json, math, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DUR = 31.2
tim = json.load(open("/home/claude/timing.json"))
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
def F(sz): return ImageFont.truetype(FONT, sz)
fcap, flab, fnum, fsmall, fbig = F(92), F(34), F(50), F(30), F(110)

# ---------- world layout (base px) ----------
GAP_KM = 397400.0            # Earth–Moon surface-to-surface at apogee (405,500 − 6,371 − 1,737)
S = 1500 / GAP_KM
EX, EY = 540, 200
R_E = 6371 * S
MOON_TOP = EY + R_E + 1500
R_M = 1737 * S
MY = MOON_TOP + R_M
PLANETS = [  # name, diameter km, color
    ("MERCURY", 4879, (150, 145, 140)), ("VENUS", 12104, (225, 195, 130)),
    ("MARS", 6779, (200, 90, 55)), ("JUPITER", 139820, (205, 165, 125)),
    ("SATURN", 116460, (225, 200, 150)), ("URANUS", 50724, (150, 215, 225)),
    ("NEPTUNE", 49244, (70, 110, 220)),
]
y = EY + R_E
for p in PLANETS:
    r = p[1] / 2 * S
    p_c = y + r
    PLANETS[PLANETS.index(p)] = p + (r, p_c)
    y += 2 * r
STACK_BOTTOM = y
TOTAL_KM = sum(p[1] for p in PLANETS)

# ---------- sprites ----------
def sphere(size, color, kind=None, seed=0):
    rng = np.random.default_rng(seed)
    n = size
    yy, xx = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    rr = np.sqrt(xx ** 2 + yy ** 2)
    z = np.sqrt(np.clip(1 - rr ** 2, 0, 1))
    L = np.array([-0.5, -0.55, 0.67]); L /= np.linalg.norm(L)
    shade = np.clip(xx * L[0] + yy * L[1] + z * L[2], 0, 1) * 0.85 + 0.15
    base = np.ones((n, n, 3)) * np.array(color) / 255
    if kind == "bands":
        v = yy + 0.03 * np.sin(xx * 9 + seed)
        b = np.sin(v * 22) * 0.5 + np.sin(v * 51 + 1) * 0.25
        base *= (1 + 0.16 * b)[..., None]
        if seed == 4:  # Jupiter red spot
            spot = np.exp(-(((xx - 0.3) / 0.16) ** 2 + ((yy - 0.32) / 0.08) ** 2))
            base = base * (1 - spot[..., None] * 0.5) + spot[..., None] * np.array([0.75, 0.35, 0.25]) * 0.5
    if kind == "earth":
        base = np.ones((n, n, 3)) * np.array([0.12, 0.35, 0.8])
        g = np.zeros((n, n))
        for _ in range(14):
            cx, cy, s = rng.uniform(-0.9, 0.9), rng.uniform(-0.8, 0.8), rng.uniform(0.1, 0.32)
            g += np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / s ** 2)
        land = np.clip((g - 0.7) * 4, 0, 1)[..., None]
        base = base * (1 - land) + np.array([0.25, 0.55, 0.25]) * land
        cl = np.clip(np.sin(xx * 7 + yy * 3 + 2) * np.sin(yy * 11) - 0.4, 0, 1)[..., None]
        base = base * (1 - cl) + cl
    if kind == "rocky":
        g = np.zeros((n, n))
        for _ in range(25):
            cx, cy, s = rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.05, 0.2)
            g += np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / s ** 2)
        base *= (1 - 0.25 * np.clip(g, 0, 1))[..., None]
    rgb = np.clip(base * shade[..., None], 0, 1)
    # atmosphere rim
    rim = np.clip((rr - 0.85) / 0.15, 0, 1) * (rr <= 1)
    rgb = rgb + rim[..., None] * 0.15
    a = np.clip((1 - rr) * n / 2, 0, 1)
    img = np.dstack([np.clip(rgb, 0, 1) * 255, a * 255]).astype(np.uint8)
    return Image.fromarray(img, "RGBA")

SPR = {}
kinds = {"MERCURY": "rocky", "MARS": "rocky", "JUPITER": "bands", "SATURN": "bands",
         "URANUS": None, "NEPTUNE": "bands", "VENUS": None}
for i, p in enumerate(PLANETS):
    SPR[p[0]] = sphere(1100 if p[1] > 40000 else 400, p[2], kinds[p[0]], seed=i)
SPR["EARTH"] = sphere(700, (0, 0, 0), "earth", seed=11)
SPR["MOON"] = sphere(400, (190, 190, 185), "rocky", seed=12)

def ring_sprite():
    n = 2400
    img = Image.new("RGBA", (n, n // 5), (0, 0, 0, 0))
    a = np.zeros((n // 5, n))
    yy, xx = np.mgrid[0:n // 5, 0:n]
    ex = (xx - n / 2) / (n / 2)
    ey = (yy - n / 10) / (n / 10)
    rr = np.sqrt(ex ** 2 + ey ** 2)
    band = ((rr > 0.52) & (rr < 1.0)).astype(float)
    band *= 0.55 + 0.35 * np.sin(rr * 60) ** 2
    band *= np.where((rr > 0.80) & (rr < 0.84), 0.15, 1)  # Cassini gap
    col = np.dstack([np.full_like(a, 215), np.full_like(a, 195), np.full_like(a, 150), band * 220])
    return Image.fromarray(col.astype(np.uint8), "RGBA")
RING = ring_sprite()

# ---------- stars ----------
rng = np.random.default_rng(7)
bg = np.zeros((H, W, 3), np.float32)
gy = np.linspace(0, 1, H)[:, None]
bg[..., 0] = 6 + 8 * gy; bg[..., 1] = 8 + 6 * gy; bg[..., 2] = 22 + 20 * gy
STARS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.6, 2.2), rng.uniform(0, 6.28), rng.uniform(0.5, 2)) for _ in range(420)]
BG = Image.fromarray(bg.astype(np.uint8))
glow = Image.new("RGB", (W, H)); gd = ImageDraw.Draw(glow)
for _ in range(5):
    cx, cy, rr_ = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(250, 500)
    gd.ellipse([cx - rr_, cy - rr_, cx + rr_, cy + rr_], fill=tuple(int(c) for c in rng.choice([[40, 20, 70], [15, 35, 70], [50, 20, 50]])))
glow = glow.filter(ImageFilter.GaussianBlur(160))
BG = Image.blend(BG, glow, 0.35)

# ---------- helpers ----------
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def eob(x):  # ease out back
    x = min(max(x, 0), 1); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def T(i): return tim[i]["start"]

def camera(t):
    # (zoom, focus x, focus y)
    if t < 4.6:
        k = ease((t - 0.3) / 4.0)
        z = math.exp(lerp(math.log(6.0), 0, k))
        return z, 540, lerp(EY, 960, k)
    if t < T(11) - 0.2:
        return 1, 540, 960
    t0 = T(11) - 0.2
    gap_c = (STACK_BOTTOM + MOON_TOP) / 2
    if t < T(12) - 0.3:
        k = ease((t - t0) / 1.2)
        return math.exp(lerp(0, math.log(4.0), k)), 540, lerp(960, gap_c + 40, k)
    k = ease((t - (T(12) - 0.3)) / 1.2)
    return math.exp(lerp(math.log(4.0), 0, k)), 540, lerp(gap_c + 40, 960, k)

def paste_sphere(img, spr, cx, cy, r, scale=1.0):
    d = max(2, int(round(2 * r * scale)))
    if cx + d < -50 or cx - d > W + 50 or cy + d < -50 or cy - d > H + 50: return
    s = spr.resize((d, d), Image.LANCZOS)
    img.alpha_composite(s, (int(round(cx - d / 2)), int(round(cy - d / 2))))

def text(d, xy, s, font, fill=(255, 255, 255), anchor="mm", stroke=6, sf=(0, 0, 0)):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf)

def caption_chunks():
    out = []
    for i, d in enumerate(tim):
        words = d["text"].replace("...", "").split()
        groups, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) == 3 or w.endswith((".", ",")):
                groups.append(cur); cur = []
        if cur: groups.append(cur)
        tot = sum(len(" ".join(g)) for g in groups)
        t0 = d["start"]
        for g in groups:
            dd = d["dur"] * len(" ".join(g)) / tot
            out.append((t0, t0 + dd, " ".join(g).upper().strip(".,")))
            t0 += dd
    return out
CAPS = caption_chunks()
HILITE = {"EVERY", "PLANET", "MOON", "FARTHEST", "400", "THOUSAND", "FIT", "FIT.", "SPARE", "FOLLOW",
          "MERCURY", "VENUS", "MARS", "JUPITER", "SATURN", "URANUS", "NEPTUNE", "SEVENTEEN", "BRAIN", "PLANETS", "SIDE"}

def fmt(n): return f"{int(round(n)):,}"

# ---------- frame ----------
def frame(t):
    img = BG.copy().convert("RGBA")
    d = ImageDraw.Draw(img)
    for (x, y_, s, ph, sp) in STARS:
        b = 0.55 + 0.45 * math.sin(t * sp + ph)
        c = int(120 + 135 * b)
        d.ellipse([x - s, y_ - s, x + s, y_ + s], fill=(c, c, min(255, c + 20)))
    z, fx, fy = camera(t)
    def P(x, y): return ((x - fx) * z + 540, (y - fy) * z + 960)

    # measuring line (Earth→Moon)
    mline = ease((t - T(1)) / 2.5)
    if mline > 0:
        x0, y0 = P(EX - 0, EY + R_E); x1, y1 = P(EX, MOON_TOP)
        yy = lerp(y0, y1, mline)
        lx = P(EX + 0, 0)[0]
        ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
        dash_x = lx
        for k in np.arange(y0, yy, 28):
            od.line([dash_x, k, dash_x, min(k + 14, yy)], fill=(255, 220, 90, 150), width=4)
        img.alpha_composite(ov)

    # Earth & Moon
    ex, ey = P(EX, EY); paste_sphere(img, SPR["EARTH"], ex, ey, R_E * z)
    mx, my = P(EX, MY); paste_sphere(img, SPR["MOON"], mx, my, R_M * z)
    # glows for tiny bodies
    if z < 2:
        text(d, (ex + R_E * z + 20, ey), "EARTH", flab, (140, 200, 255), anchor="lm", stroke=4)
    text(d, (mx + R_M * z + 20, my), "MOON", flab, (220, 220, 220), anchor="lm", stroke=4)

    # planets
    for i, (nm, dia, col, r, cy) in enumerate(PLANETS):
        ts = T(3 + i)
        k = (t - ts) / 0.55
        if k <= 0: continue
        e = eob(k)
        x_world = lerp(EX + 900, EX, e)
        px, py = P(x_world, cy)
        rz = r * z
        if nm == "SATURN":
            rw = rz * 2 * 2.25
            rs = RING.resize((max(2, int(rw)), max(2, int(rw / 5 * 0.55))), Image.LANCZOS)
            back = rs.crop((0, 0, rs.width, rs.height // 2))
            img.alpha_composite(back, (int(px - rs.width / 2), int(py - rs.height / 2)))
            paste_sphere(img, SPR[nm], px, py, rz)
            front = rs.crop((0, rs.height // 2, rs.width, rs.height))
            img.alpha_composite(front, (int(px - rs.width / 2), int(py)))
        else:
            paste_sphere(img, SPR[nm], px, py, rz)
        d = ImageDraw.Draw(img)
        la = ease((t - ts - 0.2) / 0.3)
        if la > 0 and z < 1.5:
            lab_x = px - rz - 22 if rz > 30 else px - 40
            if nm == "SATURN": lab_x = 80
            anchor = "rm" if nm != "SATURN" else "lm"
            yoff = {"MERCURY": -8, "VENUS": 0, "MARS": 10}.get(nm, 0)
            text(d, (lab_x, py + yoff), nm, flab, (255, 255, 255, int(255 * la)), anchor=anchor, stroke=4)

    # counters (screen space, top)
    if t > T(1):
        a = ease((t - T(1)) / 0.4)
        gap_val = GAP_KM * ease((t - T(1)) / 2.5)
        text(d, (40, 60), "EARTH–MOON GAP", fsmall, (255, 220, 90), anchor="lm", stroke=4)
        text(d, (40, 112), fmt(gap_val) + " km", fnum, anchor="lm", stroke=5)
    if t > T(2):
        tot = 0
        for i, p in enumerate(PLANETS):
            k = ease((t - T(3 + i)) / 0.5)
            tot += p[1] * k
        okc = (120, 255, 150) if t > T(11) else (255, 255, 255)
        text(d, (1040, 60), "ALL PLANETS", fsmall, (140, 200, 255), anchor="rm", stroke=4)
        text(d, (1040, 112), fmt(tot) + " km", fnum, okc, anchor="rm", stroke=5)

    # spare-gap bracket
    sa = ease((t - T(11) - 0.4) / 0.5) * (1 - ease((t - T(12) + 0.1) / 0.4))
    if sa > 0:
        ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
        _, yb = P(EX, STACK_BOTTOM); _, ym = P(EX, MOON_TOP)
        bx = 540 + 150
        col = (120, 255, 150, int(255 * sa))
        od.line([bx, yb, bx, ym], fill=col, width=6)
        od.line([bx - 22, yb, bx + 22, yb], fill=col, width=6)
        od.line([bx - 22, ym, bx + 22, ym], fill=col, width=6)
        img.alpha_composite(ov)
        d = ImageDraw.Draw(img)
        text(d, (bx + 30, (yb + ym) / 2 - 30), "~17,000 km", fnum, (120, 255, 150), anchor="lm", stroke=6)
        text(d, (bx + 30, (yb + ym) / 2 + 25), "TO SPARE", flab, (255, 255, 255), anchor="lm", stroke=5)

    # captions
    d = ImageDraw.Draw(img)
    for (a0, a1, s) in CAPS:
        if a0 <= t < a1 + 0.08:
            pop = eob((t - a0) / 0.18)
            fz = int(92 * (0.75 + 0.25 * pop))
            f = F(fz)
            words = s.split()
            # wrap to max width
            lines, cur = [], ""
            for w in words:
                trial = (cur + " " + w).strip()
                if d.textlength(trial, font=f) > 940 and cur: lines.append(cur); cur = w
                else: cur = trial
            lines.append(cur)
            cy0 = 1330 - (len(lines) - 1) * 55
            for li, ln in enumerate(lines):
                ws = ln.split(); tw = d.textlength(ln, font=f); x = 540 - tw / 2
                for w in ws:
                    hl = w.strip(".,") in HILITE or any(ch.isdigit() for ch in w)
                    d.text((x, cy0 + li * 110), w, font=f, fill=(255, 225, 60) if hl else (255, 255, 255),
                           anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
                    x += d.textlength(w + " ", font=f)
            break

    # ending card
    ea = ease((t - T(12) - 0.9) / 0.4)
    if ea > 0:
        text(d, (540, 760), "🪐" if False else "MIND = BLOWN", fbig, (255, 225, 60), stroke=10)
    return img.convert("RGB")

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in map(float, sys.argv[2:]):
            frame(ts).save(f"/home/claude/still_{ts:.1f}.jpg", quality=88)
    else:
        n = int(DUR * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                              "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                              "-crf", "18", "-pix_fmt", "yuv420p", "/home/claude/video_tmp.mp4"], stdin=subprocess.PIPE)
        for i in range(n):
            p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); sys.exit(p.wait())
