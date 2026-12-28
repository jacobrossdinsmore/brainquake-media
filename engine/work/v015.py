from art2 import *; from scripts import S
v = Video(15, "Your Sunlight Is Older Than You Think", *S[15], seed=151, tint=((70, 40, 20), (50, 25, 70), (20, 30, 70)))
T, E = v.Ts, v.Te
REV = T(4) + .1
rng = np.random.default_rng(15)
# random walk path inside the Sun (scene 3), in unit coords
WALK = [(0.0, 0.0)]
while math.hypot(*WALK[-1]) < 1:
    an = rng.uniform(0, 2 * math.pi); x, y = WALK[-1]; WALK.append((x + .06 * math.cos(an) + .004, y + .06 * math.sin(an) - .004))
WALK = WALK[:-1] + [tuple(np.array(WALK[-1]) / math.hypot(*WALK[-1]))]
OPTS = [("A", "8 SECONDS"), ("B", "8 YEARS"), ("C", "TENS OF THOUSANDS OF YEARS")]

def option(c, i, t, t0):
    a = min(pop(t, t0, .35), 1)
    if a <= 0: return
    y = 560 + i * 190; won = t > REV
    dim = .35 if (won and i != 2) else 1
    col_ = YEL if (won and i == 2) else DEEP
    c.drawRoundRect(skia.Rect.MakeXYWH(90, y - 75, 900, 150), 40, 40, fill(col_, .92 * a * dim))
    c.drawRoundRect(skia.Rect.MakeXYWH(90, y - 75, 900, 150), 40, 40, line(YEL, 5, a * dim))
    c.drawCircle(170, y, 48, fill(YEL if not (won and i == 2) else INK, a * dim))
    txt(c, 170, y, OPTS[i][0], 56, INK if not (won and i == 2) else YEL, a * dim, stroke=0)
    txt(c, 600, y, OPTS[i][1], 62 if i < 2 else 50, INK if (won and i == 2) else WHITE, a * dim, stroke=0 if (won and i == 2) else None, maxw=720)

def draw(c, t):
    if t < T(5) - .1:
        k = min(pop(t, 0, .5), 1)
        glow(c, 540, 260, 330, (255, 160, 50), .5 * k); img_at(c, SUN_S, 540, 260, 300 * k + 1)
        if t < T(1):
            txt(c, 540, 600, "8 MINUTES OLD...", 80, WHITE, k)
            txt(c, 540, 760, "BUT ITS ENERGY?", 80, YEL, min(pop(t, 2.6), 1))
            return
        option(c, 0, t, T(1)); option(c, 1, t, T(2)); option(c, 2, t, T(3))
        if E(3) < t < REV:   # countdown ring
            f = (t - E(3)) / (REV - E(3)); c.drawArc(skia.Rect.MakeXYWH(465, 1045, 150, 150), -90, 360 * (1 - f), False, line(YEL, 12))
            txt(c, 540, 1120, str(max(1, 3 - int(f * 3))), 70, WHITE)
        return
    # scene: inside the Sun, random walk, then 8-minute dash
    cx, cy, R = 540, 700, 380
    c.drawCircle(cx, cy, R, fill(WHITE, 1, shader=rad(cx, cy, R, [(255, 250, 200), (255, 190, 70), (235, 110, 30)], [0, .5, 1])))
    c.drawCircle(cx, cy, R * .25, fill((255, 255, 235), .9)); txt(c, cx, cy + R * .25 + 30, "CORE", 34, INK, stroke=0)
    k = ease((t - T(5) - .3) / (T(6) + 1.6 - T(5) - .3)); n = max(2, int(len(WALK) * k))
    pts = [(cx + x * R, cy + y * R) for x, y in WALK[:n]]
    c.drawPath(poly(pts, False), line((120, 30, 20), 4, .85)); glow(c, *pts[-1], 40, (255, 255, 255), .9); c.drawCircle(*pts[-1], 10, fill(WHITE))
    yrs = 170000 * k
    c.drawRoundRect(skia.Rect.MakeXYWH(190, 110, 700, 120), 60, 60, fill(DEEP, .92))
    txt(c, 540, 170, f"{fmt(round(yrs, -2))} YEARS", 76, YEL if k >= 1 else WHITE, stroke=0)
    txt(c, 540, 262, "ESTIMATES: 10,000s TO ~170,000 YEARS", 34, SOFT)
    if k >= 1:
        d = ease((t - T(6) - 2.0) / .7); ex = lerp(cx, 960, d)
        ox, oy = pts[-1]; c.drawLine(ox, oy, lerp(ox, 1000, d), lerp(oy, 1150, d), line(YEL, 10))
        txt(c, 800, 1160, "THEN 8 MIN", 56, YEL, min(d * 2, 1))

v.run(draw, [REV, (T(6) + 1.7, 20)], pops=[T(1), T(2), T(3), REV], whooshes=[T(5) - .4], seed=15,
      chords=[[48, 55, 60, 64], [53, 57, 60, 65], [50, 57, 62, 65], [43, 50, 55, 59]])
