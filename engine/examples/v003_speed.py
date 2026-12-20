import sys, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, "/home/claude/shorts")
from lib import *

P = "/home/claude/shorts/v003"
LINES = [
    "Right now, sitting perfectly still... you're flying through space faster than a bullet.",
    "First, Earth spins. At the equator, that's about one thousand six hundred and seventy kilometers an hour.",
    "But Earth is also racing around the Sun. A hundred and seven thousand kilometers an hour.",
    "And the Sun drags us all around the galaxy. About eight hundred thousand kilometers an hour.",
    "Even at that speed, one lap of the galaxy takes over two hundred million years.",
    CTA,
]
GAPS = [0.45, 0.4, 0.4, 0.45, 0.6, 0.6]
if sys.argv[1] == "voice":
    info, T = tts(LINES, GAPS, P); print(T)
    for d in info: print(round(d["start"], 2), round(d["dur"], 2), d["text"])
    sys.exit()

tim = json.load(open(P + "_timing.json"))
def Ts(i): return tim[i]["start"]
def Te(i): return tim[i]["start"] + tim[i]["dur"]
DUR = Ts(5) + tim[5]['dur'] + 1.0
QUAKES = [(0.35, 12)] + [Ts(3) + 3.7]
BG, STARS = make_bg(seed=33)
CAPS = caption_chunks(tim)
HL = {"STILL", "BULLET", "SPINS", "EQUATOR", "SUN", "GALAXY", "THOUSAND", "HUNDRED", "MILLION", "YEARS", "FOLLOW", "BRAIN", "RACING", "LAP"}

# ---- rotating Earth from an equirectangular texture ----
rng = np.random.default_rng(4)
TW, TH = 1024, 512
lon = np.linspace(0, 2 * np.pi, TW, endpoint=False)[None, :]
lat = np.linspace(-np.pi / 2, np.pi / 2, TH)[:, None]
g = np.zeros((TH, TW))
for _ in range(40):
    c_lon, c_lat, s = rng.uniform(0, 2 * np.pi), rng.uniform(-1.1, 1.1), rng.uniform(0.15, 0.45)
    dlon = np.angle(np.exp(1j * (lon - c_lon)))
    g += np.exp(-((dlon * np.cos(lat)) ** 2 + (lat - c_lat) ** 2) / s ** 2)
land = np.clip((g - 1.5) * 3, 0, 1)
TEX = np.ones((TH, TW, 3)) * np.array([0.12, 0.35, 0.8])
TEX = TEX * (1 - land[..., None]) + np.array([0.27, 0.55, 0.25]) * land[..., None]
ice = np.clip((np.abs(lat) - 1.25) * 4, 0, 1)
TEX = TEX * (1 - ice[..., None]) + ice[..., None] * 0.95
CL = np.clip(np.sin(lon * 7 + lat * 3 + np.sin(lon * 3) * 2) * np.sin(lat * 13 + lon * 2) - 0.6, 0, 1) * 1.2

def earth_img(n, rot):
    yy, xx = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    rr2 = xx ** 2 + yy ** 2; m = rr2 <= 1
    z = np.sqrt(np.clip(1 - rr2, 0, 1))
    tilt = 0.41
    y2 = yy * math.cos(tilt) - z * math.sin(tilt); z2 = yy * math.sin(tilt) + z * math.cos(tilt)
    la = np.arcsin(np.clip(-y2, -1, 1)); lo = (np.arctan2(xx, z2) + rot) % (2 * np.pi)
    iy = ((la + np.pi / 2) / np.pi * (TH - 1)).astype(int); ix = (lo / (2 * np.pi) * TW).astype(int) % TW
    col = TEX[iy, ix]; cl = np.clip(CL[iy, ix], 0, 1)[..., None]; col = col * (1 - cl) + cl
    L = np.array([-0.5, -0.55, 0.67]); L /= np.linalg.norm(L)
    shade = np.clip(xx * L[0] + yy * L[1] + z * L[2], 0, 1) * 0.85 + 0.15
    rgb = np.clip(col * shade[..., None] + (np.clip((np.sqrt(rr2) - 0.85) / 0.15, 0, 1) * m)[..., None] * np.array([0.1, 0.2, 0.35]), 0, 1)
    a = np.clip((1 - np.sqrt(rr2)) * n / 2, 0, 1)
    return Image.fromarray(np.dstack([rgb * 255, a * 255]).astype(np.uint8), "RGBA")

SUN = sphere(300, (255, 170, 50), seed=5, emissive=True)
EARTH_S = sphere(80, (0, 0, 0), "earth", seed=11)

# ---- galaxy particles ----
N = 9000
arm = rng.integers(0, 2, N); rad = rng.gamma(2.0, 0.22, N); rad = rad[rad < 1.25][:N]
arm = arm[:len(rad)]
theta = rad * 4.2 + arm * np.pi + rng.normal(0, 0.28, len(rad)) * (1.1 - rad * 0.4)
GX = rad * np.cos(theta); GY = rad * np.sin(theta)
GC = np.where(rad[:, None] < 0.25, np.array([255, 225, 170]), np.where(rng.random(len(rad))[:, None] < 0.2, np.array([255, 180, 200]), np.array([170, 200, 255])))
GS = rng.uniform(0.8, 2.4, len(rad))
SUN_R = 0.62  # Sun's position as fraction of radius (~26,000 ly of ~50,000)

def galaxy(img, t, alpha, cx, cy, R, tilt=0.55):
    ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
    rot = t * 0.12
    c, s = math.cos(rot), math.sin(rot)
    xs = (GX * c - GY * s) * R + cx; ys = (GX * s + GY * c) * R * tilt + cy
    for x, y, col, sz in zip(xs, ys, GC, GS):
        od.ellipse([x - sz, y - sz, x + sz, y + sz], fill=tuple(int(v) for v in col) + (int(200 * alpha),))
    core = Image.new("RGBA", (W, H)); cd = ImageDraw.Draw(core)
    cd.ellipse([cx - R * 0.3, cy - R * 0.3 * tilt, cx + R * 0.3, cy + R * 0.3 * tilt], fill=(255, 220, 160, int(160 * alpha)))
    img.alpha_composite(core.filter(ImageFilter.GaussianBlur(40)))
    img.alpha_composite(ov)
    a = rot + 0.9
    return cx + SUN_R * R * math.cos(a), cy + SUN_R * R * tilt * math.sin(a)

SPEEDS = [(Ts(1) + 2.0, 1670), (Ts(2) + 1.8, 107000), (Ts(3) + 2.2, 828000)]
def speed(t):
    v = 0
    for (t0, val) in SPEEDS:
        v = lerp(v, val, ease((t - t0) / 1.6)) if t > t0 else v
    return v

def stage_alpha(t, a, b):
    return ease((t - a) / 0.5) * (1 - ease((t - b) / 0.5))

def frame(t):
    img = draw_bg(BG, STARS, t)
    d = ImageDraw.Draw(img)
    CX, CY = 540, 860
    # stage A: spinning Earth (hook + line 1)
    aA = stage_alpha(t, -1, Ts(2) - 0.2)
    if aA > 0:
        n = 560
        e = earth_img(n, t * 0.9)
        if aA < 1: e.putalpha(e.getchannel("A").point(lambda v: int(v * aA)))
        img.alpha_composite(e, (CX - n // 2, CY - n // 2))
        d = ImageDraw.Draw(img)
        # rotation arrow
        if t > Ts(1):
            k = ease((t - Ts(1)) / 0.6) * aA
            box = [CX - 330, CY - 120, CX + 330, CY + 120]
            d.arc(box, 200, 340, fill=(255, 220, 90, int(255 * k)), width=8)
            ax, ay = CX + 330 * math.cos(math.radians(340)), CY + 120 * math.sin(math.radians(340))
            d.polygon([(ax + 16, ay - 2), (ax - 22, ay - 20), (ax - 8, ay + 18)], fill=(255, 220, 90))
            if Ts(1) + 1.2 < t:
                text(d, (CX, CY + 340), "EARTH'S SPIN", F(48), (140, 200, 255), stroke=5)
    # stage B: orbit around the Sun
    aB = stage_alpha(t, Ts(2) - 0.2, Ts(3) - 0.2)
    if aB > 0:
        ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
        R = 380; tilt = 0.45
        od.ellipse([CX - R, CY - R * tilt, CX + R, CY + R * tilt], outline=(255, 255, 255, int(70 * aB)), width=3)
        ang = (t - Ts(2)) * 1.3 + 0.5
        for k in range(30):
            a2 = ang - k * 0.04
            x, y = CX + R * math.cos(a2), CY + R * tilt * math.sin(a2)
            od.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(120, 180, 255, int(200 * aB * (1 - k / 30))))
        img.alpha_composite(ov)
        glow_dot(img, CX, CY, 60, (255, 150, 40), 0.6 * aB)
        sun = SUN.resize((150, 150)); sun.putalpha(sun.getchannel("A").point(lambda v: int(v * aB)))
        img.alpha_composite(sun, (CX - 75, CY - 75))
        ex, ey = CX + R * math.cos(ang), CY + R * tilt * math.sin(ang)
        es = EARTH_S.resize((44, 44)); es.putalpha(es.getchannel("A").point(lambda v: int(v * aB)))
        img.alpha_composite(es, (int(ex - 22), int(ey - 22)))
        d = ImageDraw.Draw(img)
        text(d, (CX, CY + 300), "ORBIT AROUND THE SUN", F(48), (255, 220, 90, int(255 * aB)), stroke=5)
    # stage C: galaxy
    aC = ease((t - Ts(3) + 0.2) / 0.6)
    if aC > 0:
        sx, sy = galaxy(img, t, aC, CX, CY, 480)
        d = ImageDraw.Draw(img)
        if t > Ts(3) + 1.0:
            pulse = 1 + 0.25 * math.sin(t * 8)
            d.ellipse([sx - 18 * pulse, sy - 18 * pulse, sx + 18 * pulse, sy + 18 * pulse], outline=(255, 225, 60), width=4)
            d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=(255, 225, 60))
            text(d, (sx, sy - 48), "YOU ARE HERE", F(36), (255, 225, 60), stroke=5)
        if t > Ts(4) + 0.3:
            k = eob((t - Ts(4) - 0.3) / 0.4)
            text(d, (CX, CY + 380), "1 LAP ≈ 230 MILLION YEARS".replace("≈", "="), F(int(56 * k) + 1), (255, 255, 255), stroke=6)
    # speed readout
    d = ImageDraw.Draw(img)
    if t < Ts(1) + 1.8:
        blink = (int(t * 4) % 2 == 0)
        text(d, (540, 250), "??? km/h", F(120), (255, 225, 60) if blink else (255, 255, 255), stroke=9)
        text(d, (540, 150), "YOUR SPEED RIGHT NOW", F(40), (140, 200, 255), stroke=5)
    else:
        v = speed(t)
        text(d, (540, 150), "YOUR SPEED RIGHT NOW", F(40), (140, 200, 255), stroke=5)
        text(d, (540, 250), fmt(v) + " km/h", F(120 if v < 100000 else 108), (255, 255, 255), stroke=9)
        if t > Ts(0) and v > 3000:
            text(d, (540, 345), "a rifle bullet: ~3,000 km/h", F(34), (200, 200, 200), stroke=4)
    draw_caption(img, CAPS, t, HL, y=1420)
    return img.convert("RGB")

if sys.argv[1] == "stills":
    stills(brand(frame, Ts(5), QUAKES), [float(x) for x in sys.argv[2:]], P)
else:
    music(P, DUR + 0.5, pops=[s[0] for s in SPEEDS], whooshes=(0.2, Ts(2) - 0.3, Ts(3) - 0.3), seed=8,
          chords=[[52, 59, 64, 67], [48, 55, 60, 64], [55, 59, 62, 67], [50, 57, 62, 66]])
    rumble(P + "_fx.wav", [x if not isinstance(x, tuple) else x[0] for x in QUAKES] + [Ts(5)], DUR)
    render(brand(frame, Ts(5), QUAKES), DUR, P, "/home/claude/out/BQ 003 How Fast You Are Moving Right Now.mp4")
