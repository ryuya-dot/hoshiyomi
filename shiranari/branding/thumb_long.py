#!/usr/bin/env python3
"""Thumbnail (1280x720) for 見守りカメラ 7日間の記録. usage: thumb_long.py <frame.png> <out.png>"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from lib.common import F, GOTH, PIX, Image, ImageDraw, ImageFilter  # noqa: E402

bg = Image.open(sys.argv[1]).convert('RGB').resize((1280, 720))
# push the face to the right, darken the left for the words
im = Image.new('RGB', (1280, 720), (0, 0, 0))
im.paste(bg.crop((200, 0, 1280, 720)), (330, 0))
ImageDraw.Draw(im).rectangle([330, 0, 560, 80], fill=(0, 0, 0))   # hide the cut-off timestamp
dark = Image.linear_gradient('L').rotate(90).resize((1280, 720))
im = Image.composite(im, Image.new('RGB', im.size, (0, 0, 0)), dark.point(lambda v: min(255, int(v * 1.6))))


def big(im, x, y, text, size, fill, glow, stroke=11):
    font = F(GOTH, size)
    g = Image.new('L', im.size, 0)
    ImageDraw.Draw(g).text((x, y), text, font=font, fill=255, stroke_width=stroke + 10, stroke_fill=255)
    g = g.filter(ImageFilter.GaussianBlur(14))
    im.paste(Image.new('RGB', im.size, glow), (0, 0), g.point(lambda v: min(255, v * 2)))
    d = ImageDraw.Draw(im)
    d.text((x, y), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
    d.text((x + 2, y), text, font=font, fill=fill)


big(im, 40, 120, "毎晩", 170, (255, 255, 255), (170, 0, 0))
big(im, 40, 320, "近づいてくる", 120, (255, 50, 50), (255, 255, 255), stroke=10)
d = ImageDraw.Draw(im)
d.rectangle([40, 560, 640, 640], fill=(0, 0, 0))
d.text((58, 572), "見守りカメラ 7日間の記録", font=F(GOTH, 50), fill=(255, 230, 120))
d.text((1080, 24), "● REC", font=F(PIX, 40), fill=(240, 60, 60))
im.save(sys.argv[2])
