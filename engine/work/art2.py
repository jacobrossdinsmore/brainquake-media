"""Extra vector props for batch 012-018."""
from art import *
GREEN, RED, BLUE = (110, 230, 140), (255, 95, 85), (120, 200, 255)
EARTH_S = to_skia(sphere(500, (0, 0, 0), "earth", seed=11))
MOON_S = to_skia(sphere(300, (190, 190, 185), "rocky", seed=12))
SUN_S = to_skia(sphere(700, (255, 175, 60), seed=5, emissive=True))

def voyager(c, x, y, s, a=1.0, rot=0):
    """Generic deep-space probe: dish, bus, booms. s = dish radius."""
    c.save(); c.translate(x, y); c.rotate(rot)
    if a < 1: c.saveLayerAlpha(None, int(255 * a))
    c.drawLine(-s * 0.2, s * 0.35, -s * 2.6, s * 1.9, line((200, 200, 210), s * 0.06))   # magnetometer boom
    c.drawLine(s * 0.2, s * 0.4, s * 1.5, s * 1.3, line((190, 190, 200), s * 0.09))      # RTG boom
    c.drawRoundRect(skia.Rect.MakeXYWH(s * 1.35, s * 1.1, s * 0.5, s * 0.75), s * .08, s * .08, fill((130, 130, 145)))
    c.drawLine(-s * 0.15, s * 0.4, -s * 1.3, s * 1.2, line((190, 190, 200), s * 0.09))   # science boom
    c.drawRect(skia.Rect.MakeXYWH(-s * 1.55, s * 1.05, s * 0.5, s * 0.35), fill((210, 180, 90)))
    c.drawPath(poly([(-s * .45, s * .3), (s * .45, s * .3), (s * .55, s * .75), (-s * .55, s * .75)]), fill((200, 170, 80)))  # bus
    c.drawOval(skia.Rect.MakeXYWH(-s, -s * .45, 2 * s, s * .9), fill((240, 242, 250), shader=lin(0, -s * .45, 0, s * .45, [(255, 255, 255), (170, 175, 195)])))
    c.drawOval(skia.Rect.MakeXYWH(-s, -s * .45, 2 * s, s * .9), line((120, 125, 150), s * .04))
    c.drawLine(0, -s * .05, 0, -s * .55, line((220, 220, 230), s * .05)); c.drawCircle(0, -s * .58, s * .07, fill(WHITE))
    if a < 1: c.restore()
    c.restore()

def satellite(c, x, y, s, a=1.0, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot)
    for sx in (-1, 1):
        r = skia.Rect.MakeXYWH(sx * s * .55 if sx > 0 else -s * 1.95, -s * .32, s * 1.4, s * .64)
        c.drawRect(r, fill((60, 90, 200), a));
        for k in range(1, 4): c.drawLine(r.left() + r.width() * k / 4, r.top(), r.left() + r.width() * k / 4, r.bottom(), line((150, 180, 255), 2, a))
    c.drawLine(-s * .55, 0, s * .55, 0, line((200, 200, 210), s * .08, a))
    c.drawRoundRect(skia.Rect.MakeXYWH(-s * .4, -s * .45, s * .8, s * .9), s * .1, s * .1, fill((230, 200, 110), a))
    c.restore()

def clock(c, x, y, r, frac=None, a=1.0, ring=YEL, wedge=None):
    """A 24h-style dial. wedge=(f0,f1) highlighted slice."""
    c.drawCircle(x, y, r, fill(DEEP, .92 * a)); c.drawCircle(x, y, r, line(ring, r * .07, a))
    for k in range(24):
        an = k / 24 * 2 * math.pi - math.pi / 2; L = r * (.16 if k % 6 == 0 else .08)
        c.drawLine(x + math.cos(an) * (r * .86 - L), y + math.sin(an) * (r * .86 - L), x + math.cos(an) * r * .86, y + math.sin(an) * r * .86, line(WHITE, r * .025, a))
    if wedge:
        p = skia.Path(); rr = skia.Rect.MakeXYWH(x - r * .8, y - r * .8, r * 1.6, r * 1.6)
        p.moveTo(x, y); p.arcTo(rr, -90 + wedge[0] * 360, (wedge[1] - wedge[0]) * 360, False); p.close()
        c.drawPath(p, fill(RED, .75 * a))
    if frac is not None:
        an = frac * 2 * math.pi - math.pi / 2
        c.drawLine(x, y, x + math.cos(an) * r * .72, y + math.sin(an) * r * .72, line(YEL, r * .05, a))
    c.drawCircle(x, y, r * .06, fill(YEL, a))

def iss(c, x, y, s, a=1.0, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawLine(-s * 1.6, 0, s * 1.6, 0, line((210, 210, 220), s * .1, a))
    for sx in (-1.45, -.95, .95, 1.45):
        for sy in (-1, 1):
            c.drawRect(skia.Rect.MakeXYWH(s * sx - s * .2, sy * s * .12 if sy > 0 else -s * .92, s * .4, s * .8), fill((180, 140, 60), a))
    c.drawRoundRect(skia.Rect.MakeXYWH(-s * .18, -s * .55, s * .36, s * 1.1), s * .1, s * .1, fill((235, 235, 245), a))
    c.drawRoundRect(skia.Rect.MakeXYWH(-s * .5, -s * .14, s * 1.0, s * .28), s * .1, s * .1, fill((245, 245, 250), a))
    c.restore()

def sauropod(c, x, base, s, color=(20, 24, 60), a=1.0):
    """Generic long-necked dinosaur silhouette, s = body length."""
    p = skia.Path(); P = lambda u, v: (x + u * s, base - v * s)
    p.moveTo(*P(-.95, .28)); p.cubicTo(*P(-.6, .32), *P(-.45, .46), *P(-.2, .5))
    p.cubicTo(*P(0, .56), *P(.2, .55), *P(.3, .5))
    p.cubicTo(*P(.45, .62), *P(.55, .95), *P(.62, 1.05)); p.cubicTo(*P(.66, 1.12), *P(.8, 1.12), *P(.8, 1.05))
    p.cubicTo(*P(.78, 1.0), *P(.7, 1.0), *P(.66, .95)); p.cubicTo(*P(.58, .7), *P(.5, .45), *P(.42, .3))
    p.lineTo(*P(.42, 0)); p.lineTo(*P(.3, 0)); p.lineTo(*P(.28, .22)); p.lineTo(*P(-.05, .22)); p.lineTo(*P(-.08, 0)); p.lineTo(*P(-.2, 0))
    p.lineTo(*P(-.25, .3)); p.cubicTo(*P(-.5, .3), *P(-.7, .26), *P(-.95, .28)); p.close()
    c.drawPath(p, fill(color, a))

def shell(c, x, y, s, layers=1.0, a=1.0, t=0):
    """Clam-like conical shell with growth layers; layers 0..1 reveals the lines."""
    c.drawPath(poly([(x - s * .55, y - s), (x + s * .55, y - s), (x + s * .12, y + s), (x - s * .12, y + s)]),
               fill((215, 195, 160), a, shader=lin(x - s, 0, x + s, 0, [(150, 130, 105), (235, 220, 190), (160, 140, 110)])))
    n = 46
    for k in range(int(n * layers)):
        f = k / n; yy = lerp(y + s * .95, y - s * .95, f); hw = lerp(s * .12, s * .55, f)
        c.drawLine(x - hw, yy, x + hw, yy, line((110, 85, 60) if k % 2 else (90, 70, 50), 2.5, a * .9))
    c.drawOval(skia.Rect.MakeXYWH(x - s * .55, y - s * 1.12, s * 1.1, s * .24), fill((240, 230, 205), a))

def rbc(c, x, y, r, a=1.0):
    c.drawCircle(x, y, r, fill((215, 45, 60), a)); c.drawCircle(x, y, r * .5, fill((160, 25, 40), a * .8))

def bar_meter(c, x0, y, w, h, frac, color=YEL, a=1.0, label=None):
    c.drawRoundRect(skia.Rect.MakeXYWH(x0, y - h / 2, w, h), h / 2, h / 2, fill(DEEP, .85 * a))
    if frac > 0: c.drawRoundRect(skia.Rect.MakeXYWH(x0, y - h / 2, max(h, w * min(frac, 1)), h), h / 2, h / 2, fill(color, a))
    c.drawRoundRect(skia.Rect.MakeXYWH(x0, y - h / 2, w, h), h / 2, h / 2, line(WHITE, 4, .6 * a))
