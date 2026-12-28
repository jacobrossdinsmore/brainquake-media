from art2 import *; from scripts import S
v = Video(14, "Dinosaur Days Were Shorter", *S[14], seed=141, tint=((40, 30, 80), (20, 50, 70), (60, 35, 60)))
T, E = v.Ts, v.Te
DAYS = T(3) + 1.8      # 372 reveal

def ground(c, a=1.0):
    hill = [(x, 1200 - 40 * math.sin(x * .006 + 1) - 25 * math.sin(x * .017)) for x in range(-20, 1120, 20)]
    c.drawPath(poly(hill + [(1120, 2000), (-20, 2000)]), fill((30, 34, 80), a))

def draw(c, t):
    if t < T(1) - .1:
        ground(c); sauropod(c, 250, 1205, 420, (70, 80, 150)); glow(c, 250, 1000, 380, (120, 100, 200), .25)
        k = ease((t - 1.0) / 1.2)
        clock(c, 790, 470, 215, frac=None, wedge=(1 - k / 48, 1) if k > 0 else None)
        c.drawRoundRect(skia.Rect.MakeXYWH(660, 415, 260, 110), 40, 40, fill(DEEP, .95))
        txt(c, 790, 470, f"{24 - .5 * k:.1f} h", 80, YEL if k >= 1 else WHITE)
        if k >= 1: txt(c, 760, 745, "30 MINUTES SHORTER", 46, RED)
        return
    if t < T(4) - .1:
        a = min(pop(t, T(1) - .1, .4), 1)
        lay = ease((t - T(2)) / (T(3) - T(2) + .5)) if t > T(2) else 0
        shell(c, 540, 640, 300, layers=lay, a=a)
        txt(c, 540, 240, "70 MILLION YEARS OLD", 64, YEL, min(pop(t, T(1) + 1.6), 1))
        if t > T(2): txt(c, 880, 900, "1 LAYER", 40, WHITE, min(pop(t, T(2) + .3), 1)); txt(c, 880, 945, "= 1 DAY", 40, YEL, min(pop(t, T(2) + .3), 1))
        if t > T(3):
            n = int(lerp(0, 372, ease((t - T(3)) / 1.8)))
            b = pop(t, DAYS - .1, .35)
            c.drawRoundRect(skia.Rect.MakeXYWH(140, 1000, 800, 160), 80, 80, fill(YEL if b > 0 else DEEP, .95))
            txt(c, 540, 1080, f"{n} DAYS A YEAR", 84, INK if b > 0 else WHITE, stroke=0 if b > 0 else None)
        return
    # Earth, Moon, tidal braking, drifting Moon
    a = min(pop(t, T(4) - .1, .4), 1)
    ex, ey = 360, 720; rot = t * 40
    c.drawOval(skia.Rect.MakeXYWH(ex - 185, ey - 150, 370, 300), fill((70, 140, 255), .25 * a))   # tidal bulge
    c.save(); c.translate(ex, ey); c.rotate(rot); img_at(c, EARTH_S, 0, 0, 260, a=a); c.restore()
    c.drawArc(skia.Rect.MakeXYWH(ex - 200, ey - 200, 400, 400), -60, 120, False, line(YEL, 8, .8 * a))
    drift = ease((t - T(5) - .8) / 3.0) if t > T(5) else 0
    mx = lerp(820, 960, drift); img_at(c, MOON_S, mx, ey, 110, a=a)
    c.drawLine(ex + 200, ey, mx - 70, ey, line(WHITE, 4, .3 * a, dash=(6, 14)))
    if t < T(5):
        txt(c, 540, 300, "TIDES BRAKE THE SPIN", 62, YEL, min(pop(t, T(4) + .8), 1))
    else:
        if drift > 0: c.drawLine(820, ey + 110, mx, ey + 110, line(YEL, 8, 1)); txt(c, 860, ey + 170, "+3.8 cm / YEAR", 46, YEL, min(drift * 3, 1))
        clock(c, 540, 330, 130, frac=(t * .4) % 1)
        txt(c, 540, 515, "DAYS GETTING LONGER", 46, WHITE, min(pop(t, T(5) + .2), 1))

v.run(draw, [DAYS, (T(1) - .2, 16)], pops=[2.2, T(1) + 1.6, T(2) + .3, DAYS], whooshes=[T(1) - .4, T(4) - .4], seed=14,
      chords=[[52, 59, 64, 67], [48, 55, 60, 64], [45, 52, 57, 60], [47, 54, 59, 62]])
