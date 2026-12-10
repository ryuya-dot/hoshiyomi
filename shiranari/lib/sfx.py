"""Shared horror sound effects (mono float32 at common.SR)."""
import numpy as np

from .common import PI2, SR, T, band, band_sig, dec, env, ns, room


def voice_hum(dur, seed, base=1.0, drift=0.06):
    """A woman humming a lullaby that keeps going flat: jittery pitch, nasal 'mm', breaths,
    phrases that stop half-way."""
    rr = np.random.default_rng(seed)
    notes = [(392, .9), (440, .9), (392, .6), (330, 1.3), (294, .9), (330, .9), (392, 1.7),
             (440, .9), (392, .9), (330, .6), (294, 1.3), (262, 2.2)]
    out = np.zeros(ns(dur), np.float32)
    t0, phrase, i = 0.0, 0, 0
    harm = np.arange(1, 14)
    while t0 < dur - 1:
        cut = rr.integers(5, len(notes) + 1) if phrase % 2 else len(notes)
        for f, l in notes[:cut]:
            nn = ns(l * rr.uniform(0.95, 1.25))
            i = ns(t0)
            if i + nn > len(out):
                break
            tt_ = T(nn)
            flat = 1 - drift * (t0 / dur)
            jit = 1 + 0.012 * np.cumsum(rr.normal(0, 1, nn)) / np.sqrt(np.arange(1, nn + 1)) \
                + 0.01 * np.sin(PI2 * 4.6 * tt_)
            ph = np.cumsum(f * base * flat * jit) / SR
            fr = harm * f * base * flat
            g = np.exp(-((fr - 260) / 170) ** 2) + 0.35 * np.exp(-((fr - 2500) / 450) ** 2) + 0.05
            s_ = sum(g[k] * np.sin(PI2 * ph * harm[k]) for k in range(len(harm)))
            out[i:i + nn] += s_ * env(nn, 0.15, 0.25) * (1 + 0.15 * band(nn, 2, 12))
            t0 += nn / SR
        j = ns(t0) + ns(.2)
        nb = ns(0.7)
        if j + nb < len(out):  # a breath before the next phrase
            out[j:j + nb] += band(nb, 500, 4000) * np.sin(np.linspace(0, np.pi, nb)) ** 2 * 0.25
        t0 += rr.uniform(1.4, 2.6)
        phrase += 1
    return out / (np.abs(out).max() + 1e-9)


def hum_through_mic(dur, seed=1):
    """Two voices (one an octave down, a beat late) through a cheap camera mic in a room."""
    h1 = voice_hum(dur, seed)
    h2 = voice_hum(dur, seed, base=0.5 * 1.01)
    mix = np.zeros(len(h1) + ns(0.35), np.float32)
    mix[:len(h1)] += h1
    mix[ns(0.35):ns(0.35) + len(h2)] += h2 * 0.55
    mic = np.tanh(band_sig(mix, 200, 3600) * 1.6)
    mic = room(mic, 150, 4000, 0.4, 0.09)[:len(mic)] * 0.6 + mic * 0.4
    return mic / (np.abs(mic).max() + 1e-9)


def crack():
    r = np.random.default_rng()
    out = np.zeros(ns(0.1), np.float32)
    for _ in range(6):
        i = ns(r.uniform(0, 0.08))
        c = band(ns(0.006), 1500, 7000) * dec(ns(0.006), 0.0015)
        out[i:i + len(c)] += c
    return out


def drip(f):
    return np.sin(PI2 * f * T(ns(0.12))) * dec(ns(0.12), 0.02)


def creak(d=3.8):
    n = ns(d)
    c = np.sin(PI2 * np.cumsum(90 + 40 * np.sin(PI2 * 0.7 * T(n)) + 30 * band(n, 1, 8)) / SR)
    return band_sig(np.tanh(c * 3), 200, 3000) * env(n, .3, .5)


def swell(d=1.6):
    n = ns(d)
    return band(n, 300, 8000) * np.linspace(0, 1, n) ** 3


def glass(d):
    n = ns(d)
    tt = T(n)
    return sum(np.sin(PI2 * f * tt + k) for k, f in enumerate((1976, 2093, 2217))) * (0.6 + 0.4 * np.sin(PI2 * 0.31 * tt))


def low_cluster(d):
    n = ns(d)
    tt = T(n)
    c = sum(band_sig(2 * ((f * tt) % 1) - 1, 20, 320) for f in (55.0, 58.3, 61.7))
    return c / (np.abs(c).max() + 1e-9)


def rumble(d):
    n = ns(d)
    tt = T(n)
    return (np.sin(PI2 * 31 * tt) + 0.8 * np.sin(PI2 * 33.7 * tt)) * (0.6 + 0.4 * np.sin(PI2 * 0.09 * tt))


def hit(d=2.6):
    n = ns(d)
    tt = T(n)
    h = sum(band_sig(2 * ((f * tt) % 1) - 1, 40, 4000) for f in (110, 116.5, 155.6, 233))
    h = np.tanh(h * 1.5) * dec(n, 0.9)
    return h / (np.abs(h).max() + 1e-9)


def gurgle(d=2.0):
    n = ns(d)
    return band(n, 150, 1200) * (0.5 + 0.5 * np.sin(PI2 * 7 * T(n))) * np.sin(np.linspace(0, np.pi, n)) ** 2
