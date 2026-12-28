from art2 import *; from scripts import S
v = Video(13, "Clocks Above You Run Faster", *S[13], seed=131, tint=((20, 40, 90), (50, 25, 90), (20, 60, 80)))
T, E = v.Ts, v.Te
NET = T(4) + 1.6       # "+38" reveal
DRIFT = T(5) + 2.4

def orbit_scene(c, t, a=1.0):
    ex, ey, er = 540, 760, 150
    c.drawOval(skia.Rect.MakeXYWH(ex - 400, ey - 400, 800, 800), line(WHITE, 3, .2 * a, dash=(6, 16)))
    img_at(c, EARTH_S, ex, ey, er * 2, a=a)
    for i in range(4):
        an = t * .35 + i * math.pi / 2
        satellite(c, ex + math.cos(an) * 400, ey + math.sin(an) * 400, 34, a, rot=math.degrees(an) + 90)

def counter_box(c, x, y, label, val, color, a):
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 220, y - 95, 440, 190), 34, 34, fill(DEEP, .9 * a))
    c.drawRoundRect(skia.Rect.MakeXYWH(x - 220, y - 95, 440, 190), 34, 34, line(color, 5, a))
    txt(c, x, y - 40, label, 34, SOFT, a); txt(c, x, y + 30, val, 84, color, a)

def draw(c, t):
    if t < T(2) - .1:
        orbit_scene(c, t, min(pop(t, 0, .4), 1))
        if t < T(1):
            txt(c, 540, 300, "FASTER", 110, YEL, min(pop(t, 1.2), 1))
        else:
            txt(c, 540, 260, "20,000 km UP", 90, YEL, min(pop(t, T(1) + 1.2), 1))
        return
    # ledger of microseconds per day
    a = min(pop(t, T(2) - .1, .4), 1) * (1 - ease((t - T(5) + .1) / .3))
    satellite(c, 540, 300, 60, a)
    k1 = ease((t - T(2) - .8) / 1.0); counter_box(c, 290, 620, "SPEED", f"-{k1 * 7:.0f} µs", RED, a)
    if t > T(3):
        k2 = ease((t - T(3) - .8) / 1.2); counter_box(c, 790, 620, "WEAK GRAVITY", f"+{k2 * 45:.0f} µs", GREEN, min(pop(t, T(3)), 1) * (1 - ease((t - T(5) + .1) / .3)))
    if t > T(4) and t < T(5):
        b = pop(t, NET - .2, .4)
        if b > 0:
            c.save(); c.translate(540, 930); c.scale(b, b)
            c.drawRoundRect(skia.Rect.MakeXYWH(-330, -95, 660, 190), 95, 95, fill(YEL)); txt(c, 0, -5, "+38 µs / DAY", 92, INK, stroke=0)
            c.restore()
        txt(c, 540, 1100, "38 MILLIONTHS OF A SECOND", 40, SOFT, min(pop(t, NET + .4), 1))
    if t > T(5) - .1:
        # map with drifting pin
        m = min(pop(t, T(5) - .1, .4), 1)
        txt(c, 540, 420, "IF NOBODY FIXED IT", 52, SOFT, m)
        c.drawRoundRect(skia.Rect.MakeXYWH(90, 820, 900, 380), 30, 30, fill((24, 30, 70), m))
        for gx in range(1, 9): c.drawLine(90 + gx * 100, 820, 90 + gx * 100, 1200, line(SOFT, 2, .2 * m))
        for gy in range(1, 4): c.drawLine(90, 820 + gy * 95, 990, 820 + gy * 95, line(SOFT, 2, .2 * m))
        c.drawPath(poly([(90, 1080), (300, 1000), (520, 1040), (760, 930), (990, 960)], False), line((90, 110, 170), 14, m))
        d = ease((t - DRIFT) / 2.2); px = lerp(230, 880, d)
        c.drawCircle(230, 1010, 18, fill(GREEN, m)); txt(c, 230, 1065, "YOU", 32, GREEN, m)
        c.drawLine(230, 1010, px, 900, line(RED, 6, .8 * min(1, d * 5), dash=(14, 10)))
        c.drawCircle(px, 900, 26, fill(RED, m)); c.drawCircle(px, 900, 10, fill(WHITE, m))
        txt(c, 540, 600, f"{d * 10:.1f} km OFF", 96, RED if d > .99 else WHITE, m)

v.run(draw, [NET, (DRIFT + 2.2, 22)], pops=[1.2, T(2) + .8, T(3) + .8, NET, DRIFT + 2.2], whooshes=[T(2) - .4, T(5) - .4], seed=13,
      chords=[[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]])
