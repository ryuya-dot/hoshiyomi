#!/usr/bin/env python3
"""ホラー再生中 単発「バックカメラ」 (≈23s, vertical, loops).

Reversing into a space in an empty car park at 2:14 AM. On the rear camera a man
stands in the guide lines. The car stops and he's gone — but the parking sensor
keeps beeping faster, until it screams. Then his head rises from right behind
the bumper.

usage: python3 oneshots/backcam.py [outdir]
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
rng = C.set_seed(808)

SW, SH = 960, 640            # camera scene
DW, DH = 720, 480            # display area on the frame
DY = 330
HOR = 210
FL = 520
CAMH = 1.0

REVERSE = (0.0, 4.5)
GONE = 7.0
SCREAM = (11.0, 19.2)
RISE = (12.0, 16.0)
WHISPER = 17.0
DEAD = 19.2
END = 23.0
N = int(END * FPS)


def car_z(t):
    """How far the car has reversed (m)."""
    return 1.7 * smooth(np.clip((t - REVERSE[0]) / (REVERSE[1] - REVERSE[0]), 0, 1))


# ------------------------------------------------------------------ the car park behind the car
_rows = np.arange(HOR + 1, SH, dtype=np.float32)
ZR = CAMH * FL / (_rows - HOR)
XC = (np.arange(SW, dtype=np.float32) - SW / 2) / FL
TEX = np.asarray(Image.fromarray((np.random.default_rng(3).random((256, 256)) * 255).astype(np.uint8))
                 .resize((512, 512), Image.BICUBIC)).astype(np.float32) / 255


def P(x, y, z):
    return (SW / 2 + FL * x / z, HOR + FL * (CAMH - y) / z)


def scene(t, fi):
    off = car_z(t)
    a = np.zeros((SH, SW), np.float32) + 0.05
    zz = ZR[:, None] + off
    X = XC[None, :] * ZR[:, None]
    g = 0.22 + 0.08 * TEX[(zz * 40).astype(int) % 512, ((X + 10) * 40).astype(int) % 512]
    stall = (np.abs(np.abs(X) - 1.25) < 0.06) & (zz < 6.0)
    back = np.abs(zz - 6.0) < 0.06
    g = np.where(stall | (back & (np.abs(X) < 1.31)), 0.75, g)
    light = 1.3 / (1 + 0.06 * ZR[:, None] ** 2) * np.exp(-(X / 3.2) ** 2) + 0.08     # reversing lights
    a[HOR + 1:] = g * light
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    wz = 7.2 - off                                                                       # concrete wall + pillar
    x0, y0 = P(-6, 3.0, wz)
    x1, y1 = P(6, 0, wz)
    d.rectangle([x0, y0, x1, y1], fill=int(60 / (1 + .03 * wz * wz) + 14))
    px0, _ = P(1.6, 3, wz - .2)
    px1, py1 = P(2.3, 0, wz - .2)
    d.rectangle([px0, y0, px1, py1], fill=int(80 / (1 + .03 * wz * wz) + 18))
    a = np.asarray(im).astype(np.float32) / 255
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    a += np.exp(-(((xx - 200) / 90) ** 2 + ((yy - 120) / 60) ** 2)) * 0.18             # far lamp
    rgb = np.repeat(a[..., None], 3, 2)
    # the man standing in the space (until he is "gone")
    if t < GONE:
        mz = 3.9 - off
        L, A, _ = fig('stand')
        hpx = FL * 1.8 / mz
        Lr, Ar = scaled(L, A, hpx)
        fx, fy = P(0.1, 0, mz)
        rgb = yurei.composite(rgb, Lr, Ar, fx, fy, light=1.25 / (1 + .03 * mz * mz) + 0.2)
    # his head rising from right behind the bumper
    if RISE[0] <= t < DEAD:
        p = smooth((t - RISE[0]) / (RISE[1] - RISE[0]))
        L, A, _ = fig('close')
        top, ta = L[:int(L.shape[0] * .26)], A[:int(A.shape[0] * .26)]
        k = 1.0
        size = (int(top.shape[1] * k), int(top.shape[0] * k))
        Lb = np.asarray(Image.fromarray((top * 255).astype(np.uint8)).resize(size, Image.BICUBIC)).astype(np.float32) / 255
        Ab = np.asarray(Image.fromarray((ta * 255).astype(np.uint8)).resize(size, Image.BICUBIC)).astype(np.float32) / 255
        feet_y = SH + Lb.shape[0] * (1.0 - 1.0 * p) + 40
        rgb = yurei.composite(rgb, Lb, Ab, SW / 2 + int(4 * np.sin(t * 9)), feet_y, light=1.35)
    return rgb


_fig = {}


def fig(key):
    if key not in _fig:
        if key == 'stand':
            _fig[key] = yurei.render(h=900, view='front', tilt=-.35, seed=41, man=True, face=('hollow', 'ohaguro'),
                                     hair=False)
        else:
            _fig[key] = yurei.render(h=1900, view='front', tilt=-.12, seed=41, man=True, face=('hollow', 'ohaguro'),
                                     hair=False)
    return _fig[key]


def scaled(L, A, hpx):
    k = hpx / L.shape[0] * 1.08
    size = (max(2, int(L.shape[1] * k)), max(2, int(L.shape[0] * k)))
    Lr = np.asarray(Image.fromarray((L * 255).astype(np.uint8)).resize(size, Image.BILINEAR)).astype(np.float32) / 255
    Ar = np.asarray(Image.fromarray((A * 255).astype(np.uint8)).resize(size, Image.BILINEAR)).astype(np.float32) / 255
    return Lr, Ar


def camera(t, fi):
    """Wide rear-camera look: barrel distortion, warm night colour, noise, the guide lines."""
    rgb = scene(t, fi)
    h, w = SH, SW
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = (xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)
    r2 = nx ** 2 + ny ** 2
    k = 1 + 0.22 * r2
    sx = np.clip((nx / k) * (w / 2) * 1.08 + w / 2, 0, w - 1).astype(np.int32)
    sy = np.clip((ny / k) * (h / 2) * 1.08 + h / 2, 0, h - 1).astype(np.int32)
    rgb = rgb[sy, sx] * np.array([1.05, .95, .78], np.float32)                          # sodium-ish night colour
    im = C.to_pil(rgb).resize((DW, DH), Image.BILINEAR).filter(ImageFilter.GaussianBlur(0.7))
    d = ImageDraw.Draw(im, 'RGBA')
    # guide lines: red (near), yellow, green (far)
    for (z0, z1, col) in ((1.22, 1.6, (230, 40, 40)), (1.6, 2.4, (240, 210, 40)), (2.4, 3.8, (60, 220, 90))):
        for sd in (-1, 1):
            (xa, ya), (xb, yb) = Pd(sd * 0.95, z0), Pd(sd * 0.95, z1)
            d.line([(xa, ya), (xb, yb)], fill=col + (230,), width=5)
        (xa, ya), (xb, yb) = Pd(-0.95, z1), Pd(-0.3, z1)
        d.line([(xa, ya), (xb, yb)], fill=col + (230,), width=4)
        (xa, ya), (xb, yb) = Pd(0.3, z1), Pd(0.95, z1)
        d.line([(xa, ya), (xb, yb)], fill=col + (230,), width=4)
    d.rectangle([0, DH - 40, DW, DH], fill=(0, 0, 0, 120))
    d.text((16, DH - 34), "周囲の安全を直接確認してください", font=F(GOTH, 24), fill=(255, 255, 255, 255))
    f = to_np(im)
    r = np.random.default_rng(fi)
    f = f + r.normal(0, 0.04, (DH // 2, DW // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    return np.clip(f, 0, 1)


def Pd(x, z):
    """Guide-line points in display coordinates (fixed to the car, not the ground)."""
    sx, sy = SW / 2 + FL * x / z, HOR + FL * CAMH / z
    return sx * DW / SW, sy * DH / SH


def beep_rate(t):
    """Seconds between beeps (0 = continuous)."""
    if t < REVERSE[1]:
        return 0.9 - 0.45 * (t / REVERSE[1])
    if t < GONE:
        return 0.45
    if t < SCREAM[0]:
        return max(0.08, 0.45 - 0.37 * (t - GONE) / (SCREAM[0] - GONE))
    if t < SCREAM[1]:
        return 0.0
    return None


def sensor_bars(d, t):
    rate = beep_rate(t)
    lvl = 0 if rate is None else (4 if rate == 0 else int(np.clip((0.9 - rate) / 0.2, 1, 4)))
    cols = [(60, 220, 90), (240, 210, 40), (240, 140, 40), (230, 40, 40)]
    for k in range(4):
        on = k < lvl
        x0 = 160 + k * 105
        d.rounded_rectangle([x0, 900, x0 + 90, 940], 8, fill=cols[k] if on else (40, 40, 44))
    d.text((W / 2 - 60, 960), "後方センサー", font=F(GOTH, 26), fill=(200, 200, 205))


def frame(fi):
    t = fi / FPS
    im = Image.new('RGB', (W, H), (10, 10, 12))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, DY - 70, W, DY + DH + 200], 30, fill=(22, 23, 27))           # the car's display
    d.text((24, DY - 54), "R", font=F(PIX, 40), fill=(255, 255, 255))
    d.text((70, DY - 50), "リアカメラ", font=F(GOTH, 30), fill=(220, 220, 225))
    d.text((W - 110, DY - 50), "2:14", font=F(PIX, 32), fill=(220, 220, 225))
    sensor_bars(d, t)
    a = to_np(im)
    if t < DEAD:
        a[DY:DY + DH] = camera(t, fi)
    else:
        im2 = C.to_pil(a)
        d2 = ImageDraw.Draw(im2)
        d2.rectangle([0, DY, W, DY + DH], fill=(0, 0, 0))
        text_c(d2, DY + DH // 2 - 20, "カメラ映像を表示できません", F(GOTH, 32), (200, 200, 205))
        a = to_np(im2)
    if WHISPER <= t < WHISPER + 2.0:
        im2 = C.to_pil(a)
        text_c(ImageDraw.Draw(im2), 1120, "…のせて。", F(GOTH, 50), (255, 255, 255), stroke=4, sfill=(0, 0, 0))
        a = to_np(im2)
    if GONE - 0.12 <= t < GONE + 0.12:  # the picture hiccups when he goes
        a[DY:DY + DH] = np.roll(a[DY:DY + DH], int(rng.integers(-40, 40)), 1)
    return a


# ------------------------------------------------------------------ audio
M = Mixer(END)
n = M.n
tt = T(n)
M.bed((np.sin(PI2 * 32 * tt) * .5 + band(n, 30, 200)) * 0.03)                           # idling engine
M.bed(band(n, 200, 2000) * 0.004)


def bp(d=0.11):
    nn = ns(d)
    return np.sin(PI2 * 2000 * T(nn)) * env(nn, 0.004, 0.01)


t = 0.0
while t < SCREAM[0]:
    M.add(t, bp(), 0.12)
    t += beep_rate(t)
nn = ns(SCREAM[1] - SCREAM[0])
cont = np.sin(PI2 * 2000 * T(nn)) * env(nn, 0.01, 0.02)
M.add(SCREAM[0], cont, 0.10)
M.add(REVERSE[1], band(ns(0.4), 80, 1200) * dec(ns(0.4), 0.08), 0.15)                  # brake
M.add(GONE, C.glitch_sig(0.2, 0.15))
M.add(GONE, boom(1.4, 55, 30, 0.5, 0.35))
M.add(RISE[0], sfx.low_cluster(RISE[1] - RISE[0] + 3) * np.linspace(0.02, 0.09, ns(RISE[1] - RISE[0] + 3)))
for k in range(4):
    M.add(RISE[0] + k * 1.0, sfx.crack(), 0.25)
M.add(RISE[1] - 0.3, sfx.hit(2.6), 0.3)
M.add(WHISPER, C.whisperize(tts("…のせて。", -6, 0.75)), 0.55, pan=-0.3)
M.add(DEAD, C.glitch_sig(0.25, 0.2))
M.A[ns(DEAD) + ns(0.25):] *= 0.0
M.add(END - 0.4, bp(), 0.12)                                                              # beep → loop
wav = M.write(os.path.join(OUT, 'backcam_audio.wav'))

C.render(frame, N, wav, os.path.join(OUT, 'backcam.mp4'), loudness_boost_db=5)
