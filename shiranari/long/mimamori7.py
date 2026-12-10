#!/usr/bin/env python3
"""ホラー再生中 ロング「見守りカメラ 7日間の記録」 (≈11 min, 1920x1080, chapters).

A home camera, seven nights. Every night at 2:14 something in the flat gets one
step closer. Between nights, the owner's own notes. Rendered at 1280x720 (a cheap
IR camera) and scaled to 1080p.

usage:
  python3 long/mimamori7.py <outdir> parts      # list the parts and durations
  python3 long/mimamori7.py <outdir> <index>    # render one part (run several at once)
  python3 long/mimamori7.py <outdir> concat     # join the parts → mimamori7_1080p.mp4 + chapters
"""
import os
import subprocess
import sys
import wave

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib import sfx, yurei  # noqa: E402
from lib.common import (F, GOTH, PI2, PIX, SR, Image, ImageDraw, ImageFilter, T, band,  # noqa: E402,F401
                        band_sig, boom, dec, env, ns, smooth, to_np, tts)
import numpy as np  # noqa: E402

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
VW, VH = 1280, 720              # rendered frame
SW, SH = 1440, 810              # scene space
FPS = 24

DATES = ["2026/12/03", "2026/12/04", "2026/12/05", "2026/12/06", "2026/12/07", "2026/12/08", "2026/12/09"]
WD = ["木", "金", "土", "日", "月", "火", "水"]


# ------------------------------------------------------------------ plates
def living_plate(door_open):
    im = Image.new('L', (SW, SH), 0)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, SW, 470], fill=58)
    d.polygon([(0, 470), (SW, 430), (SW, SH), (0, SH)], fill=92)
    for k in range(1, 14):
        x = k * SW / 13
        d.line([(x * 0.8 + 140, 460), (x * 1.6 - 600, SH)], fill=80, width=2)
    d.rectangle([330, 90, 760, 420], fill=40)
    for k in range(14):
        x = 330 + k * 31
        d.rectangle([x, 80, x + 30, 430], fill=100 + int(25 * np.sin(k * 1.7)))
    d.rectangle([1080, 150, 1260, 470], fill=12)
    w = int(180 * (1 - door_open))
    if w > 4:
        d.rectangle([1080, 150, 1080 + w, 470], fill=70)
        d.ellipse([1080 + w - 24, 300, 1080 + w - 12, 312], fill=120)
    d.rectangle([1072, 140, 1268, 150], fill=50)
    d.rectangle([1072, 150, 1080, 470], fill=50)
    d.rectangle([1260, 150, 1268, 470], fill=50)
    d.rectangle([860, 300, 1040, 400], fill=10)
    d.rectangle([840, 400, 1060, 450], fill=45)
    d.polygon([(0, 560), (420, 540), (470, 810), (0, 810)], fill=48)
    d.polygon([(0, 470), (390, 455), (420, 560), (0, 580)], fill=38)
    d.polygon([(560, 600), (900, 590), (930, 690), (540, 700)], fill=70)
    return ir_light(im, (SW * 0.45, SH * 1.1), glow=(540, 230))


def bedroom_plate(door_open, owner, eyes_open=False):
    im = Image.new('L', (SW, SH), 0)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, SW, 450], fill=60)
    d.polygon([(0, 450), (SW, 420), (SW, SH), (0, SH)], fill=86)
    d.rectangle([120, 90, 420, 400], fill=40)                                    # window, curtains
    for k in range(10):
        d.rectangle([110 + k * 31, 80, 140 + k * 31, 410], fill=95 + int(20 * np.sin(k * 2.1)))
    d.rectangle([1150, 160, 1320, 460], fill=12)                                 # bedroom door
    w = int(170 * (1 - door_open))
    if w > 4:
        d.rectangle([1150, 160, 1150 + w, 460], fill=72)
        d.ellipse([1150 + w - 22, 300, 1150 + w - 10, 312], fill=120)
    d.rectangle([1142, 150, 1328, 160], fill=50)
    d.rectangle([900, 470, 1030, 590], fill=55)                                  # nightstand
    d.polygon([(520, 430), (860, 420), (980, 760), (420, 790)], fill=118)        # mattress / duvet
    d.polygon([(520, 400), (860, 392), (862, 430), (520, 440)], fill=70)         # headboard
    d.ellipse([560, 425, 820, 495], fill=140)                                    # pillow
    if owner == 'sleep':
        d.ellipse([500, 470, 900, 740], fill=128)                                # body under the duvet
        d.ellipse([635, 420, 745, 500], fill=30)                                 # hair on the pillow
        d.ellipse([655, 440, 725, 505], fill=150)                                # face
        if eyes_open:
            for ex in (675, 705):
                d.ellipse([ex - 5, 462, ex + 5, 470], fill=245)
    return ir_light(im, (SW * 0.55, SH * 1.1), glow=(270, 230))


def ir_light(im, src, glow):
    a = np.asarray(im).astype(np.float32) / 255
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    ir = np.clip(1.25 - 0.7 * ((xx - src[0]) ** 2 / SW ** 2 + (yy - src[1]) ** 2 / (SH * 1.4) ** 2) ** 0.5, 0.35, 1.3)
    g = np.exp(-(((xx - glow[0]) / 170) ** 2 + ((yy - glow[1]) / 140) ** 2)) * 0.12
    return np.clip(a * ir + g, 0, 1)


_plates = {}


def plate(kind, door=0.0, owner='none', eyes_open=False):
    k = (kind, round(door * 20) / 20, owner, eyes_open)
    if k not in _plates:
        if kind == 'living':
            p = living_plate(k[1])
            if owner == 'sofa':
                p = sofa_owner(p)
        else:
            p = bedroom_plate(k[1], owner, eyes_open)
        _plates[k] = np.repeat(p[..., None], 3, 2)
    return _plates[k].copy()


def sofa_owner(a):
    im = Image.fromarray((a * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.polygon([(200, 620), (230, 545), (290, 525), (360, 545), (390, 620)], fill=100)   # shoulders (shirt)
    d.ellipse([248, 440, 338, 548], fill=34)                                            # back of the head
    return np.asarray(im.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255


# ------------------------------------------------------------------ figure helpers
_fig = {}


def fig(key, **kw):
    if key not in _fig:
        _fig[key] = yurei.render(**kw)
    return _fig[key]


def lean(L, A, deg):
    """Bend the whole figure about its feet (positive = top goes right)."""
    ph, pw = L.shape
    S = int(ph * 2.2)
    canvas_l = np.zeros((S, S), np.float32)
    canvas_a = np.zeros((S, S), np.float32)
    x0, y0 = S // 2 - pw // 2, S // 2 - ph
    canvas_l[y0:y0 + ph, x0:x0 + pw] = L
    canvas_a[y0:y0 + ph, x0:x0 + pw] = A
    rot = lambda z: np.asarray(Image.fromarray((z * 255).astype(np.uint8)).rotate(  # noqa: E731
        -deg, resample=Image.BICUBIC, center=(S / 2, S / 2))).astype(np.float32) / 255
    Lr, Ar = rot(canvas_l), rot(canvas_a)
    return Lr[:S // 2 + 2], Ar[:S // 2 + 2]          # feet stay at the bottom centre


def footprints(a, n, start=(1170, 480), end=(560, 700)):
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    for k in range(n):
        f = k / 9
        x = start[0] + (end[0] - start[0]) * f + (14 if k % 2 else -14)
        y = start[1] + (end[1] - start[1]) * f
        s = 0.6 + 0.6 * f
        m = np.exp(-(((xx - x) / (16 * s)) ** 2 + ((yy - y) / (7 * s)) ** 2))
        a = a * (1 - 0.5 * m[..., None])
    return a


def puddle(a, x=640, y=548):
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    m = np.exp(-(((xx - x) / 110) ** 2 + ((yy - y) / 22) ** 2) ** 1.5)
    return a * (1 - 0.5 * m[..., None]) + m[..., None] * 0.05


def closeup(a, t, h=1300):
    L, A, _ = fig('close', h=h, view='front', tilt=.08, seed=6)
    top, topa = L[:int(L.shape[0] * 0.33)], A[:int(A.shape[0] * 0.33)]
    k = 2.6
    size = (int(top.shape[1] * k), int(top.shape[0] * k))
    Lb = np.asarray(Image.fromarray((top * 255).astype(np.uint8)).resize(size, Image.BICUBIC)).astype(np.float32) / 255
    Ab = np.asarray(Image.fromarray((topa * 255).astype(np.uint8)).resize(size, Image.BICUBIC)).astype(np.float32) / 255
    return yurei.composite(a, Lb, Ab, SW * 0.5 + int(6 * np.sin(t * 13)), Lb.shape[0] - 120, light=1.3)


# ------------------------------------------------------------------ camera look + OSD
def ir_feed(a, fi, w=VW, h=VH, zoom=1.0, cy=330):
    lum = a.mean(-1)
    cw, ch = SW / zoom, SH / zoom
    x0 = int(np.clip(640 - cw / 2, 0, SW - cw))
    y0 = int(np.clip(cy - ch / 2, 0, SH - ch))
    crop = lum[y0:y0 + int(ch), x0:x0 + int(cw)]
    im = Image.fromarray((np.clip(crop, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
    f = np.asarray(im.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) / 255
    r = np.random.default_rng(fi * 3 + w)
    f = f + r.normal(0, 0.045, ((h + 1) // 2, (w + 1) // 2)).astype(np.float32).repeat(2, 0).repeat(2, 1)[:h, :w]
    hb, wb = h // 8 * 8, w // 8 * 8
    small = f[:hb, :wb].reshape(hb // 8, 8, wb // 8, 8).mean((1, 3))
    f[:hb, :wb] = f[:hb, :wb] * 0.8 + small.repeat(8, 0).repeat(8, 1) * 0.2
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    f *= np.clip(1 - 0.5 * (((xx - w / 2) / w) ** 2 + ((yy - h / 2) / h) ** 2) * 2, 0.4, 1)
    return np.repeat(np.clip(f, 0, 1)[..., None], 3, 2)


def osd(img, items):
    im = C.to_pil(img)
    d = ImageDraw.Draw(im)
    for (x, y, s, size, col) in items:
        d.text((x + 2, y + 2), s, font=F(PIX, size), fill=(0, 0, 0))
        d.text((x, y), s, font=F(PIX, size), fill=col)
    return to_np(im)


def clock(day, secs):
    s = int(secs)
    return f"{DATES[day]}  {s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}"


def cam_osd(img, cam, day, secs, rec=True, extra=None, x=24, y=20, size=26):
    items = [(x, y, clock(day, secs), size, (240, 240, 240)), (x, y + size + 8, cam, size, (240, 240, 240))]
    if rec:
        items.append((img.shape[1] - 150 + (x - 24), y, "● REC", size, (240, 60, 60)))
    if extra:
        items.append((img.shape[1] - 200 + (x - 24), y + size + 8, extra, size, (240, 240, 240)))
    return osd(img, items)


def card(lines, t, dur, size=46, sub=None):
    im = Image.new('RGB', (VW, VH), (0, 0, 0))
    d = ImageDraw.Draw(im)
    a = smooth(t / 0.6) * (1 - smooth((t - dur + 0.6) / 0.6))
    y0 = VH / 2 - len(lines) * size * 0.8
    for k, line in enumerate(lines):
        c = int(230 * a * smooth((t - 0.3 - k * 0.5) / 0.6))
        bb = d.textbbox((0, 0), line, font=F(GOTH, size))
        d.text(((VW - bb[2]) / 2, y0 + k * size * 1.6), line, font=F(GOTH, size), fill=(c, c, c))
    if sub:
        c = int(150 * a)
        bb = d.textbbox((0, 0), sub, font=F(GOTH, 28))
        d.text(((VW - bb[2]) / 2, VH - 120), sub, font=F(GOTH, 28), fill=(c, c, c))
    return to_np(im)


def day_header(day, t, dur):
    im = Image.new('RGB', (VW, VH), (0, 0, 0))
    d = ImageDraw.Draw(im)
    a = smooth(t / 0.4) * (1 - smooth((t - dur + 0.4) / 0.4))
    c = int(240 * a)
    txt = f"{day + 1}日目"
    bb = d.textbbox((0, 0), txt, font=F(GOTH, 96))
    d.text(((VW - bb[2]) / 2, 270), txt, font=F(GOTH, 96), fill=(c, c, c))
    s = f"{DATES[day]}（{WD[day]}）"
    bb = d.textbbox((0, 0), s, font=F(PIX, 36))
    d.text(((VW - bb[2]) / 2, 420), s, font=F(PIX, 36), fill=(int(c * .7),) * 3)
    return to_np(im)


def timelapse(cam, day, t, dur, fi, plate_img):
    secs = 30 * 60 + (2 * 3600 + 13 * 60 + 40 - 30 * 60) * (t / dur)
    f = ir_feed(plate_img, fi)
    return cam_osd(f, cam, day, secs, extra="▶▶ ×32")


# ------------------------------------------------------------------ the nights
HEAD, LAPSE = 3.0, 7.0
REAL0 = 2 * 3600 + 13 * 60 + 40    # the real-time part starts at 02:13:40


def night_frame(day, scene_fn, S, memo, memo_dur=8.0, cam='LIVING', lapse_plate=None):
    total = HEAD + LAPSE + S + (memo_dur if memo else 0)

    def frame(lt, fi):
        if lt < HEAD:
            return day_header(day, lt, HEAD)
        if lt < HEAD + LAPSE:
            return timelapse(cam, day, lt - HEAD, LAPSE, fi, lapse_plate())
        if lt < HEAD + LAPSE + S:
            return scene_fn(lt - HEAD - LAPSE, fi)
        return card(memo, lt - HEAD - LAPSE - S, memo_dur, sub="（持ち主のメモより）")
    return total, frame


def stutter(fn):
    """Wrap a frame function so it can repeat its last frame (frame drops)."""
    last = {}

    def wrapped(t, fi, hold=False):
        if hold and 'f' in last:
            return last['f']
        f = fn(t, fi)
        last['f'] = f
        return f
    return wrapped


# night 1: the door opens by itself
def n1(t, fi):
    door = 0.15 * smooth((t - 15) / 7)
    f = ir_feed(plate('living', door), fi)
    return cam_osd(f, 'LIVING', 0, REAL0 + t)


# night 2: humming, nothing to see
def n2(t, fi):
    f = ir_feed(plate('living', 0.15), fi)
    return cam_osd(f, 'LIVING', 1, REAL0 + t)


# night 3: wet footprints appear one at a time
def n3(t, fi):
    a = plate('living', 0.35)
    n = int(np.clip((t - 10) / 3.0, 0, 10))
    a = footprints(a, n)
    f = ir_feed(a, fi)
    return cam_osd(f, 'LIVING', 2, REAL0 + t)


# night 4: someone in the dark hallway
def n4(t, fi):
    a = plate('living', 1.0)
    if 12 <= t < 40:
        L, A, _ = fig('hall', h=300, view='back' if t < 30 else 'turn', turn=0.5, tilt=-.3, seed=11)
        a = yurei.composite(a, L, A, 1170, 470, light=0.35 * smooth((t - 12) / 3))
    f = ir_feed(a, fi)
    if 39.7 <= t < 40.2:  # the picture tears for a moment
        r = np.random.default_rng(fi)
        for _ in range(6):
            y0 = int(r.integers(0, VH - 40))
            f[y0:y0 + 40] = np.roll(f[y0:y0 + 40], int(r.integers(-80, 80)), 1)
    return cam_osd(f, 'LIVING', 3, REAL0 + t)


# night 5: two cameras
def n5(t, fi):
    out = np.zeros((VH, VW, 3), np.float32)
    if t < 58:
        a = plate('living', 1.0)
        if 5 <= t < 25:
            L, A, _ = fig('back', h=470, view='back', tilt=-.4, seed=5)
            a = yurei.composite(a, L, A, 640, 555, light=1.05)
        if t >= 25:
            a = puddle(a)
        b = plate('bedroom', smooth((t - 30) / 15), 'sleep')
        if t >= 45:
            L, A, _ = fig('bdoor', h=330, view='front', tilt=-.35, seed=12)
            b = yurei.composite(b, L, A, 1235, 462, light=0.55)
        fl = ir_feed(a, fi, 632, 356)
        fb = ir_feed(b, fi + 7, 632, 356)
        out[182:538, 6:638] = fl
        out[182:538, 642:1274] = fb
        out = osd(out, [(16, 192, clock(4, REAL0 + t), 20, (240, 240, 240)), (16, 216, "LIVING", 20, (240, 240, 240)),
                        (652, 192, clock(4, REAL0 + t), 20, (240, 240, 240)), (652, 216, "BEDROOM", 20, (240, 240, 240)),
                        (560, 140, "● REC", 22, (240, 60, 60))])
    else:
        out = osd(out, [(560, 340, "NO SIGNAL", 34, (200, 200, 200))])
    return out


# night 6: at the bedside
def n6(t, fi):
    eyes_open = t >= 63
    a = plate('bedroom', 1.0, 'sleep', eyes_open)
    if 6 <= t < 55:
        # standing at the head of the bed, head bent right down over the sleeper's face
        if t < 40:
            L, A, _ = fig('bed0', h=540, view='back', tilt=-.95, seed=13)
        else:
            step = int(np.clip((t - 40) / 10, 0, 1) * 5)
            L, A, _ = fig(('bedturn', step), h=540, view='turn' if step < 5 else 'front', turn=step / 5,
                          tilt=-.95 + .13 * step, seed=13)
        Ll, Al = lean(L, A, -7)
        a = yurei.composite(a, Ll, Al, 800, 590, light=1.0)
    f = ir_feed(a, fi)
    return cam_osd(f, 'BEDROOM', 5, REAL0 + t)


# night 7: you stay awake
N7 = dict(hum=(8, 22), look=15, drop1=26, lean=(32, 40), whisper=41, drop2=47, drop3=52, close=56, cut=63)


def n7(t, fi):
    a = plate('living', 1.0)
    if N7['drop1'] <= t < N7['drop2']:
        # right behind you, bending her head lower and lower over yours (in jerks)
        p = np.floor(smooth((t - N7['lean'][0]) / (N7['lean'][1] - N7['lean'][0])) * 6) / 6
        tilt = -.35 - .6 * p
        L, A, _ = fig(('n7behind', round(tilt, 2)), h=520, view='back', tilt=tilt, seed=14)
        Ll, Al = lean(L, A, 6 * p)
        a = yurei.composite(a, Ll, Al, 300, 700, light=1.1)
    if t < N7['drop2']:
        a = np.repeat(sofa_owner(a.mean(-1))[..., None], 3, 2)
    elif N7['drop2'] <= t < N7['drop3']:
        L, A, _ = fig('n7front', h=520, view='front', tilt=-.2, seed=14)
        a = yurei.composite(a, L, A, 300, 760, light=1.1)
    elif N7['drop3'] <= t < N7['close']:
        L, A, _ = fig('n7near', h=760, view='front', tilt=-.1, seed=14)
        a = yurei.composite(a, L, A, 560, 1000, light=1.2)
    elif t >= N7['close']:
        a = closeup(a, t)
    if t >= N7['cut']:
        return osd(np.zeros((VH, VW, 3), np.float32), [(560, 340, "NO SIGNAL", 34, (200, 200, 200))])
    f = ir_feed(a, fi)
    out = cam_osd(f, 'LIVING', 6, REAL0 + t)
    im = C.to_pil(out)
    d = ImageDraw.Draw(im)
    for (a0, a1, cap) in ((N7['look'], N7['look'] + 2.5, "［私］…誰？"),
                          (N7['whisper'], N7['whisper'] + 3.0, "ずっと、ここにいたよ。")):
        if a0 <= t < a1:
            bb = d.textbbox((0, 0), cap, font=F(GOTH, 40), stroke_width=3)
            d.text(((VW - bb[2]) / 2, VH - 110), cap, font=F(GOTH, 40), fill=(255, 255, 255), stroke_width=3,
                   stroke_fill=(0, 0, 0))
    return to_np(im)


n7s = stutter(n7)


def n7_frame(t, fi):
    hold = ((N7['drop1'] - 0.3 <= t < N7['drop1']) or (N7['drop2'] - 0.3 <= t < N7['drop2'])
            or (N7['drop3'] - 0.3 <= t < N7['drop3']) or (N7['close'] + 1 <= t < N7['cut'] and (fi // 3) % 3))
    return n7s(t, fi, hold)


# ------------------------------------------------------------------ parts
def cold_open(t, fi):
    if t < 2.6:
        a = closeup(plate('living', 1.0), t)
        f = ir_feed(a, fi)
        return cam_osd(f, 'LIVING', 6, REAL0 + 56 + t)
    if t < 3.2:
        return np.zeros((VH, VW, 3), np.float32)
    return card(["見守りカメラ　７日間の記録"], t - 3.2, 4.6, size=60)


def intro(t, fi):
    return card(["引っ越して、一週間。", "留守中の部屋を見るために、見守りカメラを付けた。",
                 "これは、その記録を順番に並べたものです。"], t, 9.0, size=40)


def ending(t, fi):
    if t < 4.5:
        return card(["8日目の記録は、ありません。"], t, 4.5)
    if t < 9.0:
        return card(["持ち主とは、今も連絡が取れていません。"], t - 4.5, 4.5)
    if t < 13.5:
        return card(["このカメラは、今も同じ部屋に設置されています。"], t - 9.0, 4.5)
    a = puddle(footprints(plate('living', 1.0), 10))
    f = ir_feed(a, fi)
    f = osd(f, [(24, 20, "2026/12/10  02:14:" + f"{int(t - 13.5) % 60:02d}", 26, (240, 240, 240)),
                (24, 54, "LIVING", 26, (240, 240, 240)), (VW - 140, 20, "● LIVE", 26, (240, 60, 60))])
    if t > 25.0:
        f *= 1 - smooth((t - 25.0) / 1.0)
    return f


def build_parts():
    P = [('cold', 7.8, cold_open), ('intro', 9.0, intro)]
    memos = [
        ["1日目", "リビングのドアが、勝手に開いた。", "古い家だから、立て付けが悪いんだと思う。"],
        ["2日目", "女の人の鼻歌が録れていた。", "隣の部屋の音かと思ったけど、", "隣は空き部屋だった。"],
        ["3日目", "朝、床が濡れていた。雨漏りはしていない。", "足跡は、ソファの前で止まっていた。"],
        ["4日目", "廊下に、誰か立っていた。", "寝室にもカメラを付けた。今夜から2台で見る。"],
        ["5日目", "何も覚えていない。", "寝室のドアは、朝、開いていた。", "鍵はかけていたはずだった。"],
        ["6日目", "もう見たくない。でも、確かめないといけない。", "今夜は、起きて待つことにした。"],
    ]
    specs = [(n1, 40), (n2, 45), (n3, 48), (n4, 55), (n5, 65), (n6, 70)]
    for day, ((fn, S), memo) in enumerate(zip(specs, memos)):
        cam = 'BEDROOM' if day == 5 else 'LIVING'
        lp = (lambda d=day: plate('bedroom', 1.0, 'sleep')) if day == 5 else \
            (lambda d=day: plate('living', 0.0 if d < 2 else (0.15 if d < 3 else 1.0)))
        total, frame = night_frame(day, fn, S, memo, cam=cam, lapse_plate=lp)
        P.append((f'day{day + 1}', total, frame))
    total, frame = night_frame(6, n7_frame, N7['cut'] + 3.0, None, lapse_plate=lambda: plate('living', 1.0, 'sofa'))
    P.append(('day7', total, frame))
    P.append(('ending', 26.0, ending))
    return P


PARTS = build_parts()


# ------------------------------------------------------------------ audio per part
def part_audio(name, dur):
    M = C.Mixer(dur)
    hiss = band(M.n, 1500, 8000) * 0.006 + band(M.n, 50, 300) * 0.008
    M.bed(hiss)
    r = np.random.default_rng(hash(name) % 1000)
    off = HEAD + LAPSE
    if name == 'cold':
        M.add(0.0, sfx.hit(2.6), 0.35)
        M.add(0.0, boom(1.6, 60, 28, 0.6, 0.6))
        M.add(3.2, boom(3.0, 45, 25, 1.2, 0.5))
    elif name in ('intro',):
        pass
    elif name.startswith('day'):
        day = int(name[3:]) - 1
        M.add(0.2, boom(2.0, 50, 30, 0.8, 0.25))
        M.add(HEAD, band(ns(LAPSE), 2000, 9000) * 0.01)
        n = ns(dur - off)
        M.add(off, sfx.rumble(dur - off) * np.linspace(0.02, 0.05 + 0.01 * day, n) * env(n, 2.0, 0.5))
        if day == 0:
            M.add(off + 15, sfx.creak(6.0), 0.08)
            M.add(off + 34, C.glitch_sig(0.05, 0.05))
        elif day == 1:
            h = sfx.hum_through_mic(32.0, seed=2)
            h *= np.clip(np.arange(len(h)) / SR / 8.0, 0, 1)
            h[-ns(0.06):] *= np.linspace(1, 0, ns(0.06))
            M.add(off + 8, h, 0.22, pan=0.4)
        elif day == 2:
            for k in range(10):
                M.add(off + 10 + k * 3.0, sfx.drip(r.uniform(1800, 2600)), 0.07)
                M.add(off + 10 + k * 3.0 + 0.05, band(ns(0.12), 100, 1500) * dec(ns(0.12), 0.03), 0.06)
            M.add(off + 36, sfx.swell(3.0), 0.06)
        elif day == 3:
            M.add(off + 12, sfx.glass(28) * np.linspace(0, 0.012, ns(28)))
            M.add(off + 12, boom(1.6, 55, 30, 0.6, 0.35))
            M.add(off + 39.7, C.glitch_sig(0.3, 0.2))
        elif day == 4:
            M.add(off + 3.4, sfx.swell(1.6), 0.1)
            M.add(off + 5, boom(1.6, 55, 30, 0.6, 0.4))
            M.add(off + 5, sfx.low_cluster(20) * np.linspace(0.01, 0.06, ns(20)))
            M.add(off + 25, C.glitch_sig(0.15, 0.1))
            M.add(off + 30, sfx.creak(15.0), 0.06, pan=0.5)
            M.add(off + 45, sfx.hit(2.6), 0.25)
            M.add(off + 58, C.glitch_sig(0.4, 0.3))
        elif day == 5:
            M.add(off + 6, boom(1.6, 55, 30, 0.6, 0.45))
            M.add(off + 6, sfx.glass(34) * np.linspace(0, 0.014, ns(34)))
            M.add(off + 10, sfx.gurgle(3.0), 0.06)
            M.add(off + 24, sfx.gurgle(3.0), 0.06)
            for k in range(5):
                M.add(off + 40 + k * 2, sfx.crack(), 0.25)
            M.add(off + 55, C.glitch_sig(0.15, 0.1))
            M.add(off + 63, boom(2.0, 45, 25, 0.9, 0.4))
        elif day == 6:
            h = sfx.hum_through_mic(N7['hum'][1] - N7['hum'][0], seed=3)
            h[-ns(0.06):] *= np.linspace(1, 0, ns(0.06))
            M.add(off + N7['hum'][0], h, 0.26, pan=0.6)
            owner = band_sig(tts("…だれ？", -1, 0.95), 150, 6000)
            M.add(off + N7['look'], owner, 0.35, pan=-0.3)
            M.add(off + N7['drop1'] - 1.6, sfx.swell(1.6), 0.12)
            M.add(off + N7['drop1'], boom(1.6, 55, 30, 0.6, 0.5))
            M.add(off + N7['drop1'], sfx.low_cluster(N7['drop2'] - N7['drop1']) *
                  np.linspace(0.02, 0.08, ns(N7['drop2'] - N7['drop1'])))
            for k in range(6):
                M.add(off + N7['lean'][0] + k * 1.3, sfx.crack(), 0.22)
            w = C.whisperize(tts("ずっと、ここに、いたよ。", 2, 0.75))
            M.add(off + N7['whisper'], w, 0.55, pan=-0.6)
            M.add(off + N7['drop2'], C.glitch_sig(0.2, 0.15))
            M.add(off + N7['drop3'], sfx.hit(2.6), 0.3)
            M.add(off + N7['close'], sfx.hit(2.6), 0.4)
            M.add(off + N7['close'], boom(1.6, 60, 28, 0.6, 0.6))
            for k in range(10):
                M.add(off + N7['close'] + 1 + k * 0.6, C.glitch_sig(0.08, 0.07))
            M.A[ns(off + N7['cut']):] *= 0.0
        if day < 6:   # the memo card after each night: just tape hiss
            pass
    elif name == 'ending':
        M.add(13.5, boom(2.0, 45, 25, 1.0, 0.3))
        h = sfx.hum_through_mic(10.0, seed=4)
        M.add(17.0, h * np.linspace(0, 1, len(h)), 0.12, pan=0.4)
        M.A[ns(25.5):] *= 0.0
    return M


# ------------------------------------------------------------------ render / concat
def render_part(idx):
    name, dur, frame = PARTS[idx]
    n = int(round(dur * FPS))
    M = part_audio(name, dur)
    wav = os.path.join(OUT, f'part{idx:02d}_{name}.wav')
    A = np.clip(M.A, -0.98, 0.98)          # no per-part normalising: levels must match across parts
    with wave.open(wav, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((A * 32767).astype(np.int16).tobytes())
    out = os.path.join(OUT, f'part{idx:02d}_{name}.mp4')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{VW}x{VH}',
           '-r', str(FPS), '-i', '-', '-i', wav, '-vf', 'scale=1920:1080:flags=lanczos',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '6M', '-bufsize', '12M',
           '-tune', 'grain', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
           '-shortest', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(n):
        f = frame(fi / FPS, fi)
        p.stdin.write((np.clip(f, 0, 1) * 255).astype(np.uint8).tobytes())
        if fi % 480 == 0:
            print(name, fi, '/', n, flush=True)
    p.stdin.close()
    p.wait()
    print('done', out, flush=True)


def concat():
    lst = os.path.join(OUT, 'list.txt')
    t, chapters = 0.0, []
    titles = {'cold': 'オープニング', 'intro': 'はじめに', 'ending': '8日目'}
    with open(lst, 'w') as fh:
        for i, (name, dur, _) in enumerate(PARTS):
            p = os.path.join(OUT, f'part{i:02d}_{name}.mp4')
            fh.write(f"file '{os.path.abspath(p)}'\n")
            d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of',
                                      'csv=p=0', p], capture_output=True, text=True).stdout)
            label = titles.get(name, f"{name[3:]}日目")
            if name != 'intro':
                chapters.append((t, label))
            t += d
    final = os.path.join(OUT, 'mimamori7_1080p.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c:v', 'copy',
                    '-af', 'volume=5dB,alimiter=limit=0.89', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', final], check=True)
    print('done', final, round(t, 1))
    for s, label in chapters:
        print(f"{int(s) // 60}:{int(s) % 60:02d} {label}")


if __name__ == '__main__':
    arg = sys.argv[2]
    if arg == 'parts':
        tot = 0
        for i, (name, dur, _) in enumerate(PARTS):
            print(i, name, round(dur, 1))
            tot += dur
        print('total', round(tot, 1))
    elif arg == 'concat':
        concat()
    elif arg.startswith('still'):
        idx, t = arg[5:].split('@')
        name, dur, frame = PARTS[int(idx)]
        C.to_pil(frame(float(t), int(float(t) * FPS))).save(os.path.join(OUT, f'still_{name}_{t}.png'))
    else:
        render_part(int(arg))
