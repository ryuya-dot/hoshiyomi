#!/usr/bin/env python3
"""Edit screen recordings of the browser game 「最後のエレベーター」 into two vertical shorts.

usage: python3 edits/saigo_elevator.py <recA.mp4> <recB.mp4> <outdir>
  recA/recB: one continuous play session split in two files (A then B).
"""
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

A, B, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
GOTH = '/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf'
W, H, FPS, SR = 1080, 1920, 30, 44100
GY, GH = 250, 1496                     # game area on the frame (592x820 crop scaled)


def F(s):
    return ImageFont.truetype(GOTH, s)


def tel(path, text, y, size=78, fill=(255, 255, 255), stroke=(0, 0, 0), box=None):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lines = text.split('\n')
    yy = y
    for ln in lines:
        f = F(size)
        w = d.textlength(ln, font=f)
        while w > W - 60:
            size -= 4
            f = F(size)
            w = d.textlength(ln, font=f)
        x = (W - w) / 2
        if box:
            d.rounded_rectangle([x - 26, yy - 14, x + w + 26, yy + size + 20], 18, fill=box)
        d.text((x, yy), ln, font=f, fill=fill, stroke_width=max(4, size // 11), stroke_fill=stroke)
        yy += int(size * 1.25)
    im.save(path)


def frame_png(path, title, sub):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, GY], fill=(8, 8, 10, 255))
    d.rectangle([0, GY + GH, W, H], fill=(8, 8, 10, 255))
    for s, y, sz, col in ((title, 40, 50, (200, 200, 205)), (sub, 110, 92, (255, 60, 60))):
        f = F(sz)
        w = d.textlength(s, font=f)
        d.text(((W - w) / 2, y), s, font=f, fill=col, stroke_width=4 if sz > 60 else 0, stroke_fill=(0, 0, 0))
    s = "ゲーム：最後のエレベーター（aguridesu.com）"
    f = F(30)
    d.text(((W - d.textlength(s, font=f)) / 2, GY + GH + 60), s, font=f, fill=(150, 150, 155))
    im.save(path)


def atempo(sp):
    out = []
    while sp > 2.0:
        out.append('atempo=2.0')
        sp /= 2.0
    while sp < 0.5:
        out.append('atempo=0.5')
        sp /= 0.5
    out.append(f'atempo={sp:.4f}')
    return ','.join(out)


def pop():
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * (900 - 3000 * t) * t) * np.exp(-t / 0.025)


def build(name, title, sub, segs, telops, endcard, ff_marks):
    """segs: (src 0/1, start, end, speed); telops: (t, dur, text, kind)."""
    wd = os.path.join(OUT, name + '_work')
    os.makedirs(wd, exist_ok=True)
    frame_png(os.path.join(wd, 'frame.png'), title, sub)
    total = sum((e - s) / sp for _, s, e, sp in segs)
    END = total + endcard[0]
    # telop images
    ov = []
    for i, (t, dur, text, kind) in enumerate(telops):
        p = os.path.join(wd, f't{i}.png')
        if kind == 'big':
            tel(p, text, 760, 104, fill=(255, 255, 255), stroke=(170, 0, 0))
        elif kind == 'red':
            tel(p, text, 1240, 92, fill=(255, 70, 70), stroke=(0, 0, 0))
        elif kind == 'gold':
            tel(p, text, GY + 40, 100, fill=(255, 220, 90), stroke=(60, 30, 0))
        else:
            tel(p, text, 1280, 74, fill=(255, 255, 255), stroke=(0, 0, 0), box=(0, 0, 0, 120))
        ov.append((p, t, min(t + dur, END)))
    for i, (t0, t1, sp) in enumerate(ff_marks):
        p = os.path.join(wd, f'ff{i}.png')
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([W - 300, GY + 30, W - 30, GY + 120], 16, fill=(0, 0, 0, 170))
        d.text((W - 280, GY + 40), f"▶▶ ×{sp:g}", font=F(62), fill=(255, 255, 255))
        im.save(p)
        ov.append((p, t0, t1))
    pe = os.path.join(wd, 'end.png')
    tel(pe, endcard[1], 820, 96, fill=(255, 255, 255), stroke=(0, 0, 0))
    # sfx: pops at telops
    n = int(END * SR) + SR
    fx = np.zeros(n)
    for t, dur, text, kind in telops:
        i = int(t * SR)
        p = pop() * (0.5 if kind != 'big' else 0.8)
        fx[i:i + len(p)] += p[:n - i]
    import wave
    fxw = os.path.join(wd, 'fx.wav')
    with wave.open(fxw, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((np.clip(fx, -1, 1) * 32000).astype(np.int16).tobytes())
    # filter graph
    fc = []
    for k, (src, s, e, sp) in enumerate(segs):
        fc.append(f'[{src}:v]trim={s}:{e},setpts=(PTS-STARTPTS)/{sp},fps={FPS},'
                  f'crop=592:820:0:288,scale={W}:{GH}:flags=lanczos,setsar=1[v{k}]')
        vol = 0.55 if sp > 1.5 else 1.0
        fc.append(f'[{src}:a]atrim={s}:{e},asetpts=PTS-STARTPTS,{atempo(sp)},volume={vol},'
                  f'aresample={SR},aformat=channel_layouts=stereo[a{k}]')
    fc.append(''.join(f'[v{k}][a{k}]' for k in range(len(segs))) + f'concat=n={len(segs)}:v=1:a=1[gv][ga]')
    fc.append(f'color=c=0x08080a:s={W}x{H}:r={FPS}:d={END}[bg]')
    fc.append(f'[gv]tpad=stop_mode=clone:stop_duration={endcard[0]}[gv2]')
    fc.append(f'[bg][gv2]overlay=0:{GY}:shortest=1[c0]')
    fc.append('[2:v]format=rgba[fr]')
    fc.append('[c0][fr]overlay=0:0[c1]')
    last = 'c1'
    idx = 3
    inputs = ['-i', A, '-i', B, '-loop', '1', '-i', os.path.join(wd, 'frame.png')]
    # end card: darken the frozen last frame
    fc.append(f"[{last}]drawbox=x=0:y={GY}:w={W}:h={GH}:color=black@0.75:t=fill:enable='gte(t,{total})'[c2]")
    last = 'c2'
    for p, t0, t1 in ov + [(pe, total + 0.1, END)]:
        inputs += ['-loop', '1', '-i', p]
        fc.append(f"[{idx}:v]format=rgba[o{idx}]")
        fc.append(f"[{last}][o{idx}]overlay=0:0:enable='between(t,{t0:.3f},{t1:.3f})'[c{idx}]")
        last = f'c{idx}'
        idx += 1
    inputs += ['-i', fxw]
    fc.append(f'[ga]apad=whole_dur={END}[ga2]')
    fc.append(f'[{idx}:a]aformat=channel_layouts=stereo[fx]')
    fc.append('[ga2][fx]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]')
    out = os.path.join(OUT, name + '.mp4')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y'] + inputs + [
        '-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-map', '[aout]', '-t', f'{END:.3f}',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    print('done', out, round(END, 2))
    # print segment start times on the output timeline
    t = 0
    for src, s, e, sp in segs:
        print(f'  {t:6.2f}  {"AB"[src]} {s}-{e} x{sp}')
        t += (e - s) / sp


# ------------------------------------------------------------------ 1) 全員入れない
segsA = [(0, 3.0, 20.0, 1), (0, 20.0, 123.03, 8), (1, 0.0, 44.0, 8), (1, 44.0, 55.0, 1)]
ff_t0 = 17.0
ff_t1 = ff_t0 + (103.03 + 44.0) / 8
n2 = ff_t1
telA = [
    (0.0, 2.8, "誰も入れないよーー", 'big'),
    (4.2, 2.0, "スーツの人…入れません", 'sub'),
    (6.4, 1.6, "閉めまーす", 'sub'),
    (11.0, 2.0, "女の人…？", 'sub'),
    (13.0, 2.0, "窓から覗かないで！？", 'red'),
    (15.0, 2.0, "はい入れません", 'sub'),
    (ff_t0 + 0.2, 3.0, "全員スルーで\n1階をめざす", 'sub'),
    (n2 + 0.5, 2.2, "残り2階…", 'sub'),
    (n2 + 3.2, 2.0, "1階…！", 'sub'),
    (n2 + 8.0, 3.0, "脱出成功！！", 'gold'),
]
build('elevator_zenin_irenai', "最後のエレベーター", "全員入れない", segsA, telA,
      (2.6, "あなたなら\n誰か入れた？"), [(ff_t0, ff_t1, 8)])

# ------------------------------------------------------------------ 2) お化けに捕まってみた
segsB = [
    (1, 60.5, 63.5, 1), (1, 63.5, 70.5, 6), (1, 70.5, 74.0, 1), (1, 74.0, 75.5, 0.5), (1, 75.5, 77.0, 1),
    (1, 84.0, 86.0, 1), (1, 86.0, 100.5, 8), (1, 100.5, 105.5, 1), (1, 105.5, 107.5, 0.5), (1, 107.5, 109.0, 1),
    (1, 112.0, 129.0, 8), (1, 129.0, 132.5, 1), (1, 132.5, 133.5, 0.5), (1, 133.5, 135.5, 1),
    (1, 136.0, 160.5, 10), (1, 160.5, 163.5, 1), (1, 163.5, 167.0, 3), (1, 167.0, 170.5, 1),
    (1, 170.5, 172.0, 0.5), (1, 172.0, 174.5, 1),
]
starts, t = [], 0.0
for src, s, e, sp in segsB:
    starts.append(t)
    t += (e - s) / sp
S = starts
telB = [
    (0.0, 2.6, "お化けに\n捕まってみた", 'big'),
    (S[0] + 1.6, 1.6, "どうぞー", 'sub'),
    (S[2] + 0.3, 2.0, "ん？首…", 'sub'),
    (S[3] + 0.2, 2.6, "近い近い近い！！", 'red'),
    (S[4], 1.5, "1回目　捕まりました", 'sub'),
    (S[5], 2.0, "スーツの人どうぞー", 'sub'),
    (S[7] + 0.5, 2.5, "2人まとめてどうぞー", 'sub'),
    (S[8], 3.0, "髪…！？", 'red'),
    (S[9], 1.5, "2回目　捕まりました", 'sub'),
    (S[11], 2.0, "…誰？", 'sub'),
    (S[12], 2.0, "入ってくんな！！", 'red'),
    (S[13], 2.0, "3回目　閉め忘れた…", 'sub'),
    (S[15] + 0.5, 2.2, "作業員さんどうぞ", 'sub'),
    (S[17] + 0.5, 2.5, "何か来る…", 'sub'),
    (S[18], 3.0, "無理無理無理！！", 'red'),
    (S[19] + 0.3, 2.2, "4回捕まりました", 'gold'),
]
ffB = [(S[k], S[k + 1], segsB[k][3]) for k in range(len(segsB)) if segsB[k][3] > 1]
build('elevator_tsukamatte_mita', "最後のエレベーター", "お化けに捕まってみた", segsB, telB,
      (2.6, "あなたなら\n誰を入れる？"), ffB)
