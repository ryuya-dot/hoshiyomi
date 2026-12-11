#!/usr/bin/env python3
"""ホラー再生中 単発「インターホン」 (≈22s, vertical, loops).

2:14 AM, the door monitor rings. A man stands far too close to the lens. He covers
it with his hand; the bell rings and rings; it stops; the screen goes black — and
in the black glass, he is standing behind you.

usage: python3 oneshots/intercom.py [outdir]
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
rng = C.set_seed(214)

SX0, SY0, SWD, SHT = 60, 300, 600, 450      # the monitor's screen on the unit
CHIME2 = 5.0
HAND = (7.5, 10.5)
MASH = (10.5, 13.5)
OFF = 13.5
REFL = (14.5, 19.5)
WHISPER = 19.8
END = 22.3
N = int(END * FPS)


# ------------------------------------------------------------------ the porch camera (fisheye)
def porch_plate():
    S = (1200, 900)
    im = Image.new('L', S, 40)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1200, 120], fill=70)                                  # ceiling
    d.rectangle([520, 30, 680, 52], fill=235)                                # fluorescent tube
    d.rectangle([0, 120, 1200, 600], fill=58)                                # opposite wall (outdoor corridor)
    d.rectangle([0, 600, 1200, 900], fill=72)                                # floor
    for k in range(9):                                                       # railing bars
        x = 80 + k * 130
        d.rectangle([x, 380, x + 10, 600], fill=95)
    d.rectangle([0, 370, 1200, 386], fill=105)
    d.rectangle([0, 120, 1200, 370], fill=20)                                # night beyond the railing
    for (x, y) in ((200, 230), (380, 260), (900, 210), (1050, 250)):         # far windows
        d.rectangle([x, y, x + 22, y + 14], fill=90)
    a = np.asarray(im).astype(np.float32) / 255
    yy, xx = np.mgrid[0:900, 0:1200].astype(np.float32)
    light = np.clip(1.2 - (((xx - 600) / 900) ** 2 + ((yy - 60) / 700) ** 2) ** 0.5, 0.35, 1.2)
    return a * light


PORCH = porch_plate()
_fig = {}


def man(step):
    if step not in _fig:
        _fig[step] = yurei.render(h=1500, view='front', tilt=-.25 - .22 * step, seed=21, man=True, face=('hollow', 'ohaguro'), hair=False)
    return _fig[step]


def hand_layer(p):
    """A pale hand coming up to cover the lens, p 0..1."""
    m = Image.new('L', (1200, 900), 0)
    d = ImageDraw.Draw(m)
    s = 0.5 + 2.2 * p
    cx, cy = 600 + 40 * (1 - p), 900 + 200 * (1 - p) - 500 * p
    d.ellipse([cx - 170 * s, cy - 120 * s, cx + 170 * s, cy + 220 * s], fill=255)          # palm
    for k, (dx, ln) in enumerate(((-120, 260), (-45, 320), (35, 330), (110, 290))):          # long fingers
        x = cx + dx * s
        d.rounded_rectangle([x - 32 * s, cy - ln * s, x + 32 * s, cy], radius=int(30 * s), fill=255)
    d.rounded_rectangle([cx + 150 * s, cy - 40 * s, cx + 260 * s, cy + 120 * s], radius=int(40 * s), fill=255)  # thumb
    m = m.filter(ImageFilter.GaussianBlur(float(6 + 20 * p)))
    a = np.asarray(m).astype(np.float32) / 255
    yy, xx = np.mgrid[0:900, 0:1200].astype(np.float32)
    shade = 0.55 - 0.35 * p + 0.08 * np.sin(xx / 37) * (p > 0.6)
    return a, shade


def fisheye(img):
    h, w = img.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = (xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)
    r = np.sqrt(nx ** 2 + ny ** 2)
    k = 1 + 0.32 * r ** 2
    sx = np.clip((nx / k) * (w / 2) * 1.12 + w / 2, 0, w - 1).astype(np.int32)
    sy = np.clip((ny / k) * (h / 2) * 1.12 + h / 2, 0, h - 1).astype(np.int32)
    out = img[sy, sx]
    out *= np.clip(1.15 - 0.6 * r ** 2, 0.15, 1)
    return out


def porch(t, fi):
    a = PORCH.copy()
    step = 0 if t < CHIME2 else 1
    if t < MASH[1]:
        L, A, _ = man(step)
        jitter = int(3 * np.sin(t * 0.9))
        x0 = 600 + jitter
        ph, pw = L.shape
        y0 = int(1020 - ph * 0.0)  # feet far below the frame: only head and chest show
        rgb = np.repeat(a[..., None], 3, 2)
        rgb = yurei.composite(rgb, L, A, x0, 1740, light=1.25)   # head in the middle of the lens
        a = rgb.mean(-1)
    if HAND[0] <= t < MASH[1]:
        p = smooth((t - HAND[0]) / (HAND[1] - HAND[0]))
        ha, shade = hand_layer(p)
        a = a * (1 - ha) + shade * ha
    f = fisheye(a)
    im = Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).resize((SWD, SHT), Image.BILINEAR)
    f = np.asarray(im.filter(ImageFilter.GaussianBlur(0.9))).astype(np.float32) / 255
    r = np.random.default_rng(fi)
    f = f + r.normal(0, 0.05, (SHT // 2, SWD // 2)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    if MASH[0] <= t < MASH[1] and fi % 3 == 0:   # each ring makes the picture jump
        f = np.roll(f, int(r.integers(-25, 25)), 1) * 1.15
    return np.clip(f, 0, 1)


# ------------------------------------------------------------------ the reflection in the dead screen
def reflection(t):
    """What the black glass shows: your dark room, and him behind you."""
    k = smooth((t - REFL[0]) / (REFL[1] - REFL[0]))
    a = np.zeros((900, 1200), np.float32) + 0.06
    im = Image.fromarray((a * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.rectangle([760, 120, 960, 800], fill=24)                               # doorway behind you
    d.rectangle([0, 0, 1200, 90], fill=30)
    d.ellipse([420, 420, 700, 900], fill=10)                                 # your own silhouette (head/shoulders)
    d.rectangle([380, 700, 760, 900], fill=10)
    a = np.asarray(im).astype(np.float32) / 255
    L, A, _ = man(2)
    rgb = np.repeat(a[..., None], 3, 2)
    rgb = yurei.composite(rgb, L, A, 720, 1700, light=1.15 * k)
    a = rgb.mean(-1)
    # you stay in front of him
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.ellipse([420, 470, 660, 900], fill=8)
    d.rectangle([360, 760, 740, 900], fill=8)
    im = im.transpose(Image.FLIP_LEFT_RIGHT).resize((SWD, SHT), Image.BILINEAR).filter(ImageFilter.GaussianBlur(2.2))
    r = np.asarray(im).astype(np.float32) / 255 * 0.75
    yy, xx = np.mgrid[0:SHT, 0:SWD].astype(np.float32)
    glare = np.exp(-((xx - yy * 0.6 - 120) / 40) ** 2) * 0.06                # a streak of glare on the glass
    return np.clip(r + glare, 0, 1)


# ------------------------------------------------------------------ the monitor unit
def unit(screen, t, on=True):
    im = Image.new('RGB', (W, H), (14, 13, 12))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 200, 690, 1120], 40, fill=(58, 58, 56))
    d.rounded_rectangle([44, 214, 676, 1106], 32, fill=(66, 66, 64))
    d.rectangle([SX0 - 10, SY0 - 10, SX0 + SWD + 10, SY0 + SHT + 10], fill=(8, 8, 8))
    labels = [("通話", (40, 160, 70)), ("録画", (60, 60, 64)), ("終了", (60, 60, 64))]
    for k, (lab, col) in enumerate(labels):
        x = 110 + k * 190
        d.rounded_rectangle([x, 830, x + 140, 920], 20, fill=col)
        d.text((x + 38, 852), lab, font=F(GOTH, 34), fill=(230, 230, 230))
    d.ellipse([340, 980, 380, 1020], fill=(40, 200, 80) if on else (30, 40, 30))
    a = to_np(im)
    a[SY0:SY0 + SHT, SX0:SX0 + SWD] = screen[..., None] * np.array([.92, 1.0, .95], np.float32)
    if on:  # the screen lights the plastic around it
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        a += np.exp(-(((xx - 360) / 380) ** 2 + ((yy - 525) / 360) ** 2))[..., None] * 0.06 * float(screen.mean() + .3)
    im = C.to_pil(a)
    d = ImageDraw.Draw(im)
    if on:
        d.text((SX0 + 14, SY0 + 10), "玄関", font=F(GOTH, 26), fill=(240, 240, 240))
        d.text((SX0 + SWD - 110, SY0 + 10), "2:14", font=F(PIX, 28), fill=(240, 240, 240))
        if int(t * 2) % 2 == 0:
            d.text((SX0 + 14, SY0 + SHT - 40), "● 録画中", font=F(GOTH, 24), fill=(240, 70, 70))
    if WHISPER <= t < WHISPER + 2.2:
        text_c(d, 1170, "…ただいま。", F(GOTH, 46), (255, 255, 255), stroke=4, sfill=(0, 0, 0))
    return to_np(im)


def frame(fi):
    t = fi / FPS
    if t < OFF:
        return unit(porch(t, fi), t)
    return unit(reflection(t), t, on=False)


# ------------------------------------------------------------------ audio
M = Mixer(END)
M.bed(band(M.n, 50, 300) * 0.008 + band(M.n, 2000, 8000) * 0.003)          # a quiet flat at night


def chime(g=1.0):
    out = np.zeros(ns(1.8), np.float32)
    for k, f in enumerate((784, 622)):
        n = ns(1.2)
        tt = T(n)
        s = (np.sin(PI2 * f * tt) + 0.35 * np.sin(PI2 * 2.01 * f * tt) + 0.1 * np.sin(PI2 * 3 * f * tt)) * dec(n, 0.45)
        out[ns(k * 0.42):ns(k * 0.42) + n] += s * env(n, 0.004, 0.05)
    return out * g


M.add(0.0, chime(), 0.3)
n = ns(OFF)
M.add(0.0, band(n, 1500, 7000) * 0.012)                                     # monitor hiss while it's on
M.add(CHIME2, chime(), 0.3)
M.add(CHIME2, sfx.crack(), 0.25)
M.add(HAND[0], sfx.low_cluster(HAND[1] - HAND[0]) * np.linspace(0, 0.08, ns(HAND[1] - HAND[0])))
t = MASH[0]
gap = 0.62
while t < MASH[1] - 0.15:
    M.add(t, chime()[:ns(gap)], 0.3)
    t += gap
    gap = max(0.22, gap * 0.8)
M.A[ns(OFF):] *= 0.0                                                         # it stops. nothing.
M.bed(np.concatenate([np.zeros(ns(OFF + 0.6)), band(M.n - ns(OFF + 0.6), 50, 300) * 0.006]).astype(np.float32))
M.add(REFL[0], sfx.rumble(END - REFL[0]) * np.linspace(0, 0.06, ns(END - REFL[0])))
M.add(REFL[0] + 1.5, sfx.gurgle(3.0), 0.07, pan=0.5)                         # breathing, right behind you
w = C.whisperize(tts("…ただいま。", -6, 0.75))
M.add(WHISPER, w, 0.55, pan=0.6)
M.add(END - 0.4, sfx.swell(0.4), 0.12)                                      # into the loop: the chime again
wav = M.write(os.path.join(OUT, 'intercom_audio.wav'))

C.render(frame, N, wav, os.path.join(OUT, 'intercom.mp4'), loudness_boost_db=5)
