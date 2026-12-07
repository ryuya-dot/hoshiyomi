"""A small library of crayon doodles. Each returns a list of Stroke/Text parts."""
import math

import numpy as np

from crayon import Stroke, Text, ellipse


def line(x1, y1, x2, y2, color="black", width=9):
    return [Stroke([(x1, y1), (x2, y2)], color, width)]


def arrow(x1, y1, x2, y2, color="black", width=10, head=34):
    a = math.atan2(y2 - y1, x2 - x1)
    h1 = (x2 - head * math.cos(a - 0.5), y2 - head * math.sin(a - 0.5))
    h2 = (x2 - head * math.cos(a + 0.5), y2 - head * math.sin(a + 0.5))
    return [Stroke([(x1, y1), (x2, y2)], color, width),
            Stroke([h1, (x2, y2), h2], color, width)]


def circle(cx, cy, r, color="black", fill=None, width=9, seed=0):
    parts = []
    if fill:
        parts.append(Stroke(ellipse(cx, cy, r, n=48, sweep=2 * math.pi, seed=seed)[:-1], fill, fill=True))
    if color:
        parts.append(Stroke(ellipse(cx, cy, r * 1.02, seed=seed + 1), color, width))
    return parts


def rect(x, y, w, h, color="black", fill=None, width=9):
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    parts = []
    if fill:
        parts.append(Stroke(pts, fill, fill=True))
    if color:
        parts.append(Stroke(pts, color, width, closed=True))
    return parts


def poly(pts, color="black", fill=None, width=9):
    parts = []
    if fill:
        parts.append(Stroke(pts, fill, fill=True))
    if color:
        parts.append(Stroke(pts, color, width, closed=True))
    return parts


def underline(x, y, w, color="red", width=10):
    return [Stroke([(x, y), (x + w * 0.5, y + 6), (x + w, y - 4)], color, width)]


def scribble_circle(cx, cy, rx, ry, color="red", width=9):
    return [Stroke(ellipse(cx, cy, rx, ry, sweep=2 * math.pi * 1.15, seed=3), color, width)]


def sparkle(x, y, s=1.0, color="yellow"):
    r = 28 * s
    return [Stroke([(x - r, y), (x + r, y)], color, 8),
            Stroke([(x, y - r), (x, y + r)], color, 8),
            Stroke([(x - r * .55, y - r * .55), (x + r * .55, y + r * .55)], color, 6),
            Stroke([(x - r * .55, y + r * .55), (x + r * .55, y - r * .55)], color, 6)]


def tulip(x, y, s=1.0, color="red", striped=False, stem=True):
    """x, y = bottom of stem."""
    parts = []
    top = y - 260 * s
    if stem:
        parts += [Stroke([(x, y), (x - 6 * s, y - 120 * s), (x, top + 40 * s)], "green", 11 * s)]
        leaf_l = [(x - 4 * s, y - 20 * s), (x - 90 * s, y - 120 * s), (x - 70 * s, y - 190 * s), (x - 10 * s, y - 80 * s)]
        leaf_r = [(x + 2 * s, y - 40 * s), (x + 80 * s, y - 110 * s), (x + 60 * s, y - 170 * s), (x + 8 * s, y - 90 * s)]
        parts += poly(leaf_l, "green", "lime", 8 * s) + poly(leaf_r, "green", "lime", 8 * s)
    cup = [(x - 70 * s, top - 90 * s), (x - 35 * s, top - 40 * s), (x, top - 105 * s), (x + 35 * s, top - 40 * s),
           (x + 70 * s, top - 90 * s), (x + 62 * s, top - 5 * s), (x, top + 45 * s), (x - 62 * s, top - 5 * s)]
    parts += poly(cup, "black", color, 9 * s)
    if striped:
        for dx in (-38, 0, 38):
            parts.append(Stroke([(x + dx * s, top - 70 * s + abs(dx) * 0.4 * s), (x + dx * 0.8 * s, top + 20 * s)],
                                "white", 10 * s))
    return parts


def coin(x, y, r=50, label="¥"):
    return (circle(x, y, r, "brown", "yellow", 8, seed=int(x)) +
            [Stroke(ellipse(x, y, r * 0.72, seed=int(y)), "orange", 5)] +
            [Text(x, y + 2, label, int(r * 1.1), "brown")])


def coin_pile(x, y, n=6, r=42):
    parts = []
    for i in range(n):
        cx = x + ((i % 3) - 1) * r * 1.5 + (i // 3) * r * 0.75
        cy = y - (i // 3) * r * 1.1
        parts += coin(cx, cy, r)
    return parts


def money_bag(x, y, s=1.0, label="¥"):
    """x, y = bottom centre."""
    body = [(x - 95 * s, y - 20 * s), (x - 105 * s, y - 120 * s), (x - 50 * s, y - 190 * s), (x - 30 * s, y - 215 * s),
            (x + 30 * s, y - 215 * s), (x + 50 * s, y - 190 * s), (x + 105 * s, y - 120 * s), (x + 95 * s, y - 20 * s)]
    ears = [(x - 30 * s, y - 215 * s), (x - 55 * s, y - 265 * s), (x, y - 240 * s), (x + 55 * s, y - 265 * s),
            (x + 30 * s, y - 215 * s)]
    return (poly(body, "brown", "tan", 9 * s) + poly(ears, "brown", "tan", 8 * s) +
            [Stroke([(x - 40 * s, y - 212 * s), (x + 40 * s, y - 212 * s)], "brown", 10 * s),
             Text(x, y - 100 * s, label, int(100 * s), "brown")])


def house(x, y, s=1.0, wall="tan", roof="red"):
    """x, y = bottom-left."""
    w, h = 300 * s, 200 * s
    parts = rect(x, y - h, w, h, "black", wall, 9 * s)
    parts += poly([(x - 30 * s, y - h), (x + w / 2, y - h - 150 * s), (x + w + 30 * s, y - h)], "black", roof, 9 * s)
    parts += rect(x + w * 0.4, y - 110 * s, 60 * s, 110 * s, "black", "brown", 7 * s)
    parts += rect(x + 30 * s, y - 160 * s, 70 * s, 60 * s, "black", "sky", 7 * s)
    parts += rect(x + w - 100 * s, y - 160 * s, 70 * s, 60 * s, "black", "sky", 7 * s)
    return parts


def person(x, y, s=1.0, shirt="blue", mood="smile", arms="down", hat=None, wig=False):
    """x, y = feet."""
    hy = y - 300 * s
    parts = []
    if wig:  # 18th-century curly wig (Newton etc.)
        for k in range(11):
            a = math.radians(170 + k * 20)
            r = 62 * s if 190 < 170 + k * 20 < 350 else 66 * s
            cx_, cy_ = x + r * math.cos(a), hy + r * math.sin(a) + (40 * s if k in (0, 10) else 0)
            parts += circle(cx_, cy_, 22 * s, "gray", (225, 222, 215), 5 * s, seed=k)
        for side in (-1, 1):
            parts += circle(x + side * 66 * s, hy + 70 * s, 22 * s, "gray", (225, 222, 215), 5 * s, seed=20 + side)
    parts += circle(x, hy, 52 * s, "black", "white", 8 * s, seed=int(x) % 97)
    # eyes
    parts += [Stroke([(x - 18 * s, hy - 12 * s), (x - 18 * s, hy - 2 * s)], "black", 9 * s),
              Stroke([(x + 18 * s, hy - 12 * s), (x + 18 * s, hy - 2 * s)], "black", 9 * s)]
    if mood == "smile":
        parts.append(Stroke(ellipse(x, hy + 12 * s, 24 * s, 16 * s, start=0.3, sweep=2.5, n=16), "black", 7 * s))
    elif mood == "sad":
        parts.append(Stroke(ellipse(x, hy + 34 * s, 22 * s, 14 * s, start=math.pi + 0.4, sweep=2.3, n=16), "black", 7 * s))
        parts.append(Stroke([(x + 34 * s, hy - 4 * s), (x + 36 * s, hy + 18 * s)], "sky", 9 * s))  # tear
    elif mood == "shock":
        parts += circle(x, hy + 24 * s, 12 * s, "black", None, 7 * s)
    elif mood == "greedy":
        parts.append(Stroke(ellipse(x, hy + 10 * s, 28 * s, 20 * s, start=0.1, sweep=2.9, n=16), "black", 8 * s))
        parts += [Text(x - 19 * s, hy - 8 * s, "¥", int(30 * s), "orange"), Text(x + 19 * s, hy - 8 * s, "¥", int(30 * s), "orange")]
    if hat == "top":
        parts += rect(x - 40 * s, hy - 150 * s, 80 * s, 100 * s, "black", "black", 7 * s)
        parts += line(x - 70 * s, hy - 48 * s, x + 70 * s, hy - 48 * s, "black", 12 * s)
    body = [(x - 55 * s, y - 120 * s), (x - 40 * s, hy + 55 * s), (x + 40 * s, hy + 55 * s), (x + 55 * s, y - 120 * s)]
    parts += poly(body, "black", shirt, 8 * s)
    sy = hy + 85 * s
    if arms == "up":
        parts += [Stroke([(x - 42 * s, sy), (x - 100 * s, sy - 50 * s), (x - 120 * s, sy - 120 * s)], "black", 9 * s),
                  Stroke([(x + 42 * s, sy), (x + 100 * s, sy - 50 * s), (x + 120 * s, sy - 120 * s)], "black", 9 * s)]
    elif arms == "hold":
        parts += [Stroke([(x - 42 * s, sy), (x - 80 * s, sy + 50 * s), (x - 20 * s, sy + 70 * s)], "black", 9 * s),
                  Stroke([(x + 42 * s, sy), (x + 80 * s, sy + 50 * s), (x + 20 * s, sy + 70 * s)], "black", 9 * s)]
    elif arms == "head":
        parts += [Stroke([(x - 42 * s, sy), (x - 95 * s, sy - 40 * s), (x - 50 * s, hy - 30 * s)], "black", 9 * s),
                  Stroke([(x + 42 * s, sy), (x + 95 * s, sy - 40 * s), (x + 50 * s, hy - 30 * s)], "black", 9 * s)]
    else:
        parts += [Stroke([(x - 42 * s, sy), (x - 80 * s, sy + 60 * s), (x - 85 * s, y - 120 * s)], "black", 9 * s),
                  Stroke([(x + 42 * s, sy), (x + 80 * s, sy + 60 * s), (x + 85 * s, y - 120 * s)], "black", 9 * s)]
    parts += [Stroke([(x - 25 * s, y - 120 * s), (x - 35 * s, y)], "black", 10 * s),
              Stroke([(x + 25 * s, y - 120 * s), (x + 35 * s, y)], "black", 10 * s)]
    return parts


def ship(x, y, s=1.0):
    """x, y = waterline centre."""
    hull = [(x - 200 * s, y - 60 * s), (x + 220 * s, y - 60 * s), (x + 150 * s, y + 20 * s), (x - 160 * s, y + 20 * s)]
    parts = poly(hull, "black", "brown", 9 * s)
    parts += line(x, y - 60 * s, x, y - 330 * s, "black", 10 * s)
    parts += poly([(x + 8 * s, y - 320 * s), (x + 160 * s, y - 120 * s), (x + 8 * s, y - 100 * s)], "black", "white", 8 * s)
    parts += poly([(x - 8 * s, y - 290 * s), (x - 150 * s, y - 110 * s), (x - 8 * s, y - 100 * s)], "black", "white", 8 * s)
    parts += [Stroke([(x, y - 330 * s), (x + 60 * s, y - 315 * s), (x, y - 300 * s)], "red", 8 * s)]
    wave = [(x - 320 * s + i * 20 * s, y + 40 * s + 10 * s * math.sin(i * 1.2)) for i in range(33)]
    parts.append(Stroke(wave, "blue", 9 * s))
    return parts


def windmill(x, y, s=1.0):
    """x, y = bottom centre."""
    tower = [(x - 70 * s, y), (x - 40 * s, y - 260 * s), (x + 40 * s, y - 260 * s), (x + 70 * s, y)]
    parts = poly(tower, "black", "tan", 8 * s)
    parts += rect(x - 20 * s, y - 70 * s, 40 * s, 70 * s, "black", "brown", 6 * s)
    hx, hy = x, y - 250 * s
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        ex, ey = hx + 190 * s * math.cos(a), hy + 190 * s * math.sin(a)
        px, py = -math.sin(a) * 30 * s, math.cos(a) * 30 * s
        parts += poly([(hx, hy), (ex, ey), (ex + px, ey + py), (hx + px * 0.3, hy + py * 0.3)], "black", "white", 6 * s)
    parts += circle(hx, hy, 14 * s, "black", "black", 6 * s)
    return parts


def dutch_flag(x, y, w=210, h=140):
    return (rect(x, y, w, h / 3, None, "red") + rect(x, y + h / 3, w, h / 3, None, "white") +
            rect(x, y + 2 * h / 3, w, h / 3, None, "blue") + rect(x, y, w, h, "black", None, 7) +
            line(x, y, x, y + h + 140, "brown", 10))


def contract(x, y, s=1.0, title="約束"):
    """x, y = top-left."""
    w, h = 240 * s, 300 * s
    parts = rect(x, y, w, h, "black", None, 8 * s)
    parts.append(Text(x + w / 2, y + 50 * s, title, int(54 * s), "black"))
    for i in range(4):
        yy = y + (110 + i * 38) * s
        parts.append(Stroke([(x + 30 * s, yy), (x + w - 30 * s - (i == 3) * 70 * s, yy)], "gray", 6 * s))
    sig = [(x + 110 * s + i * 9 * s, y + h - 40 * s + 14 * s * math.sin(i * 1.4)) for i in range(12)]
    parts.append(Stroke(sig, "blue", 6 * s))
    return parts


def chart(x, y, w, h, values, color="green", axes=True, width=12):
    """x, y = bottom-left of plot area. values in 0..1."""
    parts = []
    if axes:
        parts += [Stroke([(x, y - h - 20), (x, y), (x + w + 20, y)], "black", 9)]
    n = len(values)
    pts = [(x + 20 + (w - 40) * i / (n - 1), y - 20 - (h - 40) * v) for i, v in enumerate(values)]
    parts.append(Stroke(pts, color, width, amp=1.2))
    return parts


def chart_points(x, y, w, h, values):
    n = len(values)
    return [(x + 20 + (w - 40) * i / (n - 1), y - 20 - (h - 40) * v) for i, v in enumerate(values)]


def equals(x, y, s=1.0, color="black"):
    return [Stroke([(x - 40 * s, y - 15 * s), (x + 40 * s, y - 15 * s)], color, 11 * s),
            Stroke([(x - 40 * s, y + 15 * s), (x + 40 * s, y + 15 * s)], color, 11 * s)]


def question(x, y, size=140, color="red"):
    return [Text(x, y, "？", size, color)]


def burst(x, y, r=150, color="red", fill="yellow"):
    pts = []
    for i in range(16):
        rr = r if i % 2 == 0 else r * 0.62
        a = i * math.pi / 8
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    return poly(pts, color, fill, 8)


def crack(x, y, h=300, color="black"):
    pts = [(x, y)]
    for i in range(1, 8):
        pts.append((x + (25 if i % 2 else -25), y + h * i / 7))
    return [Stroke(pts, color, 10)]


# ---------------------------------------------------------------- more icons
def pizza(cx, cy, r):
    parts = circle(cx, cy, r, "brown", "tan", 9, seed=11)
    parts += [Stroke(ellipse(cx, cy, r * 0.84, n=48, sweep=2 * math.pi, seed=12)[:-1], "yellow", fill=True)]
    for k in range(3):
        a = k * math.pi / 3 + 0.3
        parts.append(Stroke([(cx - r * math.cos(a), cy - r * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))],
                            "brown", 6))
    for k in range(7):
        a = k * 2 * math.pi / 7 + 0.5
        rr = r * (0.5 if k % 2 else 0.62)
        parts += circle(cx + rr * math.cos(a), cy + rr * math.sin(a), r * 0.12, None, "red", seed=k)
    return parts


def btc(cx, cy, r):
    parts = circle(cx, cy, r, "brown", "orange", 9, seed=21)
    parts += [Stroke(ellipse(cx, cy, r * 0.76, seed=22), "yellow", 6)]
    parts += [Stroke([(cx - r * 0.12, cy - r * 0.62), (cx - r * 0.12, cy + r * 0.62)], "white", 7),
              Stroke([(cx + r * 0.12, cy - r * 0.62), (cx + r * 0.12, cy + r * 0.62)], "white", 7),
              Text(cx, cy + r * 0.03, "B", int(r * 1.15), "white")]
    return parts


def apple(cx, cy, r):
    body = [(cx + r * 0.95 * math.cos(a) * (1 - 0.12 * math.sin(a)), cy + r * 0.9 * math.sin(a))
            for a in np.linspace(0, 2 * math.pi, 28)[:-1]]
    parts = poly(body, "black", "red", 8)
    parts += [Stroke([(cx, cy - r * 0.8), (cx + r * 0.1, cy - r * 1.2)], "brown", 9)]
    parts += poly([(cx + r * 0.1, cy - r * 1.0), (cx + r * 0.55, cy - r * 1.25), (cx + r * 0.6, cy - r * 0.95)], "green", "lime", 6)
    return parts


def banknote(cx, cy, w, label="100兆", color=(170, 210, 150)):
    h = w * 0.5
    parts = rect(cx - w / 2, cy - h / 2, w, h, "green", color, 8)
    parts += rect(cx - w / 2 + w * 0.06, cy - h / 2 + h * 0.12, w * 0.88, h * 0.76, "green", None, 5)
    parts += circle(cx + w * 0.26, cy, h * 0.24, "green", None, 6, seed=31)
    parts.append(Text(cx - w * 0.12, cy, label, int(min(h * 0.36, w * 0.58 / max(len(label), 1) * 1.15)), "green"))
    return parts


def printer(cx, cy, s=1.0, note_label="100兆"):
    parts = rect(cx - 90 * s, cy - 190 * s, 180 * s, 90 * s, "black", "white", 7 * s)  # paper tray
    parts += rect(cx - 170 * s, cy - 110 * s, 340 * s, 170 * s, "black", "gray", 9 * s)
    parts += circle(cx + 120 * s, cy - 60 * s, 14 * s, "black", "green", 5 * s, seed=33)
    parts += banknote(cx, cy + 100 * s, 260 * s, note_label)
    return parts


def bread(cx, cy, w):
    h = w * 0.55
    pts = [(cx - w / 2, cy + h / 2)] + [(cx + (w / 2) * math.cos(a), cy + h / 2 - h * math.sin(a))
                                        for a in np.linspace(math.pi, 0, 14)] + [(cx + w / 2, cy + h / 2)]
    parts = poly(pts, "brown", "tan", 9)
    for k in (-1, 0, 1):
        parts.append(Stroke([(cx + k * w * 0.22 - w * 0.06, cy - h * 0.05), (cx + k * w * 0.22 + w * 0.08, cy - h * 0.3)],
                            "brown", 7))
    return parts


def laptop(cx, cy, w):
    h = w * 0.62
    parts = rect(cx - w / 2, cy - h, w, h, "black", "sky", 9)
    parts += poly([(cx - w / 2 - w * 0.08, cy + h * 0.16), (cx - w / 2, cy), (cx + w / 2, cy),
                   (cx + w / 2 + w * 0.08, cy + h * 0.16)], "black", "gray", 8)
    return parts


def speech_bubble(cx, cy, w, h, text, size, tail=(0, 1), color="black"):
    tx, ty = cx + tail[0] * w * 0.2, cy + h / 2 + h * 0.35 * tail[1]
    parts = poly([(cx - w * 0.12, cy + h * 0.4), (tx, ty), (cx + w * 0.05, cy + h * 0.42)], "black", "white", 7)
    parts += [Stroke(ellipse(cx, cy, w / 2, h / 2, n=56, sweep=2 * math.pi, seed=41)[:-1], "white", fill=True, opacity=1.0),
              Stroke(ellipse(cx, cy, w / 2, h / 2, seed=42), "black", 8),
              Text(cx, cy, text, size, color)]
    return parts


def mini_chart(cx, cy, h, up=True):
    w = h * 1.2
    x0, y0 = cx - w / 2, cy + h / 2
    vals = [0.1, 0.2, 0.35, 0.6, 0.95] if up else [0.95, 0.8, 0.5, 0.25, 0.05]
    pts = [(x0 + 20 + (w - 40) * i / 4, y0 - 20 - (h - 40) * v) for i, v in enumerate(vals)]
    parts = [Stroke([(x0, y0 - h), (x0, y0), (x0 + w, y0)], "black", 8)]
    parts += [Stroke(pts, "green" if up else "red", 12)]
    return parts


def stone_money(cx, cy, r):
    """Yap-style rai: a big stone disc with a hole in the middle."""
    paper = (244, 239, 226)
    parts = circle(cx, cy, r, "black", (176, 170, 160), 10, seed=51)
    parts += circle(cx, cy, r * 0.2, "black", paper, 8, seed=52)
    for k in range(5):  # chisel marks
        a = 0.6 + k * 1.2
        parts.append(Stroke([(cx + r * 0.45 * math.cos(a), cy + r * 0.45 * math.sin(a)),
                             (cx + r * 0.75 * math.cos(a + 0.15), cy + r * 0.75 * math.sin(a + 0.15))], "gray", 6))
    return parts


def burger(cx, cy, w):
    h = w * 0.75
    top = [(cx - w / 2, cy - h * 0.05)] + [(cx + (w / 2) * math.cos(a), cy - h * 0.05 - h * 0.5 * math.sin(a))
                                           for a in np.linspace(math.pi, 0, 14)]
    parts = poly(top, "brown", "tan", 8)
    parts.append(Stroke([(cx - w * 0.5, cy + h * 0.02)] + [(cx - w * 0.5 + w * k / 8, cy + h * (0.02 + 0.06 * (k % 2)))
                                                         for k in range(1, 9)], "green", 12))
    parts += rect(cx - w * 0.48, cy + h * 0.08, w * 0.96, h * 0.16, "black", "brown", 7)
    parts += rect(cx - w * 0.5, cy + h * 0.26, w, h * 0.18, "brown", "tan", 8)
    for dx in (-0.2, 0, 0.2):
        parts.append(Stroke([(cx + w * dx - 6, cy - h * 0.32), (cx + w * dx + 6, cy - h * 0.3)], "white", 6))
    return parts


def bank(cx, cy, w):
    """A classic bank building with columns."""
    h = w * 0.8
    x0, y0 = cx - w / 2, cy + h / 2
    parts = poly([(x0 - w * 0.06, y0 - h * 0.62), (cx, y0 - h), (x0 + w * 1.06, y0 - h * 0.62)], "black", "tan", 8)
    parts += rect(x0, y0 - h * 0.62, w, h * 0.08, "black", "white", 7)
    for k in range(4):
        px = x0 + w * (0.12 + k * 0.25)
        parts += rect(px - w * 0.05, y0 - h * 0.54, w * 0.1, h * 0.44, "black", "white", 6)
    parts += rect(x0 - w * 0.04, y0 - h * 0.1, w * 1.08, h * 0.1, "black", "gray", 7)
    parts.append(Text(cx, y0 - h * 0.79, "銀行", int(w * 0.13), "brown"))
    return parts


def card(cx, cy, w, color="blue"):
    """A plastic payment card."""
    h = w * 0.63
    parts = rect(cx - w / 2, cy - h / 2, w, h, "black", color, 8)
    parts += rect(cx - w * 0.36, cy - h * 0.18, w * 0.18, h * 0.24, "brown", "yellow", 5)
    parts.append(Stroke([(cx - w * 0.36, cy + h * 0.22), (cx + w * 0.3, cy + h * 0.22)], "white", 8))
    parts.append(Stroke([(cx - w * 0.36, cy + h * 0.34), (cx + w * 0.05, cy + h * 0.34)], "white", 6))
    return parts


def coin_pile_label(x, y, n=6, r=42, label="鉄"):
    parts = []
    for i in range(n):
        cx = x + ((i % 3) - 1) * r * 1.5 + (i // 3) * r * 0.75
        cy = y - (i // 3) * r * 1.1
        parts += circle(cx, cy, r, "black", "gray", 7, seed=i)
        parts.append(Text(cx, cy + 2, label, int(r * 0.9), "black"))
    return parts


def hard_drive(cx, cy, w):
    h = w * 0.7
    parts = rect(cx - w / 2, cy - h / 2, w, h, "black", "gray", 8)
    parts += circle(cx - w * 0.08, cy, h * 0.33, "black", (215, 212, 205), 6, seed=61)
    parts += circle(cx - w * 0.08, cy, h * 0.07, "black", "black", 5, seed=62)
    parts.append(Stroke([(cx - w * 0.08, cy), (cx + w * 0.34, cy - h * 0.3)], "black", 7))
    return parts


def landfill(cx, cy, w):
    """A mound of rubbish."""
    h = w * 0.5
    pts = [(cx - w / 2, cy + h / 2), (cx - w * 0.35, cy), (cx - w * 0.15, cy - h * 0.3), (cx + w * 0.05, cy - h * 0.45),
           (cx + w * 0.25, cy - h * 0.2), (cx + w * 0.42, cy + h * 0.1), (cx + w / 2, cy + h / 2)]
    parts = poly(pts, "brown", "tan", 8)
    r = np.random.default_rng(7)
    for k in range(6):
        x = cx + r.uniform(-0.3, 0.3) * w
        y = cy + r.uniform(-0.1, 0.35) * h
        col = ["blue", "red", "green", "gray", "orange", "purple"][k]
        parts += rect(x - w * 0.04, y - w * 0.03, w * 0.08, w * 0.06, "black", col, 4)
    return parts


def gold_bar(cx, cy, w):
    h = w * 0.42
    parts = poly([(cx - w / 2, cy + h / 2), (cx - w * 0.36, cy - h / 2), (cx + w * 0.36, cy - h / 2), (cx + w / 2, cy + h / 2)],
                 "brown", "yellow", 9)
    parts.append(Stroke([(cx - w * 0.3, cy - h * 0.25), (cx + w * 0.1, cy - h * 0.25)], "white", 8))
    parts.append(Text(cx, cy + h * 0.1, "GOLD", int(h * 0.42), "brown"))
    return parts


def one_yen(cx, cy, r):
    parts = circle(cx, cy, r, "gray", (226, 226, 230), 8, seed=71)
    parts += [Stroke(ellipse(cx, cy, r * 0.8, seed=72), (180, 180, 186), 5)]
    parts.append(Text(cx, cy + r * 0.05, "1", int(r * 1.3), "gray"))
    return parts


def postage_stamp(cx, cy, h, label="1セント"):
    """A small paper stamp with perforated edges, a pink face and a tiny ship."""
    w = h * 0.8
    parts = rect(cx - w / 2, cy - h / 2, w, h, "black", "white", 7)
    r = w * 0.045
    n_x, n_y = 7, 9
    for i in range(n_x):  # perforation bites (top and bottom)
        x = cx - w / 2 + w * (i + 0.5) / n_x
        parts += circle(x, cy - h / 2, r, "gray", "white", 3, seed=200 + i)
        parts += circle(x, cy + h / 2, r, "gray", "white", 3, seed=220 + i)
    for j in range(n_y):
        y = cy - h / 2 + h * (j + 0.5) / n_y
        parts += circle(cx - w / 2, y, r, "gray", "white", 3, seed=240 + j)
        parts += circle(cx + w / 2, y, r, "gray", "white", 3, seed=260 + j)
    iw, ih = w * 0.76, h * 0.8
    parts += rect(cx - iw / 2, cy - ih / 2, iw, ih, "red", "pink", 6)
    parts += ship(cx + 8 * h / 900, cy + ih * 0.05, h / 900)
    parts.append(Text(cx, cy + ih * 0.36, label, int(min(ih * 0.13, iw * 0.9 / max(len(label), 1) * 1.1)), "black"))
    return parts


def mountain(cx, cy, h):
    """A simple snow-capped mountain, centred at cx, cy, about h tall."""
    w = h * 1.5
    base, top = cy + h / 2, cy - h / 2
    parts = poly([(cx - w / 2, base), (cx, top), (cx + w / 2, base)], "blue", "sky", 9)
    sx = w * 0.17
    parts += poly([(cx - sx, top + h * 0.23), (cx, top), (cx + sx, top + h * 0.23),
                   (cx + sx * 0.4, top + h * 0.3), (cx, top + h * 0.22), (cx - sx * 0.4, top + h * 0.3)],
                  "blue", "white", 6)
    return parts
