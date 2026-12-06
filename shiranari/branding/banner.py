#!/usr/bin/env python3
"""YouTube channel art: banner (2560x1440) and profile picture (800x800).

Everything that must be read sits inside YouTube's safe area (1546x423,
centred); the rest is atmosphere that only wide screens show.
Also writes previews of how the banner crops on phone / desktop.

usage: python3 branding/banner.py [outdir] [name] [tagline]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib import ghost as yobi  # noqa: E402
from lib.common import F, GOTH, PIX, Image, ImageDraw, ImageFilter  # noqa: E402
import numpy as np  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'out')
NAME = sys.argv[2] if len(sys.argv) > 2 else "ホラー再生中"
TAG = sys.argv[3] if len(sys.argv) > 3 else "深夜に見つかった映像を、再生しています。"
os.makedirs(OUT, exist_ok=True)
BW, BH = 2560, 1440
SAFE = (BW // 2 - 773, BH // 2 - 211, BW // 2 + 773, BH // 2 + 211)
DESK = (0, BH // 2 - 211, BW, BH // 2 + 211)   # what desktop shows (full width, safe height)
rng = np.random.default_rng(3)


def banner():
    yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
    a = np.zeros((BH, BW, 3), np.float32) + np.array([.02, .025, .04], np.float32)
    # a band of VHS blue behind the name, fading out to black at the sides
    band = np.exp(-((xx - BW / 2) / 900) ** 2) * np.exp(-((yy - BH / 2) / 260) ** 2)
    a += band[..., None] * np.array([15, 41, 178], np.float32) / 255 * 1.1
    im = C.to_pil(a)
    # far right, only on wide screens: a pale face behind wet hair
    face = Image.new('RGB', (BW, BH), (0, 0, 0))
    yobi.paste_face(face, 2280, BH / 2 + 10, 230, 330, 0.12, seed=9)
    d = ImageDraw.Draw(face)
    for k in range(70):
        x0 = rng.uniform(2140, 2290)
        pts = [(x0 + rng.normal(0, 10) * f, BH / 2 - 210 + f * rng.uniform(300, 460)) for f in np.linspace(0, 1, 10)]
        d.line(pts, fill=(6, 6, 6), width=int(rng.uniform(3, 7)))
    fa = C.to_np(face.filter(ImageFilter.GaussianBlur(1.5)))
    a = C.to_np(im) + fa * 0.55 * np.array([.85, 1.0, .9], np.float32)
    im = C.to_pil(a)
    d = ImageDraw.Draw(im)
    # far left, only on wide screens: tape labels lying in the dark
    for k, (lab, y) in enumerate((("録画", 540), ("けさないで", 660), ("提供：不明", 780))):
        x = 70 + k * 30
        d.rectangle([x, y, x + 300, y + 80], fill=(70, 66, 58))
        d.text((x + 20, y + 18), lab, font=F(GOTH, 40), fill=(30, 30, 60))
    # inside the safe area
    cx = BW // 2
    d.text((SAFE[0] + 30, SAFE[1] + 24), "PLAY ▶", font=F(PIX, 64), fill=(255, 255, 255))
    bb = d.textbbox((0, 0), NAME, font=F(GOTH, 170))
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], BH / 2 - 150), NAME, font=F(GOTH, 170), fill=(255, 255, 255))
    bb = d.textbbox((0, 0), TAG, font=F(GOTH, 52))
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], BH / 2 + 70), TAG, font=F(GOTH, 52), fill=(225, 228, 240))
    d.text((SAFE[2] - 520, SAFE[3] - 70), "毎週 火・金 21:00 更新", font=F(GOTH, 40), fill=(255, 220, 120))
    d.text((SAFE[0] + 30, SAFE[3] - 70), "AM 2:14", font=F(PIX, 48), fill=(235, 235, 235))
    a = C.to_np(im)
    # VHS: chroma split, scanlines, grain
    a[..., 0] = np.roll(a[..., 0], 4, 1)
    a[..., 2] = np.roll(a[..., 2], -4, 1)
    a[1::3] *= 0.86
    a += rng.normal(0, .035, (BH // 2, BW // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    return np.clip(a, 0, 1)


b = banner()
C.to_pil(b).save(os.path.join(OUT, 'yt_banner_2560x1440.png'))
C.to_pil(b[SAFE[1]:SAFE[3], SAFE[0]:SAFE[2]]).save(os.path.join(OUT, 'yt_banner_preview_phone.png'))
C.to_pil(b[DESK[1]:DESK[3], DESK[0]:DESK[2]]).resize((1280, 211)).save(os.path.join(OUT, 'yt_banner_preview_desktop.png'))
print('banner done')
