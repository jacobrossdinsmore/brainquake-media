from art import *; from scripts import S
v = Video(6, "On Venus a Year Is Shorter Than One Spin", *S[6], seed=62, tint=((80, 45, 15), (50, 25, 70), (70, 30, 20)))
T, E = v.Ts, v.Te
SUN = to_skia(sphere(500, (255, 175, 60), seed=5, emissive=True))
rng = np.random.default_rng(6); lo = np.linspace(0, 2 * np.pi, 1024, endpoint=False)[None]; la = np.linspace(-np.pi / 2, np.pi / 2, 512)[:, None]
w = np.zeros((512, 1024))
for i in range(22):
    f, g, p = rng.integers(1, 6), rng.uniform(2, 12), rng.uniform(0, 6.28); w = w + np.sin(f * lo + g * la * 1.6 + p + .7 * np.sin(2 * lo + la * 3)) / 22 ** .5
w = np.clip(w * .28 + .5, 0, 1)[..., None]
VT = np.array([.62, .36, .14]) * (1 - w) + np.array([1, .86, .58]) * w
ET = np.ones((512, 1024, 3)) * [.12, .35, .8]; g = np.zeros((512, 1024))
for _ in range(34):
    a, b, s = rng.uniform(0, 6.28), rng.uniform(-1, 1), rng.uniform(.15, .4); d = np.angle(np.exp(1j * (lo - a))) * np.cos(la); g += np.exp(-(d**2 + (la - b)**2) / s**2)
m = np.clip((g - 1.2) * 4, 0, 1)[..., None]; ET = ET * (1 - m) + np.array([.25, .55, .27]) * m
VS = tex_sphere(VT, 260, 0)
def days(t):
    d = 225 * ease((t - .1) / (E(0) - 1.0))
    if t > T(2): d = lerp(225, 243, ease((t - T(2) - .5) / (DONE - T(2) - .5)))
    return d
DONE = E(2) - .5
def bar(c, y, name, frac, L, color, done, t):
    txt(c, 90, y - 52, name, 42, WHITE, anchor="l")
    c.drawRoundRect(skia.Rect.MakeXYWH(90, y - 20, L, 40), 20, 20, fill((60, 66, 120), .75))
    if frac > .02: c.drawRoundRect(skia.Rect.MakeXYWH(90, y - 20, max(40, L * frac), 40), 20, 20, fill(color))
    if done: txt(c, 90 + L, y - 52, done, 42, color, anchor="r")
def orbit(c, t):
    d = days(t); x0, y0, R = 540, 630, 285
    c.drawCircle(x0, y0, R, line(WHITE, 4, .22)); th = -math.pi / 2 - 2 * math.pi * d / 225
    p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x0 - R, y0 - R, x0 + R, y0 + R), -90, -min(359.9, 360 * d / 225)); c.drawPath(p, line(AFT, 11))
    glow(c, x0, y0, 240, (255, 160, 60), .5); img_at(c, SUN, x0, y0, 190)
    x, y = x0 + R * math.cos(th), y0 + R * math.sin(th)
    r = 78; spin = 360 * d / 243  # clockwise = backwards
    c.save(); c.translate(x, y); c.rotate(spin); c.drawLine(0, 0, 0, -r - 52, line(WHITE, 8)); c.drawPath(poly([(0, -r - 54), (46, -r - 38), (0, -r - 20)]), fill((255, 90, 90))); c.restore()
    img_at(c, VS, x, y, 2 * r, rot=spin)
    p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x - r - 14, y - r - 14, x + r + 14, y + r + 14), -90, min(359.9, spin)); c.drawPath(p, line((120, 200, 255), 9))
    txt(c, 540, 125, f"EARTH DAY {int(d + .01)}", 72, YEL if d >= 224.9 else WHITE)
    bar(c, 1100, "ONE YEAR", min(d / 225, 1), 780 * 225 / 243, AFT, "225 DAYS" if t > T(1) + 1.6 else "DONE!" if d >= 224.9 else None, t)
    bar(c, 1222, "ONE SPIN", d / 243, 780, (120, 200, 255), "243 DAYS" if d > 242.9 else "NOT YET..." if d >= 224.9 else None, t)
def arrow(c, x, y, r, sgn, color, t):
    pts = [(x + sgn * r * math.sin(a), y + r * .28 * math.cos(a)) for a in np.linspace(-1.15, 1.15, 30)]
    c.drawPath(poly(pts, False), line(color, 14)); hx, hy = pts[-1]
    c.drawPath(poly([(hx + sgn * 22, hy - 34), (hx - sgn * 44, hy - 18), (hx + sgn * 2, hy + 34)]), fill(color))
def horizon(c, t):
    P = 1.9 if t < T(5) else None; day = None
    k = (t - T(4)) / (T(5) - T(4)) if t < T(5) else 0
    if t < T(5): ph = lerp(-.04, .53, ease(k * .95 + .02))
    else: ph = .53 + .53 * ease((t - T(5) - .2) / (RISE - T(5) - .2)); 
    if ph > 1: ph -= 1
    up = math.sin(ph * 2 * math.pi); lt = min(max(up * 1.6 + .35, 0), 1)
    top = [lerp(a, b, lt) for a, b in zip((14, 12, 34), (196, 110, 36))]; bot = [lerp(a, b, lt) for a, b in zip((44, 24, 40), (255, 196, 96))]
    c.drawRect(skia.Rect.MakeWH(W, H), fill(WHITE, shader=lin(0, 0, 0, 1000, [tuple(top), tuple(bot)])))
    x, y = 540 - 400 * math.cos(ph * 2 * math.pi), 980 - 620 * up
    glow(c, x, y, 330, (255, 240, 190), .75); c.drawCircle(x, y, 78, fill((255, 246, 214)))
    for i, (b, h, cl) in enumerate(((930, 60, (130, 66, 30)), (990, 45, (92, 44, 26)), (1080, 40, (52, 26, 26)))):
        cl = tuple(v_ * (.35 + .65 * lt) for v_ in cl)
        pts = [(x_, b + h * (math.sin(x_ * .006 * (i + 1) + i * 2) + .4 * math.sin(x_ * .021 + i))) for x_ in range(-20, 1120, 20)]; c.drawPath(poly(pts + [(1120, H), (-20, H)]), fill(cl))
    for s, x_, hot in (("WEST", 150, t < T(4) + 2), ("EAST", 930, T(4) + 1.9 < t < T(5))): txt(c, x_, 1090, s, 64, YEL if hot else WHITE)
    if t > T(5):
        n = 117 * ease((t - T(5) - .2) / (RISE - T(5) - .2)); txt(c, 540, 190, "SUNRISE TO SUNRISE", 56); txt(c, 540, 310, f"{int(n + .01)} EARTH DAYS", 104, YEL)
    else: txt(c, 540, 190, "A DAY ON VENUS", 60)
RISE = E(5) - .5
def draw(c, t):
    if t < T(3) - .15: orbit(c, t); return
    if t < T(4) - .1:
        img_at(c, tex_sphere(ET, 250, -t * 1.6), 540, 340, 250); arrow(c, 540, 345, 190, 1, (120, 200, 255), t); txt(c, 540, 165, "EARTH", 48, (120, 200, 255))
        img_at(c, tex_sphere(VT, 480, t * 1.6), 540, 830, 480); arrow(c, 540, 850, 320, -1, YEL, t); txt(c, 540, 545, "VENUS", 56, YEL); return
    horizon(c, t)
v.run(draw, [(E(0) - .85, 16), DONE], pops=[E(0) - .9, T(1) + 1.6, DONE, RISE], whooshes=[T(3) - .3, T(4) - .3], seed=16, chords=[[50, 57, 62, 65], [46, 53, 58, 62], [43, 55, 58, 62], [45, 57, 61, 64]])
