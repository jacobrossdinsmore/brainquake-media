from art import *; from scripts import S
v = Video(7, "Cleopatra Lived Closer to the Moon Landing Than the Pyramids", *S[7], seed=73, tint=((70, 45, 15), (30, 25, 75), (55, 30, 50)))
T, E = v.Ts, v.Te
MOON = to_skia(sphere(500, (200, 200, 200), "rocky", seed=12))
def pyramid(c, x, y, s, a=1):
    for dx, k in ((-.75, .5), (.8, .42), (0, 1)):
        X, w, h = x + dx * s, s * .8 * k, s * .98 * k; b = y + s * .45
        c.drawPath(poly([(X, b - h), (X - w, b), (X + w, b)]), fill((236, 186, 92), a, shader=lin(X - w, 0, X + w, 0, [(250, 208, 120, a), (222, 164, 76, a)])))
        c.drawPath(poly([(X, b - h), (X + w * .25, b), (X + w, b)]), fill((140, 92, 46), a * .75))
        for i in range(1, 7): q = i / 7; c.drawLine(X - w * q, b - h * (1 - q), X + w * q, b - h * (1 - q), line((110, 70, 40), 1.5, a * .35))
def queen(c, x, y, s, a=1):
    c.save(); c.translate(x, y); c.scale(s / 100, s / 100)
    hair, skin, gold = (30, 26, 52), (196, 134, 88), YEL
    c.drawRoundRect(skia.Rect.MakeLTRB(-52, -62, 52, 42), 40, 40, fill(hair, a))
    c.drawRoundRect(skia.Rect.MakeLTRB(-13, 15, 13, 60), 8, 8, fill((170, 112, 72), a))
    p = skia.Path(); p.moveTo(-70, 100); p.quadTo(-66, 52, -20, 48); p.lineTo(20, 48); p.quadTo(66, 52, 70, 100); p.close(); c.drawPath(p, fill((245, 240, 228), a))
    p = skia.Path(); p.moveTo(-46, 54); p.quadTo(0, 112, 46, 54); p.quadTo(0, 66, -46, 54); c.drawPath(p, fill(gold, a)); c.drawPath(p, line((40, 110, 170), 4, a))
    c.drawOval(skia.Rect.MakeLTRB(-31, -42, 31, 34), fill(skin, a))
    p = skia.Path(); p.moveTo(-33, -10); p.quadTo(-30, -46, 0, -46); p.quadTo(30, -46, 33, -10); p.quadTo(26, -26, 0, -26); p.quadTo(-26, -26, -33, -10); c.drawPath(p, fill(hair, a))
    c.drawRoundRect(skia.Rect.MakeLTRB(-46, -44, 46, -33), 5, 5, fill(gold, a)); c.drawCircle(0, -42, 9, fill((60, 170, 220), a)); c.drawCircle(0, -42, 9, line(gold, 3, a))
    for s_ in (-1, 1):
        c.drawOval(skia.Rect.MakeLTRB(s_ * 14 - 8, -11, s_ * 14 + 8, -2), fill(WHITE, a)); c.drawCircle(s_ * 14, -6, 4, fill(hair, a))
        c.drawPath(poly([(s_ * 5, -7), (s_ * 14, -13), (s_ * 28, -9)], False), line(hair, 3.5, a)); c.drawLine(s_ * 6, -20, s_ * 23, -20, line(hair, 3.5, a))
    c.drawPath(poly([(0, -4), (-3, 8), (3, 9)], False), line((150, 96, 60), 2.5, a)); c.drawPath(poly([(-8, 19), (0, 22), (8, 19)], False), line((170, 50, 60), 5, a)); c.restore()
def moon(c, x, y, s, a=1):
    glow(c, x, y, s * 1.1, (200, 210, 255), .3 * a); img_at(c, MOON, x, y + s * .12, s * 1.15, a=a)
    b = y + s * .02; k = s / 100; m = (236, 206, 120)
    for d in (-1, 1): c.drawLine(x + d * 8 * k, b - 4 * k, x + d * 22 * k, b + 14 * k, line(m, 3 * k, a)); c.drawLine(x + d * 17 * k, b + 14 * k, x + d * 27 * k, b + 14 * k, line(m, 3 * k, a))
    c.drawRect(skia.Rect.MakeLTRB(x - 15 * k, b - 11 * k, x + 15 * k, b + 2 * k), fill(m, a)); c.drawRoundRect(skia.Rect.MakeLTRB(x - 11 * k, b - 31 * k, x + 11 * k, b - 11 * k), 6 * k, 6 * k, fill((205, 212, 235), a)); c.drawCircle(x, b - 21 * k, 4.5 * k, fill(INK, a))
    c.drawLine(x + 36 * k, b + 16 * k, x + 36 * k, b - 26 * k, line(WHITE, 2 * k, a)); c.drawRect(skia.Rect.MakeLTRB(x + 36 * k, b - 26 * k, x + 60 * k, b - 12 * k), fill(AFT, a))
EV = [(-2560, "2560 BC", "GREAT PYRAMID", pyramid), (-30, "30 BC", "CLEOPATRA DIES", queen), (1969, "1969", "MOON LANDING", moon)]
def cam(t):  # centre year, px per year
    OV = (-295, .19)
    K = [(0, OV), (E(0), OV), (T(1) + .6, (-2560, .62)), (T(2) + .2, (-2560, .62)), (CLEO, (-30, .62)), (T(3) + .5, (-30, .62)), (LANDT, (1969, .62)), (T(4) - .1, (1969, .62)), (T(4) + 1.1, OV), (99, OV)]
    for (a, p), (b, q) in zip(K, K[1:]):
        if a <= t < b: k = ease((t - a) / (b - a)); return lerp(p[0], q[0], k), math.exp(lerp(math.log(p[1]), math.log(q[1]), k))
    return OV
CLEO = E(2) - .6; LANDT = E(3) - .9
def draw(c, t):
    cy, z = cam(t); LX = 330; Y = lambda yr: 690 + (yr - cy) * z; big = (z - .19) / .43
    c.drawLine(LX, max(-20, Y(-2560)), LX, min(1300, Y(1969)), line(WHITE, 10, .8))
    for yr in range(-2500, 2000, 100):
        y = Y(yr)
        if -20 < y < 1290 and (z > .3 or yr % 500 == 0): L = 26 if yr % 500 == 0 else 13; c.drawLine(LX - L, y, LX + L, y, line(WHITE, 4, .5))
    for i, (yr, lab, name, f) in enumerate(EV):
        y = Y(yr); s = lerp(118, 250, big); k = pop(t, .05 + (0, .0, .0)[i], .3) if t < 1 else 1
        if -300 < y < 1500:
            c.drawCircle(LX, y, 19, fill(YEL)); c.drawCircle(LX, y, 19, line(INK, 5))
            X = lerp(590, 690, big); la = min(1, max(0, 1 - (abs(y - 690) - 120) / 260)); f(c, X, y - lerp(0, 40, big), s * (.8 + .2 * k))
            if big > .5: txt(c, X, y + 280, lab, 92, YEL, (big - .5) * 2 * la); txt(c, X, y + 370, name, 46, WHITE, (big - .5) * 2 * la)
            elif t > T(4): txt(c, 865, y, lab, 56, YEL, (.5 - big) * 2)
    def gap(a, b, color, k, lab=None):
        if k <= 0: return
        y0, y1 = Y(a) + 24, Y(b) - 24; y1 = lerp(y0, y1, k); x = 205
        bracket(c, x, y0, y1, color, 13)
        if lab and k > .9:
            c.save(); c.translate(105, (y0 + y1) / 2); c.rotate(-90); txt(c, 0, 0, lab, 58, color); c.restore()
    if t < T(1): gap(-30, 1969, YEL, ease((t - .5) / 1.6)); gap(-2560, -30, (150, 175, 255), ease((t - 2.8) / 1.8))
    if t > T(4) + 1.1:
        gap(-2560, -30, (150, 175, 255), ease((t - T(4) - 1.2) / .8), "2,500 YEARS"); gap(-30, 1969, YEL, ease((t - T(5) - .2) / .9), "2,000 YEARS")
        if t > T(5) + 1.3:
            txt(c, 540, 120, "500 YEARS CLOSER", 84 * pop(t, T(5) + 1.3) + 1, YEL)
    if T(2) + .2 < t < T(4) - .3:
        n = cy + 2560 if t < T(3) + .5 else cy + 30; target = 2500 if t < T(3) + .5 else 2000; full = 2530 if target == 2500 else 1999
        n = target * min(n / full, 1)
        if n > 5:
            c.drawRoundRect(skia.Rect.MakeLTRB(150, 90, 930, 230), 40, 40, fill(DEEP, .92)); c.drawRoundRect(skia.Rect.MakeLTRB(150, 90, 930, 230), 40, 40, line(YEL, 5)); txt(c, 540, 160, "+" + fmt(n) + " YEARS", 88, WHITE if n < target - 1 else YEL)
Q = T(5) + 1.05
v.run(draw, [(CLEO, 14), LANDT, (Q, 20)], pops=[T(1) + .6, CLEO, LANDT, T(4) + 1.9, Q], whooshes=[T(1) - .2, T(2) + .6, T(3) + 1.2, T(4)], seed=17, chords=[[52, 59, 64, 68], [53, 57, 60, 65], [52, 59, 64, 68], [50, 57, 62, 65]])
