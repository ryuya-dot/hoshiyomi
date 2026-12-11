#!/usr/bin/env python3
"""Test sheet of ghost faces (eyes x mouth) under the IR-camera look. usage: face_test.py <out.png>"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib import common as C, yurei  # noqa: E402
from lib.common import F, GOTH, Image, ImageDraw, ImageFilter  # noqa: E402
import numpy as np  # noqa: E402

VARIANTS = [('A', '白い目＋裂けた笑顔', ('white', 'grin')), ('B', '黒い目＋縦に裂けた口', ('black', 'gape')),
            ('C', 'ぎょろ目＋薄笑い', ('huge', 'slit')), ('D', 'のっぺらぼう', ('none', 'none')),
            ('E', '空洞の目＋お歯黒', ('hollow', 'ohaguro')), ('F', '小さい黒目＋笑顔', ('pin', 'grin')),
            ('G', '黒い目＋笑顔', ('black', 'grin')), ('H', '白い目＋縦に裂けた口', ('white', 'gape'))]
TW, TH = 420, 500
tiles = []
for k, (letter, name, face) in enumerate(VARIANTS):
    L, A, _ = yurei.render(1300, view='front', tilt=-.18, seed=21, man=True, face=face, hair=False)
    cxp = L.shape[1] // 2
    hw_ = int(1300 * .17)
    top, ta = L[int(L.shape[0] * .0):int(L.shape[0] * .27), cxp - hw_:cxp + hw_], A[:int(A.shape[0] * .27), cxp - hw_:cxp + hw_]
    img = np.zeros(top.shape + (3,), np.float32) + 0.07
    img = img * (1 - ta[..., None]) + top[..., None] * ta[..., None]
    im = C.to_pil(img).resize((TW, int(TW * top.shape[0] / top.shape[1]))).filter(ImageFilter.GaussianBlur(1.1))
    a = C.to_np(im)
    a = np.clip(a + np.random.default_rng(k).normal(0, .04, a.shape[:2])[..., None], 0, 1)
    tile = np.zeros((TH, TW, 3), np.float32)
    tile[:min(TH - 50, a.shape[0])] = a[:min(TH - 50, a.shape[0])]
    t = C.to_pil(tile)
    d = ImageDraw.Draw(t)
    d.text((14, TH - 44), f"{letter}  {name}", font=F(GOTH, 28), fill=(255, 255, 255))
    tiles.append(np.asarray(t))
    print('rendered', letter, flush=True)
rows = [np.concatenate(tiles[i:i + 4], 1) for i in (0, 4)]
Image.fromarray(np.concatenate(rows, 0)).save(sys.argv[1])
