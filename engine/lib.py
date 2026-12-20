"""Shared engine for animated fact Shorts: voice, music, sprites, captions, render, mix."""
import json, math, os, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
_HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
if not os.path.exists(FONT):
    FONT = os.path.join(_HERE, "assets/fonts/poppins-latin-700-normal.woff2")
_fc = {}
def F(sz):
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FONT, sz)
    return _fc[sz]

# ---------------- voice ----------------
_k = None
def tts(lines, gaps, path_prefix, voice="am_michael", speed=1.12):
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro("/home/claude/models/kokoro.onnx", "/home/claude/models/voices.bin")
    sr = 24000; t = 0.3
    audio = [np.zeros(int(sr * t), np.float32)]; info = []
    for i, line in enumerate(lines):
        s, sr = _k.create(line, voice=voice, speed=speed, lang="en-us")
        info.append({"i": i, "start": t, "dur": len(s) / sr, "text": line})
        g = gaps[i] if i < len(gaps) else 0.35
        audio += [s.astype(np.float32), np.zeros(int(sr * g), np.float32)]
        t += len(s) / sr + g
    sf.write(path_prefix + "_voice.wav", np.concatenate(audio), sr)
    json.dump(info, open(path_prefix + "_timing.json", "w"), indent=1)
    return info, t

# ---------------- music + fx ----------------
def music(path_prefix, T, pops=(), whooshes=(0.2,), chords=None, pulse_from=4.8, seed=3):
    sr = 44100; t = np.arange(int(sr * T)) / sr; rng = np.random.default_rng(seed)
    note = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = chords or [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
    pad = np.zeros_like(t); seg = 4.0
    for k in range(int(T / seg) + 1):
        ch = chords[k % len(chords)]; s0 = k * seg
        idx = (t >= s0 - 0.6) & (t < s0 + seg + 0.6); tt = t[idx] - s0
        env = np.clip((tt + 0.6) / 1.2, 0, 1) * np.clip((seg + 0.6 - tt) / 1.2, 0, 1)
        for m in ch:
            f = note(m)
            for det in (-0.12, 0.12):
                pad[idx] += env * np.sin(2 * np.pi * f * (1 + det / 100) * tt + rng.random() * 6) * 0.06
            pad[idx] += env * np.sin(np.pi * f * tt) * 0.04
    pulse = np.zeros_like(t)
    for b in np.arange(pulse_from, T - 3, 0.5):
        i0 = int(b * sr); n = int(0.25 * sr); tt = np.arange(n) / sr
        pulse[i0:i0 + n] += np.sin(2 * np.pi * (55 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14) * 0.25
    arp = np.zeros_like(t)
    for k, b in enumerate(np.arange(pulse_from + 4, T - 3, 0.25)):
        ch = chords[int(b // seg) % len(chords)]; f = note(ch[k % 4] + 24)
        i0 = int(b * sr); n = int(0.3 * sr); tt = np.arange(n) / sr
        arp[i0:i0 + n] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 12) * 0.035
    mix = (pad + pulse + arp) * np.clip((T - t) / 2.0, 0, 1) * np.clip(t / 0.8, 0, 1)
    sf.write(path_prefix + "_music.wav", np.stack([mix, mix], 1) * 0.8, sr)
    fx = np.zeros_like(t); noise = rng.standard_normal(len(t))
    for p in pops:
        i0 = int(p * sr); n = int(0.35 * sr); tt = np.arange(n) / sr
        if i0 + n < len(t):
            fx[i0:i0 + n] += np.sin(2 * np.pi * (300 + 500 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 10) * 0.35
    for c in whooshes:
        ln = 1.0; i0 = int(c * sr); n = int(ln * sr); tt = np.arange(n) / sr
        if i0 + n < len(t):
            w = np.convolve(noise[i0:i0 + n], np.ones(40) / 40, mode="same")
            fx[i0:i0 + n] += w * np.sin(np.pi * tt / ln) ** 2 * 0.5
    sf.write(path_prefix + "_fx.wav", np.stack([fx, fx], 1), sr)

# ---------------- visuals ----------------
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def eob(x):
    x = min(max(x, 0), 1); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, x): return a + (b - a) * x
def fmt(n): return f"{int(round(n)):,}"

def sphere(size, color, kind=None, seed=0, emissive=False):
    rng = np.random.default_rng(seed); n = size
    yy, xx = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    rr = np.sqrt(xx ** 2 + yy ** 2); z = np.sqrt(np.clip(1 - rr ** 2, 0, 1))
    L = np.array([-0.5, -0.55, 0.67]); L /= np.linalg.norm(L)
    shade = np.clip(xx * L[0] + yy * L[1] + z * L[2], 0, 1) * 0.85 + 0.15
    base = np.ones((n, n, 3)) * np.array(color) / 255
    if kind == "bands":
        v = yy + 0.03 * np.sin(xx * 9 + seed)
        base *= (1 + 0.16 * (np.sin(v * 22) * 0.5 + np.sin(v * 51 + 1) * 0.25))[..., None]
    if kind == "earth":
        base = np.ones((n, n, 3)) * np.array([0.12, 0.35, 0.8]); g = np.zeros((n, n))
        for _ in range(14):
            cx, cy, s = rng.uniform(-0.9, 0.9), rng.uniform(-0.8, 0.8), rng.uniform(0.1, 0.32)
            g += np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / s ** 2)
        land = np.clip((g - 0.7) * 4, 0, 1)[..., None]
        base = base * (1 - land) + np.array([0.25, 0.55, 0.25]) * land
        cl = np.clip(np.sin(xx * 7 + yy * 3 + 2) * np.sin(yy * 11) - 0.4, 0, 1)[..., None]
        base = base * (1 - cl) + cl
    if kind == "rocky":
        g = np.zeros((n, n))
        for _ in range(25):
            cx, cy, s = rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.05, 0.2)
            g += np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / s ** 2)
        base *= (1 - 0.25 * np.clip(g, 0, 1))[..., None]
    if emissive:  # sun: granulation + limb darkening, no directional shade
        g = Image.fromarray((rng.random((n, n)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(n / 220))
        gran = np.asarray(g, np.float32) / 255 - 0.5
        gran /= (np.abs(gran).max() + 1e-6)
        base *= (1 + 0.18 * gran)[..., None]
        shade = 0.55 + 0.45 * z ** 0.5
    rgb = np.clip(base * shade[..., None], 0, 1)
    if not emissive:
        rgb = rgb + (np.clip((rr - 0.85) / 0.15, 0, 1) * (rr <= 1))[..., None] * 0.15
    a = np.clip((1 - rr) * n / 2, 0, 1)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 1) * 255, a * 255]).astype(np.uint8), "RGBA")

def make_bg(seed=7, tint=((40, 20, 70), (15, 35, 70), (50, 20, 50))):
    rng = np.random.default_rng(seed)
    bg = np.zeros((H, W, 3), np.float32); gy = np.linspace(0, 1, H)[:, None]
    bg[..., 0] = 6 + 8 * gy; bg[..., 1] = 8 + 6 * gy; bg[..., 2] = 22 + 20 * gy
    BG = Image.fromarray(bg.astype(np.uint8))
    glow = Image.new("RGB", (W, H)); gd = ImageDraw.Draw(glow)
    for _ in range(5):
        cx, cy, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(250, 500)
        gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=tuple(tint[rng.integers(len(tint))]))
    BG = Image.blend(BG, glow.filter(ImageFilter.GaussianBlur(160)), 0.35)
    stars = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.6, 2.2), rng.uniform(0, 6.28), rng.uniform(0.5, 2)) for _ in range(420)]
    return BG, stars

def draw_bg(BG, stars, t, dim=1.0):
    img = BG.copy().convert("RGBA"); d = ImageDraw.Draw(img)
    for (x, y, s, ph, sp) in stars:
        c = int((120 + 135 * (0.55 + 0.45 * math.sin(t * sp + ph))) * dim)
        d.ellipse([x - s, y - s, x + s, y + s], fill=(c, c, min(255, c + 20)))
    return img

_cache = {}
def paste_sphere(img, spr, cx, cy, r):
    d = max(2, int(round(2 * r)))
    if cx + d < -50 or cx - d > W + 50 or cy + d < -50 or cy - d > H + 50: return
    if d > 4000:  # huge: crop the visible part of a scaled view
        sc = d / spr.width
        x0 = max(0, (0 - (cx - d / 2)) / sc); y0 = max(0, (0 - (cy - d / 2)) / sc)
        x1 = min(spr.width, (W - (cx - d / 2)) / sc); y1 = min(spr.height, (H - (cy - d / 2)) / sc)
        if x1 <= x0 or y1 <= y0: return
        crop = spr.crop((int(x0), int(y0), int(math.ceil(x1)), int(math.ceil(y1))))
        cw, ch = int(round(crop.width * sc)), int(round(crop.height * sc))
        img.alpha_composite(crop.resize((cw, ch), Image.LANCZOS),
                            (int(round(cx - d / 2 + int(x0) * sc)), int(round(cy - d / 2 + int(y0) * sc))))
        return
    if d <= 80:
        key = (id(spr), d)
        if key not in _cache: _cache[key] = spr.resize((d, d), Image.LANCZOS)
        r_ = _cache[key]
    else:
        r_ = spr.resize((d, d), Image.LANCZOS)
    img.alpha_composite(r_, (int(round(cx - d / 2)), int(round(cy - d / 2))))

def glow_dot(img, x, y, r, color, strength=1.0):
    ov = Image.new("RGBA", (int(r * 8), int(r * 8))); od = ImageDraw.Draw(ov)
    c = ov.width / 2
    for k in range(8, 0, -1):
        rr = r * k / 2; a = int(255 * strength * (1 / k) ** 1.3)
        od.ellipse([c - rr, c - rr, c + rr, c + rr], fill=color + (a,))
    img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(r * 0.6)), (int(x - c), int(y - c)))

def text(d, xy, s, font, fill=(255, 255, 255), anchor="mm", stroke=6, sf=(0, 0, 0)):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf)

def caption_chunks(tim):
    out = []
    for d in tim:
        words = d["text"].replace("...", "").split(); groups, cur = [], []
        for w in words:
            cur.append(w)
            if len(cur) == 3 or w.endswith((".", ",", "?")): groups.append(cur); cur = []
        if cur: groups.append(cur)
        tot = sum(len(" ".join(g)) for g in groups); t0 = d["start"]
        for g in groups:
            dd = d["dur"] * len(" ".join(g)) / tot
            out.append((t0, t0 + dd, " ".join(g).upper().strip(".,")))
            t0 += dd
    return out

def draw_caption(img, caps, t, hilite, y=1330):
    d = ImageDraw.Draw(img)
    for (a0, a1, s) in caps:
        if a0 <= t < a1 + 0.08:
            f = F(int(92 * (0.75 + 0.25 * eob((t - a0) / 0.18))))
            lines, cur = [], ""
            for w in s.split():
                trial = (cur + " " + w).strip()
                if d.textlength(trial, font=f) > 940 and cur: lines.append(cur); cur = w
                else: cur = trial
            lines.append(cur)
            cy0 = y - (len(lines) - 1) * 55
            for li, ln in enumerate(lines):
                x = 540 - d.textlength(ln, font=f) / 2
                for w in ln.split():
                    hl = w.strip(".,?") in hilite or any(ch.isdigit() for ch in w)
                    d.text((x, cy0 + li * 110), w, font=f, fill=(255, 225, 60) if hl else (255, 255, 255),
                           anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
                    x += d.textlength(w + " ", font=f)
            return

# ---------------- render + mix ----------------
def stills(frame_fn, times, prefix):
    ims = [frame_fn(t).resize((360, 640)) for t in times]
    cols = 3; rows = math.ceil(len(ims) / cols)
    m = Image.new("RGB", (360 * cols, 640 * rows))
    for i, im in enumerate(ims): m.paste(im, ((i % cols) * 360, (i // cols) * 640))
    m.save(prefix + "_montage.jpg", quality=85)

def render(frame_fn, dur, prefix, out_name):
    tmp = prefix + "_video_tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        p.stdin.write(frame_fn(i / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    os.replace(tmp, prefix + "_video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", prefix + "_video.mp4", "-i", prefix + "_voice.wav",
                    "-i", prefix + "_music.wav", "-i", prefix + "_fx.wav", "-filter_complex",
                    "[1:a]aresample=44100,volume=1.6,apad[v];[v]asplit[v1][v2];[2:a]volume=0.55[m];"
                    "[m][v2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];[3:a]volume=0.7[f];"
                    "[v1][md][f]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    out_name], check=True)

# ---------------- Brainquake branding ----------------
CTA = "Follow Brainquake for more facts that break your brain."
_END = None
def _endcard():
    global _END
    if _END is None:
        _END = Image.open(os.path.join(_HERE, "assets/endcard.png")).convert("RGBA").resize((W, H))
    return _END

def quake_offset(t, quakes, amp=26, dur=0.55):
    """Decaying shake: returns (dx, dy, rot) for time t."""
    dx = dy = rot = 0.0
    for q in quakes:
        q0, a = (q, amp) if not isinstance(q, tuple) else q
        k = (t - q0) / dur
        if 0 <= k < 1:
            e = (1 - k) ** 2
            dx += a * e * math.sin(t * 91.0); dy += a * e * math.sin(t * 77.0 + 1.3)
            rot += 1.2 * (a / 26) * e * math.sin(t * 63.0 + 0.7)
    return dx, dy, rot

def apply_quake(img, t, quakes):
    dx, dy, rot = quake_offset(t, quakes)
    if dx == dy == rot == 0: return img
    big = img.resize((int(W * 1.06), int(H * 1.06)), Image.BILINEAR).rotate(rot, resample=Image.BILINEAR)
    x0 = (big.width - W) // 2 - int(dx); y0 = (big.height - H) // 2 - int(dy)
    return big.crop((x0, y0, x0 + W, y0 + H))

def brand(frame_fn, cta_start, quakes):
    """Wrap a frame function: quake shakes + Brainquake end card from cta_start."""
    def f(t):
        img = frame_fn(t) if t < cta_start + 0.3 else None
        if t >= cta_start:
            k = min((t - cta_start) / 0.25, 1)
            card = _endcard()
            if img is None or k >= 1:
                img = card.convert("RGB")
            else:
                img = Image.blend(img.convert("RGB"), card.convert("RGB"), k)
        return apply_quake(img.convert("RGB"), t, list(quakes) + [(cta_start, 18)])
    return f

def rumble(path_fx, times, T):
    """Add a low quake rumble to the fx track at each time."""
    data, sr = sf.read(path_fx)
    rng = np.random.default_rng(9)
    for q in times:
        i0 = int(q * sr); n = int(0.7 * sr)
        if i0 + n >= len(data): continue
        tt = np.arange(n) / sr
        noise = np.convolve(rng.standard_normal(n), np.ones(120) / 120, mode="same") * 6
        boom = np.sin(2 * np.pi * (48 + 30 * np.exp(-tt * 8)) * tt)
        s = (noise * 0.5 + boom * 0.6) * np.exp(-tt * 5) * 0.55
        data[i0:i0 + n] += np.stack([s, s], 1)
    sf.write(path_fx, data, sr)
