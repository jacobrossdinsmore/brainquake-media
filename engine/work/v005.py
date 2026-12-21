from art import *; from scripts import S
v = Video(5, "A Sugar Cube of This Star Weighs a Mountain", *S[5], seed=51, tint=((20, 40, 90), (45, 25, 85), (15, 30, 70)))
T, E = v.Ts, v.Te
SUN = to_skia(sphere(700, (255, 175, 60), seed=5, emissive=True)); RED = to_skia(sphere(700, (255, 110, 60), seed=8, emissive=True))
rng = np.random.default_rng(2); DEB = [(rng.uniform(0, 6.28), rng.uniform(.3, 1), rng.uniform(3, 10)) for _ in range(150)]
BLD = [(x, rng.uniform(30, 120) * (1.6 - abs(x - 540) / 420)) for x in range(130, 950, 26)]
LAND = 1.35
def scale(c, t):
    k = (t - LAND)
    ang = 13 if k < 0 else 13 * math.exp(-k * 3.2) * math.cos(k * 9)
    px, py, L = 540, 560, 330
    c.drawPath(poly([(px - 26, 1130), (px + 26, 1130), (px + 9, py), (px - 9, py)]), fill(AFT)); c.drawRoundRect(skia.Rect.MakeLTRB(px - 170, 1120, px + 170, 1160), 18, 18, fill(AFT))
    r = math.radians(ang); ends = [(px - L * math.cos(r), py - L * math.sin(r)), (px + L * math.cos(r), py + L * math.sin(r))]
    c.drawLine(*ends[0], *ends[1], line(YEL, 22)); c.drawCircle(px, py, 26, fill(WHITE))
    for i, (x, y) in enumerate(ends):
        yb = y + 250
        for d in (-135, 135): c.drawLine(x, y, x + d, yb, line(SOFT, 5))
        p = skia.Path(); p.moveTo(x - 160, yb); p.quadTo(x, yb + 70, x + 160, yb); p.close(); c.drawPath(p, fill(YEL))
        if i: mountain(c, x, yb + 2, 290, 235)
        else:
            cy = yb - 38 if t >= LAND else lerp(330, yb - 38, (max(t, 0) / LAND) ** 2)
            cube(c, x, cy, 70)
            if t > LAND: txt(c, x, yb - 140, "1 SUGAR CUBE", 38, (190, 225, 255), pop(t, LAND + .3))
    if t > LAND: txt(c, ends[1][0], ends[1][1] - 45, "1 MOUNTAIN", 38, WHITE, pop(t, LAND + .5))
def draw(c, t):
    if t < T(1) - .1: scale(c, t); return
    if t < T(2) - .1:
        k = t - T(1) + .1; B = 2.1
        if k < B:
            r = 250 + 14 * math.sin(k * 14) * k - 60 * ease((k - B + .35) / .35) * 2.5
            glow(c, 540, 660, r * 2, (255, 110, 50), .55); img_at(c, RED, 540, 660, 2 * r)
            txt(c, 540, 220, "GIANT STAR", 60, (255, 170, 120), ease(k / .3))
        else:
            q = k - B; f = math.exp(-q * 3.5)
            for a, s, z in DEB:
                d = 640 * s * (1 - math.exp(-q * 1.7)); c.drawCircle(540 + d * math.cos(a), 660 + d * math.sin(a), z, fill((255, 180, 90) if z > 6 else (190, 150, 255), math.exp(-q * .7)))
            c.drawCircle(540, 660, 620 * (1 - math.exp(-q * 1.8)), line((255, 190, 120), 26, .6 * math.exp(-q * .9), blur=14))
            nstar(c, 540, 660, 46); c.drawRect(skia.Rect.MakeWH(W, H), fill(WHITE, f * .9))
            txt(c, 540, 220, "NEUTRON STAR", 78, (170, 215, 255), pop(t, T(1) - .1 + B + .25))
        return
    if t < T(4) - .1:
        k = ease((t - T(2) - .5) / 2.4); r = lerp(330, 0, k); R = 200
        city = ease((t - T(3)) / .5)
        if k < 1: glow(c, 540, 600, r * 1.8 + 1, (255, 160, 60), .4); img_at(c, SUN, 540, 600, 2 * r + 2)
        ns = pop(t, T(2) + 2.4, .5)
        if ns > 0: nstar(c, 540, 600, R * ns)
        if k < .5: txt(c, 540, 200, "THE SUN'S MASS, AND MORE", 56, YEL, 1 - ease(k * 2.4))
        else: txt(c, 540, 200, "SQUEEZED INTO THIS", 60, (170, 215, 255), ease((k - .5) * 3))
        w = ease((t - T(2) - 3.1) / .6) * R
        if w > 0:
            c.drawLine(540 - w, 855, 540 + w, 855, line(YEL, 8))
            for s in (-1, 1): c.drawLine(540 + s * w, 835, 540 + s * w, 875, line(YEL, 8))
            txt(c, 540, 925, "20 KM", 76, YEL, ease((t - T(2) - 3.2) / .4))
        if city > 0:
            for x, h in BLD:
                h = h * .9 * pop(t, T(3) + abs(x - 540) / 1600, .4)
                c.drawRect(skia.Rect.MakeLTRB(x, 1180 - h, x + 21, 1180), fill((74, 84, 150)))
                for yy in range(int(1180 - h) + 10, 1170, 18): c.drawRect(skia.Rect.MakeXYWH(x + 6, yy, 8, 8), fill(YEL, .8 if (x * 7 + yy * 3) % 5 else .1))
            c.drawLine(110, 1182, 970, 1182, line((110, 120, 190), 6))
            txt(c, 540, 1225, "A CITY", 44, SOFT, city)
        return
    if t < T(5) - .1:
        k = min(max((t - T(4) - .3) / (HIT - T(4) - .3), 0), 1); n = 1e9 * k ** 5
        cube(c, 540, 590, 250 * (1 + .03 * math.sin(t * 5)))
        for i in range(3):
            q = (t * .8 + i / 3) % 1; c.drawCircle(540, 590, 180 + 260 * q, line((120, 190, 255), 5, .4 * (1 - q)))
        txt(c, 540, 960, fmt(n), 128 if k >= 1 else 116, YEL if k >= 1 else WHITE, maxw=980); txt(c, 540, 1080, "TONS", 84, WHITE)
        txt(c, 540, 210, "ONE SUGAR CUBE", 62, (170, 215, 255)); return
    a = t * 5.2; x, y = 540, 640
    for s in (0, math.pi):
        th = -1.05 + .42 * math.sin(a); L = 1100; q = th + s
        p = poly([(x, y), (x + L * math.cos(q - .07), y + L * math.sin(q - .07)), (x + L * math.cos(q + .07), y + L * math.sin(q + .07))])
        c.drawPath(p, fill((150, 205, 255), 1, blur=10, shader=rad(x, y, 760, [(220, 240, 255, .95), (120, 180, 255, .4), (90, 140, 255, 0)], [0, .4, 1])))
    for i in (1, 2, 3):
        for s in (-1, 1):
            c.save(); c.translate(x, y); c.rotate(24 * math.sin(a)); c.drawOval(skia.Rect.MakeXYWH(s * 85 * i - 85 * i, -52 * i, 170 * i, 104 * i), line((140, 130, 255), 5, .5)); c.restore()
    nstar(c, x, y, 105)
    for i in range(9):
        q = a * 1.7 + i * .7
        if math.cos(q) > 0.1: c.drawOval(skia.Rect.MakeXYWH(x + 88 * math.sin(q) - 5 * math.cos(q), y - 60, 10 * math.cos(q), 120), fill((60, 110, 215), .45))
    n = 716 * ease((t - T(5) - .4) / 1.4); txt(c, 540, 1030, fmt(n), 170, YEL); txt(c, 540, 1160, "SPINS EVERY SECOND", 62, WHITE)
    txt(c, 540, 190, "FASTEST KNOWN", 56, (170, 215, 255))
HIT = T(4) + 2.75
v.run(draw, [(LAND, 18), T(1) + 2.0, HIT], pops=[LAND, T(2) + 2.4, HIT, T(5) + 1.6], whooshes=[T(1) + 1.7, T(2) + .5, T(5) - .3], seed=15, chords=[[45, 57, 60, 64], [41, 53, 57, 60], [50, 57, 62, 65], [40, 52, 56, 59]])
