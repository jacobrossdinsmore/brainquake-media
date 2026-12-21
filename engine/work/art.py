from common import *
def mountain(c, cx, base, w, h, a=1.0):
    P = lambda x, y: (cx + x * w / 2, base - y * h)
    out = [(-1, 0), (-.72, .24), (-.58, .3), (-.36, .62), (-.26, .64), (0, 1), (.2, .72), (.3, .7), (.55, .36), (.68, .3), (1, 0)]
    c.save()
    if a < 1: c.saveLayerAlpha(None, int(255 * a))
    c.drawPath(poly([P(*p) for p in out]), fill((96, 104, 140), shader=lin(0, base - h, 0, base, [(140, 150, 190), (58, 62, 98)])))
    c.drawPath(poly([P(0, 1), P(.2, .72), P(.3, .7), P(.55, .36), P(.68, .3), P(1, 0), P(.1, 0), P(.2, .35), P(-.02, .6)]), fill((25, 26, 60), .45))
    c.drawPath(poly([P(-.26, .64), P(0, 1), P(.2, .72), P(.1, .74), P(.05, .62), P(-.05, .74), P(-.13, .58)]), fill((245, 248, 255)))
    c.drawPath(poly([P(0, 1), P(.2, .72), P(.1, .74), P(.05, .62), P(.0, .7)]), fill((185, 198, 230)))
    if a < 1: c.restore()
    c.restore()
def cube(c, x, y, s, a=1.0):
    """Glowing neutron-star cube centred at x,y with edge s"""
    glow(c, x, y, s * 1.9, (120, 190, 255), .55 * a)
    k = s * .5; q = s * .28
    c.drawPath(poly([(x - k, y - k + q), (x + k - q, y - k + q), (x + k - q, y + k), (x - k, y + k)]), fill((150, 205, 255), a))
    c.drawPath(poly([(x - k, y - k + q), (x - k + q, y - k), (x + k, y - k), (x + k - q, y - k + q)]), fill((235, 247, 255), a))
    c.drawPath(poly([(x + k - q, y - k + q), (x + k, y - k), (x + k, y + k - q), (x + k - q, y + k)]), fill((84, 140, 225), a))
def nstar(c, x, y, r, a=1.0):
    glow(c, x, y, r * 2.4, (120, 180, 255), .6 * a)
    c.drawCircle(x, y, r, fill(WHITE, a, shader=rad(x - r * .3, y - r * .3, r * 1.4, [(255, 255, 255, a), (165, 210, 255, a), (70, 120, 220, a)], [0, .45, 1])))
def heart(c, x, y, s, color, a=1.0):
    p = skia.Path(); p.moveTo(x, y + s * .9)
    p.cubicTo(x - s * 1.5, y - s * .1, x - s * .8, y - s * 1.05, x, y - s * .35)
    p.cubicTo(x + s * .8, y - s * 1.05, x + s * 1.5, y - s * .1, x, y + s * .9)
    c.drawPath(p, fill(color, a)); c.drawPath(p, line(WHITE, max(3, s * .08), a))
def person(c, x, base, h, color=WHITE, a=1.0):
    r = h * .13
    c.drawCircle(x, base - h + r, r, fill(color, a))
    c.drawRoundRect(skia.Rect.MakeLTRB(x - h * .17, base - h * .72, x + h * .17, base - h * .3), h * .1, h * .1, fill(color, a))
    for sx in (-.085, .085): c.drawRoundRect(skia.Rect.MakeLTRB(x + h * (sx - .07), base - h * .45, x + h * (sx + .07), base), h * .05, h * .05, fill(color, a))
def bracket(c, x, y0, y1, color, w=7, a=1.0, tick=18):
    c.drawLine(x, y0, x, y1, line(color, w, a)); c.drawLine(x - tick, y0, x + tick, y0, line(color, w, a)); c.drawLine(x - tick, y1, x + tick, y1, line(color, w, a))
def tex_sphere(TEX, n, rot, tilt=0.0):
    TH, TW = TEX.shape[:2]
    yy, xx = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; rr = xx**2 + yy**2; z = np.sqrt(np.clip(1 - rr, 0, 1))
    c_, s_ = math.cos(tilt), math.sin(tilt); X = xx * c_ + yy * s_; Y = -xx * s_ + yy * c_
    la = np.arcsin(np.clip(Y, -1, 1)); lo = (np.arctan2(X, z) + rot) % (2 * np.pi)
    q = TEX[((la / np.pi + .5) * (TH - 1)).astype(int), (lo / (2 * np.pi) * TW).astype(int) % TW]
    sh = np.clip(xx * -.45 + yy * -.5 + z * .74, 0, 1) * .85 + .15
    a = np.clip((1 - np.sqrt(rr)) * n / 2, 0, 1)
    return to_skia(Image.fromarray(np.dstack([np.clip(q * sh[..., None], 0, 1) * 255, a * 255]).astype(np.uint8), "RGBA"))
def suit(c, x, y, s, k):
    red, blk = (214, 48, 62), (24, 22, 58)
    if k == 0:
        p = skia.Path(); p.moveTo(x, y + s); p.cubicTo(x - s * 1.6, y - s * .1, x - s * .8, y - s * 1.2, x, y - s * .4); p.cubicTo(x + s * .8, y - s * 1.2, x + s * 1.6, y - s * .1, x, y + s); c.drawPath(p, fill(red))
    elif k == 1: c.drawPath(poly([(x, y - s * 1.1), (x + s * .8, y), (x, y + s * 1.1), (x - s * .8, y)]), fill(red))
    else:
        if k == 2:
            p = skia.Path(); p.moveTo(x, y - s); p.cubicTo(x - s * 1.6, y + s * .1, x - s * .7, y + s * 1.0, x, y + s * .35); p.cubicTo(x + s * .7, y + s * 1.0, x + s * 1.6, y + s * .1, x, y - s); c.drawPath(p, fill(blk))
        else:
            for dx, dy in ((0, -.55), (-.52, .2), (.52, .2)): c.drawCircle(x + dx * s, y + dy * s, s * .48, fill(blk))
        c.drawPath(poly([(x, y), (x + s * .4, y + s), (x - s * .4, y + s)]), fill(blk))
RANK = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
def card(c, x, y, w, k, rot=0, back=False):
    h = w * 1.4; c.save(); c.translate(x, y); c.rotate(rot)
    r = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h); q = w * .1
    c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 + 3, -h / 2 + 5, w, h), q, q, fill((0, 0, 0), .35))
    c.drawRoundRect(r, q, q, fill(YEL if back else (250, 250, 255)))
    if back:
        c.drawRoundRect(r.makeInset(w * .09, w * .09), q * .6, q * .6, fill(INK))
        c.drawPath(poly([(-w * .06, -h * .3), (w * .1, -h * .12), (-w * .1, h * .06), (w * .08, h * .3)], False), line(YEL, w * .06))
    else:
        s, n = k // 13, RANK[k % 13]; cl = (214, 48, 62) if s < 2 else (24, 22, 58)
        txt(c, 0, -h * .2, n, w * .48, cl, stroke=0); suit(c, 0, h * .2, w * .2, s)
    c.drawRoundRect(r, q, q, line((60, 60, 100), max(1, w * .015), .5)); c.restore()
