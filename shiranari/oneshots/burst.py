#!/usr/bin/env python3
"""ホラー再生中 単発「連写」 (≈19s, vertical, loops).

The phone's photo app. At 2:14 AM a burst of 12 photos you don't remember
taking: a dark hallway, and a man who is closer in every frame. The last one is
of your own back, with him right behind you. Then: "1枚追加されました".

usage: python3 oneshots/burst.py [outdir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib import sfx, yurei  # noqa: E402
from lib.common import (F, FPS, GOTH, H, PI2, PIX, SR, W, Image, ImageDraw, ImageFilter,  # noqa: E402,F401
                        Mixer, T, band, band_sig, boom, dec, env, ns, smooth, text_c, to_np, tts)
import numpy as np  # noqa: E402

OUT = C.outdir(sys.argv)
rng = C.set_seed(1214)

PW, PH = 720, 960          # photo size on screen
PY = 170                   # photo top on the frame
FL = 560
CAMY = 1.5
HALF_W, CEIL, DEPTH = 0.85, 2.4, 13.0

DISTS = [9.5, 8.4, 7.3, 6.3, 5.4, 4.6, 3.8, 3.1, 2.5, 1.9, 1.35]          # photos 1..11
DURS = [0.75] * 6 + [0.95] * 5 + [3.2]                                     # photo 12 is held
OPEN_FACE = 1.0            # 0..1: the "13th" photo (his face), then the gallery
GRID = (OPEN_FACE, 2.5)
T0 = GRID[1]
STARTS = list(np.cumsum([T0] + DURS[:-1]))
P12 = STARTS[-1]
ADDED = P12 + DURS[-1]     # "1枚追加されました"
WHITE = ADDED + 1.0
END = WHITE + 0.45
N = int(END * FPS)
WHISPER = P12 + 1.2


# ------------------------------------------------------------------ figures
_fig = {}


def fig(key):
    if key not in _fig:
        if key == 'hall':
            _fig[key] = yurei.render(h=1500, view='front', tilt=-.25, seed=41, man=True, face=('hollow', 'ohaguro'),
                                     hair=False)
        elif key == 'face':
            _fig[key] = yurei.render(h=2300, view='front', tilt=-.08, seed=41, man=True, face=('hollow', 'ohaguro'),
                                     hair=False)
        else:   # behind the photographer, head tipped toward them
            _fig[key] = yurei.render(h=1700, view='front', tilt=-.45, seed=41, man=True, face=('hollow', 'ohaguro'),
                                     hair=False)
    return _fig[key]


def scaled(L, A, hpx):
    k = hpx / L.shape[0] * 1.08
    size = (max(2, int(L.shape[1] * k)), max(2, int(L.shape[0] * k)))
    Lr = np.asarray(Image.fromarray((L * 255).astype(np.uint8)).resize(size, Image.LANCZOS)).astype(np.float32) / 255
    Ar = np.asarray(Image.fromarray((A * 255).astype(np.uint8)).resize(size, Image.LANCZOS)).astype(np.float32) / 255
    return Lr, Ar


# ------------------------------------------------------------------ the hallway, lit by a phone flash
def hallway(yaw=0.0, pitch=0.0, seed=0):
    cx, cy = PW / 2 + yaw, PH * 0.47 + pitch
    v, u = np.mgrid[0:PH, 0:PW].astype(np.float32)
    dx, dy = (u - cx) / FL, (cy - v) / FL
    big = np.float32(1e9)
    t_floor = np.where(dy < 0, CAMY / np.maximum(-dy, 1e-6), big)
    t_ceil = np.where(dy > 0, (CEIL - CAMY) / np.maximum(dy, 1e-6), big)
    t_wall = HALF_W / np.maximum(np.abs(dx), 1e-6)
    z = np.minimum(np.minimum(t_floor, t_ceil), np.minimum(t_wall, DEPTH))
    hx, hy = dx * z, CAMY + dy * z
    r = np.random.default_rng(seed)
    tex = np.asarray(Image.fromarray((r.random((128, 128)) * 255).astype(np.uint8))
                     .resize((512, 512), Image.BICUBIC)).astype(np.float32) / 255
    alb = np.full_like(z, 0.55)
    fl = t_floor <= np.minimum(t_ceil, np.minimum(t_wall, DEPTH))
    alb = np.where(fl, 0.42 + 0.08 * (np.abs(np.sin(hx * 9)) > 0.97) * -1
                   + 0.06 * tex[(z * 30).astype(int) % 512, ((hx + 2) * 60).astype(int) % 512], alb)
    wl = (t_wall <= np.minimum(t_floor, t_ceil)) & (t_wall < DEPTH)
    door = wl & (((z % 4.0) > 2.3) & ((z % 4.0) < 3.2)) & (hy < 2.0)
    alb = np.where(wl, 0.62 + 0.05 * tex[(z * 20).astype(int) % 512, (hy * 80).astype(int) % 512], alb)
    alb = np.where(door, 0.30, alb)
    alb = np.where(wl & (hy < 0.1), 0.25, alb)                                            # skirting board
    alb = np.where(z >= DEPTH - 1e-3, 0.18, alb)                                            # dark end
    flash = 2.2 / (1 + 0.16 * z * z) * np.exp(-((u - PW / 2) ** 2 + (v - PH * .5) ** 2) / (2 * 520 ** 2))
    a = alb * flash + 0.01
    rgb = np.stack([a * 1.0, a * 0.98, a * 0.92], -1)
    return rgb, (cx, cy)


def project(x, y, z, c):
    return c[0] + FL * x / z, c[1] + FL * (CAMY - y) / z


def finish(rgb, seed):
    """Phone-photo look: noise, slight blur, JPEG-ish blocks, crushed blacks."""
    r = np.random.default_rng(seed)
    rgb = rgb + r.normal(0, 0.035, rgb.shape[:2] + (1,)).astype(np.float32)
    rgb = np.clip(rgb, 0, 1) ** 1.15
    im = C.to_pil(rgb).filter(ImageFilter.GaussianBlur(0.6))
    return to_np(im)


_photos = {}


def photo(k):
    """k = 1..12 burst photos, 0 = the close flash of his face."""
    if k in _photos:
        return _photos[k]
    r = np.random.default_rng(100 + k)
    if k == 0:
        L, A, _ = fig('face')
        top, ta = L[:int(L.shape[0] * .30)], A[:int(A.shape[0] * .30)].copy()
        fade = np.clip((ta.shape[0] - np.arange(ta.shape[0])) / (ta.shape[0] * 0.3), 0, 1)
        ta *= fade[:, None]
        rgb, c = hallway(15, -10, seed=13)
        rgb *= 0.35
        h0 = top.shape[0]
        rgb = yurei.composite(rgb, top, ta, PW / 2 + 25, PH * 0.42 + h0 * 0.62, light=1.05)
        out = finish(rgb, 7)
    elif k <= 11:
        rgb, c = hallway(r.uniform(-40, 40), r.uniform(-30, 30), seed=k)
        d = DISTS[k - 1]
        L, A, _ = fig('hall')
        Lr, Ar = scaled(L, A, FL * 1.82 / d)
        fx, fy = project(0.12, 0, d, c)
        rgb = yurei.composite(rgb, Lr, Ar, fx, fy, light=min(0.95, 2.0 / (1 + 0.16 * d * d)) + 0.05)
        out = finish(rgb, k)
    else:
        rgb, c = hallway(-20, 10, seed=12)
        # him, right behind you
        L, A, _ = fig('behind')
        d = 1.55
        Lr, Ar = scaled(L, A, FL * 1.85 / d)
        fx, fy = project(0.22, 0, d, c)
        rgb = yurei.composite(rgb, Lr, Ar, fx, fy, light=0.85)
        rgb = you(rgb, c)
        out = finish(rgb, 12)
    _photos[k] = out
    return out


def you(rgb, c):
    """The photographer from behind: hood, shoulders, an arm holding up a phone."""
    im = Image.new('L', (PW, PH), 0)
    d = ImageDraw.Draw(im)
    hx, hy = PW / 2 - 70, 470
    d.ellipse([hx - 78, hy - 100, hx + 78, hy + 105], fill=255)                         # head (hair)
    d.ellipse([hx - 34, hy + 60, hx + 34, hy + 170], fill=255)                          # neck
    d.ellipse([hx - 330, 600, hx + 330, PH + 400], fill=255)                            # shoulders
    d.polygon([(hx - 330, PH), (hx - 330, 820), (hx + 330, 820), (hx + 330, PH)], fill=255)
    d.polygon([(hx + 170, 660), (hx + 330, 470), (hx + 380, 380), (hx + 430, 400), (hx + 360, 520),
               (hx + 270, 760)], fill=255)                                               # raised arm
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255
    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    tex = np.random.default_rng(5).normal(0, 1, (PH // 8, PW // 8)).astype(np.float32)
    tex = np.asarray(Image.fromarray(((tex * 0.15 + 0.5) * 255).clip(0, 255).astype(np.uint8))
                     .resize((PW, PH), Image.BICUBIC)).astype(np.float32) / 255
    lit = 0.30 * np.exp(-((xx - PW / 2) ** 2 + (yy - 560) ** 2) / (2 * 260 ** 2))     # flash from behind
    body = 0.07 + lit * (0.6 + 0.6 * tex)                                                # grey hoodie
    hair = (xx - hx) ** 2 / 78 ** 2 + (yy - hy) ** 2 / 105 ** 2 < 1
    body = np.where(hair & (yy < hy + 80), 0.05 + 0.08 * tex * lit / 0.3, body)          # dark hair
    out = rgb * (1 - m[..., None]) + body[..., None] * m[..., None]
    pim = C.to_pil(out)
    d2 = ImageDraw.Draw(pim)
    d2.rounded_rectangle([hx + 370, 300, hx + 450, 420], 10, fill=(20, 20, 24))         # phone held up
    d2.rounded_rectangle([hx + 376, 306, hx + 444, 414], 8, fill=(150, 170, 190))       # its screen glow
    return to_np(pim)


# ------------------------------------------------------------------ UI
def statusbar(d):
    d.text((40, 22), "2:14", font=F(GOTH, 30), fill=(240, 240, 240))
    d.rectangle([W - 90, 30, W - 46, 50], outline=(240, 240, 240), width=2)
    d.rectangle([W - 86, 34, W - 60, 46], fill=(240, 240, 240))


def viewer(k, t_in, label):
    im = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    statusbar(d)
    d.line([(48, 96), (32, 114), (48, 132)], fill=(80, 150, 255), width=5)
    text_c(d, 86, "12月13日", F(GOTH, 30), (240, 240, 240))
    text_c(d, 124, label, F(GOTH, 22), (170, 170, 175))
    a = to_np(im)
    p = photo(k)
    a[PY:PY + PH] = p
    # filmstrip at the bottom
    im = C.to_pil(a)
    d = ImageDraw.Draw(im)
    for j in range(12):
        x0 = 30 + j * 55
        th = C.to_pil(photo(j + 1)).resize((50, 66))
        im.paste(th, (x0, PY + PH + 25))
        if (j + 1) == k:
            d.rectangle([x0 - 3, PY + PH + 22, x0 + 52, PY + PH + 93], outline=(240, 240, 240), width=3)
    return to_np(im)


def grid(t):
    im = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    statusbar(d)
    d.text((30, 90), "最近の項目", font=F(GOTH, 44), fill=(245, 245, 245))
    d.text((30, 160), "12月13日 午前2:14", font=F(GOTH, 26), fill=(170, 170, 175))
    s = 176
    for j in range(13):
        k = j + 1 if j < 12 else 0
        x0, y0 = 4 + (j % 4) * (s + 4), 220 + (j // 4) * (s + 4)
        th = photo(k)
        thp = C.to_pil(th[(PH - PW) // 2:(PH - PW) // 2 + PW]).resize((s, s))
        im.paste(thp, (int(x0), int(y0)))
    d.rounded_rectangle([18, 234, 220, 274], 10, fill=(30, 30, 34))
    d.text((30, 238), "バースト 12枚", font=F(GOTH, 24), fill=(240, 240, 240))
    if t > GRID[0] + 0.9:   # tap
        p = smooth((t - GRID[0] - 0.9) / 0.4)
        d.ellipse([90 - 30 * p, 300 - 30 * p, 90 + 30 * p, 300 + 30 * p], outline=(255, 255, 255), width=3)
    return to_np(im)


def frame(fi):
    t = fi / FPS
    if t < OPEN_FACE:
        a = viewer(0, t, "13 / 13")
        if t < 0.12:
            a = np.clip(a + (1 - t / 0.12), 0, 1)
        return a
    if t < GRID[1]:
        return grid(t)
    if t >= WHITE:
        return np.ones((H, W, 3), np.float32) * (1 - 0.3 * smooth((t - WHITE) / 0.45))
    k = 12
    for j, s0 in enumerate(STARTS):
        if t < s0 + DURS[j]:
            k = j + 1
            break
    s0 = STARTS[k - 1]
    a = viewer(k, t - s0, f"{k} / 12")
    if k > 1 and t - s0 < 0.12:   # swipe
        p = smooth((t - s0) / 0.12)
        prev = viewer(k - 1, 0, f"{k - 1} / 12")
        sh = int(W * (1 - p))
        b = a.copy()
        b[PY:PY + PH] = np.concatenate([prev[PY:PY + PH, W - sh:], a[PY:PY + PH, :W - sh]], 1) if sh else a[PY:PY + PH]
        a = b
    if k == 12:
        # slow push-in on the last photo
        z = 1 + 0.10 * smooth((t - P12) / DURS[-1])
        ph = a[PY:PY + PH]
        im = C.to_pil(ph).resize((int(PW * z), int(PH * z)), Image.BILINEAR)
        ox, oy = int((im.width - PW) * 0.65), int((im.height - PH) * 0.25)
        a[PY:PY + PH] = to_np(im.crop((ox, oy, ox + PW, oy + PH)))
        im = C.to_pil(a)
        d = ImageDraw.Draw(im)
        if WHISPER <= t < WHISPER + 1.8:
            text_c(d, 1060, "…こっち、むいて。", F(GOTH, 46), (255, 255, 255), stroke=4, sfill=(0, 0, 0))
        a = to_np(im)
    if t >= ADDED:
        im = C.to_pil(a)
        d = ImageDraw.Draw(im, 'RGBA')
        p = smooth((t - ADDED) / 0.25)
        y = int(-120 + 160 * p)
        d.rounded_rectangle([20, y, W - 20, y + 110], 26, fill=(40, 40, 44, 235))
        d.text((44, y + 16), "写真", font=F(GOTH, 24), fill=(170, 170, 175))
        d.text((44, y + 52), "写真が1枚追加されました", font=F(GOTH, 32), fill=(245, 245, 245))
        a = to_np(im)
    return a


# ------------------------------------------------------------------ audio
M = Mixer(END)
n = M.n
M.bed(band(n, 40, 300) * 0.02 + band(n, 300, 4000) * 0.003)


def shutter():
    a = band(ns(0.03), 1500, 9000) * dec(ns(0.03), 0.006)
    b = band(ns(0.05), 800, 6000) * dec(ns(0.05), 0.012)
    out = np.zeros(ns(0.16))
    out[:len(a)] += a
    out[ns(0.08):ns(0.08) + len(b)] += b
    return out


def swipe():
    nn = ns(0.12)
    return band(nn, 1500, 6000) * env(nn, 0.03, 0.08)


M.add(0.0, shutter(), 0.5)
M.add(0.0, sfx.hit(1.2), 0.35)
M.add(GRID[0] + 1.1, swipe(), 0.08)
for j, s0 in enumerate(STARTS):
    M.add(s0, swipe(), 0.06)
    M.add(s0 + 0.02, shutter(), 0.05 + 0.012 * j)                                      # the burst, getting louder
nn = ns(P12 - STARTS[5] + 0.2)
M.add(STARTS[5], sfx.low_cluster(nn / SR) * np.linspace(0.0, 0.08, nn))
nn = ns(P12 - T0)
hb = np.zeros(nn)
tb = 0.0
while tb < nn / SR - 0.3:
    for o, g in ((0, 1.0), (0.17, 0.6)):
        i = ns(tb + o)
        h = band(ns(0.12), 30, 90) * dec(ns(0.12), 0.04) * g
        hb[i:i + len(h)] += h[:max(0, nn - i)]
    tb += 0.95 - 0.5 * tb / (nn / SR)
M.add(T0, hb, 0.5)
M.add(P12, sfx.hit(2.4), 0.4)
M.add(P12 + 0.1, sfx.crack(), 0.25)
M.add(WHISPER, C.whisperize(tts("…こっち、むいて。", -6, 0.75)), 0.6, pan=0.6)
dg = np.sin(PI2 * 1320 * T(ns(0.25))) * env(ns(0.25), 0.005, 0.2) \
    + np.sin(PI2 * 1980 * T(ns(0.25))) * env(ns(0.25), 0.005, 0.15) * 0.6
M.add(ADDED, dg, 0.12)
M.add(ADDED + 0.6, shutter(), 0.5)
M.add(WHITE, C.glitch_sig(0.3, 0.12))
wav = M.write(os.path.join(OUT, 'burst_audio.wav'))

C.render(frame, N, wav, os.path.join(OUT, 'burst.mp4'), loudness_boost_db=5)
