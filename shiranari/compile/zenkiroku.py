#!/usr/bin/env python3
"""白鳴アーカイブ 全記録: all 10 episodes as one 1920x1080 video for YouTube.

Each vertical episode plays in the centre; the side panels look like an archive
viewer (current tape on the left, the tape index on the right). Adds an intro
card and a closing fiction notice, and prints YouTube chapter timestamps.

usage: python3 compile/zenkiroku.py <episodes_dir> <outdir>
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib.common import F, GOTH, PIX, Image, ImageDraw  # noqa: E402

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
WORK = os.path.join(OUT, 'parts')
os.makedirs(WORK, exist_ok=True)
VW, VH = 1920, 1080
EW = 608                       # 720x1280 scaled to 1080 high
EX = (VW - EW) // 2
FPS = 24
GAP = 0.8                      # black between tapes

EPS = [  # file, no, title, provider, recorded
    ('ep01_kinkyu', 1, '緊急放送', 'K様', '1998.08.13'),
    ('ep02_tenko', 2, '点呼', 'A様', '1998.08.13'),
    ('ep03_rusuden', 3, '留守番電話', 'E様', '1998.08.13'),
    ('ep04_teiten', 4, '定点カメラ', 'S様', '1998.08.13'),
    ('ep05_tenki', 5, '天気予報', 'H様', '1998.08.12'),
    ('ep06_heikyoku', 6, '閉局', 'I様', '1999.03.31'),
    ('ep07_mukaebi', 7, '迎え火', 'T様', '1986.08.13'),
    ('ep08_gensui', 8, '減水', 'E様', '2026.08.13'),
    ('ep09_kairanban', 9, '回覧板', '不明', '1998.08.10'),
    ('ep10_henji', 10, '返事', '白鳴アーカイブ', '――'),
]
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-maxrate', '6M', '-bufsize', '12M',
       '-tune', 'grain', '-pix_fmt', 'yuv420p', '-r', str(FPS),
       '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2']


def run(cmd):
    subprocess.run(cmd, check=True)


def dur(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


def base():
    im = Image.new('RGB', (VW, VH), (9, 10, 14))
    d = ImageDraw.Draw(im)
    for y in range(0, VH, 3):
        d.line([(0, y), (VW, y)], fill=(12, 13, 18))
    return im, d


def panel(cur):
    im, d = base()
    d.rectangle([EX - 4, 0, EX + EW + 3, VH], fill=(0, 0, 0))
    d.rectangle([EX - 4, 0, EX - 2, VH], fill=(40, 42, 52))
    d.rectangle([EX + EW + 1, 0, EX + EW + 3, VH], fill=(40, 42, 52))
    # left: the tape now playing
    f, no, title, prov, rec = EPS[cur]
    d.text((70, 80), "白鳴アーカイブ", font=F(GOTH, 44), fill=(220, 222, 230))
    d.text((70, 140), "全記録", font=F(GOTH, 34), fill=(150, 152, 165))
    d.text((70, 330), f"TAPE {no:02d}", font=F(PIX, 64), fill=(120, 140, 255))
    d.text((70, 420), title, font=F(GOTH, 72 if len(title) <= 5 else 58), fill=(245, 245, 250))
    d.text((70, 540), f"提供：{prov}", font=F(GOTH, 34), fill=(190, 190, 200))
    d.text((70, 595), f"記録：{rec}", font=F(GOTH, 34), fill=(190, 190, 200))
    d.text((70, 980), "※この映像はフィクションです", font=F(GOTH, 26), fill=(120, 122, 132))
    # right: the index of all tapes
    x0 = EX + EW + 70
    d.text((x0, 80), "TAPE INDEX", font=F(PIX, 40), fill=(150, 152, 165))
    for k, (_, n, t, p, _) in enumerate(EPS):
        y = 170 + k * 80
        if k == cur:
            d.rectangle([x0 - 20, y - 12, VW - 60, y + 56], fill=(20, 30, 90))
            col, mark = (255, 255, 255), "▶"
        else:
            col, mark = ((110, 112, 122) if k < cur else (175, 177, 188)), " "
        d.text((x0 - 10, y), mark, font=F(PIX, 32), fill=(255, 220, 120))
        d.text((x0 + 30, y), f"#{n:02d}", font=F(PIX, 32), fill=col)
        d.text((x0 + 130, y - 4), t, font=F(GOTH, 38), fill=col)
    path = os.path.join(WORK, f'panel_{cur:02d}.png')
    im.save(path)
    return path


def card(name, lines, seconds):
    im, d = base()
    for (text, size, y, col, font) in lines:
        fnt = F(font, size)
        bb = d.textbbox((0, 0), text, font=fnt)
        d.text(((VW - (bb[2] - bb[0])) / 2 - bb[0], y), text, font=fnt, fill=col)
    png = os.path.join(WORK, f'{name}.png')
    im.save(png)
    mp4 = os.path.join(WORK, f'{name}.mp4')
    run(['ffmpeg', '-loglevel', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-t', str(seconds), '-i', png,
         '-f', 'lavfi', '-t', str(seconds), '-i', 'anoisesrc=color=white:amplitude=0.012:sample_rate=48000',
         '-filter_complex', f"[0:v]fade=t=in:st=0:d=0.6,fade=t=out:st={seconds - 0.6}:d=0.6[v];"
         f"[1:a]highpass=f=1500,lowpass=f=9000,afade=t=in:d=0.5,afade=t=out:st={seconds - 0.5}:d=0.5[a]",
         '-map', '[v]', '-map', '[a]', *ENC, mp4])
    return mp4


parts = [card('intro', [("白鳴アーカイブ", 110, 330, (245, 245, 250), GOTH),
                        ("全記録  TAPE 01 – 10", 56, 490, (150, 160, 230), GOTH),
                        ("※イヤホン推奨・音量注意", 40, 720, (220, 220, 225), GOTH),
                        ("※この映像はフィクションです", 34, 790, (150, 150, 160), GOTH)], 6.0)]
chapters = [(0.0, "はじめに")]
t = dur(parts[0])
for i, (f, no, title, prov, rec) in enumerate(EPS):
    src = os.path.join(SRC, f + '.mp4')
    bg = panel(i)
    out = os.path.join(WORK, f'{f}_wide.mp4')
    print('compose', f, flush=True)
    run(['ffmpeg', '-loglevel', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', bg, '-i', src,
         '-filter_complex',
         f"[1:v]scale={EW}:{VH}:flags=lanczos,setsar=1[e];[0:v][e]overlay={EX}:0:shortest=1,"
         f"tpad=stop_mode=add:stop_duration={GAP}:color=black[v];[1:a]apad=pad_dur={GAP}[a]",
         '-map', '[v]', '-map', '[a]', *ENC, out])
    chapters.append((t, f"#{no:02d}「{title}」"))
    t += dur(out)
    parts.append(out)
parts.append(card('outro', [("このチャンネルの映像はすべてフィクションです。", 44, 470, (200, 200, 210), GOTH),
                            ("実在の人物・団体・地名・放送とは関係ありません。", 34, 550, (140, 140, 150), GOTH)], 5.0))

lst = os.path.join(WORK, 'list.txt')
with open(lst, 'w') as fh:
    for p in parts:
        fh.write(f"file '{os.path.abspath(p)}'\n")
final = os.path.join(OUT, 'shiranari_zenkiroku_1080p.mp4')
run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy',
     '-movflags', '+faststart', final])
print('done', final, round(dur(final), 1), 's')
print('\nYouTube chapters:')
for (s, name) in chapters:
    print(f"{int(s) // 60}:{int(s) % 60:02d} {name}")
