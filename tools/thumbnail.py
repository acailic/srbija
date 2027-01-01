"""YouTube thumbnails from the film's own frames, 1280x720 JPG, the bottom-right corner left free for the duration badge.
.venv/bin/python tools/thumbnail.py   -> out/thumb-2027.jpg (Petrovaradin, fireworks), out/thumb-srbija.jpg (Uvac)"""
import copy
import importlib
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / 'engine'), str(R / 'cuts')]
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import render, titles

TTC = '/System/Library/Fonts/Supplemental/Baskerville.ttc'
BOLD = next(i for i in range(12) if ImageFont.truetype(TTC, 20, index=i).getname()[1] == 'Bold')
W, H = 1920, 1080


def picture(cut, k, change=None):
    render.CUT = importlib.import_module(cut); render.ROWS = copy.deepcopy(render.CUT.schedule())
    if change: change(render.ROWS)
    render.drop_caches()
    return render.frame(k, with_titles=False)


def lift(rgb, gamma, sat):
    x = (rgb.astype(np.float32) / 255) ** gamma; g = x.mean(2, keepdims=True)
    return (np.clip(g + (x - g) * sat, 0, 1) * 255).astype(np.uint8)


def words(im, lines):
    """lines: (text, size, centre y, tracking, colour); centred, over one soft shadow."""
    ink = Image.new('RGBA', im.size); d = ImageDraw.Draw(ink)
    for text, size, y, track, colour in lines:
        f = ImageFont.truetype(TTC, size, index=BOLD); adv = [f.getlength(c) + track for c in text]
        x = (W - sum(adv) + track) / 2
        for c, a in zip(text, adv): d.text((x, y), c, font=f, fill=colour, anchor='lm'); x += a
    a = ink.getchannel('A')
    for blur, k in ((34, 1.5), (7, 1.)):
        s = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, int(v * k)))
        im.paste((4, 6, 16), (0, 0), s)
    im.paste(ink, (0, 0), a)
    return im


def flag(im, h, x, y):
    icon = titles.flag_icon(h)
    return Image.fromarray(titles.paste_rgba(np.array(im)[..., ::-1].astype(np.float32), icon, x, y).clip(0, 255).astype(np.uint8)[..., ::-1].copy())


def save(im, name):
    p = R / 'out' / name; im.resize((1280, 720), Image.LANCZOS).save(p, quality=93, subsampling=0); print(p.relative_to(R), p.stat().st_size // 1024, 'KB')


def bursts(rows):
    G, RD, B, WH = (1, .70, .28), (1, .20, .20), (.30, .50, 1), (1, .95, .88)
    rows[14]['fireworks']['bursts'] = ((401, .50, .19, .27, G), (400, .20, .22, .24, RD), (402, .80, .22, .24, B), (398, .345, .12, .15, WH), (399, .655, .12, .15, WH))


im = Image.fromarray(lift(picture('cut_dyn16_ng27v', 412, bursts), .72, 1.25))
save(flag(words(im, [('SREĆNA 2027!', 235, 850, 4, (255, 246, 226))]), 104, 60, 48), 'thumb-2027.jpg')
im = Image.fromarray(lift(picture('cut_dyn16_r21', 12), .82, 1.25))
save(flag(words(im, [('SRBIJA', 300, 180, 22, (255, 252, 244)), ('U 13 SEKUNDI', 104, 412, 14, (255, 222, 150))]), 104, 1735, 48), 'thumb-srbija.jpg')
