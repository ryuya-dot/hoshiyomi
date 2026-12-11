#!/usr/bin/env python3
"""ホラー再生中 単発「エレベーター」 (≈27s, vertical, loops).

The elevator's ceiling camera, 2:14 AM. Every floor it stops at, the same man is
standing outside the doors, a little closer. Then the lights go out, and he is
inside, behind the passenger. The doors open on 4F again — and he's outside.

usage: python3 oneshots/elevator.py [outdir]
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
rng = C.set_seed(409)

SW, SH = 960, 1280            # scene
FW, FH = 720, 960             # feed on the vertical frame
FEED_Y = 150

# ------------------------------------------------------------------ timeline
STOPS = [  # (arrive, open0, open1, close0, close1, floor, man_stage)
    (-1.0, -1.0, 0.0, 1.6, 3.0, 4, 0),
    (6.0, 6.3, 7.3, 9.0, 10.2, 7, 1),
    (12.0, 12.3, 13.3, 15.0, 16.2, 9, 2),
]
DARK1 = (16.8, 17.5)
INSIDE = 17.5
LOOKUP = (20.5, 23.0)
WHISPER = 21.2
DARK2 = (23.6, 24.2)
ALONE = 24.2
FINAL = (26.0, 26.8, 27.2)      # ding, doors open on 4F, end
END = FINAL[2]
N = int(END * FPS)


def floor_at(t):
    if t < 3.0:
        return 4, '▲'
    if t < 6.0:
        return 4 + int((t - 3.0) / 1.0) + 1, '▲'
    if t < 10.2:
        return 7, '▲'
    if t < 12.0:
        return 8 if t < 11.1 else 9, '▲'
    if t < INSIDE:
        return 9, ' '
    if t < FINAL[0]:
        return 'B2', '▼'                # going down, somewhere it shouldn't
    return 4, ' '


def door_open(t):
    o = 0.0
    for (arr, o0, o1, c0, c1, fl, st) in STOPS:
        if o0 <= t < c1:
            o = smooth((t - o0) / max(1e-3, o1 - o0)) * (1 - smooth((t - c0) / (c1 - c0)))
    if t >= FINAL[1]:
        o = smooth((t - FINAL[1]) / 0.5)
    if t < 0.0001:
        o = 1.0
    return o


# ------------------------------------------------------------------ the car
VPY = 380


def car_plate():
    im = Image.new('L', (SW, SH), 0)
    d = ImageDraw.Draw(im)
    d.polygon([(0, 0), (SW, 0), (730, 180), (230, 180)], fill=150)               # ceiling
    d.rectangle([380, 110, 580, 150], fill=245)                                    # light panel
    d.polygon([(0, 0), (230, 180), (230, 760), (0, SH)], fill=120)                # left wall (brushed steel)
    d.polygon([(SW, 0), (730, 180), (730, 760), (SW, SH)], fill=112)              # right wall
    for k in range(12):
        x = k * 19
        d.line([(x, x * 0.78), (x, SH - x * 2.25)], fill=105, width=1)
        d.line([(SW - x, x * 0.78), (SW - x, SH - x * 2.25)], fill=98, width=1)
    d.polygon([(230, 760), (730, 760), (SW, SH), (0, SH)], fill=95)               # floor
    for k in range(1, 8):
        d.line([(230 - k * 33, 760 + k * 74), (730 + k * 33, 760 + k * 74)], fill=85, width=2)
    d.rectangle([230, 180, 730, 760], fill=128)                                    # front wall
    d.line([(40, 640), (215, 560)], fill=170, width=6)                             # handrails
    d.line([(SW - 40, 640), (SW - 215, 560)], fill=165, width=6)
    d.rectangle([660, 380, 700, 560], fill=85)                                     # button panel
    for k in range(8):
        d.ellipse([672, 392 + k * 20, 688, 406 + k * 20], fill=150 if k != 4 else 235)
    return np.asarray(im).astype(np.float32) / 255


CAR = car_plate()
DX0, DX1, DY0, DY1 = 320, 640, 260, 760


def hallway(floor):
    im = Image.new('L', (DX1 - DX0, DY1 - DY0), 22)
    d = ImageDraw.Draw(im)
    d.polygon([(0, 420), (320, 420), (320, 500), (0, 500)], fill=40)               # hallway floor
    d.rectangle([220, 120, 300, 200], fill=60)
    d.text((228, 132), f"{floor}F", font=F(GOTH, 50), fill=170)
    a = np.asarray(im).astype(np.float32) / 255
    yy, xx = np.mgrid[0:DY1 - DY0, 0:DX1 - DX0].astype(np.float32)
    return a * np.clip(1.2 - ((yy - 500) / 520) ** 2, 0.3, 1.2)                   # light spills out of the car


_fig = {}


def fig(key, **kw):
    if key not in _fig:
        _fig[key] = yurei.render(seed=31, man=True, face=('hollow', 'ohaguro'), hair=False, **kw)
    return _fig[key]


def passenger(a, x=480, step_back=0.0):
    """Someone in a dark coat facing the doors, seen from above and behind."""
    im = Image.fromarray((a * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    y = 1000 + 80 * step_back
    s = 0.85 + 0.12 * step_back
    d.polygon([(x - 58 * s, y - 230 * s), (x + 58 * s, y - 230 * s), (x + 72 * s, y - 20 * s), (x + 40 * s, y),
               (x - 40 * s, y), (x - 72 * s, y - 20 * s)], fill=46)                 # coat
    d.line([(x, y - 225 * s), (x, y - 10 * s)], fill=36, width=3)
    d.ellipse([x - 82 * s, y - 268 * s, x + 82 * s, y - 196 * s], fill=54)          # shoulders
    d.rectangle([x - 14 * s, y - 280 * s, x + 14 * s, y - 250 * s], fill=90)        # nape
    d.ellipse([x - 42 * s, y - 352 * s, x + 42 * s, y - 262 * s], fill=24)          # back of the head
    d.ellipse([x - 24 * s, y - 344 * s, x + 4 * s, y - 318 * s], fill=70)           # light on the hair
    for sd in (-1, 1):
        d.rectangle([x + sd * 22 * s - 12 * s, y - 4, x + sd * 22 * s + 12 * s, y + 30 * s], fill=30)   # legs
    return np.asarray(im.filter(ImageFilter.GaussianBlur(1.3))).astype(np.float32) / 255


def scene(t):
    a = CAR.copy()
    o = door_open(t)
    stage = None
    for (arr, o0, o1, c0, c1, fl, st) in STOPS:
        if o0 <= t < c1 or (t < 0.0001 and st == 0):
            stage = st
    if t >= FINAL[1] and t >= FINAL[2] - 0.35:
        stage = 0
    fl = floor_at(t)[0]
    if o > 0.01:   # the open doorway shows the hall (and who is standing in it)
        hw = hallway(4 if t >= FINAL[1] or t < 3 else fl)
        hall = np.zeros_like(a)
        hall[DY0:DY1, DX0:DX1] = hw
        if stage is not None:
            hs, fy = [(420, 790), (500, 830), (600, 880)][stage]
            L, A, _ = fig(('out', stage), h=hs, view='front', tilt=-.35 - .12 * stage)
            rgb = yurei.composite(np.repeat(hall[..., None], 3, 2), L, A, 480, fy, light=0.75 + 0.15 * stage)
            hall = rgb.mean(-1)
        gap = int(160 * o)
        m = np.zeros_like(a)
        m[DY0:DY1, 480 - gap:480 + gap] = 1
        a = a * (1 - m) + hall * m
    # door panels (sliding apart from the middle)
    gap = int(160 * o)
    a[DY0:DY1, DX0:480 - gap] = 0.62
    a[DY0:DY1, 480 + gap:DX1] = 0.60
    a[DY0:DY1, 478 - gap:482 - gap] = 0.4
    a[DY0:DY1, 478 + gap:482 + gap] = 0.4
    if t < INSIDE:
        back = smooth((t - 13.3) / 1.2) if t >= 13.3 else 0
        a = passenger(a, step_back=back)
    elif t < ALONE:
        a = passenger(a, step_back=1.0)
        if t < LOOKUP[0]:
            L, A, _ = fig('in0', h=720, view='back', tilt=-.95)
        else:
            step = int(np.clip((t - LOOKUP[0]) / (LOOKUP[1] - LOOKUP[0]), 0, 1) * 5)
            L, A, _ = fig(('in', step), h=720, view='turn' if step < 5 else 'front', turn=step / 5,
                          tilt=-.95 + .2 * step)
        rgb = yurei.composite(np.repeat(a[..., None], 3, 2), L, A, 455, 1250, light=1.05)
        a = rgb.mean(-1)
    elif t < FINAL[2] - 0.35:
        L, A, _ = fig('close', h=1500, view='front', tilt=.12)
        top, ta = L[:int(L.shape[0] * 0.36)], A[:int(A.shape[0] * 0.36)]
        k = 1.7
        size = (int(top.shape[1] * k), int(top.shape[0] * k))
        Lb = np.asarray(Image.fromarray((top * 255).astype(np.uint8)).resize(size, Image.BICUBIC)).astype(np.float32) / 255
        Ab = np.asarray(Image.fromarray((ta * 255).astype(np.uint8)).resize(size, Image.BICUBIC)).astype(np.float32) / 255
        rgb = yurei.composite(np.repeat(a[..., None], 3, 2), Lb, Ab, SW / 2 + int(5 * np.sin(t * 11)),
                              Lb.shape[0] + 60, light=1.2)
        a = rgb.mean(-1)
    # lights
    lit = 1.0
    for (d0, d1) in (DARK1, DARK2):
        if d0 <= t < d1:
            lit = 0.06
    if INSIDE <= t < INSIDE + 0.5 or ALONE <= t < ALONE + 0.5:
        lit = 0.6 + 0.4 * ((int(t * 24) % 3) != 0)
    return a * lit


def cctv(a, fi):
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((FW, FH), Image.BILINEAR)
    f = np.asarray(im.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255
    r = np.random.default_rng(fi)
    f = f + r.normal(0, 0.035, (FH // 2, FW // 2)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    hb, wb = FH // 8 * 8, FW // 8 * 8
    small = f[:hb, :wb].reshape(hb // 8, 8, wb // 8, 8).mean((1, 3))
    f[:hb, :wb] = f[:hb, :wb] * 0.78 + small.repeat(8, 0).repeat(8, 1) * 0.22
    yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
    f *= np.clip(1.1 - 0.5 * (((xx - FW / 2) / FW) ** 2 + ((yy - FH / 2) / FH) ** 2) * 2, 0.4, 1)
    return np.clip(f, 0, 1)[..., None] * np.array([.93, 1.0, .95], np.float32)


_last = {}


def frame(fi):
    t = fi / FPS
    hold = (INSIDE - 0.25 <= t < INSIDE - 0.0) or (ALONE - 0.25 <= t < ALONE)
    if hold and 'f' in _last:
        f = _last['f']
    else:
        f = cctv(scene(t), fi)
        _last['f'] = f
    full = np.zeros((H, W, 3), np.float32) + 0.02
    full[FEED_Y:FEED_Y + FH] = f
    im = C.to_pil(full)
    d = ImageDraw.Draw(im)
    s = int(t)
    d.text((18, FEED_Y + 14), f"2026/12/12  02:14:{s % 60:02d}", font=F(PIX, 26), fill=(235, 235, 235))
    d.text((18, FEED_Y + 48), "ELV-1  B棟", font=F(GOTH, 26), fill=(235, 235, 235))
    fl, arrow = floor_at(t)
    d.text((FW - 150, FEED_Y + 14), f"{arrow}{fl:>2}F" if fl != 'B2' else f"{arrow}B2", font=F(PIX, 40),
           fill=(255, 200, 80))
    if WHISPER <= t < WHISPER + 2.4:
        text_c(d, FEED_Y + FH + 40, "…どこまで、いくの。", F(GOTH, 44), (255, 255, 255), stroke=4, sfill=(0, 0, 0))
    return to_np(im)


# ------------------------------------------------------------------ audio
M = Mixer(END)
n = M.n
tt = T(n)
hum = (np.sin(PI2 * 100 * tt) * .4 + np.sin(PI2 * 200 * tt) * .15) * 0.012 + band(n, 80, 600) * 0.01
M.bed(hum)
moving = np.zeros(n, np.float32)
for (a0, a1) in ((3.0, 6.0), (10.2, 12.0), (INSIDE, FINAL[0])):
    i0, i1 = ns(a0), ns(a1)
    moving[i0:i1] = env(i1 - i0, 0.6, 0.6)
M.bed(band(n, 40, 300) * 0.05 * moving)                                          # the car moving in the shaft


def ding():
    nn = ns(1.4)
    return (np.sin(PI2 * 1319 * T(nn)) + 0.3 * np.sin(PI2 * 2638 * T(nn))) * dec(nn, 0.35)


def door_sound(d=1.1):
    nn = ns(d)
    return band(nn, 150, 2500) * env(nn, 0.1, 0.3) * 0.5


for (arr, o0, o1, c0, c1, fl, st) in STOPS:
    if arr >= 0:
        M.add(arr, ding(), 0.18)
        M.add(o0, door_sound(o1 - o0 + 0.2), 0.08)
    M.add(c0, door_sound(c1 - c0), 0.08)
    if arr >= 0:
        M.add(o1 - 0.2, boom(1.4, 55, 30, 0.5, 0.25 + 0.12 * st))
M.add(13.3, band(ns(0.3), 100, 1500) * dec(ns(0.3), 0.06), 0.15)                 # a step back
for (d0, d1) in (DARK1, DARK2):
    M.add(d0, band(ns(0.05), 1000, 6000) * dec(ns(0.05), 0.01), 0.25)            # lights cut out
    M.A[ns(d0) + ns(0.05):ns(d1)] *= 0.15
M.add(INSIDE, sfx.hit(2.6), 0.32)
M.add(INSIDE, boom(1.6, 60, 28, 0.6, 0.55))
M.add(INSIDE, sfx.low_cluster(ALONE - INSIDE) * np.linspace(0.02, 0.08, ns(ALONE - INSIDE)))
M.add(INSIDE + 0.8, sfx.gurgle(2.5), 0.08, pan=-0.3)
for k in range(5):
    M.add(LOOKUP[0] + k * (LOOKUP[1] - LOOKUP[0]) / 5, sfx.crack(), 0.3)
M.add(WHISPER, C.whisperize(tts("…どこまで、いくの。", -6, 0.75)), 0.55, pan=0.4)
M.add(ALONE, sfx.hit(2.6), 0.4)
M.add(ALONE, boom(1.6, 60, 28, 0.6, 0.6))
M.add(FINAL[0], ding(), 0.18)
M.add(FINAL[1], door_sound(0.6), 0.08)
wav = M.write(os.path.join(OUT, 'elevator_audio.wav'))

C.render(frame, N, wav, os.path.join(OUT, 'elevator.mp4'), loudness_boost_db=5)
