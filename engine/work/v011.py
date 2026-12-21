from art import *; from scripts import S
v = Video(11, "Your Shuffled Deck Has Never Existed Before", *S[11], seed=117, tint=((70, 20, 60), (25, 25, 90), (60, 40, 20)))
T, E = v.Ts, v.Te
rng = np.random.default_rng(12); ORD = [list(range(52))]
for _ in range(9): ORD.append(list(rng.permutation(52)))
POS = lambda i: (138 + (i % 8) * 115 + (230 if i >= 48 else 0), 270 + (i // 8) * 142)
EARTH = to_skia(sphere(600, (0, 0, 0), "earth", seed=11)); STOP = E(0) - 1.0
ONE8 = "8" + "0" * 67; ONE8 = ONE8[:2] + "".join("," + ONE8[i:i + 3] for i in range(2, 68, 3))
CH = ONE8.split(",")
def grid(c, t):
    ph = min(t, STOP) / (STOP / 9); i = min(int(ph), 8); k = ease(min((ph - i) * 1.25, 1)) if t < STOP else 1
    a, b = ORD[i], ORD[i + 1]; ia = {x: n for n, x in enumerate(a)}
    for n, x in enumerate(b):
        p, q = POS(ia[x]), POS(n); u = math.sin(k * math.pi); dx, dy = q[0] - p[0], q[1] - p[1]
        card(c, lerp(p[0], q[0], k) - dy * .12 * u, lerp(p[1], q[1], k) + dx * .12 * u, 92 * (1 + .12 * u), x, rot=u * (10 if n % 2 else -10))
    s = pop(t, STOP + .1, .3)
    if s > 0:
        c.save(); c.translate(540, 660); c.rotate(-9); c.scale(2 - s if s < 1 else 1, 2 - s if s < 1 else 1); r = skia.Rect.MakeXYWH(-430, -115, 860, 230)
        c.drawRoundRect(r, 34, 34, fill(INK, .95)); c.drawRoundRect(r, 34, 34, line(YEL, 14)); txt(c, 0, 0, "NEVER SEEN BEFORE", 82, YEL, maxw=780); c.restore()
def number(c, t):
    q = ease((t - T(1)) / .4); 
    for i in range(52):
        u = ease((t - T(1) - i * .008) / .5); a = -1.05 + i / 51 * 2.1; R = 500; card(c, 540 + R * math.sin(a) * u, 930 - R * math.cos(a) * u + 40, 112, ORD[9][i], rot=math.degrees(a) * u) if t < NUM else None
    if t < NUM: txt(c, 540, 860, "52 CARDS", 120, YEL, q); return
    n = 1 + 67 * min(max((t - T(2) + .1) / (E(2) - T(2) + .1), 0), 1); cnt = 0
    txt(c, 540, 170, "POSSIBLE ORDERS", 66, SOFT)
    big = 1 - ease((t - T(2) + .15) / .35)
    for g, s in enumerate(CH):
        r, cc = divmod(g, 4); x, y = 190 + cc * 225, 330 + r * 150
        vis = s[:max(0, int(n) - cnt)]; cnt += len(s)
        if vis: txt(c, x - 70 if not (g == 0 and big > 0) else lerp(x - 70, 380, big), y if g else lerp(y, 640, big), vis + ("," if len(vis) == len(s) and g < 22 else ""), 78 if g else lerp(78, 520, big), YEL if g == 0 and big > .3 else WHITE, anchor="l")
    if big <= 0:
        f = font(86); txt(c, 120, 330, "8", 78, YEL, anchor="l")
NUM = T(1) + 2.0
def atoms(c, t):
    k = pop(t, T(3) - .1, .5); glow(c, 540, 390, 420, (80, 150, 255), .35); img_at(c, EARTH, 540, 390, 430 * min(k, 1.05), rot=t * 4)
    for y, nm, z, cl, t0 in ((800, "ATOMS IN THE EARTH", 50, (120, 200, 255), T(3) + 1.3), (1040, "CARD ORDERS", 67, YEL, T(3) + 1.9)):
        q = ease((t - t0) / .7); n = int(z * q)
        if q > 0:
            txt(c, 80, y - 58, nm, 44, cl, anchor="l"); txt(c, 960, y - 58, f"{n} ZEROS", 44, cl, anchor="r")
            for i in range(n): r, cc = divmod(i, 34); c.drawCircle(92 + cc * 26.3, y + r * 44, 9.5, line(cl, 6))
def bang(c, t):
    q = t - T(4); f = ease((t - T(4) - .2) / 2.6)
    for i in range(170): a = i * 2.39996; d = ((i / 170) ** .5) * 900 * (1 - math.exp(-q * .9)) ; c.drawCircle(540 + d * math.cos(a), 480 + d * math.sin(a) * .8, 3 + i % 5, fill([(255, 220, 150), (160, 190, 255), (255, 150, 190)][i % 3], .75))
    glow(c, 540, 480, 380 * math.exp(-q * .35), (255, 235, 190), .95 * math.exp(-q * .5))
    if q < .35: c.drawRect(skia.Rect.MakeWH(W, H), fill(WHITE, 1 - q / .35))
    txt(c, 540, 170, "1 SHUFFLE EVERY SECOND", 60); txt(c, 540, 265, "FOR 13.8 BILLION YEARS", 66, YEL, ease((q - .5) / .4))
    txt(c, 540, 860, "SHUFFLES SO FAR", 44, SOFT); txt(c, 540, 940, fmt(int(435 * f) * 10**15) if f < 1 else "435,000,000,000,000,000", 72, maxw=960)
    txt(c, 90, 1070, "PROGRESS", 44, WHITE, anchor="l"); txt(c, 990, 1070, "BASICALLY 0%", 44, YEL, ease((q - 2.4) / .3), anchor="r")
    r = skia.Rect.MakeLTRB(90, 1115, 990, 1175); c.drawRoundRect(r, 30, 30, fill((40, 46, 100))); c.drawRoundRect(r, 30, 30, line(WHITE, 5)); c.drawRect(skia.Rect.MakeLTRB(118, 1125, 121, 1165), fill(YEL))
def riffle(c, t):
    q = t - T(5) - .1; per = (DONE - T(5) - .1) / 7; n = min(int(q / per) + 1, 7) if q > 0 else 0; u = (q / per) % 1 if 0 < q < per * 7 else 1
    for i in range(52):
        s = -1 if i % 2 else 1; m = ease(u * 1.7 - i / 52 * .7); x = 540 + s * 215 * (1 - m) ; y = 1010 - i * 5.0 - 60 * math.sin(math.pi * min(max(m, 0), 1)); rot = s * 10 * (1 - m)
        if t < DONE + .15 or i < 45: card(c, x, y, 270, ORD[7][i], rot, back=i == 51 or t < DONE)
    if t > DONE + .15:
        for j in range(7): k = pop(t, DONE + .15 + j * .05, .4); a = (j - 3) * .2; card(c, 540 + 780 * math.sin(a) * k, 1290 - 640 * math.cos(a) * k - 60 * k + 60, 215, ORD[7][45 + j], math.degrees(a) * k)
    if t < DONE: txt(c, 540, 215, f"SHUFFLE {n}", 130, YEL if n == 7 else WHITE)
    else:
        glow(c, 540, 220, 420, YEL, .3); txt(c, 540, 190, "YOU MADE HISTORY", 94 * pop(t, DONE + .1) + 1, YEL)
        for i in range(60): a = i * 2.4; d = (t - DONE) * (250 + i * 9); c.save(); c.translate(540 + d * math.cos(a), 560 + d * math.sin(a) + 260 * (t - DONE) ** 2); c.rotate(t * 300 + i * 40); c.drawRect(skia.Rect.MakeXYWH(-9, -14, 18, 28), fill([YEL, AFT, WHITE, (150, 175, 255)][i % 4], max(0, 1 - (t - DONE) / 1.8))); c.restore()
DONE = T(5) + 2.75
def draw(c, t): (grid if t < T(1) - .1 else number if t < T(3) - .15 else atoms if t < T(4) else bang if t < T(5) - .1 else riffle)(c, t)
def snap(d, sr):
    r = np.random.default_rng(1); ts = [STOP / 9 * j for j in range(9)] + [T(5) + .1 + (DONE - T(5) - .1) / 7 * j for j in range(7)]
    for s0 in ts:
        for m in range(9): i0 = int((s0 + .05 + m * .02) * sr); n = int(.012 * sr); x = r.standard_normal(n) * np.exp(-np.arange(n) / sr * 420) * .16; d[i0:i0 + n] += np.stack([x, x], 1)
v.run(draw, [STOP + .1, E(2) - .1, (T(4) + .05, 18), (DONE, 16)], pops=[STOP + .1, NUM, T(3), DONE], whooshes=[T(1) - .2, T(3) - .3, T(4) - .3], seed=21, extra_fx=snap, chords=[[45, 57, 60, 64], [50, 57, 62, 65], [43, 55, 59, 62], [48, 55, 60, 64]])
