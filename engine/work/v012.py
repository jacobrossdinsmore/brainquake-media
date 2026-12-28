from art2 import *; from scripts import S
v = Video(12, "Voyager 1 Is Now One Light-Day Away", *S[12], seed=121, tint=((25, 30, 90), (60, 25, 80), (15, 45, 85)))
T, E = v.Ts, v.Te
EX, EY = 540, 1120          # Earth
PX, PY = 540, 300           # probe (far)
REV = T(3) + 3.2            # "first ... one light-day" reveal
ANS = T(5) + 2.6            # answer arrives

def hms(h):
    hh = int(h); mm = int((h - hh) * 60); return f"{hh:02d}:{mm:02d}"

def signal(c, t, t0, t1, up=True, color=YEL):
    k = (t - t0) / (t1 - t0)
    if not 0 <= k <= 1.15: return min(max(k, 0), 1)
    k = min(k, 1); y0, y1 = (EY - 80, PY + 60) if up else (PY + 60, EY - 80)
    y = lerp(y0, y1, k)
    for i in range(3):
        r = 40 + i * 26; c.drawArc(skia.Rect.MakeXYWH(PX - r, y - r * (0.5 if up else -0.5) - r, 2 * r, 2 * r),
                                   200 if up else 20, 140, False, line(color, 7, .9 - i * .25))
    glow(c, PX, y, 70, color, .5)
    return k

def draw(c, t):
    # scene 1: message leaving Earth, 24 h timer
    if t < T(1) - .1:
        img_at(c, EARTH_S, EX, EY, 230 * min(pop(t, 0, .4), 1.0) + 1)
        voyager(c, PX, PY, 55, a=min(pop(t, .2), 1))
        c.drawLine(PX, PY + 70, EX, EY - 120, line(WHITE, 4, .25, dash=(4, 20)))
        k = signal(c, t, .5, T(1) - .4)
        txt(c, 540, 760, hms(24 * k), 130, YEL if k >= 1 else WHITE); txt(c, 540, 860, "HOURS ON THE WAY", 40, SOFT)
        txt(c, 820, 300, "VOYAGER 1", 40, WHITE, min(pop(t, .4), 1), anchor="l")
        return
    # scene 2: the probe close up, launch year, speed
    if t < T(3) - .1:
        k = pop(t, T(1) - .1, .5); bob = 10 * math.sin(t * 1.3)
        voyager(c, 470, 640 + bob, 175 * min(k, 1.05), rot=-12)
        if t > T(1) + 1.3: txt(c, 540, 230, "LAUNCHED 1977", 70, YEL, min(pop(t, T(1) + 1.3), 1))
        if t > T(2):
            kk = ease((t - T(2) - .2) / 1.6); txt(c, 540, 1080, f"{fmt(61000 * kk)} km/h", 96, WHITE, min(pop(t, T(2)), 1))
            txt(c, 540, 1170, "STILL GOING", 40, SOFT, min(pop(t, T(2) + .6), 1))
        return
    # scene 3: distance grows to one light-day
    if t < T(5) - .1:
        zoom = ease((t - T(3)) / 2.0)
        er = lerp(120, 34, zoom)
        img_at(c, EARTH_S, EX, EY + 40, er * 2); txt(c, EX + er + 20, EY + 40, "EARTH", 40, BLUE, anchor="l")
        voyager(c, PX, PY - 20, lerp(60, 30, zoom))
        c.drawLine(PX, PY + 30, EX, EY + 40 - er - 10, line(YEL, 6, .8, dash=(18, 14)))
        dist = 25.9e9 * ease((t - T(3) - .3) / (REV - T(3) - .3))
        if t < T(4):
            txt(c, 540, 640, f"{fmt(dist)}", 92 if dist < 1e10 else 84, YEL if t > REV else WHITE); txt(c, 540, 735, "KILOMETERS", 40, SOFT)
        else:
            txt(c, 540, 640, "26 BILLION KM", 96, YEL)
        b = pop(t, REV, .35)
        if b > 0:
            c.save(); c.translate(540, 900); c.scale(b, b)
            c.drawRoundRect(skia.Rect.MakeXYWH(-300, -70, 600, 140), 70, 70, fill(YEL)); txt(c, 0, 0, "1 LIGHT-DAY", 80, INK, stroke=0)
            c.restore(); txt(c, 540, 1020, "NOV 18, 2026", 46, WHITE, min(b, 1))
        return
    # scene 4: question out, answer back: two days
    img_at(c, EARTH_S, EX, EY, 150); voyager(c, PX, PY, 55)
    c.drawLine(PX, PY + 70, EX, EY - 90, line(WHITE, 4, .25, dash=(4, 20)))
    t0 = T(5) + .2; mid = lerp(t0, ANS, .5)
    k1 = signal(c, t, t0, mid, True, YEL); k2 = signal(c, t, mid, ANS, False, GREEN) if t > mid else 0
    hrs = 24 * k1 + 24 * k2
    txt(c, 540, 680, f"{int(hrs)} HOURS" if t < ANS else "2 DAYS", 120, YEL if t >= ANS else WHITE)
    if t > t0: txt(c, 300, 560, "?", 110, YEL, 1 - ease((t - mid) / .3))
    if t > mid: txt(c, 780, 820, "!", 110, GREEN, min(pop(t, ANS), 1))

v.run(draw, [REV, (ANS, 22)], pops=[.5, T(1) + 1.3, REV, ANS], whooshes=[T(1) - .4, T(3) - .4, T(5) - .3], seed=12,
      chords=[[45, 52, 57, 60], [41, 48, 53, 57], [43, 50, 55, 59], [40, 47, 52, 55]])
