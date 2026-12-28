from art2 import *; from scripts import S
v = Video(18, "23 People and a Shared Birthday", *S[18], seed=181, tint=((30, 30, 90), (60, 30, 70), (20, 50, 80)))
T, E = v.Ts, v.Te
PAIRS = T(3) + 2.2
rng = np.random.default_rng(18)
SEATS = [(125 + (i % 10) * 92 + rng.uniform(-10, 10), 420 + (i // 10) * 112 + rng.uniform(-8, 8)) for i in range(60)]
def p_match(n):
    q = 1.0
    for k in range(int(n)): q *= (365 - k) / 365
    return 1 - q

def crowd(c, t, n, color=WHITE, a=1.0, hi=None):
    for i in range(int(n)):
        x, y = SEATS[i]; s = min(pop(t, 0) if hi is None else 1, 1)
        person(c, x, y + 45, 84, YEL if hi and i in hi else color, a)

def meter(c, n, y=1190, a=1.0):
    p = p_match(n); bar_meter(c, 140, y, 800, 56, p, YEL, a)
    txt(c, 540, y - 85, f"{int(p * 100)}% CHANCE OF A SHARED BIRTHDAY" if n < 57 else "OVER 99% CHANCE", 44, WHITE, a)

def draw(c, t):
    if t < T(1) - .1:
        n = min(23, int(ease((t - .1) / 1.3) * 23) + (1 if t > .2 else 0))
        crowd(c, t, n); txt(c, 540, 250, f"{n} PEOPLE", 96, YEL)
        meter(c, n)
        return
    if t < T(2) - .1:
        a = min(pop(t, T(1) - .1, .4), 1)
        for d in range(365):
            x = 120 + (d % 21) * 40; y = 380 + (d // 21) * 40
            c.drawRoundRect(skia.Rect.MakeXYWH(x, y, 32, 32), 6, 6, fill(SOFT if d > int(365 * ease((t - T(1)) / 1.5)) else YEL, .6 * a))
        txt(c, 540, 260, "365 DAYS", 100, YEL, a)
        if t > T(1) + 2.4: txt(c, 540, 1150, "23 IS TOO FEW...?", 64, WHITE, min(pop(t, T(1) + 2.4), 1))
        return
    # pairs: lines between every two people
    crowd(c, t, 23, a=.9)
    k = ease((t - T(2) - .8) / (PAIRS - T(2) - .8)); m = int(253 * k)
    idx = [(i, j) for i in range(23) for j in range(i + 1, 23)]
    rng2 = np.random.default_rng(5); order = rng2.permutation(len(idx))
    if t < T(4):
        for q in order[:m]:
            i, j = idx[q]; (x1, y1), (x2, y2) = SEATS[i], SEATS[j]
            c.drawLine(x1, y1 + 20, x2, y2 + 20, line(YEL, 2, .35))
        txt(c, 540, 250, f"{m} PAIRS", 100, YEL if m == 253 else WHITE)
        meter(c, 23, a=.6 + .4 * (m == 253))
        return
    # more people join
    if t < T(5): n = lerp(23, 30, ease((t - T(4) - .2) / 1.4))
    else: n = lerp(30, 57, ease((t - T(5) - .2) / 2.0))
    crowd(c, t, n)
    hi = {3, 17} if n >= 57 else None
    if hi: crowd(c, t, n, hi=hi)
    if hi: x1, y1 = SEATS[3]; x2, y2 = SEATS[17]; c.drawLine(x1, y1 + 20, x2, y2 + 20, line(YEL, 8)); txt(c, 540, 330, "SAME BIRTHDAY!", 52, YEL)
    txt(c, 540, 250, f"{int(n)} PEOPLE", 96, YEL)
    meter(c, n)

v.run(draw, [PAIRS, (T(5) + 2.3, 22)], pops=[T(1) + .3, PAIRS, T(4) + 1.6, T(5) + 2.3], whooshes=[T(1) - .4, T(2) - .4], seed=18,
      chords=[[50, 57, 62, 66], [52, 59, 64, 67], [47, 54, 59, 62], [45, 52, 57, 61]])
