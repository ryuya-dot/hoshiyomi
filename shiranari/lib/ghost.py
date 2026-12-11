"""The ヨビゴエ: a drowned, too-tall figure with wet hanging hair.

All functions draw in place onto a PIL RGB image and return the pupil points
(for an optional glint) so episodes can light the eyes.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

INK = (6, 6, 6)
SKIN = (150, 153, 147)
SHEEN = (62, 66, 63)


def face_patch(w, h, seed=0, look=(0.0, 0.0), realistic=False):
    """A drowned face as a soft-shaded patch. Returns (luma 'L', alpha 'L', pupil offsets in px)."""
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx - w / 2) / (w / 2)
    v = (yy - h * .45) / (h / 2)
    narrow = 1 - .28 * np.clip(v, 0, 1)                       # long, narrowing jaw
    rr = (u / narrow) ** 2 + v ** 2
    alpha = np.clip((1.0 - rr) * 2.2, 0, 1) ** 1.3      # soft edge: the face melts into the hair
    lum = .56 - .24 * rr
    def blob(cx, cy, sx, sy, k):
        return k * np.exp(-(((u - cx) / sx) ** 2 + ((v - cy) / sy) ** 2))
    eyes = []
    for s_ in (-1, 1):
        ex, ey = s_ * .36 + r.normal(0, .02), -.18 + r.normal(0, .02)
        if realistic:  # real eyes: shadowed sockets, grey whites, big dark irises, heavy lids
            lum -= blob(ex, ey, .27, .22, .30)
            ew = blob(ex, ey + .01, .13, .045, 1.0)
            lum = lum * (1 - .7 * ew) + .52 * ew
            lum -= blob(ex + look[0] * .04, ey + .012, .045, .042, .55)
            lum -= blob(ex, ey - .045, .15, .025, .22)        # upper lid
            lum -= blob(ex, ey + .055, .14, .02, .1)          # lower lid
        else:
            lum -= blob(ex, ey, .27, .23, .45)               # sunken sockets
            lum -= blob(ex, ey, .14, .12, .5)                # the hole itself
        lum -= blob(s_ * .5, .25, .18, .3, .12)              # hollow cheeks
        eyes.append((ex, ey))
    lum -= blob(0, .18, .07, .05, .25)                      # nostrils
    lum -= blob(0, .58, .15, .11, .62)                      # mouth hangs open
    lum -= blob(0, .68, .1, .08, .35)                       # dark inside, slack jaw
    lum += blob(0, .47, .18, .04, .06)                      # upper lip catches a little light
    lum -= blob(0, .52, .2, .05, .15)
    lum += blob(-.15, -.55, .35, .2, .08)                   # wet forehead sheen
    tex = np.asarray(Image.fromarray((r.random((h // 4 + 1, w // 4 + 1)) * 255).astype(np.uint8))
                     .resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
    streak = np.repeat(r.random((1, w)), h, 0)
    mott = np.asarray(Image.fromarray((r.random((h // 14 + 1, w // 14 + 1)) * 255).astype(np.uint8))
                      .resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
    fine = r.normal(0, 1, (h, w)).astype(np.float32)
    lum = lum * (.85 + .25 * tex) * (.9 + .12 * streak) * (.88 + .2 * mott) + fine * 0.015
    for s_ in (-1, 1):
        lum += blob(s_ * .3, .05, .12, .08, .05)               # cheekbones
        lum -= blob(s_ * .36, -.02, .22, .05, .12)             # bags under the eyes
    pupils = []
    for (ex, ey) in eyes:  # tiny pinpoint pupils, both staring at the lens
        px, py = ex + look[0] * .05, ey + look[1] * .05
        lum += blob(px, py, .035, .035, .9) if not realistic else blob(px + .015, py - .005, .012, .012, .5)
        pupils.append(((px) * w / 2, (py) * h / 2 + h * .45 - h / 2))
    L = Image.fromarray((np.clip(lum, 0, 1) * 255).astype(np.uint8))
    A = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(1, w * .01)))
    return L, A, pupils


def face_relief(w, h, seed=0, look=(0.0, 0.0), man=True):
    """A face built as a height field and lit, so it shades like a real one.
    Returns (luma 'L', alpha 'L', pupil offsets from the patch centre in px)."""
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx - w / 2) / (w / 2)
    v = (yy - h * .46) / (h / 2)                                  # v grows downwards
    narrow = 1 - (.30 if man else .36) * np.clip(v, 0, 1.2) ** 1.4  # cheekbones down to a narrow jaw
    q = (u / narrow) ** 2 + (v / 1.02) ** 2
    z = np.sqrt(np.clip(1 - q, 0, 1)) * 0.55                      # the skull's curve
    alpha = np.clip((1 - q) * 5, 0, 1)

    def g(cx, cy, sx, sy, k):
        return k * np.exp(-(((u - cx) / sx) ** 2 + ((v - cy) / sy) ** 2))

    ex, ey = 0.36, -0.10
    z += g(0, -.3, .75, .07, .05)                                 # brow ridge
    for s_ in (-1, 1):
        z -= g(s_ * ex, ey, .20, .13, .14)                        # sockets
        z += g(s_ * ex, ey + .01, .10, .07, .07)                  # eyeballs inside them
        z += g(s_ * .47, .10, .16, .09, .05)                      # cheekbones
        z -= g(s_ * .40, .36, .16, .17, .07)                      # hollow cheeks
        z -= g(s_ * .17, .40, .03, .14, .02)                      # nasolabial folds
        z -= g(s_ * .075, .315, .035, .022, .05)                  # nostrils
    ridge = np.exp(-(u / .075) ** 2) * np.clip((v + .12) / .38, 0, 1) * (v < .30)
    z += 0.17 * ridge                                             # nose bridge
    z += g(0, .27, .12, .075, .09)                                # nose tip
    z += g(0, .50, .22, .035, .035)                               # upper lip
    z += g(0, .615, .19, .04, .04)                                # lower lip
    z -= g(0, .555, .16, .018, .07)                               # lips parted
    z += g(0, .86, .22, .09, .04)                                 # chin
    z -= g(0, .74, .22, .04, .02)
    # normals and light (IR lamp next to the lens, a little from above), wet sheen
    dzdx = np.gradient(z, axis=1) * (w / 2)
    dzdy = np.gradient(z, axis=0) * (h / 2)
    nrm = np.sqrt(dzdx ** 2 + dzdy ** 2 + 1)
    nx_, ny_, nz_ = -dzdx / nrm, -dzdy / nrm, 1 / nrm
    Lv = np.array([0.08, -0.35, 1.0])
    Lv = Lv / np.linalg.norm(Lv)
    diff = np.clip(nx_ * Lv[0] + ny_ * Lv[1] + nz_ * Lv[2], 0, 1)
    Hv = Lv + np.array([0, 0, 1.0])
    Hv = Hv / np.linalg.norm(Hv)
    spec = np.clip(nx_ * Hv[0] + ny_ * Hv[1] + nz_ * Hv[2], 0, 1) ** 40
    mott = np.asarray(Image.fromarray((r.random((h // 10 + 1, w // 10 + 1)) * 255).astype(np.uint8))
                      .resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
    fine = r.normal(0, 1, (h, w)).astype(np.float32)
    alb = 0.68 * (0.88 + 0.2 * mott) + fine * 0.012
    for s_ in (-1, 1):
        alb -= g(s_ * ex, ey, .24, .17, .22)                      # bruised, sunken around the eyes
    alb -= g(0, .556, .15, .016, .55)                             # dark between the lips
    alb -= g(0, .58, .2, .05, .12)                                # bloodless lips
    for s_ in (-1, 1):  # the eyes: grey whites, dark iris, heavy upper lid
        sx_, sy_ = s_ * ex + look[0] * .03, ey + .012 + look[1] * .02
        white = g(s_ * ex, ey + .012, .085, .032, 1.0)
        alb = alb * (1 - .8 * white) + .55 * white
        alb -= g(sx_, sy_, .032, .03, .5)
        alb -= g(s_ * ex, ey - .03, .11, .018, .25)
    lum = alb * (0.18 + 0.82 * diff) + spec * 0.22
    pupils = []
    for s_ in (-1, 1):
        px, py = s_ * ex + look[0] * .03 + .012, ey + .004
        lum += g(px, py, .009, .009, .55)                         # the wet glint
        pupils.append((px * w / 2, py * h / 2 + h * .46 - h / 2))
    L = Image.fromarray((np.clip(lum, 0, 1) * 255).astype(np.uint8))
    A = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(1, w * .015)))
    return L, A, pupils


def smooth_(x):
    return x * x * (3 - 2 * x)


def face_grin(w, h, seed=0, eyes='white'):
    return face_custom(w, h, seed, eyes=eyes, mouth='grin')


def face_custom(w, h, seed=0, eyes='white', mouth='grin'):
    """A lit height-field face with interchangeable eyes and mouth.
    eyes:  white (cloudy, no pupils) | black (all black, glossy) | pin (wide stare, tiny pupils)
           | huge (bulging, small pupils) | hollow (empty black sockets) | none (smooth skin)
    mouth: grin (up into the cheeks, packed with teeth) | gape (jaw hanging, mouth stretched long)
           | slit (lipless thin smile) | ohaguro (open, blackened teeth) | none"""
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx - w / 2) / (w / 2)
    v = (yy - h * .44) / (h / 2)
    vlen = 1.12 if mouth == 'gape' else 1.04                        # the jaw hangs lower
    narrow = 1 - .24 * np.clip(v, 0, 1.2) ** 1.4
    q = (u / narrow) ** 2 + (v / vlen) ** 2
    z = np.sqrt(np.clip(1 - q, 0, 1)) * 0.55
    alpha = np.clip((1 - q) * 5, 0, 1)

    def g(cx, cy, sx, sy, k):
        return k * np.exp(-(((u - cx) / sx) ** 2 + ((v - cy) / sy) ** 2))

    # ---- mouth shape: a centre line mc(u), a half-opening oh(u), a half-width mw
    if mouth == 'grin':
        mw = 0.72
        mc = 0.52 - 0.30 * (u / mw) ** 2
        oh = 0.15 * np.clip(1 - (u / mw) ** 2, 0, 1) ** 0.6 + 1e-4
    elif mouth == 'gape':
        mw = 0.26
        mc = 0.66 + 0 * u
        oh = 0.28 * np.clip(1 - (u / mw) ** 2, 0, 1) ** 0.5 + 1e-4
    elif mouth == 'ohaguro':
        mw = 0.36
        mc = 0.55 - 0.05 * (u / mw) ** 2
        oh = 0.10 * np.clip(1 - (u / mw) ** 2, 0, 1) ** 0.6 + 1e-4
    elif mouth == 'slit':
        mw = 0.62
        mc = 0.54 - 0.10 * (u / mw) ** 2
        oh = 0.008 * np.clip(1 - (u / mw) ** 2, 0, 1) + 1e-4
    else:
        mw, mc, oh = 0.01, 0.55 + 0 * u, 1e-4 + 0 * u
    dist = v - mc
    inside = np.clip((oh - np.abs(dist)) / 0.012, 0, 1) * (np.abs(u) < mw) if mouth != 'none' else 0 * u
    lips = np.clip(1 - np.abs(np.abs(dist) - oh) / 0.022, 0, 1) * (np.abs(u) < mw + .03) if mouth not in ('none', 'slit') else 0 * u

    ex, ey = 0.34, -0.12
    z += g(0, -.32, .75, .07, .05)
    for s_ in (-1, 1):
        if eyes == 'none':
            z += g(s_ * ex, ey, .2, .12, .02)                     # just smooth skin where eyes should be
        elif eyes == 'hollow':
            z -= g(s_ * ex, ey, .16, .11, .25)
        else:
            z -= g(s_ * ex, ey, .21, .14, .13)
            z += g(s_ * ex, ey + .01, .13 if eyes == 'huge' else .11, .1 if eyes == 'huge' else .08,
                   .14 if eyes == 'huge' else .09)
        if mouth == 'grin':
            z += g(s_ * .42, .18, .19, .13, .12)                   # cheeks pushed up by the smile
            z -= g(s_ * .52, ey + .02, .05, .09, .02)
        else:
            z += g(s_ * .46, .10, .16, .09, .05)
            z -= g(s_ * .40, .38, .16, .18, .07 if mouth == 'gape' else .05)
    if mouth == 'grin':
        crease_w = np.clip((np.abs(u) - .2) / .2, 0, 1) * np.clip((mw + .08 - np.abs(u)) / .08, 0, 1)
        z -= np.exp(-((dist + oh + .05) / .02) ** 2) * crease_w * .05
    z += 0.15 * np.exp(-(u / .07) ** 2) * smooth_(np.clip((v + .14) / .34, 0, 1)) * smooth_(np.clip((.24 - v) / .1, 0, 1))
    z += g(0, .22, .11, .07, .07)
    for s_ in (-1, 1):
        z -= g(s_ * .07, .27, .03, .02, .04)
    z += g(0, .9 if mouth != 'gape' else 1.0, .22, .08, .04)
    z = z * (1 - inside) + (z - 0.08) * inside
    dzdx = np.gradient(z, axis=1) * (w / 2)
    dzdy = np.gradient(z, axis=0) * (h / 2)
    nrm = np.sqrt(dzdx ** 2 + dzdy ** 2 + 1)
    Lv = np.array([0.08, -0.35, 1.0]) / np.linalg.norm([0.08, -0.35, 1.0])
    diff = np.clip((-dzdx * Lv[0] - dzdy * Lv[1] + Lv[2]) / nrm, 0, 1)
    Hv = (Lv + np.array([0, 0, 1.0])) / np.linalg.norm(Lv + np.array([0, 0, 1.0]))
    spec = np.clip((-dzdx * Hv[0] - dzdy * Hv[1] + Hv[2]) / nrm, 0, 1) ** 40

    mott = np.asarray(Image.fromarray((r.random((h // 10 + 1, w // 10 + 1)) * 255).astype(np.uint8))
                      .resize((w, h), Image.BICUBIC)).astype(np.float32) / 255
    alb = 0.86 * (0.92 + 0.12 * mott) + r.normal(0, 1, (h, w)).astype(np.float32) * 0.01
    if eyes != 'none':
        for s_ in (-1, 1):
            alb -= g(s_ * ex, ey, .24, .16, .5)
    lum = alb * (0.22 + 0.78 * diff) + spec * 0.2

    pupils = []
    for s_ in (-1, 1):
        cx_, cy_ = s_ * ex, ey + .01
        if eyes in ('white', 'pin', 'huge'):
            sx_, sy_ = (.15, .1) if eyes == 'huge' else (.12, .075)
            ball = np.clip(g(cx_, cy_, sx_, sy_, 1.0) * 1.6, 0, 1)
            lum = lum * (1 - ball) + (0.82 + 0.06 * diff) * ball
            if eyes == 'white':
                lum -= g(cx_, cy_, .045, .045, .12) * ball
            else:
                pr = .02 if eyes == 'huge' else .014
                lum -= g(cx_ - s_ * .01, cy_, pr, pr, .85)
            lum += g(cx_ + .02, cy_ - .01, .012, .01, .4)
        elif eyes == 'black':
            ball = np.clip(g(cx_, cy_, .12, .075, 1.0) * 1.7, 0, 1)
            lum = lum * (1 - ball) + 0.02 * ball
            lum += g(cx_ + .025, cy_ - .02, .015, .012, .55)       # glossy, wet
        elif eyes == 'hollow':
            hole = np.clip(g(cx_, cy_, .12, .085, 1.0) * 1.7, 0, 1)
            lum = lum * (1 - hole) + 0.0 * hole
        pupils.append((cx_ * w / 2, cy_ * h / 2 + h * .44 - h / 2))

    if mouth in ('grin', 'ohaguro'):
        n_teeth = 22 if mouth == 'grin' else 12
        k = (u + mw) / (2 * mw) * n_teeth
        frac = k - np.floor(k)
        tid = np.clip(np.floor(k).astype(int), 0, n_teeth + 1)
        tooth_var = np.take(r.uniform(.8, 1.05, n_teeth + 2), tid)
        tlen = np.take(r.uniform(.62, .95, n_teeth + 2), tid)
        tilt_ = np.take(r.normal(0, .012, n_teeth + 2), tid)
        upper = (dist < -0.008 + tilt_ * (frac - .5)) & (dist > -oh * tlen)
        lower = (dist > 0.008 + tilt_ * (frac - .5)) & (dist < oh * (tlen - .05))
        gaps = np.clip(np.minimum(frac, 1 - frac) / 0.08, 0, 1)
        teeth = (upper | lower) * gaps * inside
        shade_side = np.clip(1 - (np.abs(u) / mw) ** 2 * 0.75, 0, 1)
        tooth_l = (0.84 if mouth == 'grin' else 0.16) * tooth_var * shade_side * \
            (1 - 0.35 * np.clip(np.abs(dist) / oh, 0, 1))
        lum = lum * (1 - inside) + 0.03 * inside + teeth * tooth_l
        if mouth == 'ohaguro':
            lum += teeth * g(0, .5, .3, .2, .12) * 0.0 + teeth * spec * 0.6   # lacquered shine on black teeth
    elif mouth == 'gape':
        depth = np.clip(1 - np.abs(dist) / np.maximum(oh, 1e-3), 0, 1)
        lum = lum * (1 - inside) + (0.04 * (1 - depth)) * inside
    elif mouth == 'slit':
        lum = lum * (1 - 0.85 * np.clip(1 - np.abs(dist) / 0.012, 0, 1) * (np.abs(u) < mw))
    lum = lum * (1 - 0.75 * lips * (1 - inside))
    L = Image.fromarray((np.clip(lum, 0, 1) * 255).astype(np.uint8))
    A = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(1, w * .015)))
    return L, A, pupils


def paste_face(im, cx, cy, fw, fh, angle, seed=0, realistic=False, relief=False, alpha_im=None):
    """Paste a face patch centred at (cx, cy), rotated by angle (radians). Returns pupil points."""
    if isinstance(relief, tuple):
        L, A, pupils = face_custom(int(fw), int(fh), seed, eyes=relief[0], mouth=relief[1])
    elif relief == 'grin':
        L, A, pupils = face_grin(int(fw), int(fh), seed)
    elif relief:
        L, A, pupils = face_relief(int(fw), int(fh), seed)
    else:
        L, A, pupils = face_patch(int(fw), int(fh), seed, realistic=realistic)
    deg = -np.degrees(angle)
    Lr = L.rotate(deg, resample=Image.BICUBIC, expand=True)
    Ar = A.rotate(deg, resample=Image.BICUBIC, expand=True)
    x0, y0 = int(cx - Lr.width / 2), int(cy - Lr.height / 2)
    im.paste(Image.merge('RGB', (Lr, Lr, Lr)), (x0, y0), Ar)
    if alpha_im is not None:  # where the face actually is (dark features included)
        alpha_im.paste(Image.new('L', Lr.size, 255), (x0, y0), Ar)
    return [_rot((cx + px, cy + py), (cx, cy), angle) for (px, py) in pupils]


def _rot(p, c, a):
    x, y = p[0] - c[0], p[1] - c[1]
    ca, sa = np.cos(a), np.sin(a)
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)


def ghost(im, cx, feet, h, tilt=-0.45, bow=0.0, face='none', hair_len=0.5, seed=0, drips=True):
    """Draw the full figure.

    cx, feet: screen position of the feet; h: height in px (head top = feet - h).
    tilt: head angle in radians (0 = upright, + = toward screen right).
    bow: upper body leans from the hips (radians, + = toward screen left).
    face: 'none' (all hair), 'peek' (one eye through the hair), 'full' (hair parted).
    """
    r = np.random.default_rng(seed)
    pivot = (cx, feet - .45 * h)

    def P(x, y, jitter=True):
        p = (cx + x * h, feet - y * h)
        if y > .45 and bow:
            p = _rot(p, pivot, -bow)
        if jitter:
            p = (p[0] + r.normal(0, .004) * h, p[1] + r.normal(0, .003) * h)
        return p

    m = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(m)
    torso = [(-.075, .45), (-.06, .55), (-.085, .68), (-.105, .79), (-.03, .815), (.03, .815),
             (.105, .79), (.085, .68), (.06, .55), (.075, .45), (.04, .40), (-.04, .40)]
    d.polygon([P(*p) for p in torso], fill=255)
    for s in (-1, 1):
        leg = [(s * .07, .44), (s * .03, .44), (s * .034, .26), (s * .04, .02), (s * .066, 0), (s * .07, .02),
               (s * .06, .26)]
        d.polygon([P(*p) for p in leg], fill=255)
        arm = [(s * .095, .795), (s * .118, .78), (s * .142, .50), (s * .138, .19), (s * .12, .19),
               (s * .122, .50), (s * .09, .74)]
        d.polygon([P(*p) for p in arm], fill=255)
        for k in range(4):  # long fingers
            x0 = s * (.12 + .006 * k)
            d.line([P(x0, .195), P(x0 + s * r.uniform(-.006, .012), r.uniform(.085, .115))],
                   fill=255, width=max(1, int(h * .006)))
    d.polygon([P(-.02, .80), P(.02, .80), P(.017, .875), P(-.017, .875)], fill=255)
    # head: an ellipse rotated by tilt around the top of the neck
    neck = P(0, .87, jitter=False)
    hc = _rot((neck[0], neck[1] - .07 * h), neck, tilt)
    head = []
    for k in range(28):
        a = 2 * np.pi * k / 28
        q = (hc[0] + np.cos(a) * .056 * h * (1 + r.normal(0, .03)), hc[1] + np.sin(a) * .076 * h)
        head.append(_rot(q, hc, tilt))
    d.polygon(head, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(max(0.6, h * .0025)))
    im.paste(Image.new('RGB', im.size, INK), (0, 0), m)

    dr = ImageDraw.Draw(im)
    eyes = []
    if face != 'none':
        eyes = paste_face(im, hc[0], hc[1] + .004 * h, .1 * h, .15 * h, tilt, seed=seed + 1)
    # wet hair: falls straight down from the crown, whatever the head does
    strands = 70
    gap = None
    if face == 'peek' and eyes:
        gap = (eyes[1][0] - h * .018, eyes[1][0] + h * .018)
    if face == 'full' and eyes:
        gap = (min(e[0] for e in eyes) - h * .02, max(e[0] for e in eyes) + h * .02)
    width = max(1, int(h * .0045))
    for k in range(strands):
        a = np.pi + np.pi * k / (strands - 1) + r.normal(0, .05)  # upper half of the head
        q = (hc[0] + np.cos(a) * .058 * h, hc[1] + np.sin(a) * .078 * h)
        sx, sy = _rot(q, hc, tilt)
        if gap and gap[0] < sx < gap[1] and r.random() < .9:
            continue
        L = hair_len * h * r.uniform(.55, 1.0)
        pts = [(sx, sy)]
        drift = r.normal(0, .01) * h
        for j in range(1, 10):
            f = j / 9
            pts.append((sx + drift * f + np.sin(f * 5 + k) * h * .004, sy + L * f))
        sheen = r.random() < .18
        dr.line(pts, fill=SHEEN if sheen else INK, width=1 if sheen else width)
        if drips and r.random() < .12:
            ex, ey = pts[-1]
            g = r.uniform(.015, .05) * h
            dr.line([(ex, ey + g), (ex, ey + g + max(2, h * .008))], fill=(150, 155, 150), width=1)
    if drips:
        for s in (-1, 1):
            x, y = P(s * .125, .08, jitter=False)
            for _ in range(2):
                yy = y + r.uniform(.01, .08) * h
                dr.line([(x, yy), (x, yy + max(2, h * .008))], fill=(150, 155, 150), width=1)
    return eyes, max(1.0, h * .004)


def face_up(im, cx, cy, R, seed=0):
    """Right under the lens, looking up: wet hair hangs toward the camera around the face."""
    r = np.random.default_rng(seed)
    dr = ImageDraw.Draw(im)
    m = Image.new('L', im.size, 0)
    dm = ImageDraw.Draw(m)
    dm.ellipse([cx - R * 1.15, cy - R * 1.25, cx + R * 1.1, cy + R * 1.2], fill=255)
    for k in range(40):  # clumps of hair, not rays
        a = r.uniform(0, 2 * np.pi)
        L = R * r.uniform(1.3, 2.6)
        wdt = R * r.uniform(.08, .22)
        x, y = cx + np.cos(a) * R * .8, cy + np.sin(a) * R * .9
        pts = []
        for f in np.linspace(0, 1, 12):
            a += r.normal(0, .12)
            x += np.cos(a) * L / 12
            y += np.sin(a) * L / 12
            pts.append((x, y))
        dm.line(pts, fill=255, width=int(wdt * (1 - .5 * r.random())))
    m = m.filter(ImageFilter.GaussianBlur(R * .02))
    im.paste(Image.new('RGB', im.size, INK), (0, 0), m)
    for k in range(120):  # loose wet strands with a little sheen
        a = r.uniform(0, 2 * np.pi)
        x, y = cx + np.cos(a) * R * .6, cy + np.sin(a) * R * .75
        pts = [(x, y)]
        for _ in range(10):
            a += r.normal(0, .25)
            x += np.cos(a) * R * .2
            y += np.sin(a) * R * .2
            pts.append((x, y))
        dr.line(pts, fill=SHEEN if r.random() < .25 else INK, width=max(1, int(R * .012)))
    eyes = paste_face(im, cx, cy, R * 1.05, R * 1.45, r.normal(0, .08), seed=seed + 3)
    for k in range(7):  # strands lying across the face
        x0 = cx + r.uniform(-.45, .45) * R
        drift, length = r.normal(0, .15) * R, R * r.uniform(.6, 1.4)
        pts = [(x0 + np.sin(f * 3 + k) * R * .03 + f * drift, cy - R * .75 + f * length)
               for f in np.linspace(0, 1, 12)]
        dr.line(pts, fill=INK, width=max(1, int(R * .025)))
    return eyes, R * .025


def lens_drops(im, n=7, seed=0):
    """Water on the lens: soft bright-rimmed blobs."""
    r = np.random.default_rng(seed)
    W, H = im.size
    layer = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(layer)
    for _ in range(n):
        x, y, rad = r.uniform(0, W), r.uniform(0, H), r.uniform(14, 46)
        d.ellipse([x - rad, y - rad, x + rad, y + rad], outline=200, width=3)
        d.ellipse([x - rad * .5, y - rad * .7, x - rad * .2, y - rad * .4], fill=230)
    layer = layer.filter(ImageFilter.GaussianBlur(3))
    im.paste(Image.new('RGB', im.size, (225, 230, 225)), (0, 0), layer.point(lambda v: v * .55))


def footprints(dr, project, z_from, z_to, step=.38, seed=0, fill=(105, 105, 102), glint=(185, 188, 185)):
    """Wet footprints on a floor. project(x, z) → screen point on the floor plane."""
    r = np.random.default_rng(seed)
    z, k = z_from, 0
    while z > z_to:
        s = -1 if k % 2 else 1
        x = s * .07 + r.normal(0, .01)
        p0, p1 = project(x - .045, z), project(x + .045, z - .12)
        box = [min(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[0], p1[0]), max(p0[1], p1[1])]
        dr.ellipse(box, fill=fill)
        dr.ellipse([box[0] + 1, box[1], box[0] + (box[2] - box[0]) * .4, box[1] + (box[3] - box[1]) * .4],
                   fill=glint)
        z -= step
        k += 1
