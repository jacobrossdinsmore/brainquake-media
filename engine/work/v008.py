from art import *; from scripts import S
v = Video(8, "Light Older Than Our Species", *S[8], seed=84, tint=((30, 25, 90), (15, 45, 80), (60, 25, 80)))
T, E = v.Ts, v.Te
rng = np.random.default_rng(4)
def mkgal(n=1500):
    N = 60000; im = np.zeros((n, n, 3), np.float32)
    r = rng.gamma(2, .16, N); r = r[r < .97]; N = len(r); arm = rng.integers(0, 2, N) * np.pi
    th = np.log(r + .04) * 3.1 + arm + rng.normal(0, .33, N); x = ((r * np.cos(th) + 1) * n / 2).astype(int).clip(0, n - 1); y = ((r * np.sin(th) + 1) * n / 2).astype(int).clip(0, n - 1)
    cols = np.where(r[:, None] < .22, [1, .85, .62], np.where(rng.random(N)[:, None] < .12, [1, .55, .7], [.62, .76, 1])) * rng.uniform(.3, 1, N)[:, None]
    np.add.at(im, (y, x), cols); base = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
    f = lambda b: np.asarray(base.filter(ImageFilter.GaussianBlur(b)), np.float32) / 255
    g = np.asarray(base, np.float32) / 255 * .9 + f(2) * 1.6 + f(14) * 2.6 + f(50) * 1.5
    yy, xx = np.mgrid[0:n, 0:n] / n * 2 - 1; q = np.sqrt(xx**2 + yy**2)
    g += (np.exp(-(q / .09) ** 1.2) * 1.0)[..., None] * [1, .9, .72]; g *= np.clip((1 - q) * 5, 0, 1)[..., None]; g = np.clip(g, 0, 1)
    al = g.max(2, keepdims=True); rgb = g / np.maximum(al, .02)
    return to_skia(Image.fromarray((np.dstack([np.clip(rgb, 0, 1), al]) * 255).astype(np.uint8), "RGBA"))
GAL = mkgal(); EARTH = to_skia(sphere(500, (0, 0, 0), "earth", seed=11))
MORE = [(rng.uniform(0, W), rng.uniform(0, 1050), rng.gamma(2, .7) + .6, rng.uniform(0, 6.28)) for _ in range(420)]
def gal(c, x, y, w, a=1, sq=.36, rot=-32):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(1, sq); img_at(c, GAL, 0, 0, w, a=a, rot=0); c.restore()
SM = (640, 400); ZOOM0, ZOOM1 = T(1) + 3.0, T(2) + .4
def night(c, t):
    k = ease((t - ZOOM0) / (ZOOM1 - ZOOM0)); z = math.exp(k * math.log(8))
    c.save(); fx, fy = lerp(540, SM[0], k), lerp(960, SM[1], k); c.translate(540, lerp(960, 640, k)); c.scale(z, z); c.translate(-fx, -fy)
    c.drawRect(skia.Rect.MakeLTRB(-20, -20, W + 20, 1300), fill(WHITE, .55 * (1 - k) + .001, shader=lin(0, 0, 0, 1250, [(8, 10, 36), (30, 36, 96), (96, 70, 130)])))
    for x, y, r, ph in MORE: c.drawCircle(x, y, r / z ** .6, fill((225, 232, 255), .55 + .35 * math.sin(t * 1.7 + ph)))
    gal(c, *SM, 105, a=lerp(.75 + .1 * math.sin(t * 3), 1, k))
    hill = [(x, 1130 - 90 * math.exp(-((x - 330) / 260) ** 2) + 18 * math.sin(x * .011)) for x in range(-20, 1120, 20)]
    c.drawPath(poly(hill + [(1120, 2000), (-20, 2000)]), fill((8, 9, 26)))
    person(c, 330, 1052, 210, (8, 9, 26)); c.drawLine(352, 912, 420, 850, line((8, 9, 26), 22)); c.restore()
    r = 95 + 8 * math.sin(t * 5); q = min(pop(t, .1), 1) * (1 - ease((t - ZOOM0) / .4))
    if q > 0:
        c.drawCircle(*SM, r * (2 - q), line(YEL, 8, q)); 
        if t > T(1): txt(c, 640, 255, "ANDROMEDA GALAXY" if t > T(1) + 2.6 else "SEE IT?", 58, YEL, q)
TOP, BOT, X = 330, 1120, 540
def prog(t): 
    if t < T(4): return .55 * ease((t - T(3) - .3) / (T(4) - T(3) - .3))
    if t < T(5): return lerp(.55, .88, ease((t - T(4)) / (HUM - T(4))))
    return lerp(.88, 1, ease((t - E(5) + .1) / .9))
HUM = E(4) - .9; Q = T(5) + 2.3
def trip(c, t):
    k = ease((t - T(3) + .2) / .6); p = prog(t); yp = lerp(TOP, BOT, p)
    gal(c, X, lerp(560, 215, k), lerp(900, 430, k)); ea = pop(t, T(2) + .9, .4)
    if ea > 0: img_at(c, EARTH, X, lerp(1100, 1175, k), 100 * ea); txt(c, X + 85, lerp(1100, 1175, k), "EARTH", 44, (140, 200, 255), min(ea, 1), anchor="l")
    if k < 1: txt(c, 540, 160, "2.5 MILLION LIGHT-YEARS", 64, YEL, (1 - k) * ease((t - T(2) - .7) / .3)); return
    c.drawLine(X, TOP, X, BOT, line(WHITE, 6, .25, dash=(4, 22)))
    if p > 0:
        c.drawLine(X, TOP, X, yp, line(YEL, 9, 1, )); glow(c, X, yp, 120, (255, 220, 120), .9); c.drawCircle(X, yp, 17, fill(WHITE))
    ago = 2.5e6 * (1 - p)
    if p < 1:
        c.drawRoundRect(skia.Rect.MakeLTRB(90, yp - 62, 480, yp + 62), 26, 26, fill(DEEP, .9)); c.drawRoundRect(skia.Rect.MakeLTRB(90, yp - 62, 480, yp + 62), 26, 26, line(YEL, 4, .8))
        txt(c, 285, yp - 18, fmt(round(ago, -4)), 58, YEL if p > .87 else WHITE); txt(c, 285, yp + 34, "YEARS AGO", 32, SOFT)
    h = pop(t, HUM, .4); yh = lerp(TOP, BOT, .88)
    if h > 0:
        c.drawLine(X + 28, yh, X + 75, yh, line((120, 220, 255), 7, min(h, 1)))
        for i in range(3): person(c, X + 120 + i * 58, yh + 45, 118 * h, (120, 220, 255))
        txt(c, X + 290, yh - 6, "OLDEST", 36, WHITE, min(h, 1), anchor="l"); txt(c, X + 290, yh + 36, "FOSSILS", 36, WHITE, min(h, 1), anchor="l")
    if t > T(5) + .2:
        n = 88 * ease((t - T(5) - .3) / (Q - T(5) - .3)); bracket(c, X + 60, TOP, lerp(TOP, yh - 60, n / 88), YEL, 9)
        txt(c, X + 250, 640, f"{int(n + .01)}%", 150, YEL); txt(c, X + 250, 750, "ALREADY DONE", 44)
def draw(c, t): (night if t < ZOOM1 else trip)(c, t)
_o = draw
def draw(c, t):
    if t < ZOOM1: night(c, t)
    else:
        trip(c, t)
v.run(draw, [ZOOM1 + .1, HUM and (Q, 26)], pops=[.5, T(2) + .9, HUM, Q], whooshes=[ZOOM0, T(3) - .2], seed=18, chords=[[48, 55, 62, 64], [45, 52, 59, 60], [41, 53, 57, 64], [43, 55, 59, 62]])
