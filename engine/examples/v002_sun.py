import sys, json, math
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "/home/claude/shorts")
from lib import *

P = "/home/claude/shorts/v002"
LINES = [
    "The Sun is so big... you could fit one point three million Earths inside it.",
    "Here's Earth. And here's the Sun, to scale.",
    "It's a hundred and nine Earths wide.",
    "Now start filling it up.",
    "A thousand. A hundred thousand.",
    "One point three million Earths.",
    "And the Sun is just an average-sized star.",
    CTA,
]
GAPS = [0.4, 0.35, 0.35, 0.2, 0.3, 0.45, 0.6, 0.6]
if sys.argv[1] == "voice":
    info, T = tts(LINES, GAPS, P); print(T)
    for d in info: print(round(d["start"], 2), round(d["dur"], 2), d["text"])
    sys.exit()

tim = json.load(open(P + "_timing.json"))
def Ts(i): return tim[i]["start"]
DUR = Ts(7) + tim[7]['dur'] + 1.0
QUAKES = [(0.35, 12)] + [Ts(5) - 0.05]
BG, STARS = make_bg(seed=21, tint=((70, 35, 15), (40, 20, 60), (60, 30, 20)))
CAPS = caption_chunks(tim)
HL = {"BIG", "1.3", "MILLION", "EARTHS", "EARTH", "SUN", "109", "HUNDRED", "NINE", "THOUSAND", "AVERAGE-SIZED", "FOLLOW", "BRAIN", "SCALE"}

SR = 470                      # Sun radius in base px
ER = SR / 109                 # Earth radius
SX, SY = 540, 900
EX, EY = 540, SY - SR - 60
SUN = sphere(1400, (255, 170, 50), seed=5, emissive=True)
EARTH = sphere(600, (0, 0, 0), "earth", seed=11)
DOT = sphere(64, (0, 0, 0), "earth", seed=11)

# fill positions: random points inside sun disc (packing order: random)
rng = np.random.default_rng(1)
FILL = []
while len(FILL) < 9000:
    x, y = rng.uniform(-1, 1, 2)
    if x * x + y * y < 0.96: FILL.append((x, y))
FILL = np.array(FILL)

def camera(t):
    if t < Ts(1):
        return 14.0, EX, EY
    k = ease((t - Ts(1) - 0.9) / 2.2)
    z = math.exp(lerp(math.log(14.0), 0, k))
    return z, lerp(EX, 540, k), lerp(EY, 960, k)

def frame(t):
    img = draw_bg(BG, STARS, t)
    z, fx, fy = camera(t)
    if t > Ts(6) - 0.2:  # final zoom-out: shrink the sun into a star field
        k = ease((t - Ts(6) + 0.2) / 2.2)
        z = z * math.exp(lerp(0, math.log(0.04), k))
    def Pp(x, y): return ((x - fx) * z + 540, (y - fy) * z + 960)
    sx, sy = Pp(SX, SY)
    sr = SR * z
    if sr < 700:
        glow_dot(img, sx, sy, sr * 0.6, (255, 150, 40), 0.55)
    paste_sphere(img, SUN, sx, sy, sr)
    d = ImageDraw.Draw(img)
    # 109-Earth row across the diameter
    ra = ease((t - Ts(2)) / 1.6) * (1 - ease((t - Ts(3)) / 0.5))
    if ra > 0:
        n = int(109 * ease((t - Ts(2)) / 1.6))
        for i in range(n):
            x = SX - SR + ER + i * 2 * ER
            px, py = Pp(x, SY)
            paste_sphere(img, DOT, px, py, ER * z)
        d = ImageDraw.Draw(img)
        text(d, (540, Pp(0, SY)[1] - 60), f"{n} EARTHS WIDE", F(56), (140, 200, 255), stroke=6)
    # filling
    if t > Ts(3) + 0.3 and t < Ts(6) + 0.5:
        k = (t - Ts(3) - 0.3) / (Ts(5) + 0.6 - Ts(3) - 0.3)
        k = min(max(k, 0), 1)
        count = 1.3e6 * (k ** 4)
        nvis = int(len(FILL) * ease(k) ** 0.8)
        for (x, y) in FILL[:nvis]:
            px, py = Pp(SX + x * SR, SY + y * SR)
            paste_sphere(img, DOT, px, py, ER * z * 1.1)
        d = ImageDraw.Draw(img)
        text(d, (540, 250), "EARTHS INSIDE", F(36), (255, 220, 90), stroke=5)
        text(d, (540, 320), fmt(count), F(110), (255, 255, 255) if k < 1 else (255, 225, 60), stroke=9)
    # Earth
    ex, ey = Pp(EX, EY)
    if z < 3 and t < Ts(3):
        dd = ImageDraw.Draw(img); rr_ = 22
        dd.ellipse([ex - rr_, ey - rr_, ex + rr_, ey + rr_], outline=(140, 200, 255), width=3)
    paste_sphere(img, EARTH, ex, ey, ER * z)
    d = ImageDraw.Draw(img)
    if Ts(1) < t < Ts(3):
        text(d, (ex, ey - ER * z - 40), "EARTH", F(40), (140, 200, 255), stroke=5)
    if Ts(1) + 2.5 < t < Ts(2):
        text(d, (sx, sy + sr * 0.15), "THE SUN", F(70), (255, 240, 200), stroke=7)
    if t > Ts(6) + 1.5:
        d.line([sx + 14, sy, sx + 50, sy], fill=(255, 220, 90), width=4); text(d, (sx + 60, sy - 4), "OUR SUN", F(44), (255, 220, 90), anchor="lm", stroke=5)
    draw_caption(img, CAPS, t, HL)
    return img.convert("RGB")

if sys.argv[1] == "stills":
    stills(brand(frame, Ts(7), QUAKES), [float(x) for x in sys.argv[2:]], P)
else:
    music(P, DUR + 0.5, pops=[Ts(2), Ts(4), Ts(5)], whooshes=(0.2, Ts(1) + 0.8, Ts(6)), seed=5)
    rumble(P + "_fx.wav", [x if not isinstance(x, tuple) else x[0] for x in QUAKES] + [Ts(7)], DUR)
    render(brand(frame, Ts(7), QUAKES), DUR, P, "/home/claude/out/BQ 002 How Many Earths Fit in the Sun.mp4")
