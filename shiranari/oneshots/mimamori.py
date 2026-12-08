#!/usr/bin/env python3
"""ホラー再生中 単発「留守中の見守りカメラ」 (≈50s, vertical).

A home-camera app on the owner's phone, 2:14 AM, nobody home. Someone is humming
in the living room. The owner talks through the camera; the woman in the wet
white dress turns her head, and then she is under the lens.

usage: python3 oneshots/mimamori.py [outdir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib import yurei  # noqa: E402
from lib.common import (F, FPS, GOTH, H, PI2, PIX, SR, W, Image, ImageDraw, ImageFilter,  # noqa: E402,F401
                        Mixer, T, band, band_sig, boom, dec, env, ns, smooth, text_c, to_np, tts)
import numpy as np  # noqa: E402

OUT = C.outdir(sys.argv)
rng = C.set_seed(1214)

SW, SH = 1440, 810            # scene rendered at 2x, shown at 720x405 (zoom crops into it)
FW, FH = 720, 405
FEED_Y = 190

# ------------------------------------------------------------------ timeline
NOTIF = (3.5, 5.6)
HUM = (6.0, 28.0)
DOOR = (9.0, 13.0)
HAND = 13.4
PERSON_EVT = 15.0
DROP1 = 16.6                  # → standing in the room, back to camera
ZOOM_IN = (21.0, 22.2)
TALK = 24.4
TURN = (29.0, 33.0)
ZOOM_OUT = (33.4, 34.0)
DROP2 = 34.6                  # → gone; a puddle and footprints
DROP3 = 36.4                  # → right under the lens
UNSTABLE = (36.6, 39.4)
OFFLINE = 39.4
CAMDOT = 41.2
FADE = 42.6
END_T = 49.0
DUR = END_T
N = int(DUR * FPS)

# ------------------------------------------------------------------ the room (IR, camera high in a corner)
def room_plate(door_open):
    im = Image.new('L', (SW, SH), 0)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, SW, 470], fill=58)                                        # back wall
    d.polygon([(0, 470), (SW, 430), (SW, SH), (0, SH)], fill=92)                 # floor
    for k in range(1, 14):                                                       # planks
        x = k * SW / 13
        d.line([(x * 0.8 + 140, 460), (x * 1.6 - 600, SH)], fill=80, width=2)
    # window + curtains (streetlight glowing through)
    d.rectangle([330, 90, 760, 420], fill=40)
    for k in range(14):
        x = 330 + k * 31
        v = 100 + int(25 * np.sin(k * 1.7))
        d.rectangle([x, 80, x + 30, 430], fill=v)
    # hallway door on the right
    d.rectangle([1080, 150, 1260, 470], fill=12)                                 # dark hallway
    w = int(180 * (1 - door_open))
    if w > 4:
        d.rectangle([1080, 150, 1080 + w, 470], fill=70)
        d.ellipse([1080 + w - 24, 300, 1080 + w - 12, 312], fill=120)
    d.rectangle([1072, 140, 1268, 150], fill=50)
    d.rectangle([1072, 150, 1080, 470], fill=50)
    d.rectangle([1260, 150, 1268, 470], fill=50)
    # TV on a low stand (right), sofa (left foreground), low table
    d.rectangle([860, 300, 1040, 400], fill=10)
    d.rectangle([840, 400, 1060, 450], fill=45)
    d.polygon([(0, 560), (420, 540), (470, 810), (0, 810)], fill=48)            # sofa seat
    d.polygon([(0, 470), (390, 455), (420, 560), (0, 580)], fill=38)            # sofa back
    d.polygon([(560, 600), (900, 590), (930, 690), (540, 700)], fill=70)        # table
    a = np.asarray(im).astype(np.float32) / 255
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    ir = np.clip(1.25 - 0.7 * ((xx - SW * 0.45) ** 2 / SW ** 2 + (yy - SH * 1.1) ** 2 / (SH * 1.4) ** 2) ** 0.5, 0.35, 1.3)
    glow = np.exp(-(((xx - 540) / 170) ** 2 + ((yy - 230) / 140) ** 2)) * 0.12  # street light behind the curtain
    return np.clip(a * ir + glow, 0, 1)


_rooms = {}


def room(door_open):
    k = round(door_open * 20) / 20
    if k not in _rooms:
        _rooms[k] = room_plate(k)
    return _rooms[k]


def puddle(a):
    yy, xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
    m = np.exp(-(((xx - 640) / 110) ** 2 + ((yy - 548) / 22) ** 2) ** 1.5)
    out = a * (1 - 0.5 * m[..., None]) + m[..., None] * 0.05
    for k, (x, y) in enumerate([(690, 585), (650, 625), (710, 668), (670, 715), (735, 762)]):  # wet steps → camera
        f = np.exp(-(((xx - x) / 20) ** 2 + ((yy - y) / 9) ** 2))
        out = out * (1 - 0.45 * f[..., None])
    return out


# ------------------------------------------------------------------ figures (cached renders)
_fig = {}


def figure(key, **kw):
    if key not in _fig:
        _fig[key] = yurei.render(**kw)
    return _fig[key]


def hand_on_door(a, t):
    """Four pale fingers curling round the door frame."""
    p = smooth((t - HAND) / 1.2)
    if p <= 0:
        return a
    im = Image.new('L', (SW, SH), 0)
    d = ImageDraw.Draw(im)
    for k in range(4):
        y = 250 + k * 15
        d.line([(1082, y), (1082 - 34 * p - k * 2, y + 6)], fill=200, width=8)
    im = im.filter(ImageFilter.GaussianBlur(2.5))
    m = np.asarray(im).astype(np.float32)[..., None] / 255
    return a * (1 - m) + 0.62 * m


def scene(t, fi):
    door = smooth((t - DOOR[0]) / (DOOR[1] - DOOR[0]))
    a = np.repeat(room(door)[..., None], 3, 2)
    if t < DROP1:
        a = hand_on_door(a, t)
    elif t < DROP2:
        if TURN[0] <= t:  # the head turns in small steps
            step = int(np.clip((t - TURN[0]) / (TURN[1] - TURN[0]), 0, 1) * 5)
            L, A, eyes = figure(('turn', step), h=470, view='turn' if step < 5 else 'front', turn=step / 5,
                                tilt=-.45 + .06 * step, seed=5)
        else:
            L, A, eyes = figure('back', h=470, view='back', tilt=-.4, seed=5)
        a = yurei.composite(a, L, A, 640, 555, light=1.05)
        a = puddle(a) if t > DROP1 + 3 else a
    elif t < DROP3:
        a = puddle(a)
    else:  # right under the lens, looking up: only head and shoulders fit
        L, A, eyes = figure('close', h=1300, view='front', tilt=.08, seed=6)
        a = puddle(a)
        top = L[:int(L.shape[0] * 0.33)]                       # head and shoulders only, blown up
        topa = A[:int(A.shape[0] * 0.33)]
        k = 2.6
        size = (int(top.shape[1] * k), int(top.shape[0] * k))
        Lb = np.asarray(Image.fromarray((top * 255).astype(np.uint8)).resize(size, Image.BICUBIC)).astype(np.float32) / 255
        Ab = np.asarray(Image.fromarray((topa * 255).astype(np.uint8)).resize(size, Image.BICUBIC)).astype(np.float32) / 255
        jitter = int(6 * np.sin(t * 13))
        a = yurei.composite(a, Lb, Ab, SW * 0.5 + jitter, Lb.shape[0] - 120, light=1.3)
    return a


def ir_look(a, fi, zoom):
    """Downscale/crop the 2x scene to the 720x405 feed and give it a cheap IR camera's look."""
    lum = a.mean(-1)
    cx, cy = 640, 300
    cw, ch = SW / zoom, SH / zoom
    x0 = int(np.clip(cx - cw / 2, 0, SW - cw))
    y0 = int(np.clip(cy - ch / 2, 0, SH - ch))
    crop = lum[y0:y0 + int(ch), x0:x0 + int(cw)]
    im = Image.fromarray((np.clip(crop, 0, 1) * 255).astype(np.uint8)).resize((FW, FH), Image.BILINEAR)
    im = im.filter(ImageFilter.GaussianBlur(float(0.6 + 0.4 * (zoom > 1.2))))
    f = np.asarray(im).astype(np.float32) / 255
    r = np.random.default_rng(fi)
    f = f + r.normal(0, 0.045, ((FH + 1) // 2, FW // 2)).astype(np.float32).repeat(2, 0).repeat(2, 1)[:FH, :FW]
    small = f[:FH // 9 * 9, :FW // 8 * 8].reshape(FH // 9, 9, FW // 8, 8).mean((1, 3))
    f[:FH // 9 * 9, :FW // 8 * 8] = f[:FH // 9 * 9, :FW // 8 * 8] * 0.8 + small.repeat(9, 0).repeat(8, 1) * 0.2
    yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
    f *= np.clip(1 - 0.5 * (((xx - FW / 2) / FW) ** 2 + ((yy - FH / 2) / FH) ** 2) * 2, 0.4, 1)
    return np.clip(f, 0, 1)


def zoom_at(t):
    z = 1 + 0.75 * smooth((t - ZOOM_IN[0]) / (ZOOM_IN[1] - ZOOM_IN[0]))
    z -= 0.75 * smooth((t - ZOOM_OUT[0]) / (ZOOM_OUT[1] - ZOOM_OUT[0]))
    return z


_last = {}


def feed(t, fi):
    # connection stutter: repeat old frames
    if UNSTABLE[0] <= t < UNSTABLE[1] and (fi // 3) % 3 != 0 and 'f' in _last:
        return _last['f']
    if (DROP1 - 0.3 <= t < DROP1) or (DROP2 - 0.25 <= t < DROP2) or (DROP3 - 0.25 <= t < DROP3):
        if 'f' in _last:  # frozen just before something changes
            return _last['f']
    f = ir_look(scene(t, fi), fi, zoom_at(t))
    _last['f'] = f
    return f


# ------------------------------------------------------------------ the phone app
EVENTS = [(0.0, "02:14", "動きを検知しました"), (7.0, "02:14", "音を検知しました"),
          (PERSON_EVT, "02:15", "人物を検知しました"), (DROP3, "02:16", "人物を検知しました")]


def app(t, fi):
    im = Image.new('RGB', (W, H), (16, 17, 22))
    d = ImageDraw.Draw(im)
    d.text((30, 26), "2:14", font=F(GOTH, 30), fill=(255, 255, 255))
    d.rectangle([W - 90, 32, W - 44, 54], outline=(255, 255, 255), width=2)
    d.rectangle([W - 86, 36, W - 70, 50], fill=(255, 255, 255))
    d.line([(44, 112), (30, 126), (44, 140)], fill=(255, 255, 255), width=4)
    d.text((66, 100), "自宅リビング", font=F(GOTH, 38), fill=(255, 255, 255))
    if t < OFFLINE:
        d.ellipse([W - 150, 116, W - 136, 130], fill=(240, 50, 50))
        d.text((W - 128, 106), "LIVE", font=F(GOTH, 28), fill=(240, 240, 240))
    # controls
    labels = ["話す", "録画", "撮影", "全画面"]
    for k, lab in enumerate(labels):
        cx = 110 + k * 167
        active = (k == 0 and TALK <= t < TALK + 4.0)
        d.ellipse([cx - 46, 640, cx + 46, 732], fill=(200, 40, 40) if active else (40, 42, 52))
        if k == 0:  # microphone glyph
            d.rounded_rectangle([cx - 10, 662, cx + 10, 696], 10, fill=(240, 240, 245))
            d.arc([cx - 20, 672, cx + 20, 712], 0, 180, fill=(240, 240, 245), width=4)
            d.line([(cx, 712), (cx, 722)], fill=(240, 240, 245), width=4)
        elif k == 1:
            d.ellipse([cx - 16, 670, cx + 16, 702], fill=(240, 60, 60))
        elif k == 2:
            d.rounded_rectangle([cx - 22, 668, cx + 22, 704], 6, outline=(240, 240, 245), width=4)
            d.ellipse([cx - 9, 677, cx + 9, 695], outline=(240, 240, 245), width=4)
        else:
            for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                d.line([(cx + sx * 20, 686 + sy * 16), (cx + sx * 10, 686 + sy * 16)], fill=(240, 240, 245), width=4)
                d.line([(cx + sx * 20, 686 + sy * 16), (cx + sx * 20, 686 + sy * 6)], fill=(240, 240, 245), width=4)
        txt = "通話中" if active else lab
        d.text((cx - 13 * len(txt), 744), txt, font=F(GOTH, 26), fill=(255, 120, 120) if active else (200, 200, 210))
    # event timeline
    d.text((28, 820), "今日", font=F(GOTH, 30), fill=(170, 170, 185))
    shown = [e for e in EVENTS if t >= e[0] + 3.5 or e[0] == 0.0]
    for k, (et, hm, msg) in enumerate(reversed(shown)):
        y = 870 + k * 96
        slide = smooth((t - et - 3.5) / 0.4) if et > 0 else 1
        x = 28 + int(400 * (1 - slide))
        d.rounded_rectangle([x, y, W - 28, y + 82], 14, fill=(30, 32, 40))
        d.rectangle([x + 14, y + 12, x + 114, y + 70], fill=(70, 72, 80))
        d.text((x + 132, y + 10), hm, font=F(GOTH, 26), fill=(170, 170, 185))
        d.text((x + 132, y + 42), msg, font=F(GOTH, 30),
               fill=(255, 110, 110) if '人物' in msg else (235, 235, 240))
    # captions (owner's voice through the camera speaker / sounds)
    for (a, b, cap) in CAPS:
        if a <= t < b:
            text_c(d, 1200, cap, F(GOTH, 34), (255, 255, 255), stroke=3, sfill=(0, 0, 0))
    out = to_np(im)
    # the feed
    if t < OFFLINE:
        f = feed(t, fi)
        out[FEED_Y:FEED_Y + FH] = f[..., None]
        fim = C.to_pil(out)
        fd = ImageDraw.Draw(fim)
        s = int(t)
        fd.text((14, FEED_Y + 10), f"2026-12-11  02:{14 + s // 60:02d}:{s % 60:02d}", font=F(PIX, 22),
                fill=(240, 240, 240))
        z = zoom_at(t)
        if z > 1.05:
            fd.text((FW - 90, FEED_Y + 10), f"{z:.1f}x", font=F(PIX, 22), fill=(240, 240, 240))
        if UNSTABLE[0] <= t:
            fd.rounded_rectangle([W / 2 - 170, FEED_Y + FH - 60, W / 2 + 170, FEED_Y + FH - 16], 12, fill=(0, 0, 0))
            text_c(fd, FEED_Y + FH - 54, "接続が不安定です", F(GOTH, 28), (255, 255, 255))
        out = to_np(fim)
    else:
        fim = C.to_pil(out)
        fd = ImageDraw.Draw(fim)
        fd.rectangle([0, FEED_Y, W, FEED_Y + FH], fill=(40, 42, 48))
        text_c(fd, FEED_Y + 150, "カメラがオフラインです", F(GOTH, 34), (220, 220, 225))
        text_c(fd, FEED_Y + 210, "電源とネットワークを確認してください", F(GOTH, 24), (150, 150, 160))
        if t >= CAMDOT:  # the phone's own camera turns on
            fd.ellipse([W - 34, 18, W - 18, 34], fill=(60, 230, 90))
        out = to_np(fim)
    # notification banner at the very start
    if NOTIF[0] <= t < NOTIF[1]:
        p = smooth((t - NOTIF[0]) / 0.3) * (1 - smooth((t - NOTIF[1] + 0.3) / 0.3))
        nim = C.to_pil(out)
        nd = ImageDraw.Draw(nim)
        y = -160 + 200 * p
        nd.rounded_rectangle([20, y, W - 20, y + 140], 26, fill=(236, 236, 240))
        nd.rounded_rectangle([40, y + 28, 120, y + 108], 18, fill=(40, 120, 220))
        nd.ellipse([62, y + 50, 98, y + 86], outline=(255, 255, 255), width=5)
        nd.text((140, y + 24), "見守りカメラ", font=F(GOTH, 28), fill=(40, 40, 40))
        nd.text((140, y + 66), "自宅リビング：動きを検知しました", font=F(GOTH, 30), fill=(20, 20, 20))
        out = to_np(nim)
    return out


# ------------------------------------------------------------------ voices
print('tts...', flush=True)
owner = band_sig(tts("…だれですか。警察、呼びますよ。", 0, 1.0), 300, 3800)
owner = np.tanh(owner * 2.0)
whisper = C.whisperize(tts("いま、いくね。", 2, 0.75))
CAPS = [(TALK, TALK + len(owner) / SR + 0.4, "［あなた］…誰ですか。警察 呼びますよ。"),
        (UNSTABLE[0] + 1.0, UNSTABLE[0] + 1.0 + len(whisper) / SR + 0.6, "いま、いくね。")]


SKIP = 3.5          # no title card: the video opens on the notification


def frame(fi):
    t = fi / FPS + SKIP
    if t < FADE:
        return app(t, fi)
    a = app(FADE - 0.01, fi) * (1 - smooth((t - FADE) / 0.8))
    im = C.to_pil(a)
    d = ImageDraw.Draw(im)
    if t > FADE + 1.4:
        c = int(220 * smooth((t - FADE - 1.4) / 0.6))
        text_c(d, 600, "この映像は、持ち主の", F(GOTH, 40), (c, c, c))
        text_c(d, 660, "スマートフォンに残されていた。", F(GOTH, 40), (c, c, c))
    return to_np(im)


# ------------------------------------------------------------------ audio (camera mic + score), in story time
M = Mixer(END_T)
r = np.random.default_rng(4)


def seg(t0, t1):
    return int((t1 - t0) * SR)


# room tone + a sub-bass you feel more than hear, from the first second
n = seg(NOTIF[0], OFFLINE)
tt = T(n)
M.add(NOTIF[0], band(n, 1500, 8000) * 0.006 + band(n, 50, 300) * 0.01)
rumble = (np.sin(PI2 * 31 * tt) + 0.8 * np.sin(PI2 * 33.7 * tt)) * (0.6 + 0.4 * np.sin(PI2 * 0.09 * tt))
M.add(NOTIF[0], rumble * np.linspace(0.04, 0.09, n) * env(n, 2.0, 0.01))
ding = np.sin(PI2 * 1175 * T(ns(0.3))) * dec(ns(0.3), 0.1)
M.add(NOTIF[0], ding, 0.18)


def voice_hum(dur, seed, base=1.0, drift=0.06):
    """A woman humming a lullaby that keeps going flat: jittery pitch, nasal 'mm', breaths,
    phrases that stop half-way."""
    rr = np.random.default_rng(seed)
    notes = [(392, .9), (440, .9), (392, .6), (330, 1.3), (294, .9), (330, .9), (392, 1.7),
             (440, .9), (392, .9), (330, .6), (294, 1.3), (262, 2.2)]
    out = np.zeros(ns(dur), np.float32)
    t0, phrase = 0.0, 0
    harm = np.arange(1, 14)
    while t0 < dur - 1:
        cut = rr.integers(5, len(notes) + 1) if phrase % 2 else len(notes)   # sometimes she just stops
        for f, l in notes[:cut]:
            nn = ns(l * rr.uniform(0.95, 1.25))
            i = ns(t0)
            if i + nn > len(out):
                break
            tt_ = T(nn)
            flat = 1 - drift * (t0 / dur)                                      # goes flatter and flatter
            jit = 1 + 0.012 * np.cumsum(rr.normal(0, 1, nn)) / np.sqrt(np.arange(1, nn + 1)) \
                + 0.01 * np.sin(PI2 * 4.6 * tt_)
            ph = np.cumsum(f * base * flat * jit) / SR
            fr = harm * f * base * flat
            g = np.exp(-((fr - 260) / 170) ** 2) + 0.35 * np.exp(-((fr - 2500) / 450) ** 2) + 0.05
            s_ = sum(g[k] * np.sin(PI2 * ph * harm[k]) for k in range(len(harm)))
            shimmer = 1 + 0.15 * band(nn, 2, 12)
            out[i:i + nn] += s_ * env(nn, 0.15, 0.25) * shimmer
            t0 += nn / SR
        if i + ns(0.8) < len(out):  # a breath before the next phrase
            nb = ns(0.7)
            out[ns(t0) + ns(.2):ns(t0) + ns(.2) + nb] += band(nb, 500, 4000)[:len(out) - ns(t0) - ns(.2)] * \
                np.sin(np.linspace(0, np.pi, nb))[:len(out) - ns(t0) - ns(.2)] ** 2 * 0.25
        t0 += rr.uniform(1.4, 2.6)
        phrase += 1
    return out / (np.abs(out).max() + 1e-9)


hum_len = TALK + 3.6 - HUM[0]                                    # it stops the moment you speak
h1 = voice_hum(hum_len, 1)
h2 = voice_hum(hum_len, 1, base=0.5 * 1.01)                      # someone else, an octave down, a beat behind
mix = np.zeros(len(h1) + ns(0.35), np.float32)
mix[:len(h1)] += h1
mix[ns(0.35):ns(0.35) + len(h2)] += h2 * 0.55
mic = np.tanh(band_sig(mix, 200, 3600) * 1.6)
mic = C.room(mic, 150, 4000, 0.4, 0.09)[:len(mic)] * 0.6 + mic * 0.4
fadein = np.clip(np.arange(len(mic)) / SR / 6.0, 0, 1)
mic[-ns(0.06):] *= np.linspace(1, 0, ns(0.06))                    # cut, not faded
M.add(HUM[0], mic / np.abs(mic).max() * fadein, 0.24, pan=0.25)

# the door
nn = ns(3.8)
creak = np.sin(PI2 * np.cumsum(90 + 40 * np.sin(PI2 * 0.7 * T(nn)) + 30 * band(nn, 1, 8)) / SR)
M.add(DOOR[0], band_sig(np.tanh(creak * 3), 200, 3000) * env(nn, .3, .5) * 0.07)

# glass: two close high tones rubbing against each other once a "person" is detected
n = seg(PERSON_EVT, TALK + 3.6)
tt = T(n)
glass = sum(np.sin(PI2 * f * tt + k) for k, f in enumerate((1976, 2093, 2217))) * (0.6 + 0.4 * np.sin(PI2 * 0.31 * tt))
glass[-ns(0.06):] *= np.linspace(1, 0, ns(0.06))
M.add(PERSON_EVT, glass * np.linspace(0, 0.012, n), pan=-0.3)

# a reversed swell sucks the air out right before she is standing there
nn = ns(1.6)
swell = band(nn, 300, 8000) * np.linspace(0, 1, nn) ** 3
M.add(DROP1 - 1.6, swell, 0.12)
M.add(DROP1, boom(1.6, 55, 30, 0.6, 0.45))

# a low cluster grows under her while she stands there
n = seg(DROP1, TALK + 3.6)
tt = T(n)
cl = sum(band_sig(2 * ((f * tt) % 1) - 1, 20, 320) for f in (55.0, 58.3, 61.7))
cl[-ns(0.06):] *= np.linspace(1, 0, ns(0.06))
M.add(DROP1, cl / np.abs(cl).max() * np.linspace(0.01, 0.07, n))

# drips
pl = lambda f: np.sin(PI2 * f * T(ns(0.12))) * dec(ns(0.12), 0.02)  # noqa: E731
tt_ = DROP1 + 0.5
while tt_ < DROP3:
    M.add(tt_, pl(r.uniform(1800, 2600)), 0.05)
    tt_ += r.uniform(0.6, 1.4)
for x in (DROP1, DROP2, DROP3):
    M.add(x, C.glitch_sig(0.12, 0.12))
M.add(PERSON_EVT + 3.5, ding, 0.12)

# you speak — and everything stops
M.add(TALK, owner, 0.5)
M.add(TALK + len(owner) / SR, band(ns(0.4), 300, 3000) * env(ns(0.4), .01, .1) * 0.03)

# the head turns: joint cracks, a slow breath in, a cluster rising in pitch
crack = np.zeros(ns(0.1), np.float32)
for k in range(6):
    i = ns(r.uniform(0, 0.08))
    cc = band(ns(0.006), 1500, 7000) * dec(ns(0.006), 0.0015)
    crack[i:i + len(cc)] += cc
for k in range(5):
    M.add(TURN[0] + k * (TURN[1] - TURN[0]) / 5, crack, 0.25)
n = seg(TURN[0], DROP2)
tt = T(n)
rise = sum(np.sin(PI2 * np.cumsum(f * (1 + 0.6 * tt / tt[-1])) / SR) for f in (220, 233, 247))
rise[-ns(0.05):] *= np.linspace(1, 0, ns(0.05))
M.add(TURN[0], rise * np.linspace(0, 0.03, n))
nb = ns(2.5)
M.add(TURN[0] + 0.5, band(nb, 200, 2500) * np.sin(np.linspace(0, np.pi, nb)) ** 2 * 0.05, pan=0.2)

# she is under the lens: a dissonant hit, then the stutter and the whisper
n = ns(2.6)
tt = T(n)
hit = sum(band_sig(2 * ((f * tt) % 1) - 1, 40, 4000) for f in (110, 116.5, 155.6, 233))
hit = np.tanh(hit * 1.5) * dec(n, 0.9)
M.add(DROP3, hit / np.abs(hit).max(), 0.35)
M.add(DROP3, boom(1.6, 60, 28, 0.6, 0.6))
M.add(DROP3, band(ns(0.4), 200, 9000) * dec(ns(0.4), 0.08), 0.25)
nn = ns(2.0)
gur = band(nn, 150, 1200) * (0.5 + 0.5 * np.sin(PI2 * 7 * T(nn))) * np.sin(np.linspace(0, np.pi, nn)) ** 2
M.add(DROP3 + 0.1, gur, 0.1)
M.add(UNSTABLE[0] + 1.0, whisper, 0.55, pan=0.5)
for k in range(8):
    M.add(UNSTABLE[0] + k * 0.35, C.glitch_sig(0.08, 0.07))
M.A[ns(OFFLINE):] *= 0.0                                         # offline: dead silence
nn = ns(0.04)
M.add(CAMDOT, band(nn, 1000, 6000) * dec(nn, 0.01), 0.2)          # a tiny click: the phone's camera

M.A = M.A[ns(SKIP):]
M.n = len(M.A)
wav = M.write(os.path.join(OUT, 'mimamori_audio.wav'))
N = int((END_T - SKIP) * FPS)
C.render(frame, N, wav, os.path.join(OUT, 'mimamori.mp4'), loudness_boost_db=6)
