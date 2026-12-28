from art2 import *; from scripts import S
v = Video(16, "16 Sunrises Every Day", *S[16], seed=161, tint=((20, 40, 90), (30, 60, 90), (50, 30, 80)))
T, E = v.Ts, v.Te
EX, EY, ER = 540, 720, 250
BIG = T(5) + 2.0      # "up to 16 sunrises" counter lands
L0 = T(3)             # laps start

def earth_day_night(c, a=1.0):
    img_at(c, EARTH_S, EX, EY, ER * 2, a=a)
    # night half on the right (Sun is to the left)
    p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(EX - ER, EY - ER, 2 * ER, 2 * ER), -90, 180); p.close()
    c.drawPath(p, fill((0, 0, 15), .62 * a))
    glow(c, -40, EY, 260, (255, 200, 90), .55 * a)

def orbit_pos(ph, r=ER + 90):
    return EX + math.cos(ph) * r, EY + math.sin(ph) * r

def draw(c, t):
    if t < T(2) - .1:
        earth_day_night(c, min(pop(t, 0, .4), 1))
        ph = t * .9 + math.pi; x, y = orbit_pos(ph); iss(c, x, y, 34, rot=math.degrees(ph) + 90)
        if t < T(1):
            q = min(pop(t, .15, .35), 1.2)
            txt(c, 540, 1025, "UP TO", 42, SOFT, min(q, 1))
            txt(c, 540, 1110, "16 SUNRISES", 100 * q + 1, YEL)
            txt(c, 540, 1200, "EVERY DAY", 42, SOFT, min(q, 1))
        else:
            kk = ease((t - T(1) - .2) / 1.8)
            txt(c, 540, 1140, f"{fmt(round(28000 * kk, -2))} km/h", 100, YEL if kk >= 1 else WHITE)
        return
    if t < T(3) - .1:
        a = min(pop(t, T(2) - .1, .4), 1)
        c.drawPath(poly([(100, 640), (300, 560), (520, 600), (760, 520), (980, 580)], False), line((60, 90, 150), 5, .35 * a))
        k = ease((t - T(2) - .6) / 1.8); x = lerp(170, 910, k)
        c.drawCircle(170, 620, 22, fill(GREEN, a)); txt(c, 170, 700, "NEW YORK", 40, WHITE, a)
        c.drawCircle(910, 620, 22, fill(YEL, a)); txt(c, 910, 700, "LONDON", 40, WHITE, a)
        c.drawLine(170, 620, x, 620, line(YEL, 8, a)); iss(c, x, 560, 30, a)
        txt(c, 540, 400, f"{12 * k:.0f} MIN", 120, YEL if k >= 1 else WHITE, a)
        txt(c, 540, 870, "5,570 km", 52, SOFT, a)
        return
    earth_day_night(c)
    c.drawCircle(EX, EY, ER + 90, line(WHITE, 3, .2, dash=(6, 16)))
    lap_t = 2.4 if t < T(5) else 0.9
    if t < T(5): ph = (t - L0) / lap_t * 2 * math.pi + math.pi
    else: ph = (T(5) - L0) / 2.4 * 2 * math.pi + math.pi + (t - T(5)) / .9 * 2 * math.pi
    x, y = orbit_pos(ph); iss(c, x, y, 34, rot=math.degrees(ph) + 90)
    sunny = math.cos(ph) < 0.0
    if sunny: glow(c, x, y, 70, (255, 220, 120), .5)
    if t < T(4):
        txt(c, 540, 270, "1 LAP = ~90 MIN", 76, YEL, min(pop(t, L0 + .3), 1))
    elif t < T(5):
        txt(c, 540, 220, "SUNLIGHT" if sunny else "DARKNESS", 80, YEL if sunny else BLUE)
    else:
        n = min(16, 1 + int((t - T(5)) / .9 * 2) // 2 * 1 + int((t - T(5)) / .9))
        n = min(16, int(ease((t - T(5)) / 2.0) * 16))
        txt(c, 300, 1135, f"{n}", 120, YEL); txt(c, 300, 1225, "SUNRISES", 38, WHITE)
        txt(c, 780, 1135, f"{n}", 120, BLUE); txt(c, 780, 1225, "SUNSETS", 38, WHITE)

v.run(draw, [BIG, (T(1) + 2.0, 18)], pops=[T(1) + 2.0, T(2) + 2.4, BIG], whooshes=[T(2) - .4, T(3) - .4], seed=16,
      chords=[[47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61], [42, 49, 54, 57]])
