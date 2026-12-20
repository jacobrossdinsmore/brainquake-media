import sys, json, math
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "/home/claude/shorts")
from lib import *

P = "/home/claude/shorts/v004"
LINES = [
    "The sunlight hitting your face right now... left the Sun over eight minutes ago.",
    "Light is the fastest thing there is. Three hundred thousand kilometers every second.",
    "It could reach the Moon in just over one second.",
    "But the Sun is a hundred and fifty million kilometers away.",
    "So sunlight takes about eight minutes and twenty seconds to get here.",
    "If the Sun vanished right now... you wouldn't know for eight minutes.",
    CTA,
]
GAPS = [0.45, 0.35, 0.4, 0.35, 0.5, 0.6, 0.6]
if sys.argv[1] == "voice":
    info, T = tts(LINES, GAPS, P); print(T)
    for d in info: print(round(d["start"], 2), round(d["dur"], 2), d["text"])
    sys.exit()

tim = json.load(open(P + "_timing.json"))
def Ts(i): return tim[i]["start"]
def Te(i): return tim[i]["start"] + tim[i]["dur"]
DUR = Ts(6) + tim[6]['dur'] + 1.0
QUAKES = [(0.35, 12)] + [Ts(5) + 1.0]
BG, STARS = make_bg(seed=44, tint=((60, 40, 15), (20, 30, 70), (40, 20, 60)))
CAPS = caption_chunks(tim)
HL = {"SUNLIGHT", "EIGHT", "MINUTES", "FASTEST", "SECOND", "MOON", "MILLION", "VANISHED", "KNOW", "FOLLOW", "BRAIN", "TWENTY", "SUN"}

SUN = sphere(700, (255, 175, 60), seed=5, emissive=True)
EARTH = sphere(300, (0, 0, 0), "earth", seed=11)
MOON = sphere(200, (190, 190, 185), "rocky", seed=12)
SUNP = (540, 40, 270)        # x, y, r
EARTHP = (540, 1660, 52)
LIGHT_TIME = 499.0           # seconds, 1 AU

def timer_str(s):
    m = int(s // 60); return f"{m}:{s - m * 60:05.2f}" if m else f"{s:.2f} s"

def photon_stream(img, y0, y1, t, alpha, speed=500, spacing=110, x=540, color=(255, 230, 150)):
    ov = Image.new("RGBA", (W, H)); od = ImageDraw.Draw(ov)
    off = (t * speed) % spacing
    y = y0 + off
    while y < y1:
        for k in range(10):
            yy = y - k * 6
            if yy > y0:
                od.ellipse([x - 5 + k * 0.3, yy - 5, x + 5 - k * 0.3, yy + 5], fill=color + (int(alpha * 220 * (1 - k / 10)),))
        y += spacing
    img.alpha_composite(ov)

def frame(t):
    img = draw_bg(BG, STARS, t)
    d = ImageDraw.Draw(img)
    sceneB = Ts(1) - 0.15 <= t < Ts(3) - 0.15
    fade = min(ease((t - (Ts(1) - 0.15)) / 0.3) if sceneB else ease((t - (Ts(3) - 0.15)) / 0.3) if t > Ts(3) else 1, 1)
    if sceneB:
        # Earth–Moon: Moon at top, Earth at bottom
        ex, ey, er = 540, 1600, 110
        mx, my, mr = 540, 330, 30
        paste_sphere(img, MOON, mx, my, mr); paste_sphere(img, EARTH, ex, ey, er)
        d = ImageDraw.Draw(img)
        text(d, (mx + 50, my), "MOON", F(40), (220, 220, 220), anchor="lm", stroke=5)
        text(d, (ex + er + 20, ey), "EARTH", F(40), (140, 200, 255), anchor="lm", stroke=5)
        text(d, (540, 520), "384,400 km", F(44), (255, 220, 90), stroke=5)
        # photon in real time (1.28 s) from Earth to Moon
        t0 = Ts(2) + 0.5; k = (t - t0) / 1.28
        if t < t0:
            el = 0
        else:
            el = min(t - t0, 1.28)
        if 0 <= k <= 1:
            py = lerp(ey - er, my + mr, k)
            glow_dot(img, 540, py, 14, (255, 240, 170), 1.0)
        if t >= t0:
            d = ImageDraw.Draw(img)
            text(d, (540, 760), "LIGHT TRAVEL TIME", F(36), (140, 200, 255), stroke=4)
            text(d, (540, 850), timer_str(el), F(110), (255, 225, 60) if k >= 1 else (255, 255, 255), stroke=9)
        if Ts(1) + 1.6 < t < Ts(2):
            text(d, (540, 850), "300,000 km/s", F(96), (255, 255, 255), stroke=9)
    else:
        sx, sy, sr = SUNP
        ex, ey, er = EARTHP
        vanish = Ts(5) + 1.0
        sun_a = 1 - ease((t - vanish) / 0.25)
        if sun_a > 0:
            glow_dot(img, sx, sy, 160, (255, 150, 40), 0.5 * sun_a)
            s = SUN.resize((2 * sr, 2 * sr), Image.LANCZOS)
            if sun_a < 1: s.putalpha(s.getchannel("A").point(lambda v: int(v * sun_a)))
            img.alpha_composite(s, (sx - sr, sy - sr))
        if vanish < t < vanish + 0.35:  # flash
            fl = Image.new("RGBA", (W, H), (255, 240, 200, int(160 * (1 - (t - vanish) / 0.35))))
            img.alpha_composite(fl)
        # light stream from Sun to Earth
        y0, y1 = sy + sr, ey - er
        if t < Ts(3) - 0.2:
            photon_stream(img, y0, y1, t, 1.0)
        elif t < Ts(5):
            # one tracked photon crossing, time-lapsed
            t0 = Ts(3) + 0.6; T1 = Ts(4) + 3.0
            k = min(max((t - t0) / (T1 - t0), 0), 1)
            photon_stream(img, y0, y1, t, 0.35)
            if k > 0:
                py = lerp(y0, y1, k)
                d = ImageDraw.Draw(img); d.line([540, y0, 540, py], fill=(255, 225, 60, 120), width=3)
                glow_dot(img, 540, py, 16, (255, 240, 170), 1.0)
            d = ImageDraw.Draw(img)
            text(d, (540, 760), "LIGHT TRAVEL TIME", F(36), (140, 200, 255), stroke=4)
            text(d, (540, 850), timer_str(LIGHT_TIME * k), F(110), (255, 225, 60) if k >= 1 else (255, 255, 255), stroke=9)
            if 0 < k < 1: text(d, (540, 930), "time-lapse", F(30), (200, 200, 200), stroke=4)
            text(d, (540, 470), "150,000,000 km", F(44), (255, 220, 90), stroke=5)
        else:
            # Sun vanishes; light already en route keeps arriving
            front = 0 if t < vanish else min((t - vanish) / (Te(5) + 0.4 - vanish), 1)
            yf = lerp(y0, y1, front)
            photon_stream(img, max(yf, y0), y1, t, 1.0 if front < 1 else 0)
            d = ImageDraw.Draw(img)
            if t > vanish:
                remain = max(LIGHT_TIME * (1 - front), 0)
                text(d, (540, 760), "YOU'D NOTICE IN", F(36), (140, 200, 255), stroke=4)
                text(d, (540, 850), timer_str(remain), F(110), (255, 120, 90), stroke=9)
                text(d, (540, 930), "time-lapse", F(30), (200, 200, 200), stroke=4)
        # Earth (darkens after the front arrives)
        dark = ease((t - (Te(5) + 0.4)) / 0.6)
        paste_sphere(img, EARTH, ex, ey, er)
        if dark > 0:
            sh = Image.new("RGBA", (W, H)); sd = ImageDraw.Draw(sh)
            sd.ellipse([ex - er - 1, ey - er - 1, ex + er + 1, ey + er + 1], fill=(0, 0, 10, int(170 * dark)))
            img.alpha_composite(sh)
        d = ImageDraw.Draw(img)
        text(d, (ex + er + 20, ey), "YOU", F(40), (140, 200, 255), anchor="lm", stroke=5)
        if t < Ts(1) - 0.2 and t > 1.0:
            text(d, (540, 850), "8 MIN OLD", F(110), (255, 225, 60), stroke=9)
    if fade < 1:
        img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - fade)))))
    draw_caption(img, CAPS, t, HL, y=1330)
    return img.convert("RGB")

if sys.argv[1] == "stills":
    stills(brand(frame, Ts(6), QUAKES), [float(x) for x in sys.argv[2:]], P)
else:
    music(P, DUR + 0.5, pops=[Ts(2) + 1.78, Ts(4) + 3.0, Ts(5) + 1.0], whooshes=(0.2, Ts(1) - 0.5, Ts(3) - 0.5), seed=11,
          chords=[[50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 64], [45, 52, 57, 61]])
    rumble(P + "_fx.wav", [x if not isinstance(x, tuple) else x[0] for x in QUAKES] + [Ts(6)], DUR)
    render(brand(frame, Ts(6), QUAKES), DUR, P, "/home/claude/out/BQ 004 The Sunlight on Your Face Is 8 Minutes Old.mp4")
