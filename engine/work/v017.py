from art2 import *; from scripts import S
v = Video(17, "Your Body Makes 4 Million Cells a Second", *S[17], seed=171, tint=((70, 25, 60), (30, 30, 90), (60, 20, 50)))
T, E = v.Ts, v.Te
RATE = 3.8e6
WHOLE = T(5) + 2.4
rng = np.random.default_rng(17)
DOTS = [(rng.uniform(80, 1000), rng.uniform(380, 1180), rng.uniform(8, 16), rng.uniform(0, 6.28)) for _ in range(260)]

def body(c, x, y, h, fillk=0.0, a=1.0):
    """Simple human figure outline that fills from the feet up."""
    p = skia.Path(); s = h / 10
    p.addCircle(x, y - h * .43, s * .95)
    p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - s * 1.5, y - h * .33, x + s * 1.5, y + h * .08), s * .8, s * .8))
    for sx in (-1, 1):
        p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x + sx * s * 1.55 - s * .45, y - h * .32, x + sx * s * 1.55 + s * .45, y + h * .06), s * .4, s * .4))
        p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x + sx * s * .7 - s * .55, y + h * .02, x + sx * s * .7 + s * .55, y + h * .5), s * .5, s * .5))
    c.drawPath(p, fill((40, 40, 90), .8 * a))
    if fillk > 0:
        c.save(); c.clipPath(p, doAntiAlias=True)
        top = lerp(y + h * .5, y - h * .55, fillk)
        c.drawRect(skia.Rect.MakeLTRB(x - h, top, x + h, y + h), fill(YEL, a)); c.restore()
    c.drawPath(p, line(WHITE, 5, .7 * a))

def counter(c, t, y=230, a=1.0):
    c.drawRoundRect(skia.Rect.MakeXYWH(110, y - 95, 860, 190), 50, 50, fill(DEEP, .92 * a))
    c.drawRoundRect(skia.Rect.MakeXYWH(110, y - 95, 860, 190), 50, 50, line(YEL, 5, a))
    txt(c, 540, y - 42, "NEW CELLS SINCE YOU STARTED", 36, SOFT, a)
    txt(c, 540, y + 32, fmt(RATE * t), 92, YEL, a, stroke=0)

def draw(c, t):
    counter(c, t, 230)
    if t < T(3) - .1:
        k = 1 if t > T(1) else ease(t / 2)
        n = int(len(DOTS) * min(1, (t + .3) / 3))
        for x, y, r, ph in DOTS[:n]:
            pulse = 1 + .08 * math.sin(t * 3 + ph)
            c.drawCircle(x, y, r * pulse, fill((255, 150, 170), .55)); c.drawCircle(x, y, r * .35 * pulse, fill((150, 40, 80), .7))
        if t > T(1):
            b = min(pop(t, T(1) + 1.2), 1)
            c.drawRoundRect(skia.Rect.MakeXYWH(140, 640, 800, 220), 50, 50, fill(DEEP, .9 * b))
            if t < T(2): txt(c, 540, 710, "330 BILLION", 100, YEL, b); txt(c, 540, 805, "CELLS A DAY", 50, WHITE, b)
            else: txt(c, 540, 710, "~4 MILLION", 100, YEL); txt(c, 540, 805, "EVERY SECOND", 50, WHITE)
        return
    if t < T(4) - .1:
        a = min(pop(t, T(3) - .1, .4), 1)
        # bone cross-section with marrow releasing blood cells
        c.drawRoundRect(skia.Rect.MakeXYWH(170, 560, 740, 260), 130, 130, fill((235, 225, 200), a))
        c.drawRoundRect(skia.Rect.MakeXYWH(230, 610, 620, 160), 80, 80, fill((190, 70, 80), a))
        txt(c, 540, 500, "BONE MARROW", 60, YEL, a)
        for i in range(40):
            ph = (t * .5 + i / 40) % 1; x = 260 + (i * 97) % 560; y = lerp(690, 1180, ph)
            if y > 830: rbc(c, x + 20 * math.sin(t + i), y, 22, a * (1 - ph * .6))
        return
    if t < T(5) - .1:
        a = min(pop(t, T(4) - .1, .4), 1)
        c.drawRect(skia.Rect.MakeXYWH(240, 900, 600, 40), fill((150, 160, 200), a)); c.drawPath(poly([(540, 940), (470, 1060), (610, 1060)]), fill((110, 120, 170), a))
        hp = ease((t - T(4) - .4) / .8)
        for i in range(int(hp * 30)):
            rbc(c, 330 + (i % 10) * 42, 875 - (i // 10) * 40, 20, a)
        txt(c, 540, 650, "~80 GRAMS", 110, YEL, min(pop(t, T(4) + 1.2), 1)); txt(c, 540, 755, "OF NEW YOU, DAILY", 48, WHITE, a)
        return
    a = min(pop(t, T(5) - .1, .4), 1)
    k = ease((t - T(5) - .5) / (WHOLE - T(5) - .5))
    body(c, 540, 800, 700, k, a)
    txt(c, 540, 1230, f"DAY {int(80 * k)}", 70, YEL if k >= 1 else WHITE, a)
    if k >= 1: txt(c, 540, 1300 - 0, "", 10)

v.run(draw, [(T(2) + 1.0, 22), WHOLE], pops=[T(1) + 1.2, T(2) + .4, T(4) + 1.2, WHOLE], whooshes=[T(3) - .4, T(5) - .4], seed=17,
      chords=[[48, 55, 60, 63], [44, 51, 56, 60], [46, 53, 58, 62], [43, 50, 55, 58]])
