"""A more realistic ghost: a woman in a wet white dress with long wet hair.

Rendered from smooth signed-distance shapes (no polygon edges), shaded, and with
hair drawn as hundreds of supersampled strands. Returns a luminance layer and an
alpha layer so a scene can light and composite it (meant for IR / night footage).

    L, A, eyes = render(h, view='back' | 'turn' | 'front', tilt=..., turn=..., seed=...)
    L, A have shape (ph, pw); the feet are at the bottom centre of the patch.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import ghost as _g


def _noise1(n, seed, smooth=8):
    r = np.random.default_rng(seed)
    x = r.normal(0, 1, n + smooth * 4)
    k = np.exp(-np.linspace(-2, 2, smooth * 2 + 1) ** 2)
    x = np.convolve(x, k / k.sum(), 'same')
    return x[smooth * 2: smooth * 2 + n] / (x.std() + 1e-9)


def _noise2(shape, seed, scale):
    r = np.random.default_rng(seed)
    sh = (max(2, int(shape[0] / scale)), max(2, int(shape[1] / scale)))
    im = Image.fromarray((r.random(sh) * 255).astype(np.uint8)).resize((shape[1], shape[0]), Image.BICUBIC)
    return np.asarray(im).astype(np.float32) / 255 - 0.5


def _capsule(X, Y, a, b, r0, r1):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
    d = np.hypot(X - (ax + t * dx), Y - (ay + t * dy))
    return d - (r0 + (r1 - r0) * t)


def _soft(sdf, aa):
    return np.clip(0.5 - sdf / aa, 0, 1)


def render(h, view='back', tilt=-0.35, turn=0.0, seed=0, sway=0.0, wet=1.0):
    """h: figure height in px. view: 'back' (hair over the head), 'turn' (head turned, face
    showing through the hair by `turn` 0..1), 'front' (facing, hair parted a little)."""
    h = float(h)
    pw, ph = int(h * 0.62), int(h * 1.08)
    ss = 2  # supersample
    W2, H2 = pw * ss, ph * ss
    yy, xx = np.mgrid[0:H2, 0:W2].astype(np.float32)
    # body coordinates: x in h-units from centre, y in h-units up from the feet
    X = (xx - W2 / 2) / (h * ss)
    Y = (H2 - yy) / (h * ss)
    aa = 1.5 / (h * ss)
    rs = np.random.default_rng(seed)

    # --- dress: a tapered column with a ragged, wet hem
    rows = np.linspace(0, 1.08, H2)
    prof = np.interp(rows, [0.05, 0.25, 0.52, 0.66, 0.80, 0.82], [0.13, 0.115, 0.083, 0.088, 0.105, 0.0])
    edge_n = _noise1(H2, seed + 1, 60) * 0.0016
    sway_y = sway * np.clip((rows - 0.05) / 0.8, 0, 1) ** 2
    hw = (prof + edge_n)[::-1][:, None]
    cx = sway_y[::-1][:, None]
    hem = 0.07 + 0.007 * _noise1(W2, seed + 2, 30)[None, :]
    dress_sdf = np.maximum(np.abs(X - cx) - hw, hem - Y)
    dress_sdf = np.maximum(dress_sdf, Y - (0.815 - 0.05 * ((X - cx) / 0.105) ** 2))   # rounded shoulders
    dress = _soft(dress_sdf, aa)

    u = (X - cx) / np.maximum(hw, 1e-3)                     # -1..1 across the dress
    folds = 0.5 + 0.5 * np.sin(u * np.pi * 3.2 + _noise2((H2, W2), seed + 3, 40 * ss) * 5 + Y * 6)
    cloth = 0.80 * (0.82 + 0.18 * folds) * (1 - 0.55 * np.abs(u) ** 3)
    wetmask = np.clip((0.30 - Y) / 0.25, 0, 1) * wet + np.clip(_noise2((H2, W2), seed + 4, 30 * ss) * 3, 0, 1) * 0.5 * wet
    cloth *= 1 - 0.35 * np.clip(wetmask, 0, 1)              # soaked hem goes grey and translucent
    cloth += 0.04 * _noise2((H2, W2), seed + 5, 3 * ss)

    # --- skin: arms, hands, long fingers, neck, feet
    skin_sdf = np.full_like(X, 9.0)
    for s in (-1, 1):
        sh = (s * 0.090 + sway * 0.9, 0.775)
        el = (s * 0.112 + sway * 0.6, 0.535)
        wr = (s * 0.106 + sway * 0.4, 0.31)
        hd = (s * 0.110 + sway * 0.3, 0.235)
        skin_sdf = np.minimum(skin_sdf, _capsule(X, Y, sh, el, .0155, .0115))
        skin_sdf = np.minimum(skin_sdf, _capsule(X, Y, el, wr, .0115, .0085))
        skin_sdf = np.minimum(skin_sdf, _capsule(X, Y, wr, hd, .0105, .0095))
        for k in range(4):
            fx = hd[0] + s * (k - 1.5) * 0.0045
            tip = (fx + s * rs.uniform(-.003, .006), hd[1] - rs.uniform(.085, .11))
            skin_sdf = np.minimum(skin_sdf, _capsule(X, Y, (fx, hd[1]), tip, .0032, .0022))
        skin_sdf = np.minimum(skin_sdf, _capsule(X, Y, (s * 0.03, 0.045), (s * 0.034, 0.0), .016, .012))
    skin_sdf = np.minimum(skin_sdf, _capsule(X, Y, (sway * 1.0, 0.79), (sway * 1.05, 0.875), .021, .019))
    skin = _soft(skin_sdf, aa)
    inner = np.clip(-skin_sdf / 0.012, 0, 1)                # rounder: brighter in the middle of a limb
    skin_l = 0.40 + 0.26 * inner + 0.03 * _noise2((H2, W2), seed + 6, 2 * ss)

    # --- head
    nx, ny = sway * 1.05, 0.875
    hcx, hcy = nx + np.sin(tilt) * 0.07, ny + np.cos(tilt) * 0.07
    cr, sr = np.cos(-tilt), np.sin(-tilt)
    hxr = (X - hcx) * cr - (Y - hcy) * sr
    hyr = (X - hcx) * sr + (Y - hcy) * cr
    head_sdf = (np.hypot(hxr / 0.056, hyr / 0.077) - 1) * 0.056
    head = _soft(head_sdf, aa)

    A = np.clip(np.maximum.reduce([dress, skin, head]), 0, 1)
    L = np.where(skin > dress, skin_l, cloth)
    L = np.where(head > 0.5, 0.06, L)                       # back of the head is hair

    # --- face (only where it shows)
    eyes = []
    face_vis = {'back': 0.0, 'turn': float(np.clip(turn, 0, 1)), 'front': 1.0}[view]
    face_l = np.zeros((H2, W2), np.float32)
    face_a = np.zeros((H2, W2), np.float32)
    if face_vis > 0:
        fim = Image.new('RGB', (W2, H2), (0, 0, 0))
        fcx = W2 / 2 + hcx * h * ss + (1 - face_vis) * 0.03 * h * ss
        fcy = H2 - hcy * h * ss
        fw = 0.10 * h * ss * (0.55 + 0.45 * face_vis)
        pts = _g.paste_face(fim, fcx, fcy + 0.004 * h * ss, fw, 0.15 * h * ss, tilt, seed=seed + 7, realistic=True)
        fa = np.asarray(fim.convert('L')).astype(np.float32) / 255
        face_a = (fa > 0.02).astype(np.float32) * head
        face_l = fa * 0.95
        eyes = [(x / ss, y / ss) for (x, y) in pts]
        if face_vis < 0.7:
            eyes = eyes[1:]                                   # only the near eye shows
    L = np.where(face_a > 0, face_l, L)

    # --- hair: a dark mass plus hundreds of supersampled wet strands
    hair = Image.new('L', (W2, H2), 0)
    hl = Image.new('L', (W2, H2), 0)                         # sheen
    dh, dl = ImageDraw.Draw(hair), ImageDraw.Draw(hl)
    hair_len = 0.42
    gap = None
    if face_vis > 0:
        gx = W2 / 2 + hcx * h * ss
        gw = 0.028 * h * ss * (0.4 + face_vis)
        gap = (gx - gw + (1 - face_vis) * 0.03 * h * ss, gx + gw + (1 - face_vis) * 0.03 * h * ss)
    n = 950
    for k in range(n):
        a = np.pi + np.pi * rs.random()                       # from the upper half of the head
        qx = hcx + np.cos(a) * 0.058
        qy = hcy - np.sin(a) * 0.08
        lx, ly = qx - hcx, qy - hcy                            # head-local → world (same rotation as the head)
        rx_ = lx * np.cos(tilt) - ly * np.sin(tilt) + hcx
        ry_ = lx * np.sin(tilt) + ly * np.cos(tilt) + hcy
        sx, sy = W2 / 2 + rx_ * h * ss, H2 - ry_ * h * ss
        if gap and gap[0] < sx < gap[1] and rs.random() < (0.86 if view == 'front' else 0.62):
            continue
        L_ = hair_len * h * ss * rs.uniform(0.5, 1.15)
        drift = rs.normal(0, 0.012) * h * ss
        clump = rs.normal(0, 1)
        pts = []
        for j in range(18):
            f = j / 17
            wav = np.sin(f * 4 + clump) * 0.004 * h * ss
            pts.append((sx + drift * f ** 1.5 + wav + (sway * h * ss * f * 0.5), sy + L_ * f))
        w = int(rs.choice([1, 1, 2, 2, 3]))
        dh.line(pts, fill=int(rs.uniform(110, 255)), width=w)
        if rs.random() < 0.12:
            dl.line(pts[3:12], fill=int(rs.uniform(60, 140)), width=1)
    mass = Image.new('L', (W2, H2), 0)                       # the dense core of the hair
    dm = ImageDraw.Draw(mass)
    top = (W2 / 2 + hcx * h * ss, H2 - hcy * h * ss)
    dm.ellipse([top[0] - .06 * h * ss, top[1] - .08 * h * ss, top[0] + .06 * h * ss, top[1] + .02 * h * ss], fill=200)
    for sd in (-1, 1):  # side curtains of hair falling past the shoulders
        dm.polygon([(top[0] + sd * .045 * h * ss, top[1] - .02 * h * ss), (top[0] + sd * .068 * h * ss, top[1]),
                    (top[0] + sd * .075 * h * ss, top[1] + .3 * h * ss), (top[0] + sd * .035 * h * ss, top[1] + .26 * h * ss)],
                   fill=170)
    if view == 'back':
        dm.polygon([(top[0] - .065 * h * ss, top[1]), (top[0] + .065 * h * ss, top[1]),
                    (top[0] + .07 * h * ss, top[1] + .3 * h * ss), (top[0] - .07 * h * ss, top[1] + .3 * h * ss)], fill=220)
    mass = mass.filter(ImageFilter.GaussianBlur(7 * ss))
    hair_a = np.maximum(np.asarray(hair).astype(np.float32), np.asarray(mass).astype(np.float32)) / 255
    if face_vis > 0:
        hair_a = np.where(face_a > 0, np.asarray(hair).astype(np.float32) / 255 * 0.9, hair_a)
    sheen = np.asarray(hl).astype(np.float32) / 255
    L = L * (1 - hair_a) + (0.035 + 0.25 * sheen) * hair_a
    A = np.maximum(A, hair_a)

    # drips from the hem and the fingertips
    dr = Image.new('L', (W2, H2), 0)
    dd = ImageDraw.Draw(dr)
    for _ in range(10):
        x = W2 / 2 + rs.uniform(-0.12, 0.12) * h * ss
        y = H2 - rs.uniform(0.0, 0.07) * h * ss
        dd.line([(x, y), (x, y + rs.uniform(4, 10) * ss)], fill=180, width=ss)
    da = np.asarray(dr).astype(np.float32) / 255
    L = L * (1 - da) + 0.7 * da
    A = np.maximum(A, da * 0.8)

    # downsample (this is what makes edges and strands read as real)
    Lp = Image.fromarray((np.clip(L, 0, 1) * 255).astype(np.uint8)).resize((pw, ph), Image.LANCZOS)
    Ap = Image.fromarray((np.clip(A, 0, 1) * 255).astype(np.uint8)).resize((pw, ph), Image.LANCZOS)
    return (np.asarray(Lp).astype(np.float32) / 255, np.asarray(Ap).astype(np.float32) / 255, eyes)


def composite(img, L, A, feet_x, feet_y, light=1.0, tint=(1.0, 1.0, 1.0)):
    """Place a rendered figure into img (HxWx3 float) with its feet at (feet_x, feet_y)."""
    ph, pw = L.shape
    x0, y0 = int(round(feet_x - pw / 2)), int(round(feet_y - ph))
    H, W = img.shape[:2]
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    w = min(pw - sx0, W - dx0)
    hgt = min(ph - sy0, H - dy0)
    if w <= 0 or hgt <= 0:
        return img
    a = A[sy0:sy0 + hgt, sx0:sx0 + w, None]
    l = L[sy0:sy0 + hgt, sx0:sx0 + w, None] * light * np.asarray(tint, np.float32)
    img[dy0:dy0 + hgt, dx0:dx0 + w] = img[dy0:dy0 + hgt, dx0:dx0 + w] * (1 - a) + l * a
    return img
