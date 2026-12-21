from art import *; from scripts import S
v = Video(10, "Mount Everest Would Vanish in the Ocean", *S[10], seed=106, tint=((10, 45, 90), (15, 30, 80), (30, 20, 70)))
T, E = v.Ts, v.Te
D = 10935.; EVH = 8849.; rng = np.random.default_rng(5)
SNOW = [(rng.uniform(0, W), rng.uniform(0, 1), rng.uniform(1.5, 5)) for _ in range(90)]
FALL = 2.75; LANDT = 4.35
def cam(t):  # px per metre, depth shown at y=690
    OV = (.0865, 5300)
    K = [(0, OV), (T(1), OV), (T(1) + .6, (.32, 1500)), (E(1) - .4, (.32, 10000)), (T(2) - .1, (.32, 10000)), (T(2) + .7, OV), (T(3) + .2, OV), (T(3) + 1.3, (.24, 1350)), (T(4) - .3, (.24, 1350)), (T(4) + .8, (.8, 10700)), (999, (.8, 10700))]
    for (a, p), (b, q) in zip(K, K[1:]):
        if a <= t < b: k = ease((t - a) / (b - a)); return math.exp(lerp(math.log(p[0]), math.log(q[0]), k)), lerp(p[1], q[1], k)
OC = [(0, (40, 140, 205)), (1200, (18, 84, 160)), (4000, (10, 42, 104)), (8000, (6, 18, 58)), (11200, (3, 8, 30))]
LW = [(0, 40), (1500, 75), (3500, 130), (6000, 170), (8500, 210), (10300, 250), (D, 300)]
def draw(c, t):
    z, dc = cam(t); Y = lambda d: 690 + (d - dc) * z; X = lambda x: 540 + x * (z / .0865)
    ys, yb = Y(0), Y(D)
    if ys > 0: 
        c.drawRect(skia.Rect.MakeLTRB(0, 0, W, ys + 4), fill(WHITE, 1, shader=lin(0, ys - 700, 0, ys, [(16, 20, 54), (40, 60, 130), (120, 130, 200)])))
    c.drawRect(skia.Rect.MakeLTRB(0, ys, W, H), fill(WHITE, 1, shader=lin(0, ys, 0, Y(11200), [q[1] for q in OC], [q[0] / 11200 for q in OC])))
    if ys > -200:
        for i in range(7): x = X(-520 + i * 175 + 20 * math.sin(t + i)); c.drawPath(poly([(x, ys), (x + 50, ys), (x + 170, ys + 420), (x + 20, ys + 420)]), fill((190, 235, 255), 1, blur=12, shader=lin(0, ys, 0, ys + 420, [(190, 235, 255, .22), (190, 235, 255, 0)])))
        w = [(x, ys + 7 * math.sin(x * .02 + t * 3)) for x in range(-20, 1120, 20)]; c.drawPath(poly(w, False), line((215, 242, 255), 7))
    for x, u, r in SNOW: c.drawCircle((x + 10 * math.sin(t + x)) % W, (u * 2200 - dc * z * .8) % 2100 - 60, r, fill((200, 225, 255), .28))
    # Everest, summit at depth pk
    if t < LANDT: k = max(0, t - .2) / (LANDT - .2); pk = lerp(-7600, D - EVH, k ** 1.55 if k < 1 else 1)
    else: pk = D - EVH
    a = 1 if t < T(1) - .1 or t > T(2) else 0
    a = a if t < T(1) - .4 else ease((T(1) + .1 - t) / .5) if t < T(1) + .1 else ease((t - T(2)) / .5)
    if a > 0 and t < T(4) + .8: mountain(c, 540, Y(pk + EVH), 500 * (z / .0865), EVH * z, a)
    for s in (-1, 1):  # trench walls
        L = [(X(s * (560 - q)), Y(d)) for d, q in LW]
        L = [(X(s * (560 - q + 14 * math.sin(d * .004 + s))), Y(d)) for d in np.linspace(0, D, 60) for q in [np.interp(d, [a_[0] for a_ in LW], [a_[1] for a_ in LW])]]
        L = [(x if abs(x - 540) > 262 * z / .0865 else 540 + s * 262 * z / .0865, y) for x, y in L]
        far = 540 + s * 6000; c.drawPath(poly(L + [(far, yb), (far, Y(0))]), fill((40, 34, 62), 1, shader=lin(0, ys, 0, yb, [(92, 78, 106), (44, 38, 74), (22, 20, 46)]))); c.drawPath(poly(L, False), line((140, 124, 170), 4, .5))
    c.drawRect(skia.Rect.MakeLTRB(0, yb, W, max(H, yb + 10)), fill((20, 18, 42))); c.drawLine(0, yb, W, yb, line((140, 124, 170), 5, .6))
    if FALL < t < FALL + 1.3 or LANDT - 2.3 < t < LANDT - 1.2: pass
    q = t - SPL
    if 0 < q < 1.1:
        for i in range(26): a_ = -math.pi * (i + .5) / 26; vx, vy = 420 * math.cos(a_), 620 * math.sin(a_) * (.6 + .4 * (i % 3) / 2); c.drawCircle(540 + vx * q, ys + vy * q + 700 * q * q, 13 * (1 - q / 1.2), fill((225, 245, 255), .9))
    q = t - LANDT
    if 0 < q < 1.4 and t < T(1):
        for i in range(24): s = -1 if i % 2 else 1; c.drawCircle(540 + s * (120 + (60 + i * 11) * q), yb - 25 * abs(math.sin(i)) * (1 + q), 30 + 22 * q, fill((120, 110, 150), .22 * (1 - q / 1.4)))
    if t < T(1) - .2: txt(c, 540, 150, "WHERE DID EVEREST GO?" if t > LANDT else "DROPPING EVEREST...", 62, YEL if t > LANDT else WHITE)
    elif t < T(2):
        n = min(max(dc, 0) / 10000 * D, D) if t > T(1) + .5 else 0; r = skia.Rect.MakeLTRB(190, 560, 890, 830); c.drawRoundRect(r, 44, 44, fill(DEEP, .8)); c.drawRoundRect(r, 44, 44, line(YEL, 5))
        txt(c, 540, 660, fmt(n) + " M", 132, YEL if n > 10900 else WHITE); txt(c, 540, 770, "BELOW THE SURFACE", 44, SOFT); txt(c, 540, 170, "CHALLENGER DEEP", 78)
    elif t < T(3): 
        k = ease((t - T(2) - .8) / .9)
        if k > 0: bracket(c, 860, yb, lerp(yb, Y(D - EVH), k), YEL, 9); txt(c, 540, 150, f"EVEREST: {fmt(EVH * k)} M", 76, YEL)
    elif t < T(4) + .1:
        k = ease((t - T(3) - 1.2) / .7); f = 1 - ease((t - T(4) + .3) / .3)
        if k > 0: bracket(c, 540, ys + 12, lerp(ys, Y(D - EVH) - 10, k), YEL, 11, f, 34); txt(c, 640, (ys + Y(D - EVH)) / 2 - 40, "OVER 2 KM", 78, YEL, k * f, anchor="l", maxw=360); txt(c, 640, (ys + Y(D - EVH)) / 2 + 40, "OF WATER", 60, WHITE, k * f, anchor="l")
    else:
        k = ease((t - T(4) - .7) / .4); 
        if t < T(5):  # diving sphere under pressure
            x, y = 540, 700; glow(c, x, y, 330, (255, 230, 150), .35 * k)
            for i in range(10):
                a_ = i * math.pi / 5 + .314; d = 205 + 45 * (.5 + .5 * math.sin(t * 6)); p0 = (x + (d + 115) * math.cos(a_), y + (d + 115) * math.sin(a_)); p1 = (x + d * math.cos(a_), y + d * math.sin(a_)); c.drawLine(*p0, *p1, line((120, 200, 255), 16, k))
                b = a_ + math.pi / 2; c.drawPath(poly([(p1[0] - 28 * math.cos(a_), p1[1] - 28 * math.sin(a_)), (p1[0] + 28 * math.cos(b), p1[1] + 28 * math.sin(b)), (p1[0] - 28 * math.cos(b), p1[1] - 28 * math.sin(b))]), fill((120, 200, 255), k))
            c.drawCircle(x, y, 150 * k, fill(AFT)); c.drawCircle(x, y, 150 * k, line(YEL, 10)); c.drawCircle(x, y, 82 * k, fill((190, 235, 255))); c.drawCircle(x, y, 82 * k, line(INK, 12)); person(c, x, y + 74, 118 * k, INK)
            n = 1000 * ease((t - T(4) - 1.3) / 1.2); txt(c, 540, 170, f"{fmt(n)}x" + ("+" if n > 999 else ""), 150, YEL, k); txt(c, 540, 290, "THE PRESSURE", 60, WHITE, k)
        else:
            for i in range(27):
                r_, cc = divmod(i, 9); q = pop(t, T(5) + 1.2 + i * .035, .3)
                if q > 0: person(c, 172 + cc * 92, 640 + r_ * 210, 165 * q, YEL if i % 2 else AFT)
            n = min(27, max(0, int((t - T(5) - 1.2) / .035) + 1)); txt(c, 540, 210, f"{n} PEOPLE", 140, YEL, ease((t - T(5) - 1.1) / .2)); txt(c, 540, 345, "EVER (AS OF 2022)", 54, WHITE, ease((t - T(5) - 1.1) / .2))
# moment the base touches the surface: pk + EVH = 0 -> pk = -8849 (before start); summit goes under when pk = 0
_k = (7600 / (7600 + D - EVH)) ** (1 / 1.55); SPL = .2 + _k * (LANDT - .2)
v.run(draw, [SPL, LANDT, T(3) + 1.8], pops=[SPL, T(2) + 1.7, T(3) + 1.8, T(5) + 1.3], whooshes=[SPL - .3, T(1), T(4) - .2], seed=20, chords=[[43, 55, 58, 62], [39, 51, 55, 58], [41, 53, 56, 60], [38, 50, 54, 57]])
