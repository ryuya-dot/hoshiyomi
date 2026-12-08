#!/usr/bin/env python3
"""ホラー再生中 単発「深夜のナビ」 (≈55s, vertical).

Dash-cam playback, front camera on top, in-cabin IR camera below. The car
navigation leads the driver off his route, says the destination is 0 minutes
away, then "arrived" — and asks the passenger in the back to fasten their belt.
Only the cabin camera shows who is sitting there.

usage: python3 oneshots/navi.py [outdir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib import ghost as yobi  # noqa: E402
from lib.common import (F, FPS, GOTH, H, PI2, PIX, SR, W, Image, ImageDraw, ImageFilter,  # noqa: E402,F401
                        Mixer, T, band, band_sig, boom, dec, detune_layer, env, ns, room, smooth, text_c,
                        to_np, tts)
import numpy as np  # noqa: E402

OUT = C.outdir(sys.argv)
rng = C.set_seed(2214)

CW, CH = 720, 405
FY, IY = 120, 560                  # top of the front / inside views

# ------------------------------------------------------------------ script
print('tts...', flush=True)


def navi(text, dark=False):
    x = detune_layer(text, 2, 0.88, low=-9, mix=0.8) if dark else tts(text, 4, 1.02)
    y = band_sig(x, 200, 7000)
    return y / (np.abs(y).max() + 1e-9)


def driver(text):
    x = tts(text, 0, 1.08)
    r = room(x, 120, 7000, 0.12, 0.02)
    r[:len(x)] += x
    return r / np.abs(r).max()


SCRIPT = [  # (time gap before, who, text, caption)
    (0.6, 'n', "ルート案内を、開始します。目的地まで、およそ、じゅっぷんです。", "ルート案内を開始します。目的地まで およそ10分です。"),
    (2.0, 'n', "およそ、さんびゃくメートル先、右方向です。", "およそ300メートル先、右方向です。"),
    (2.2, 'n', "まもなく、右方向です。", "まもなく、右方向です。"),
    (2.6, 'n', "この先、しばらく、道なりです。", "この先、しばらく道なりです。"),
    (2.2, 'd', "え、こんな道、あったっけ。", "え、こんな道あったっけ…"),
    (1.4, 'n', "ルートを、外れました。再検索します。", "ルートを外れました。再検索します。"),
    (1.6, 'n', "目的地まで、およそ、ゼロふんです。", "目的地まで およそ0分です。"),
]
EV = []
t = 3.6
for gap, who, text, cap in SCRIPT:
    t += gap
    c = navi(text) if who == 'n' else driver(text)
    EV.append((t, t + len(c) / SR, who, cap, c))
    t = EV[-1][1]
TURN = (EV[2][0], EV[2][0] + 3.0)          # the right turn
NARROW_T = EV[3][0]                         # the road gets narrower, no centre line
FIG_T = EV[-1][1] + 0.8                     # someone standing in the road
BRAKE_T = FIG_T + 2.0
c_uwa = driver("うわっ！")
STOP_T = BRAKE_T + 1.4                      # car stopped
late = [(STOP_T + 1.6, 'n', "目的地に、到着しました。", "目的地に、到着しました。", navi("目的地に、到着しました。", True))]
t = late[-1][0] + len(late[-1][4]) / SR + 1.4
c = navi("うしろの席の方も、シートベルトを、お締めください。", True)
late.append((t, 'n', "", "うしろの席の方も シートベルトを お締めください。", c))
LEAN = (t + 0.5, t + len(c) / SR + 2.2)
t = LEAN[1] + 0.3
_w = C.whisperize(tts("おかえりなさい。", 0, 0.8))
_n = band_sig(navi("おかえりなさい。", True), 300, 5000)
c2 = np.zeros(max(len(_w), len(_n)), np.float32)
c2[:len(_w)] += _w * 0.6
c2[:len(_n)] += _n * 0.4
late.append((t, 'n', "", "おかえりなさい。", c2))
CUT_T = t + len(c2) / SR + 0.6
END_T = CUT_T + 5.0
for (a, who, _, cap, clip) in late:
    EV.append((a, a + len(clip) / SR, who, cap, clip))
DUR = END_T
N = int(DUR * FPS)
print('duration', round(DUR, 1), 'narrow', round(NARROW_T, 1), 'fig', round(FIG_T, 1), 'stop', round(STOP_T, 1), 'lean', [round(x, 1) for x in LEAN], 'cut', round(CUT_T, 1), flush=True)


def speed(t):
    if t < 3.6:
        return 0.0
    if t < BRAKE_T:
        return 42.0 if t < NARROW_T else 34.0
    return max(0.0, 34.0 * (1 - (t - BRAKE_T) / (STOP_T - BRAKE_T)))


# distance travelled (metres) per frame
DIST = np.cumsum([speed(f / FPS) / 3.6 / FPS for f in range(N + 1)])

# ------------------------------------------------------------------ front camera (road at night)
HOR = 150
FL = 420
CAMH = 1.2
_rows = np.arange(HOR + 1, CH, dtype=np.float32)
ZR = CAMH * FL / (_rows - HOR)
XC = (np.arange(CW, dtype=np.float32) - CW / 2) / FL


def curve_at(t):
    c = 0.0
    if TURN[0] <= t < TURN[1]:
        c = 0.012 * np.sin(np.pi * (t - TURN[0]) / (TURN[1] - TURN[0]))
    if t >= NARROW_T:
        c += 0.004 * np.sin(t * 0.6)
    return c


def front(t, fi):
    d0 = DIST[min(fi, N)]
    cur = curve_at(t)
    narrow = smooth((t - NARROW_T) / 3.0)
    hw = 3.4 - 1.5 * narrow
    zz = ZR[:, None]
    X = XC[None, :] * zz - cur * zz ** 2
    a = np.zeros((CH, CW), np.float32)
    road = np.abs(X) < hw
    g = np.where(road, 0.16, 0.07)
    centre = (np.abs(X) < 0.07) & (((zz + d0) % 8) < 3.5) & (narrow < 0.5)
    edge = (np.abs(np.abs(X) - (hw - 0.15)) < 0.06)
    g = np.where(centre | edge, 0.75, g)
    tex = rng.random(g.shape).astype(np.float32) * 0.03
    light = np.exp(-(X / 3.2) ** 2) * (1.0 / (1 + 0.012 * zz ** 2))
    a[HOR + 1:] = (g + tex) * (0.08 + 1.6 * light)
    im = C.to_pil(np.repeat(a[..., None], 3, 2) * np.array([1.0, .96, .86], np.float32))
    d = ImageDraw.Draw(im)
    def P(xw, yw, z):
        """World (x across, y up, z ahead) → screen, with the same curve as the road surface."""
        sc = FL / z
        return (CW / 2 + (xw + cur * z * z) * sc, HOR + (CAMH - yw) * sc)

    # trees beyond the guardrail, far to near
    for side in (-1, 1):
        k0 = int(d0 // 7)
        for k in range(k0 + 12, k0, -1):
            z = k * 7 - d0
            if z < 1.2:
                continue
            s = FL / z
            px, py = P(side * (hw + 1.8 + (k * 37 % 5) * .3), 0, z)
            lit = int(np.clip(140 / (1 + .02 * z * z), 4, 120))
            h = 7 * s
            d.polygon([(px - 1.4 * s, py - .9 * s), (px, py - h), (px + 1.4 * s, py - .9 * s)],
                      fill=(lit // 3, lit // 3, lit // 4))
            d.rectangle([px - .12 * s, py - 1 * s, px + .12 * s, py], fill=(lit // 2, lit // 2, lit // 3))
    # guardrail right on the road edge: a band along the curve, posts, and reflectors on it
    zs = np.concatenate([np.linspace(1.3, 8, 20), np.linspace(8, 70, 40)])
    for side in (-1, 1):
        xg = side * (hw + 0.35)
        for z0, z1 in zip(zs[:-1], zs[1:]):
            lit = int(np.clip(170 / (1 + .015 * z0 * z0), 6, 160))
            quad = [P(xg, .75, z0), P(xg, .75, z1), P(xg, .5, z1), P(xg, .5, z0)]
            d.polygon(quad, fill=(lit, lit, int(lit * .95)))
        for zp in np.arange(4 - (d0 % 4), 70, 4):  # posts move with the car
            if zp < 1.3:
                continue
            lit = int(np.clip(120 / (1 + .015 * zp * zp), 5, 110))
            (x0, y0), (x1, y1) = P(xg, .75, zp), P(xg, 0, zp)
            d.line([(x0, y0), (x1, y1)], fill=(lit, lit, lit), width=max(1, int(.06 * FL / zp)))
            if zp < 60:
                rx, ry = P(xg, .62, zp)
                r = max(1.5, .07 * FL / zp)
                d.ellipse([rx - r, ry - r, rx + r, ry + r], fill=(255, 150, 40))
    if FIG_T <= t < BRAKE_T + 0.35:  # someone in the road, in the headlights
        z = 24 - (DIST[min(fi, N)] - DIST[int(FIG_T * FPS)]) - 3 * (t - FIG_T)
        z = max(z, 4.0)
        s = FL / z
        px, py = P(0.2, 0, z)
        g = Image.new('RGB', (CW, CH), (0, 0, 0))
        yobi.ghost(g, px, py, 2.1 * s, tilt=-.5, face='full' if z < 16 else 'peek', hair_len=.55,
                   seed=int(z), drips=False)
        gm = np.asarray(g.convert('L')).astype(np.float32)[..., None] / 255
        # the body is a hole in the headlights; the face catches them
        sil = Image.new('RGB', (CW, CH), (255, 255, 255))
        yobi.ghost(sil, px, py, 2.1 * s, tilt=-.5, face='none', hair_len=.55, seed=int(z), drips=False)
        hole = (np.asarray(sil.convert('L')).astype(np.float32)[..., None] < 128)
        im = C.to_pil(to_np(im) * (1 - 0.95 * hole) + gm * 1.2)
    return to_np(im)


# ------------------------------------------------------------------ inside camera (IR, facing back)
def inside_plate():
    im = Image.new('RGB', (CW, CH), (38, 38, 40))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, CW, 70], fill=(20, 20, 22))                          # roof lining
    d.rectangle([150, 40, 570, 150], fill=(8, 8, 10))                       # rear window: night
    d.rectangle([60, 150, 660, 300], fill=(62, 62, 64))                     # rear bench
    return im


PLATE = inside_plate()


def inside(t, fi):
    im = PLATE.copy()
    # the one in the back
    stage = 0
    if t >= NARROW_T + 2.0:
        stage = 1
    if t >= STOP_T:
        stage = 2
    if t >= LEAN[0]:
        stage = 3
    tw = 1 if fi % 31 < 2 else 0
    eyes = []
    if stage == 1:   # behind the passenger seat, barely there
        g = Image.new('RGB', (CW, CH), (0, 0, 0))
        yobi.ghost(g, 540, 520, 480, tilt=-.4, face='peek', hair_len=.5, seed=7, drips=False)
        im = C.to_pil(to_np(im) + to_np(g) * 0.35)
    elif stage == 2:  # sitting up, right behind the driver
        eyes, _ = yobi.ghost(im, 205, 560, 560, tilt=-.6 + .8 * tw, face='peek', hair_len=.55, seed=8, drips=False)
    elif stage == 3:  # leaning forward to the driver's ear, in jerks
        p = smooth((t - LEAN[0]) / (LEAN[1] - LEAN[0]))
        p = np.floor(p * 6) / 6
        eyes, _ = yobi.ghost(im, 400, 600, 500, tilt=-.5 + .6 * tw, bow=.75 * p, face='full',
                             hair_len=.6, seed=9, drips=False)
    d = ImageDraw.Draw(im)
    # front seats + driver (right-hand drive: driver is on the left of a rear-facing camera)
    d.rounded_rectangle([40, 160, 300, CH + 40], 30, fill=(28, 28, 30))      # driver's seat back
    d.rounded_rectangle([430, 170, 680, CH + 40], 30, fill=(30, 30, 32))     # passenger seat (empty)
    d.rounded_rectangle([110, 120, 230, 200], 24, fill=(30, 30, 32))         # headrest
    d.rounded_rectangle([500, 130, 610, 205], 24, fill=(32, 32, 34))
    hx = 170 + (4 * np.sin(t * 0.8) if t < BRAKE_T else 0)
    d.polygon([(40, CH), (70, 300), (120, 270), (230, 270), (280, 300), (300, CH)], fill=(70, 70, 72))   # driver
    d.ellipse([hx - 55, 150, hx + 55, 290], fill=(150, 150, 150))           # face in IR
    d.chord([hx - 58, 140, hx + 58, 250], 180, 360, fill=(30, 30, 30))       # hair
    for ex in (hx - 20, hx + 20):
        d.ellipse([ex - 11, 208, ex + 11, 226], fill=(95, 95, 95))          # eye sockets in IR
        d.ellipse([ex - 4, 214, ex + 4, 220], fill=(240, 240, 240))         # IR eyeshine
    d.line([(hx - 30, 200), (hx - 10, 198)], fill=(60, 60, 60), width=4)
    d.line([(hx + 10, 198), (hx + 30, 200)], fill=(60, 60, 60), width=4)
    d.polygon([(hx - 6, 232), (hx + 6, 232), (hx, 248)], fill=(115, 115, 115))   # nose shadow
    d.line([(hx - 16, 262), (hx + 16, 262)], fill=(90, 90, 90), width=3)
    a = to_np(im.filter(ImageFilter.GaussianBlur(1.2)))
    lum = a @ np.array([.3, .59, .11], np.float32)
    out = np.repeat(lum[..., None], 3, 2)
    for (x, y) in eyes:
        out += np.exp(-(((np.arange(CW)[None, :] - x) ** 2 + (np.arange(CH)[:, None] - y) ** 2) / 18.0))[..., None] * .7
    return out


def digital(a, fi, iso):
    r = np.random.default_rng(fi * 7 + a.shape[0])
    h, w = a.shape[:2]
    nz = r.normal(0, iso, (h // 3, w // 3, 1)).astype(np.float32).repeat(3, 0).repeat(3, 1)
    a = np.clip(a + nz[:h, :w], 0, 1)
    small = a[:h // 8 * 8, :w // 8 * 8].reshape(h // 8, 8, w // 8, 8, 3).mean((1, 3))
    a[:h // 8 * 8, :w // 8 * 8] = a[:h // 8 * 8, :w // 8 * 8] * 0.75 + small.repeat(8, 0).repeat(8, 1) * 0.25
    return a


def osd_line(d, x, y, t, cam):
    s = int(max(0, t - 3.6)) + 33
    d.text((x, y), f"2026/11/28 02:{14 + s // 60:02d}:{s % 60:02d}", font=F(PIX, 22), fill=(240, 240, 240))
    if cam == 'F':
        d.text((x + 330, y), f"{int(speed(t)):3d}km/h", font=F(PIX, 22), fill=(240, 240, 240))
        d.text((x + 480, y), "GPS ●", font=F(PIX, 22), fill=(120, 255, 120))


def caption(d, t):
    for (a, b, who, cap, _) in EV:
        if a <= t < b + 0.4:
            label = "［ナビ］" if who == 'n' else "［運転手］"
            lines = C.wrap_ja(label + cap, 17)
            for k, line in enumerate(lines[:3]):
                text_c(d, 990 + k * 54, line, F(GOTH, 40), (255, 255, 255) if who == 'n' else (255, 225, 160),
                       stroke=3, sfill=(0, 0, 0))
    if BRAKE_T - 0.4 <= t < BRAKE_T + 0.8:
        text_c(d, 990, "［運転手］うわっ！", F(GOTH, 40), (255, 225, 160), stroke=3, sfill=(0, 0, 0))


def frame(fi):
    t = fi / FPS
    if t < 3.6:
        im = Image.new('RGB', (W, H), (0, 0, 0))
        d = ImageDraw.Draw(im)
        a = int(235 * smooth(t / 0.4) * (1 - smooth((t - 3.2) / 0.4)))
        c = (a, a, a)
        text_c(d, 470, "ホラー再生中", F(GOTH, 36), c)
        text_c(d, 530, "深夜のナビ", F(GOTH, 72), c)
        text_c(d, 680, "ドライブレコーダー映像", F(GOTH, 34), c)
        text_c(d, 730, "提供：不明", F(GOTH, 34), c)
        text_c(d, 950, "※イヤホン推奨・音量注意", F(GOTH, 30), c)
        return to_np(im)
    full = np.zeros((H, W, 3), np.float32) + 0.03
    if t < CUT_T:
        shake = int(10 * np.sin(t * 60) * np.exp(-(t - BRAKE_T) * 3)) if t > BRAKE_T else 0
        fr = digital(front(t, fi), fi, 0.03)
        fr = np.roll(fr, shake, 0)
        ins = digital(inside(t, fi), fi + 1, 0.05)
        full[FY:FY + CH] = fr
        full[IY:IY + CH] = ins
        if FIG_T + 1.2 <= t < BRAKE_T + 0.35 and fi % 2 == 0:  # the front camera glitches as it gets close
            full[FY:FY + CH] = np.roll(full[FY:FY + CH], int(rng.integers(-30, 30)), 1)
        im = C.to_pil(full)
        d = ImageDraw.Draw(im)
        d.text((14, FY - 34), "● FRONT", font=F(PIX, 24), fill=(230, 60, 60))
        d.text((14, IY - 34), "● INSIDE (IR)", font=F(PIX, 24), fill=(230, 60, 60))
        osd_line(d, 14, FY + CH - 30, t, 'F')
        osd_line(d, 14, IY + CH - 30, t, 'I')
        caption(d, t)
        out = to_np(im)
        if CUT_T - 0.6 <= t:  # both cameras tear apart
            out = C.vhs(out, fi, 0.9, noise=0.15, band=False)
        return out
    im = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    lt = t - CUT_T
    if lt > 0.6:
        text_c(d, 540, "録画を停止しました", F(GOTH, 40), (220, 220, 220))
    if lt > 2.0:
        a = int(220 * smooth((lt - 2.0) / 0.6))
        text_c(d, 680, "車両は、ダム湖のほとりで", F(GOTH, 38), (a, a, a))
        text_c(d, 735, "発見された。", F(GOTH, 38), (a, a, a))
    return to_np(im)


# ------------------------------------------------------------------ audio
M = Mixer(DUR)
n = int((CUT_T - 3.6) * SR)
tt = T(n)
spd = np.array([speed(3.6 + k / 100) for k in range(int(n / SR * 100) + 2)], np.float32)
spd = np.interp(np.arange(n) / SR * 100, np.arange(len(spd)), spd)
rpm = 28 + spd * 0.9
engine = np.sin(PI2 * np.cumsum(rpm) / SR) * 0.5 + np.sin(PI2 * np.cumsum(rpm * 2) / SR) * 0.25
road = band(n, 80, 1200) * (0.2 + spd / 42)
M.add(3.6, (engine * 0.05 + road * 0.03) * env(n, 0.5, 0.05))
chime = np.zeros(ns(0.5), np.float32)
for k, f in enumerate((1047, 1319)):
    nn = ns(0.25)
    chime[ns(k * .14):ns(k * .14) + nn] += np.sin(PI2 * f * T(nn)) * dec(nn, 0.08)
for (a, b, who, cap, clip) in EV:
    if who == 'n' and a < CUT_T - 3:
        M.add(a - 0.45, chime, 0.12)
    M.add(a, clip, 0.6 if who == 'n' else 0.5, pan=0.15 if who == 'n' else -0.1)
tick = band(ns(0.03), 1500, 5000) * dec(ns(0.03), 0.006)
for k in range(10):  # indicator
    M.add(EV[1][1] + 0.3 + k * 0.42, tick, 0.12 if k % 2 == 0 else 0.08)
M.add(BRAKE_T - 0.4, c_uwa, 0.55)
n = ns(1.3)
sq = band(n, 1800, 4000) * (0.6 + 0.4 * np.sin(PI2 * 33 * T(n))) * env(n, 0.05, 0.3)
M.add(BRAKE_T, sq, 0.18)
M.add(BRAKE_T + 0.1, boom(0.8, 70, 40, 0.15, 0.35))
n = int((CUT_T - STOP_T) * SR)
tt = T(n)
M.add(STOP_T, (np.sin(PI2 * 41 * tt) + .7 * np.sin(PI2 * 43.1 * tt) + .3 * band(n, 60, 250)) * np.linspace(.02, .13, n)
      * env(n, .5, .05))
nn = ns(2.0)
gur = band(nn, 150, 1200) * (0.5 + 0.5 * np.sin(PI2 * 7 * T(nn))) * np.sin(np.linspace(0, np.pi, nn)) ** 2
M.add(LEAN[0] + 0.5, gur, 0.08, pan=-0.6)
crack = np.zeros(ns(0.1), np.float32)
for k in range(6):
    i = ns(rng.uniform(0, 0.08))
    cc = band(ns(0.006), 1500, 7000) * dec(ns(0.006), 0.0015)
    crack[i:i + len(cc)] += cc
f = int(STOP_T * FPS)
while f / FPS < CUT_T:
    if f % 31 == 0:
        M.add(f / FPS, crack, 0.2, pan=-0.4)
    f += 1
M.add(CUT_T - 0.6, C.glitch_sig(0.6, 0.35))
nn = ns(0.3)
M.add(CUT_T + 0.6, np.sin(PI2 * 880 * T(nn)) * env(nn, .01, .1) * 0.15)   # recorder beep
wav = M.write(os.path.join(OUT, 'navi_audio.wav'))

C.render(frame, N, wav, os.path.join(OUT, 'navi.mp4'), loudness_boost_db=5)
