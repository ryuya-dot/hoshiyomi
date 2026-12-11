"""Write an episode once, get both a YouTube (16:9) and a TikTok/Shorts (9:16) video.

An episode module defines EPISODE = dict(slug, series, number, header_short, beats=[...], meta=...).
Each beat picks a layout ("stamp", "versus", "counter", "chart", "people", "list",
"icon_text", "question") with args, and gives narration per format:
    yt=[...]  sentences for the YouTube version (omit -> beat skipped there)
    tt=[...]  sentences for the TikTok version  (omit -> beat skipped there)
Words wrapped in 【】 are highlighted in the subtitles (and stripped for speech).
A step with on="word" fires exactly when that word is spoken.
"""
import crayon
import shapes as sh
from crayon import Counter, Element, Text

FORMATS = {
    "youtube": dict(
        size=(1920, 1080), box=(110, 90, 1810, 860),
        subtitle=dict(size=52, wrap=26, y=None),
        voice=dict(speed=0.98, half_tone=-1.0), hook_voice=dict(speed=1.04, half_tone=-1.5),
        progress=False, gap=0.32, lead=0.4, tail=0.7),
    "tiktok": dict(
        size=(1080, 1920), box=(70, 290, 1010, 1300),
        subtitle=dict(size=60, wrap=12, y=1470),
        voice=dict(speed=1.1, half_tone=-1.0), hook_voice=dict(speed=1.1, half_tone=-1.5),
        progress=True, gap=0.18, lead=0.15, tail=0.35),
}


# ---------------------------------------------------------------- geometry
class Box:
    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.w, self.h = x1 - x0, y1 - y0
        self.cx, self.cy = (x0 + x1) / 2, (y0 + y1) / 2
        self.tall = self.h > self.w

    def at(self, fx, fy):
        return self.x0 + self.w * fx, self.y0 + self.h * fy


def fit(text, max_w, max_size, max_h=None):
    """Largest font size (<= max_size) at which `text` fits in max_w (and max_h)."""
    f = crayon.font(100)
    lines = text.split("\n")
    width = max(f.getlength(l) for l in lines) or 1
    size = min(max_size, 100 * max_w / width * 0.96)
    if max_h:
        size = min(size, max_h / (len(lines) * 1.28))
    return int(max(36, size))


# ---------------------------------------------------------------- icons
def icon(spec, cx, cy, h):
    """spec: name or (name, {kwargs}). Draws the icon centred at cx, cy, about h tall."""
    name, kw = (spec, {}) if isinstance(spec, str) else spec
    if name == "tulip":
        s = h / 370
        return sh.tulip(cx, cy + h / 2, s, kw.get("color", "red"), kw.get("striped", True))
    if name == "house":
        s = h / 350
        return sh.house(cx - 150 * s, cy + h / 2, s)
    if name in ("person", "newton"):
        s = h / 370
        d = dict(shirt="purple", wig=True) if name == "newton" else {}
        d.update(kw)
        return sh.person(cx, cy + h / 2, s, d.get("shirt", "blue"), d.get("mood", "smile"),
                         d.get("arms", "down"), hat=d.get("hat"), wig=d.get("wig", False))
    if name == "money_bag":
        s = h / 270
        return sh.money_bag(cx, cy + h / 2, s, kw.get("label", "¥"))
    if name == "coin":
        return sh.coin(cx, cy, h / 2, kw.get("label", "¥"))
    if name == "dollar":
        return sh.coin(cx, cy, h / 2, "$")
    if name == "coins":
        return sh.coin_pile(cx, cy + h * 0.25, 6, h * 0.22)
    if name == "ship":
        s = h / 400
        return sh.ship(cx + 20 * s, cy + h * 0.3, s)
    if name == "windmill":
        s = h / 440
        return sh.windmill(cx, cy + h / 2, s)
    if name == "contract":
        s = h / 300
        return sh.contract(cx - 120 * s, cy - 150 * s, s, kw.get("label", "約束"))
    if name == "pizza":
        return sh.pizza(cx, cy, h / 2)
    if name == "pizzas":
        return sh.pizza(cx - h * 0.3, cy, h * 0.36) + sh.pizza(cx + h * 0.3, cy, h * 0.36)
    if name == "btc":
        return sh.btc(cx, cy, h / 2)
    if name == "apple":
        return sh.apple(cx, cy + h * 0.1, h * 0.4)
    if name == "banknote":
        return sh.banknote(cx, cy, h * 1.15, kw.get("label", "100兆"))
    if name == "printer":
        s = h / 400
        return sh.printer(cx, cy + 20 * s, s, kw.get("label", "100兆"))
    if name == "bread":
        return sh.bread(cx, cy, h * 1.2)
    if name == "laptop":
        return sh.laptop(cx, cy + h * 0.35, h * 1.2)
    if name == "gold":
        return sh.gold_bar(cx, cy, h * 1.4)
    if name == "one_yen":
        return sh.one_yen(cx, cy, h / 2)
    if name == "hdd":
        return sh.hard_drive(cx, cy, h * 1.2)
    if name == "landfill":
        return sh.landfill(cx, cy, h * 1.6)
    if name == "bank":
        return sh.bank(cx, cy, h * 1.1)
    if name == "card":
        return sh.card(cx, cy, h * 1.3, kw.get("color", "blue"))
    if name == "iron_coins":
        return sh.coin_pile_label(cx, cy + h * 0.25, 6, h * 0.22, kw.get("label", "鉄"))
    if name == "stone":
        return sh.stone_money(cx, cy, h / 2)
    if name == "stone_sea":  # a stone money disc lying on the sea floor
        parts = [sh.Stroke([(cx - h * 0.8 + i * h * 0.08, cy - h * 0.38 + 10 * ((i % 2) * 2 - 1)) for i in range(21)], "blue", 10)]
        return parts + sh.stone_money(cx, cy + h * 0.15, h * 0.3) + [sh.Stroke([(cx - h * 0.7, cy + h * 0.48), (cx + h * 0.7, cy + h * 0.48)], "brown", 9)]
    if name == "burger":
        return sh.burger(cx, cy, h * 1.2)
    if name == "chart_up":
        return sh.mini_chart(cx, cy, h, True)
    if name == "chart_down":
        return sh.mini_chart(cx, cy, h, False)
    if name == "question":
        return [Text(cx, cy, "？", int(h), kw.get("color", "red"))]
    if name == "burst":
        return sh.burst(cx, cy, h / 2)
    if name == "mountain":
        return sh.mountain(cx, cy, h)
    if name == "postage_stamp":
        return sh.postage_stamp(cx, cy, h, kw.get("label", "1セント"))
    if name == "text":
        return [Text(cx, cy, kw["text"], int(h * kw.get("scale", 0.5)), kw.get("color", "black"))]
    raise ValueError(f"unknown icon {name}")


def T(x, y, text, size, color="black"):
    return Text(x, y, text, size, color)


# ---------------------------------------------------------------- layouts
# each returns a list of steps: dict(parts, dur, sfx, shake, punch, flash, on, chain)
IMPACT = dict(dur=0, sfx="impact", shake=20, punch=0.06, flash=0.35)
STAMP = dict(dur=0, sfx="stamp", shake=9, punch=0.03)


def L_stamp(b, text, icon_=None, sub=None, color="red", on=None, sub_on=None):
    steps = []
    if b.tall:
        ic, tx, sb = (b.cx, b.y0 + b.h * 0.27), (b.cx, b.y0 + b.h * 0.68), (b.cx, b.y0 + b.h * 0.97)
        ih, tw = b.h * 0.46, b.w * 0.95
    else:
        ic, tx, sb = (b.x0 + b.w * 0.24, b.cy), (b.x0 + b.w * 0.72, b.cy - 20), (b.x0 + b.w * 0.72, b.y0 + b.h * 0.86)
        ih, tw = b.h * 0.78, b.w * 0.48
    if not icon_:
        tx, tw = (b.cx, b.cy - 30), b.w * 0.95
        sb = (b.cx, b.y0 + b.h * 0.85)
    if icon_:
        steps.append(dict(parts=icon(icon_, ic[0], ic[1], ih), dur=0.7, sfx="whoosh"))
    max_h = (b.h * 0.3 if b.tall else b.h * 0.55) if sub else None
    steps.append(dict(parts=[T(tx[0], tx[1], text, fit(text, tw, 230 if b.tall else 220, max_h), color)], on=on, **IMPACT))
    if sub:
        steps.append(dict(parts=[T(sb[0], sb[1], sub, fit(sub, b.w * 0.9, 70), "brown")], dur=0.6, on=sub_on))
    return steps


def sign_parts(sign, x, y, s, down=False):
    """=, ≠ and → drawn as strokes (the handwriting font lacks some symbols)."""
    if sign == "=":
        return sh.equals(x, y, s)
    if sign == "≠":
        return sh.equals(x, y, s) + [sh.Stroke([(x + 30 * s, y - 55 * s), (x - 30 * s, y + 55 * s)], "black", 11 * s)]
    if sign == "→":
        return (sh.arrow(x, y - 60 * s, x, y + 60 * s, "black", 12 * s, 40 * s) if down
                else sh.arrow(x - 60 * s, y, x + 60 * s, y, "black", 12 * s, 40 * s))
    return [T(x, y, sign, int(130 * s), "black")]


def L_versus(b, a, bb, a_label, b_label, sign="=", b_color="red", on=None, a_on=None):
    if b.tall:  # stacked: label, A, sign, label, B
        ih = b.h * 0.26
        la, pa = (b.cx, b.y0 + b.h * 0.05), (b.cx, b.y0 + b.h * 0.25)
        ps = (b.cx, b.y0 + b.h * 0.455)
        lb, pb = (b.cx, b.y0 + b.h * 0.6), (b.cx, b.y0 + b.h * 0.83)
        lw, lsize, ss = b.w * 0.9, 120, 0.9
    else:
        ih = b.h * 0.6
        ya = b.y0 + b.h * 0.58
        pa, pb, ps = (b.x0 + b.w * 0.22, ya), (b.x0 + b.w * 0.78, ya), (b.cx, ya)
        la = lb = None
        ly = ya - ih / 2 - 95
        la, lb = (pa[0], ly), (pb[0], ly)
        lw, lsize, ss = b.w * 0.44, 150, 1.5
    return [
        dict(parts=icon(a, pa[0], pa[1], ih), dur=0.6, sfx="whoosh"),
        dict(parts=[T(la[0], la[1], a_label, fit(a_label, lw, lsize), "black")], on=a_on, **STAMP),
        dict(parts=sign_parts(sign, ps[0], ps[1], ss, down=b.tall), dur=0.25, scribble=False),
        dict(parts=icon(bb, pb[0], pb[1], ih), dur=0.6),
        dict(parts=[T(lb[0], lb[1], b_label, fit(b_label, lw * 1.05, lsize + 10), b_color)], on=on, **IMPACT),
    ]


def L_counter(b, start, end, label, unit="", prefix="", icon_=None, color="red", on=None, decimals=0,
              geometric=True, jp=False):
    steps = []
    if b.tall:
        lab, ic, num = (b.cx, b.y0 + 40), (b.cx, b.y0 + b.h * 0.38), (b.cx, b.y0 + b.h * 0.8)
        ih, nw = b.h * 0.42, b.w * 0.95
    else:
        lab, ic, num = (b.cx, b.y0 + 40), (b.x0 + b.w * 0.2, b.cy + 50), (b.x0 + b.w * 0.62, b.cy + 50)
        ih, nw = b.h * 0.62, b.w * 0.62
    if not icon_:
        num, nw = (b.cx, b.cy + 40), b.w * 0.95
    # size the text for the widest string shown while counting (e.g. "8億1400万" is wider than "86億")
    probe = crayon.Counter(0, 0, start, end, prefix=prefix, suffix=unit, geometric=geometric,
                           decimals=decimals, jp=jp)
    fmt = (lambda v: crayon.jp_number(v)) if jp else (lambda v: f"{v:,.{decimals}f}")
    longest = max((f"{prefix}{fmt(probe.value(i / 200))}{unit}" for i in range(201)), key=len)
    size = fit(longest, nw, 230)
    first = [T(lab[0], lab[1], label, fit(label, b.w * 0.9, 84), "black")]
    if icon_:
        first += icon(icon_, ic[0], ic[1], ih)
    steps.append(dict(parts=first, dur=0.7, sfx="whoosh"))
    steps.append(dict(parts=[Counter(num[0], num[1], start, end, size, color, prefix, unit, geometric, decimals, jp)],
                      dur=1.8, scribble=False, sfx="riser", on=on))
    steps.append(dict(parts=[], chain=True, **IMPACT))
    return steps


def L_chart(b, kind="up", label="ねだん", note=None, note_on=None, values=None):
    if b.tall:
        x0, y0, w, h = b.x0 + 30, b.y0 + b.h * 0.64, b.w - 60, b.h * 0.56
        note_xy, nw = (b.cx, b.y0 + b.h * 0.85), b.w * 0.9
    else:
        x0, y0, w, h = b.x0 + 30, b.y1 - 10, b.w * 0.6, b.h * 0.9
        note_xy, nw = (b.x0 + b.w * 0.82, b.cy), b.w * 0.33
    if values is None:
        values = {"up": [0.05, 0.08, 0.12, 0.2, 0.32, 0.5, 0.72, 0.97],
                  "crash": [0.05, 0.1, 0.2, 0.38, 0.65, 0.97, 0.3, 0.06]}[kind]
    pts = sh.chart_points(x0, y0, w, h, values)
    axes = sh.Stroke([(x0, y0 - h), (x0, y0), (x0 + w, y0)], "black", 9)
    lab = T(x0 + 40 + len(label) * 30, y0 - h - 10, label, 62, "black")
    steps = []
    if kind == "up":
        steps.append(dict(parts=[axes, lab, sh.Stroke(pts, "green", 14, amp=1.0)], dur=1.4, sfx="whoosh"))
        ex, ey = pts[-1]
        steps.append(dict(parts=sh.arrow(ex - 70, ey + 60, ex + 10, ey - 30, "green", 12), dur=0.3, scribble=False))
    else:
        peak = max(range(len(values)), key=lambda i: values[i])
        steps.append(dict(parts=[axes, lab, sh.Stroke(pts[:peak + 1], "green", 14, amp=1.0)], dur=1.2, sfx="whoosh"))
        steps.append(dict(parts=[sh.Stroke(pts[peak:], "red", 16, amp=1.0)], dur=0.6, sfx="fall", scribble=False))
        steps.append(dict(parts=[], chain=True, dur=0, shake=26, punch=0.07, flash=0.4, delay=0.85))
    if note:
        steps.append(dict(parts=[T(note_xy[0], note_xy[1], note, fit(note, nw, 150, b.h * 0.3), "red")], on=note_on,
                          **(STAMP if kind == "up" else dict(dur=0))))
    return steps


def L_people(b, persons, bubble=None, bubble_on=None, stamp=None, stamp_on=None, speaker=0):
    n = len(persons)
    ph = (b.h * 0.42) if b.tall else b.h * 0.62
    yb = b.y1 - ph / 2 - (10 if b.tall else 0)
    xs = [b.x0 + b.w * (i + 0.5) / n for i in range(n)]
    if not b.tall and n == 1:
        xs = [b.x0 + b.w * 0.25]
    steps = [dict(parts=icon(p if isinstance(p, tuple) else ("person", p), xs[i], yb, ph), dur=0.6)
             for i, p in enumerate(persons)]
    if bubble:
        if b.tall:
            bx, by, bw, bh = (b.cx, b.y0 + b.h * 0.16, b.w * 0.96, b.h * 0.3) if stamp else \
                (b.cx, b.y0 + b.h * 0.22, b.w * 0.96, b.h * 0.4)
            tail = ((xs[speaker] - b.cx) / (bw * 0.2), 1)
        else:
            if n == 1:
                bx, by, bw, bh, tail = b.x0 + b.w * 0.65, b.y0 + b.h * 0.38, b.w * 0.6, b.h * 0.6, (-1.6, 0.6)
            else:
                bw, bh = b.w * 0.42, b.h * 0.3
                bx = min(max(xs[speaker], b.x0 + bw / 2), b.x1 - bw / 2)
                by = b.y0 + b.h * 0.14
                tail = ((xs[speaker] - bx) / (bw * 0.2), 1)
        size = fit(bubble, bw * 0.74, 110, bh * 0.66)
        steps.append(dict(parts=sh.speech_bubble(bx, by, bw, bh, bubble, size, tail), dur=0.5, sfx="pop",
                          on=bubble_on))
    if stamp:
        sy = b.y0 + b.h * (0.505 if b.tall else 0.5)
        sx = b.cx if (b.tall or n > 1) else b.x0 + b.w * 0.65
        if not b.tall and n > 1:  # top, on the side away from the speech bubble
            sy = b.y0 + b.h * 0.14
            sx = b.x0 + b.w * (0.27 if xs[speaker] > b.cx else 0.73)
        sw = b.w * (0.8 if b.tall or n == 1 else 0.42)
        steps.append(dict(parts=[T(sx, sy, stamp, fit(stamp, sw, 170, b.h * 0.13 if b.tall else None), "red")],
                          on=stamp_on, **IMPACT))
    return steps


def L_list(b, items, title=None):
    steps = []
    n = len(items)
    if title:
        steps.append(dict(parts=[T(b.cx, b.y0 + 40, title, fit(title, b.w * 0.9, 80), "black")], dur=0.5))
    top = b.y0 + (120 if title else 0)
    for i, it in enumerate(items):
        ic, text = it[0], it[1]
        on = it[2] if len(it) > 2 else None
        if b.tall:
            rh = (b.y1 - top) / n
            y = top + rh * (i + 0.5)
            parts = icon(ic, b.x0 + 130, y, min(rh * 0.6, 200))
            parts.append(T(b.x0 + 260, y, text, fit(text, b.w - 290, 84), "black"))
            parts[-1].anchor = "lm"
        else:
            cw = b.w / n
            x = b.x0 + cw * (i + 0.5)
            ih = (b.y1 - top) * 0.55
            parts = icon(ic, x, top + ih / 2 + 30, ih)
            parts.append(T(x, b.y1 - 70, text, fit(text, cw * 0.92, 80), "black"))
            if i < n - 1:
                parts += sh.arrow(x + cw * 0.36, top + ih / 2 + 30, x + cw * 0.62, top + ih / 2 + 30, "orange", 10)
        steps.append(dict(parts=parts, dur=0.6, sfx="pop", on=on))
    return steps


def L_icon_text(b, icons, text, sub=None, on=None, color="black"):
    n = len(icons)
    if b.tall:
        ih = min(b.h * 0.45, b.w / n * 0.85)
        iy, ty, sy = b.y0 + b.h * 0.36, b.y0 + b.h * 0.76, b.y0 + b.h * 0.92
    else:
        ih = min(b.h * 0.6, b.w / n * 0.7)
        iy, ty, sy = b.y0 + b.h * 0.38, b.y0 + b.h * 0.78, b.y0 + b.h * 0.97
    steps = []
    for i, ic in enumerate(icons):
        x = b.x0 + b.w * (i + 0.5) / n
        steps.append(dict(parts=icon(ic, x, iy, ih), dur=0.7, sfx="whoosh" if i == 0 else None))
    steps.append(dict(parts=[T(b.cx, ty, text, fit(text, b.w * 0.92, 120), color)], on=on, **STAMP))
    if sub:
        steps.append(dict(parts=[T(b.cx, sy, sub, fit(sub, b.w * 0.9, 64), "brown")], dur=0.6))
    return steps


def L_question(b, text, sub=None, icon_=None):
    if b.tall:
        q, tx, sb = (b.cx, b.y0 + b.h * 0.26), (b.cx, b.y0 + b.h * 0.66), (b.cx, b.y0 + b.h * 0.93)
    else:
        q, tx, sb = (b.x0 + b.w * 0.18, b.cy), (b.x0 + b.w * 0.6, b.cy - 40), (b.x0 + b.w * 0.6, b.y0 + b.h * 0.85)
    tw = b.w * (0.92 if b.tall else 0.66)
    first = icon(icon_, q[0], q[1], b.h * (0.4 if b.tall else 0.6)) if icon_ else [T(q[0], q[1], "？", 380, "red")]
    steps = [dict(parts=first, dur=0.6, sfx="pop"),
             dict(parts=[T(tx[0], tx[1], text, fit(text, tw, 150, b.h * (0.3 if b.tall else 0.5)), "black")],
                  dur=1.0, sfx="ding")]
    if sub:
        steps.append(dict(parts=[T(sb[0], sb[1], sub, fit(sub, tw, 76), "red")], dur=0.6))
    return steps


LAYOUTS = dict(stamp=L_stamp, versus=L_versus, counter=L_counter, chart=L_chart, people=L_people,
               list=L_list, icon_text=L_icon_text, question=L_question)


# ---------------------------------------------------------------- adapter
class Adapter:
    """Makes an EPISODE dict look like a hand-written episode module for make_video."""

    def __init__(self, ep, fmt):
        self.ep, self.fmt = ep, fmt
        f = FORMATS[fmt]
        self.SIZE = f["size"]
        self.SUBTITLE = f["subtitle"]
        self.PROGRESS = f["progress"]
        self.HEADER = ep.get("header_short") if fmt == "tiktok" else None
        self.HEADER_STYLE = dict(header_size=64, header_y=215)
        self.BADGE = f"{ep['series']} #{ep['number']}" if fmt == "youtube" and ep.get("series") else None
        self.THUMB_AT = (0, ("f", 0.98))
        self.META = ep.get("meta", {})
        self.SLUG = ep["slug"]

    def scenes(self):
        crayon.set_size(*self.SIZE)
        f = FORMATS[self.fmt]
        b = Box(*f["box"])
        key = "yt" if self.fmt == "youtube" else "tt"
        out = []
        for beat in self.ep["beats"]:
            sents = beat.get(key)
            if not sents:
                continue
            hook = beat.get("hook", False)
            steps = LAYOUTS[beat["layout"]](b, **beat.get("args", {}))
            n = len(steps)
            span = 0.45 if hook else 0.8   # hooks hit fast; others spread over the narration
            els, prev = [], None
            for k, st in enumerate(steps):
                if st.get("chain") and prev is not None:
                    at = ("rel", prev, st.get("delay", 0.0))
                elif st.get("on"):
                    at = ("kw", st["on"], span * k / max(n, 1))
                else:
                    at = ("f", span * k / max(n, 1))
                el = Element(st["parts"], at=at, dur=st.get("dur", 0.6), sfx=st.get("sfx"),
                             scribble=st.get("scribble"), shake=st.get("shake", 0), punch=st.get("punch", 0),
                             flash=st.get("flash", 0))
                els.append(el)
                prev = el
            if hook:
                els[0].at = ("f", 0.0)
            out.append(dict(
                sentences=sents, elements=els,
                music=beat.get("music", "hook" if hook else "main"),
                lead=0.08 if hook else f["lead"], gap=f["gap"] * (0.8 if hook else 1),
                tail=beat.get("tail", f["tail"]), header=not hook,
                voice=f["hook_voice"] if hook else f["voice"]))
        return out
