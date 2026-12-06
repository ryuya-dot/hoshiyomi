"""Crayon-on-paper rendering engine.

Everything is drawn procedurally: wobbly lines, scribble fills and grainy
crayon texture on a paper background. Lines "boil" (re-jitter a few times a
second) like hand-drawn animation.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(HERE, "assets", "fonts", "Yomogi-Regular.woff2")

C = dict(
    black=(42, 40, 48),
    red=(210, 58, 50),
    green=(70, 148, 70),
    lime=(150, 196, 70),
    yellow=(246, 198, 46),
    orange=(236, 130, 40),
    blue=(56, 110, 196),
    sky=(120, 180, 228),
    pink=(236, 120, 160),
    brown=(140, 92, 56),
    tan=(214, 172, 110),
    gray=(128, 126, 134),
    white=(252, 250, 244),
    purple=(132, 84, 172),
)

# ---------------------------------------------------------------- textures
_TEX = {}


def _blur(a, radius, lo, hi):
    u8 = (np.clip((a - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)
    b = np.asarray(Image.fromarray(u8).filter(ImageFilter.GaussianBlur(radius)), np.float32) / 255
    return b * (hi - lo) + lo


def _textures():
    if _TEX:
        return _TEX
    r = np.random.default_rng(1234)
    # paper: warm off-white with soft blotches and fibres
    base = np.array([247, 242, 229], np.float32) / 255
    blot = r.normal(0, 1, (H // 40, W // 40)).astype(np.float32)
    blot = np.asarray(Image.fromarray(blot).resize((W, H), Image.BICUBIC))
    fib = _blur(r.normal(0, 1, (H, W)), 0.7, -3, 3) * 1.5
    paper = base[None, None, :] * (1 + 0.012 * blot[..., None] + 0.025 * fib[..., None])
    # vignette
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
    paper *= (1 - 0.06 * d)[..., None]
    _TEX["paper"] = np.clip(paper, 0, 1).astype(np.float32)

    # crayon grain: fine noise + horizontal streaks (wax skipping over paper tooth)
    fine = _blur(r.random((H, W)), 0.8, 0, 1)
    streak = r.random((H // 2, W // 7)).astype(np.float32)
    streak = np.asarray(Image.fromarray(streak).resize((W, H), Image.BILINEAR))
    g = 0.6 * fine + 0.4 * streak
    lo, hi = np.percentile(g, 2), np.percentile(g, 98)
    _TEX["grain"] = np.clip((g - lo) / (hi - lo), 0, 1).astype(np.float32)
    return _TEX


def set_size(w, h):
    """Switch canvas size (e.g. 1080x1920 for TikTok / Shorts). Call before rendering."""
    global W, H
    if (w, h) != (W, H):
        W, H = w, h
        _TEX.clear()


_FONTS = {}


def font(size):
    if size not in _FONTS:
        _FONTS[size] = ImageFont.truetype(FONT_PATH, size)
    return _FONTS[size]


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self):
        t = _textures()
        self.img = t["paper"].copy()
        self.grain = t["grain"]

    def ink(self, x0, y0, mask, color, opacity=0.95, grainy=True):
        """Composite a float mask (h, w) at (x0, y0) as crayon of `color`."""
        h, w = mask.shape
        X0, Y0 = max(x0, 0), max(y0, 0)
        X1, Y1 = min(x0 + w, W), min(y0 + h, H)
        if X1 <= X0 or Y1 <= Y0:
            return
        m = mask[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
        if grainy:
            g = self.grain[Y0:Y1, X0:X1]
            a = np.clip((m - (1 - g) * 0.72) * 1.9, 0, 1) * opacity
        else:
            a = m * opacity
        col = np.array(color, np.float32) / 255
        reg = self.img[Y0:Y1, X0:X1]
        # slightly multiplicative mix so overlapping crayon darkens like wax
        mixed = reg * (1 - a[..., None]) + (col * (0.75 + 0.25 * reg)) * a[..., None]
        self.img[Y0:Y1, X0:X1] = mixed

    def to_image(self):
        return Image.fromarray((np.clip(self.img, 0, 1) * 255).astype(np.uint8))


# ---------------------------------------------------------------- geometry
def resample(pts, step=6.0):
    pts = np.asarray(pts, np.float32)
    if len(pts) < 2:
        return pts
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    total = cum[-1]
    if total < 1e-3:
        return pts[:1]
    n = max(2, int(total / step) + 1)
    s = np.linspace(0, total, n)
    return np.stack([np.interp(s, cum, pts[:, 0]), np.interp(s, cum, pts[:, 1])], 1)


def poly_len(pts):
    pts = np.asarray(pts, np.float32)
    if len(pts) < 2:
        return 0.0
    return float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())


def wobble(pts, amp, seed):
    """Offset a resampled polyline along its normals with smooth noise."""
    pts = resample(pts)
    if len(pts) < 3:
        return pts
    r = np.random.default_rng(seed)
    d = np.gradient(pts, axis=0)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-6
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]) / 90.0
    off = np.zeros(len(pts), np.float32)
    for f, wgt in ((0.9, 0.6), (2.3, 0.3), (5.1, 0.1)):
        off += wgt * np.sin(s * f * r.uniform(0.7, 1.3) + r.uniform(0, 6.28))
    return pts + nrm * (off * amp)[:, None]


def cut(pts, q):
    """First q fraction (by length) of polyline."""
    if q >= 1:
        return pts
    if q <= 0 or len(pts) < 2:
        return pts[:1]
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    target = q * cum[-1]
    k = int(np.searchsorted(cum, target))
    k = max(1, min(k, len(pts) - 1))
    t = (target - cum[k - 1]) / max(seg[k - 1], 1e-6)
    end = pts[k - 1] + (pts[k] - pts[k - 1]) * t
    return np.vstack([pts[:k], end[None]])


def ellipse(cx, cy, rx, ry=None, start=None, sweep=None, n=64, seed=0):
    ry = rx if ry is None else ry
    r = np.random.default_rng(seed)
    start = r.uniform(0, 6.28) if start is None else start
    sweep = 2 * math.pi + 0.35 if sweep is None else sweep
    a = start + np.linspace(0, sweep, n)
    return np.stack([cx + rx * np.cos(a), cy + ry * np.sin(a)], 1)


# ---------------------------------------------------------------- primitives
class Stroke:
    """A crayon line (or a scribble fill when fill=True) along points."""

    def __init__(self, pts, color="black", width=9, fill=False, opacity=0.95,
                 amp=None, seed=None, closed=False, hatch_angle=None):
        self.pts = np.asarray(pts, np.float32)
        if closed and not fill:
            self.pts = np.vstack([self.pts, self.pts[:1], self.pts[:1] + (self.pts[1:2] - self.pts[:1]) * 0.2])
        self.color = C.get(color, color) if isinstance(color, str) else color
        self.width = width
        self.fill = fill
        self.opacity = opacity
        self.amp = (2.2 if not fill else 1.5) if amp is None else amp
        self.seed = seed if seed is not None else int(abs(self.pts.sum() * 13)) % 100000
        self.hatch_angle = hatch_angle
        if fill:
            x0, y0 = self.pts.min(0)
            x1, y1 = self.pts.max(0)
            self.length = (x1 - x0) * (y1 - y0) / 60.0 + 80  # fills draw fast
        else:
            self.length = poly_len(self.pts)

    def render(self, cv, q, boil):
        seed = self.seed * 31 + boil
        if self.fill:
            self._render_fill(cv, q, seed)
        else:
            self._render_line(cv, q, seed)

    def _render_line(self, cv, q, seed):
        base = wobble(self.pts, self.amp, self.seed)
        pts = wobble(base, 1.1, seed)
        pts = cut(pts, q)
        if len(pts) < 2:
            return
        pad = int(self.width * 2 + 6)
        x0, y0 = np.floor(pts.min(0)).astype(int) - pad
        x1, y1 = np.ceil(pts.max(0)).astype(int) + pad
        im = Image.new("L", (int(x1 - x0), int(y1 - y0)), 0)
        dr = ImageDraw.Draw(im)
        local = pts - [x0, y0]
        r = np.random.default_rng(seed)
        w = self.width
        dr.line([tuple(p) for p in local], fill=255, width=int(w), joint="curve")
        off = r.normal(0, w * 0.18, 2)
        dr.line([tuple(p + off) for p in local], fill=200, width=max(1, int(w * 0.7)), joint="curve")
        for p in (local[0], local[-1]):  # rounded crayon tips
            dr.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=255)
        m = np.asarray(im.filter(ImageFilter.GaussianBlur(0.9)), np.float32) / 255
        cv.ink(int(x0), int(y0), m, self.color, self.opacity)

    def _render_fill(self, cv, q, seed):
        poly = wobble(np.vstack([self.pts, self.pts[:1]]), self.amp, self.seed)
        pad = 12
        x0, y0 = np.floor(poly.min(0)).astype(int) - pad
        x1, y1 = np.ceil(poly.max(0)).astype(int) + pad
        w, h = int(x1 - x0), int(y1 - y0)
        r = np.random.default_rng(self.seed)
        ang = self.hatch_angle if self.hatch_angle is not None else r.uniform(-0.9, -0.4)
        d = np.array([math.cos(ang), math.sin(ang)])
        n = np.array([-d[1], d[0]])
        ctr = np.array([w / 2, h / 2])
        corners = np.array([[0, 0], [w, 0], [0, h], [w, h]]) - ctr
        proj = corners @ n
        L = math.hypot(w, h)
        spacing = 9.0
        offs = np.arange(proj.min(), proj.max() + spacing, spacing)
        zig = []
        for i, o in enumerate(offs):
            c = ctr + n * (o + r.normal(0, 1.5))
            a, b = c - d * L / 2, c + d * L / 2
            zig += [a, b] if i % 2 == 0 else [b, a]
        zig = np.array(zig)
        zig = cut(zig, q)
        if len(zig) < 2:
            return
        hatch = Image.new("L", (w, h), 0)
        ImageDraw.Draw(hatch).line([tuple(p) for p in zig], fill=255, width=13, joint="curve")
        mask = Image.new("L", (w, h), 0)
        jit = wobble(poly, 1.0, seed) - [x0, y0]
        ImageDraw.Draw(mask).polygon([tuple(p) for p in jit], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(1.5))
        m = (np.asarray(hatch.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255) * \
            (np.asarray(mask, np.float32) / 255)
        cv.ink(int(x0), int(y0), m, self.color, self.opacity * 0.88)


class Text:
    """Hand-lettered text, written on left to right."""

    def __init__(self, x, y, text, size=80, color="black", anchor="mm", opacity=0.95):
        self.x, self.y, self.text, self.size = x, y, text, size
        self.color = C.get(color, color) if isinstance(color, str) else color
        self.anchor, self.opacity = anchor, opacity
        self.length = max(1, len(text)) * size * 0.9
        self._mask = None

    def _build(self):
        f = font(self.size)
        lines = self.text.split("\n")
        bbs = [f.getbbox(l or " ") for l in lines]
        lh = int(self.size * 1.25)
        tw = max(b[2] for b in bbs) + 20
        th = lh * len(lines) + 20
        im = Image.new("L", (tw, th), 0)
        dr = ImageDraw.Draw(im)
        for i, l in enumerate(lines):
            lw = bbs[i][2]
            dx = (tw - 20 - lw) / 2 if self.anchor[0] == "m" else 0
            # draw twice, slightly offset, for a thick waxy look
            dr.text((10 + dx, 10 + i * lh), l, font=f, fill=255,
                    stroke_width=max(1, self.size // 28), stroke_fill=255)
        self._mask = np.asarray(im.filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255
        ax = {"l": 0, "m": 0.5, "r": 1}[self.anchor[0]]
        ay = {"t": 0, "m": 0.5, "b": 1}[self.anchor[1]]
        self.ox = int(self.x - tw * ax)
        self.oy = int(self.y - th * ay)

    def render(self, cv, q, boil):
        if self._mask is None:
            self._build()
        m = self._mask
        if q < 1:
            cols = int(m.shape[1] * q)
            m = m.copy()
            m[:, cols:] = 0
        r = np.random.default_rng(boil * 7 + len(self.text))
        dx, dy = r.integers(-1, 2, 2)
        cv.ink(self.ox + int(dx), self.oy + int(dy), m, self.color, self.opacity)


# ---------------------------------------------------------------- elements
class Element:
    """A group of strokes that draws itself on between at and at+dur."""

    def __init__(self, parts, at=0.0, dur=1.0, until=None, name="", sfx=None, scribble=None,
                 shake=0.0, punch=0.0, flash=0.0):
        """sfx: sound played when the element starts ("impact", "whoosh", "fall", "pop",
        "ding", "stamp"). scribble: crayon scratching sound while drawing (default: on
        when dur >= 0.4). shake / punch / flash: camera shake, zoom punch and white
        flash strengths triggered at `at` — use them for impact moments."""
        self.parts = [p for p in parts if p is not None]
        self.at, self.dur, self.until, self.name = at, dur, until, name
        self.sfx, self.shake, self.punch, self.flash = sfx, shake, punch, flash
        self.scribble = (dur >= 0.4) if scribble is None else scribble
        self.total = sum(p.length for p in self.parts) or 1

    def render(self, cv, t, boil):
        if t < self.at or (self.until is not None and t >= self.until):
            return
        p = 1.0 if self.dur <= 0 else min(1.0, (t - self.at) / self.dur)
        p = 1 - (1 - p) ** 1.6  # ease out
        drawn = p * self.total
        acc = 0.0
        for part in self.parts:
            if drawn <= acc:
                break
            q = min(1.0, (drawn - acc) / max(part.length, 1e-6))
            part.render(cv, q, boil)
            acc += part.length


class Counter:
    """A number that counts up while the element draws (e.g. 0 → 1,000億円)."""

    def __init__(self, x, y, start, end, size=160, color="red", prefix="", suffix="",
                 geometric=True, decimals=0, jp=False):
        self.jp = jp
        self.x, self.y, self.start, self.end = x, y, start, end
        self.size, self.color, self.prefix, self.suffix = size, color, prefix, suffix
        self.geometric = geometric and start > 0 and end > 0
        self.decimals = decimals
        self.length = 1500.0
        self._cache = {}

    def value(self, q):
        if q >= 1:
            return self.end
        if self.geometric:
            return self.start * (self.end / self.start) ** q
        return self.start + (self.end - self.start) * q

    def render(self, cv, q, boil):
        v = self.value(q)
        txt = f"{self.prefix}{jp_number(v) if self.jp else f'{v:,.{self.decimals}f}'}{self.suffix}"
        t = self._cache.get(txt)
        if t is None:
            if len(self._cache) > 64:
                self._cache.clear()
            t = self._cache[txt] = Text(self.x, self.y, txt, self.size, self.color)
        t.render(cv, 1.0, boil)


def jp_number(v):
    """1234567890 -> '12億' style (rounded), for big-number counters."""
    for unit, n in (("兆", 1e12), ("億", 1e8), ("万", 1e4)):
        if v >= n:
            if unit == "億" and v < 1e10 and int(v % 1e8 / 1e4) >= 1000:
                return f"{int(v // 1e8)}億{int(v % 1e8 / 1e4 // 100 * 100)}万"  # 1億3400万
            return f"{v / n:.0f}{unit}"
    return f"{v:,.0f}"
