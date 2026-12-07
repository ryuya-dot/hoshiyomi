#!/usr/bin/env python3
"""YouTube thumbnails (1280x720) for 白鳴アーカイブ 全記録. Two variants + small previews.

usage: python3 branding/thumbnail.py [outdir]
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C  # noqa: E402
from lib import ghost as yobi  # noqa: E402
from lib.common import F, GOTH, PIX, Image, ImageDraw, ImageFilter  # noqa: E402
import numpy as np  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'out')
os.makedirs(OUT, exist_ok=True)
TW, TH = 1280, 720
rng = np.random.default_rng(13)
yy, xx = np.mgrid[0:TH, 0:TW].astype(np.float32)


def vhs_finish(a, chroma=6):
    a = a.copy()
    a[..., 0] = np.roll(a[..., 0], chroma, 1)
    a[..., 2] = np.roll(a[..., 2], -chroma, 1)
    for _ in range(5):  # a few torn lines
        y0 = int(rng.integers(0, TH - 20))
        h = int(rng.integers(3, 14))
        a[y0:y0 + h] = np.roll(a[y0:y0 + h], int(rng.integers(-40, 40)), 1)
    a[1::3] *= 0.85
    a += rng.normal(0, .045, (TH // 2, TW // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
    vig = np.clip(1 - 0.45 * (((xx - TW / 2) / (TW / 2)) ** 2 + ((yy - TH / 2) / (TH / 2)) ** 2), 0.35, 1)
    return np.clip(a * vig[..., None], 0, 1)


def big_text(im, x, y, text, size, fill=(255, 255, 255), glow=(200, 0, 0), stroke=12, spacing=1.05):
    """Heavy text: red glow, thick black outline, white fill (IPA Gothic has no bold, so we build weight)."""
    font = F(GOTH, size)
    g = Image.new('L', im.size, 0)
    dg = ImageDraw.Draw(g)
    for k, line in enumerate(text.split('\n')):
        dg.text((x, y + k * size * spacing), line, font=font, fill=255, stroke_width=stroke + 10, stroke_fill=255)
    g = g.filter(ImageFilter.GaussianBlur(14))
    im.paste(Image.new('RGB', im.size, glow), (0, 0), g.point(lambda v: min(255, v * 2)))
    d = ImageDraw.Draw(im)
    for k, line in enumerate(text.split('\n')):
        d.text((x, y + k * size * spacing), line, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
        d.text((x + 2, y + k * size * spacing), line, font=font, fill=fill)  # a little extra weight


def face_layer(cx, cy, R, seed):
    f = Image.new('RGB', (TW, TH), (0, 0, 0))
    yobi.face_up(f, cx, cy, R, seed=seed)
    a = C.to_np(f.filter(ImageFilter.GaussianBlur(1.0)))
    lum = a @ np.array([.3, .59, .11], np.float32)
    return lum[..., None] * np.array([.9, 1.0, .93], np.float32)


def thumb_a():
    """A: the face fills the right side; 返事をするな on the left."""
    a = np.zeros((TH, TW, 3), np.float32) + np.array([.02, .02, .03], np.float32)
    a = np.maximum(a, np.clip((face_layer(960, 390, 420, seed=31) - 0.04) * 1.45, 0, 1))
    im = C.to_pil(vhs_finish(a))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 560, 70], fill=(170, 0, 0))
    d.text((24, 10), "緊急放送", font=F(GOTH, 48), fill=(255, 255, 255))
    big_text(im, 40, 150, "返事を\nするな", 190)
    d = ImageDraw.Draw(im)
    d.rectangle([40, 600, 610, 680], fill=(0, 0, 0))
    d.text((56, 612), "白鳴アーカイブ 全記録", font=F(GOTH, 50), fill=(255, 230, 120))
    d.text((TW - 250, 26), "PLAY ▶", font=F(PIX, 48), fill=(255, 255, 255))
    return im


def thumb_b():
    """B: the emergency broadcast screen; the face bleeding through it."""
    a = np.zeros((TH, TW, 3), np.float32) + np.array([.02, .02, .03], np.float32)
    a = a + face_layer(TW / 2, 400, 330, seed=32) * 0.38
    im = C.to_pil(vhs_finish(a, chroma=8))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 40, TW, 150], fill=(175, 0, 0))
    bb = d.textbbox((0, 0), "緊急放送", font=F(GOTH, 84))
    d.text(((TW - bb[2]) / 2, 50), "緊急放送", font=F(GOTH, 84), fill=(255, 255, 255))
    big_text(im, 90, 230, "名前を呼ばれても", 112, glow=(150, 0, 0), stroke=10)
    big_text(im, 90, 380, "返事をしないで", 150, fill=(255, 40, 40), glow=(255, 255, 255), stroke=12)
    d = ImageDraw.Draw(im)
    d.text((40, 640), "白鳴アーカイブ 全記録  TAPE 01–10", font=F(GOTH, 44), fill=(255, 230, 120),
           stroke_width=4, stroke_fill=(0, 0, 0))
    d.text((TW - 230, 648), "AM 2:14", font=F(PIX, 40), fill=(235, 235, 235))
    return im


for name, fn in (('thumb_A_face', thumb_a), ('thumb_B_broadcast', thumb_b)):
    im = fn()
    im.save(os.path.join(OUT, f'{name}.png'))
    im.resize((320, 180), Image.LANCZOS).save(os.path.join(OUT, f'{name}_small.png'))
    print('wrote', name)
