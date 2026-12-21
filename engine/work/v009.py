from art import *; from scripts import S
v = Video(9, "Three Hearts and Blue Blood Guess the Animal", *S[9], seed=95, tint=((10, 50, 95), (20, 30, 90), (45, 20, 85)))
T, E = v.Ts, v.Te
rng = np.random.default_rng(3); BUB = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(3, 13), rng.uniform(40, 120)) for _ in range(46)]
BLUE = (90, 170, 255); RED = (255, 88, 104); BODY, DARK = (255, 128, 84), (196, 62, 78)
def arm_pts(i, t, spread=1.0):
    side = -1 if i < 4 else 1; j = i if i < 4 else 7 - i   # j 0 = outermost
    bx = side * (118 - j * 30); a0 = [.25, .62, .98, 1.32][j] * spread + (1 - spread) * 1.45; L = [430, 450, 430, 400][j]
    pts, x, y = [], bx, 95 - abs(bx) * .12
    for k in range(27):
        u = k / 26; pts.append((x, y, lerp(33, 5, u ** .8)))
        a = a0 + .55 * math.sin(u * 5.2 - t * 2.4 + j * 1.3 + (side > 0) * .8) * (.25 + u) - 1.0 * max(0, u - .6) * (1 if j < 2 else .3)
        x += side * math.cos(a) * L / 26; y += math.sin(a) * L / 26
    return pts
def octo(c, cx, cy, s, t, sil=False, spread=1.0, veins=0, neur=0, hearts=0, stop=0):
    c.save(); c.translate(cx, cy); c.scale(s, s)
    A = [arm_pts(i, t, spread) for i in range(8)]; see = max(veins, neur, hearts); al = 1 - .5 * see
    if see: c.saveLayerAlpha(None, int(255 * al))
    for i in (3, 4, 2, 5, 1, 6, 0, 7):
        pts = A[i]; cl = (22, 26, 70) if sil else tuple(lerp(a, b, .45 if i in (3, 4, 1, 6) else .12) for a, b in zip(BODY, DARK))
        L_, R_ = [], []
        for k, (x, y, r) in enumerate(pts):
            x2, y2, _ = pts[min(k + 1, 26)]; x1, y1, _ = pts[max(k - 1, 0)]; d = math.hypot(x2 - x1, y2 - y1) or 1; nx, ny = -(y2 - y1) / d, (x2 - x1) / d
            L_.append((x + nx * r, y + ny * r)); R_.append((x - nx * r, y - ny * r))
        c.drawPath(poly(L_ + R_[::-1]), fill(cl)); c.drawCircle(pts[-1][0], pts[-1][1], 5, fill(cl))
        if not sil:
            for k in range(3, 26, 2): x, y, r = pts[k]; q = L_[k] if i >= 4 else R_[k]; c.drawCircle(lerp(x, q[0], .55), lerp(y, q[1], .55), r * .27, fill((255, 214, 190), .85))
    p = skia.Path(); p.moveTo(-138, 105); p.cubicTo(-175, 20, -120, -20, -150, -130); p.cubicTo(-185, -390, 185, -390, 150, -130); p.cubicTo(120, -20, 175, 20, 138, 105); p.cubicTo(80, 160, -80, 160, -138, 105); p.close()
    c.drawPath(p, fill((22, 26, 70)) if sil else fill(BODY, 1, shader=rad(-50, -200, 400, [(255, 172, 116), BODY, DARK], [0, .5, 1])))
    if sil: c.drawPath(p, line(BLUE, 5, .7))
    else:
        for x, y, r in ((-60, -245, 17), (30, -270, 12), (80, -205, 20), (-95, -170, 12), (10, -215, 9)): c.drawCircle(x, y, r, fill(DARK, .35))
        for sd in (-1, 1):
            c.drawOval(skia.Rect.MakeXYWH(sd * 82 - 40, -8, 80, 74), fill(WHITE)); c.drawRoundRect(skia.Rect.MakeXYWH(sd * 82 - 27, 16, 54, 26), 13, 13, fill(INK)); c.drawCircle(sd * 82 - 13, 20, 7, fill(WHITE))
    if see: c.restore()
    if veins:
        for i in range(8): c.drawPath(poly([(x, y) for x, y, r in A[i]], False), line(BLUE, 11, veins)); 
        for i in range(8):
            for q in range(3): u = (t * .55 + q / 3 + i * .1) % 1; x, y, _ = A[i][int(u * 26)]; c.drawCircle(x, y, 11, fill(WHITE, veins))
        for sd in (-1, 0, 1): c.drawPath(poly([(sd * 60, 95), (sd * 85, -60), (sd * 45, -200)], False), line(BLUE, 11, veins))
    if neur:
        for i in range(8):
            c.drawPath(poly([(x, y) for x, y, r in A[i]], False), line(YEL, 5, neur * .8))
            for k in range(1, 27, 2): x, y, _ = A[i][k]; f = .5 + .5 * math.sin(t * 9 - k * .7 + i); glow(c, x, y, 34, YEL, neur * f); c.drawCircle(x, y, 7, fill(WHITE, neur))
    if hearts:
        for (x, y, big, ph) in ((-82, -130, 0, 0), (82, -130, 0, .5), (0, -215, 1, .25)):
            on = 1 - stop if big else 1; b = 1 + .16 * on * max(0, math.sin(t * 7 + ph * 4)); cl = tuple(lerp(a, d, stop if big else 0) for a, d in zip(RED if not big else YEL, (120, 124, 150)))
            heart(c, x, y, (58 if big else 40) * b * hearts, cl)
    c.restore()
GUESS = E(1) + .1; REV = T(2) + .15
def clue(c, y, k, label, icon, a=1):
    if k <= 0: return
    c.save(); c.translate(540, y); c.scale(k, k); r = skia.Rect.MakeXYWH(-420, -125, 840, 250); c.drawRoundRect(r, 44, 44, fill((24, 30, 82), .95)); c.drawRoundRect(r, 44, 44, line(BLUE, 5, .6)); icon(); [txt(c, 95, (j - (len(label.split('|')) - 1) / 2) * 76, s_, 66 if '|' in label else 84, maxw=560) for j, s_ in enumerate(label.split('|'))]; c.restore()
def drop(c, x, y, s, cl):
    p = skia.Path(); p.moveTo(x, y - s * 1.2); p.cubicTo(x + s * .2, y - s * .5, x + s * .85, y, x + s * .8, y + s * .35); p.cubicTo(x + s * .7, y + s * 1.15, x - s * .7, y + s * 1.15, x - s * .8, y + s * .35); p.cubicTo(x - s * .85, y, x - s * .2, y - s * .5, x, y - s * 1.2); c.drawPath(p, fill(cl)); c.drawCircle(x - s * .3, y + s * .3, s * .17, fill(WHITE, .8))
def draw(c, t):
    for x, y, r, sp in BUB: c.drawCircle(x + 12 * math.sin(t + x), (y - t * sp) % H, r, line((150, 210, 255), 2.5, .4))
    if t < T(1) - .05:
        def i1():
            for j, (x, y) in enumerate(((-355, 0), (-275, 0), (-195, 0))): heart(c, x, y, 30 * (1 + .15 * max(0, math.sin(t * 8 + j))), RED)
        def i3():
            for j in range(9): a = j * .7; x, y = -290 + 55 * math.cos(a) * (.5 + j % 3 * .3), 55 * math.sin(a) * (.5 + j % 3 * .3); c.drawLine(-290, 0, x, y, line(YEL, 5, .7)); c.drawCircle(x, y, 11, fill(YEL))
        clue(c, 370, pop(t, -.2), "3 HEARTS", i1); clue(c, 670, pop(t, 1.15), "BLUE BLOOD", lambda: drop(c, -290, 0, 62, BLUE)); clue(c, 970, pop(t, 2.3), "BRAIN CELLS|NOT IN ITS HEAD", i3); return
    if t < REV:
        for q in range(3): c.drawRoundRect(skia.Rect.MakeLTRB(120, 250, 960, 1210), 60, 60, fill((14, 24, 70), .2))
        txt(c, 540, 170, "GUESS THE ANIMAL", 78, YEL); u = (t - GUESS) / 1.0; n = 3 - int(max(u, 0)) if u < 3 else 0
        c.drawCircle(540, 690, 270, line((60, 70, 140), 34)); fr = 1 if u < 0 else max(0, 1 - (u % 1)) if u < 3 else 0
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(270, 420, 810, 960), -90, -min(359.9, 360 * fr)); c.drawPath(p, line(YEL, 34))
        k = 1.25 - .25 * eob(((u % 1) if u >= 0 else 1) / .25); txt(c, 540, 690, "?" if u < 0 or n == 0 else str(n), 330 * k, WHITE)
        for i, x in enumerate((300, 540, 780)):
            if i == 0: [heart(c, x - 46 + 46 * j, 1090, 21, RED) for j in range(3)]
            elif i == 1: drop(c, x, 1090, 44, BLUE)
            else:
                c.drawCircle(x, 1090, 14, fill(YEL)); [(c.drawLine(x, 1090, x + 50 * math.cos(a), 1090 + 50 * math.sin(a), line(YEL, 5)), c.drawCircle(x + 50 * math.cos(a), 1090 + 50 * math.sin(a), 9, fill(YEL))) for a in np.arange(6) * 1.047]
        return
    k = pop(t, REV, .45); swim = ease((t - T(4)) / .5) * (1 - ease((t - T(5) + .2) / .4))
    y = 640 + 14 * math.sin(t * 1.8) - swim * 60 * abs(math.sin(t * 2.6)); s = .93 * k * (1 + .04 * swim * math.sin(t * 5.2))
    H_ = fade(t, T(3) + .2, T(5) - .2); V_ = fade(t, T(5) - .1, T(6) - .1); N_ = ease((t - T(6)) / .4)
    if t < REV + .8: glow(c, 540, 640, 620, (255, 190, 90), .5 * (1 - (t - REV) / .8))
    octo(c, 540, y, s, t * (1 + .4 * swim), spread=1 - .55 * swim, veins=V_, neur=N_, hearts=H_, stop=ease((t - T(4) - 1.2) / .4) if t > T(4) else 0)
    if t < T(3): txt(c, 540, 170, "OCTOPUS", 130, YEL, min(k, 1))
    elif t < T(4) - .1: txt(c, 540, 135, "2 GILL HEARTS", 60, RED, ease((t - T(3) - .3) / .3)); txt(c, 540, 215, "1 BODY HEART", 60, YEL, ease((t - T(3) - 2.6) / .3))
    elif t < T(5) - .1: txt(c, 540, 170, "HEART 3: PAUSED" if t > T(4) + 1.2 else "SWIMMING...", 84, YEL if t > T(4) + 1.2 else WHITE)
    elif t < T(6) - .1:
        for x, sy, nm, cl, d in ((330, "Cu", "COPPER = BLUE", BLUE, 1.0), (750, "Fe", "IRON = RED", RED, 2.1)):
            q = pop(t, T(5) + d); 
            if q > 0: c.drawRoundRect(skia.Rect.MakeXYWH(x - 70 * q, 150 - 70 * q, 140 * q, 140 * q), 22, 22, fill(cl)); txt(c, x, 150, sy, 74 * q + 1, WHITE, stroke=0); txt(c, x, 258, nm, 40, cl, min(q, 1))
    else: txt(c, 540, 150, "2/3 OF ITS NEURONS", 82, YEL, ease((t - T(6) - .3) / .3)); txt(c, 540, 245, "ARE IN ITS ARMS", 60, WHITE, ease((t - T(6) - 1.4) / .3))
def ticks(d, sr):
    for j in range(3):
        i0 = int((GUESS + j) * sr); n = int(.12 * sr); tt = np.arange(n) / sr; s = np.sin(2 * np.pi * (900 + 120 * j) * tt) * np.exp(-tt * 38) * .5; d[i0:i0 + n] += np.stack([s, s], 1)
v.run(draw, [REV, (T(6) + 1.4, 14)], pops=[1.15, 2.3, REV, T(5) + 1, T(5) + 2.1], whooshes=[T(1) - .3, T(2) - .4, T(4) - .1], seed=19, extra_fx=ticks, chords=[[48, 55, 60, 63], [44, 56, 60, 63], [51, 55, 58, 63], [46, 53, 58, 62]])
