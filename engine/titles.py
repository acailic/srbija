# Adapted from github.com/zahT3/china (china-v5-claude/v98.py, title warp and credit), MIT License, Copyright (c) 2026 zahT3.
# Changes for "Srbija": standalone module; words come from lettering.draw_word; arc supplied by the renderer's screen_arc.
"""Title, tagline and credit over the film. Each word bends along its own shot's arc: the mask is shifted column by
column so it follows the screen-space parabola y = c + t*u + s*u^2 (u in [-1, 1] across the frame width, y in px),
with the tilt limited to MAXTILT degrees. Without an arc the word is drawn straight.
The cut table supplies TITLES (title start frame -> text; the first entry is the film title, the rest the tagline words),
CREDIT, END, and optionally CREDIT_START / CREDIT_FADE (frames).
API:
    draw_titles(img, frame_index, cut_module, arc_of_shot) -> new BGR frame   (arc_of_shot(shot, frame) -> (c, t, s) or None)
    draw_credit(img, frame_index, cut_module)             -> new BGR frame"""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import numpy as np, cv2 as cv
import lettering

MAXTILT = 11.0                 # degrees a letter may lean with the arc's local slope
W, H = 1920, 1080
TITLE_H, TAG_H0, TAG_H1 = 72, 96, 150     # cap heights, the reference's proportions; the word grows through its whole shot (discover 565 -> 826 px)
REVEAL = 10                   # frames in which the word is lit from the crest outward along the arc (our motif: the arc writes the word)
LUMA = np.array([.2126, .7152, .0722], np.float32)
FADE = 8                       # frames for a word to fade in
BASE_GAP = 13                  # the reference (v98.word): the word's foot sits 13 px + 1.2 % of its width above the crest

WEIGHT = 0.0                   # the reference: Times regular, no dilation
TRACKING = 0.03; TITLE_TRACKING = 0.06   # the title a touch wider, like a masthead                # letter spacing as a fraction of the height
OUTLINE_PX = 0                 # the reference uses the shade under the word (render.py), not a contour
INK_BLUR = 0.6                  # the reference's word is slightly soft (blur .72): a hard edge reads as a sticker
INK_OPACITY = .80               # the picture's texture shows inside the letters (reference .72)
OUTLINE_RGB = (22, 18, 16)
OUTLINE_ALPHA = 0.75
COLOR = (235, 228, 210)        # RGB cream

def _shot_at(rows, f):
    for sh in rows:
        if sh['start'] <= f < sh['start'] + sh['frames']: return sh
    return rows[-1]

def _bend(mask, shift):
    """Shift every column x by shift[x] px (sub-pixel) so the word follows the arc."""
    shift = np.ascontiguousarray(shift, dtype=np.float32)   # remap with a float64 map returns garbage without an error
    h, w = mask.shape
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    out = cv.remap(mask.astype(np.float32), gx, gy - shift[None, :], cv.INTER_LINEAR, borderMode=cv.BORDER_CONSTANT, borderValue=0)
    return np.clip(out, 0, 255).astype(np.uint8)

GAIN_OF_SHOT = None   # set by the renderer: (shot, frame) -> the picture's scale over its first frame

def _titles(cut_module):
    """TITLES as (text, start, end) rows: the reference form is a tuple of triples; a dict {start: text} is also accepted."""
    T = getattr(cut_module, 'TITLES', ()) or ()
    if isinstance(T, dict):
        ks = sorted(T); end = getattr(cut_module, 'END', 0) or (ks[-1] + 1 if ks else 1)
        return [(T[k], k, (ks[i + 1] if i + 1 < len(ks) else end)) for i, k in enumerate(ks)]
    return [(t, a, b) + ((size,) if len(row) > 3 else ()) for row in T for t, a, b, *rest in [row] for size in [rest[0] if rest else None] if True] if all(len(r) >= 3 for r in T) else [(t, a, b) for t, a, b in T]

def draw_titles(img, frame_index, cut_module, arc_of_shot):
    rows = _titles(cut_module)
    live = [r for r in rows if r[1] <= frame_index < r[2]]
    if not live: return img
    text, start, _, size = (list(live[0]) + [None])[:4]          # a 4th element: a constant cap height (the sign-off)
    flag = FLAG in text; text = text.replace(FLAG, '').strip()      # 🇷🇸 in the text: the flag icon beside the word
    sh = _shot_at(cut_module.schedule(), frame_index)
    is_title = text.startswith('Srbija')                     # the title is the word itself (the pilot's first row, the sign-off), never 'whatever comes first'
    frac = (frame_index - start) / max(1, (live[0][2] - start))
    hpx = size if size else TITLE_H if is_title else TAG_H0 + (TAG_H1 - TAG_H0) * frac        # the tagline words grow over their shot; a sized row holds still
    is_title = is_title or bool(size)
    hpx *= GAIN_OF_SHOT(sh, frame_index) if GAIN_OF_SHOT else 1.0        # the word lives in the picture: it scales with the camera
    mask = lettering.draw_word(text, hpx, tracking=TITLE_TRACKING if is_title else TRACKING, weight=WEIGHT, stroke=0 if is_title else max(1, round(hpx / 100)))   # the reference: the title regular, the tagline words with a 1 % stroke
    if mask.shape[1] > 0.7 * W:
        sc = 0.7 * W / mask.shape[1]
        mask = cv.resize(mask, (int(mask.shape[1] * sc), int(mask.shape[0] * sc)), interpolation=cv.INTER_AREA)
    mh, mw = mask.shape
    icon = flag_icon(hpx) if flag else None; gap = round(.32 * hpx) if flag else 0
    total = mw + gap + (icon.shape[1] if flag else 0); x0 = (W - total) // 2   # the word and its flag, centred together
    arc = arc_of_shot(sh, frame_index) if arc_of_shot else None            # the arc where the picture carries it at this frame
    xs = np.arange(mw, dtype=np.float32)
    if arc:
        c, t, s = arc
        def y(x): u = (x / W) * 2 - 1; return c + t * u + s * u * u
        d = y(x0 + xs) - y(W / 2)
        maxslope = np.tan(np.radians(MAXTILT))
        d = np.clip(d, -maxslope * np.abs(xs - mw / 2), maxslope * np.abs(xs - mw / 2))
        mask = _bend(mask, d)
        yc = None
    else:
        yc = None
    y0 = int((y(W / 2) - BASE_GAP - .012 * mw) - mh) if arc else int(.45 * H - mh / 2)   # the foot of the word on the arc, as the reference
    age = frame_index - start
    if 0 < REVEAL:                                                # lit from the crest outward: a soft front travels |x - centre| <= front
        xs_ = np.arange(mw, dtype=np.float32); front = (age / REVEAL) * 1.15 * (mw / 2)
        lit = np.clip((front - np.abs(xs_ - mw / 2)) / 24.0, 0, 1).astype(np.float32)[None, :]
        mask = np.clip(mask.astype(np.float32) * lit, 0, 255).astype(np.uint8)
    fade = min(1.0, age / FADE) if REVEAL <= 0 else 1.0
    if OUTLINE_PX:
        k = cv.getStructuringElement(cv.MORPH_ELLIPSE, (2 * OUTLINE_PX + 1, 2 * OUTLINE_PX + 1))
        halo = np.clip(cv.dilate(mask, k).astype(np.int16) - mask.astype(np.int16), 0, 255).astype(np.uint8)
        img = lettering.compose(img, halo, x0, y0, OUTLINE_RGB, alpha=fade * OUTLINE_ALPHA)
    if INK_BLUR: mask = cv.GaussianBlur(mask, (0, 0), INK_BLUR)
    out = ink_from_plate(img, mask, x0, y0, alpha=fade)
    if flag:                                                       # the icon stands on the word's baseline, right of it, on the arc, lit with the word
        cx = x0 + mw + gap + icon.shape[1] / 2
        if arc:
            lim = maxslope * abs(cx - (x0 + total / 2)); dy = float(np.clip(y(cx) - y(W / 2), -lim, lim))
        else: dy = 0.
        col = mask.max(1) if mh else np.zeros(1); base = y0 + int(np.where(col > 0)[0].max()) + 1 if col.any() else y0 + mh   # the last letter's foot: the baseline
        ih, iw = icon.shape[:2]; ix = int(round(x0 + mw + gap)); iy = int(round(base - ih + .08 * hpx + dy))
        if 0 < REVEAL:
            front = (age / REVEAL) * 1.15 * (total / 2); lit_c = float(np.clip((front - abs(ix + iw / 2 - (x0 + total / 2))) / 24.0, 0, 1))
        else: lit_c = 1.
        out = paste_rgba(out, icon, ix, iy, alpha=fade * lit_c)
    return out

FLAG = '\U0001F1F7\U0001F1F8'                      # 🇷🇸 written in a TITLES row: drawn by code beside the word (the emoji font needs a shaping engine we do not have)

def flag_icon(h, ss=4):
    """The Serbian flag as an icon in the emoji's manner, drawn by code: a rounded tricolour (red over blue over white) with a
    soft drop shadow, 1.3 h wide and 1.0 h tall, supersampled; BGR float 0..255 with alpha 0..1 in the last channel."""
    w, hh = round(1.3 * h), round(h); W_, H_ = w * ss, hh * ss
    r = round(.13 * hh) * ss
    m = np.zeros((H_ + 2 * int(.1 * H_), W_ + 2 * int(.1 * W_)), np.float32)      # room for the shadow
    cv.rectangle(m, (int(.1 * W_), int(.1 * H_)), (int(.1 * W_) + W_, int(.1 * H_) + H_), 1., -1)
    k = cv.getStructuringElement(cv.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    m = cv.erode(m, k); m = cv.dilate(m, k)                                        # rounded corners
    shadow = cv.GaussianBlur(np.roll(m, round(.06 * hh) * ss, axis=0), (0, 0), .05 * hh * ss) * .45
    img = np.zeros(m.shape + (3,), np.float32)
    bands = [(198, 54, 60), (12, 64, 118), (255, 255, 255)]                        # RGB: red, blue, white
    top = int(.1 * H_)
    for i, col in enumerate(bands):
        y0_, y1_ = top + round(i * H_ / 3), top + round((i + 1) * H_ / 3)
        img[y0_:y1_] = col[::-1]                                                   # BGR
    shade = (1 - .08 * np.linspace(0, 1, img.shape[0]))[:, None, None]              # a hair darker at the bottom, as a printed flag
    img *= shade
    out = np.dstack([img, m]); sh = np.dstack([np.zeros_like(img), shadow])
    comp = sh * (1 - m[..., None]) + out * m[..., None]
    comp = cv.resize(comp, (comp.shape[1] // ss, comp.shape[0] // ss), interpolation=cv.INTER_AREA)
    crop = comp[int(.1 * hh) - 2: int(.1 * hh) + hh + round(.1 * hh) + 2, int(.1 * w) - 2: int(.1 * w) + w + 2]
    return crop

def paste_rgba(img_bgr, rgba, x, y, alpha=1.0):
    h, w = rgba.shape[:2]; H, W = img_bgr.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return img_bgr
    src = rgba[y0 - y:y0 - y + (y1 - y0), x0 - x:x0 - x + (x1 - x0)]
    a = (src[..., 3:4] * alpha); out = img_bgr.copy()
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a) + src[..., :3] * a
    return out

_LUMA = np.array([.2126, .7152, .0722], np.float32)
def ink_from_plate(img_bgr, mask, x, y, alpha=1.0):
    """The reference's ink (china-v4/lettering.py draw_title): a warm off-white tinted by the plate's own colour under the
    strokes, at ~0.9 opacity so the picture's texture shows inside the letters; a near-black ink on light plates."""
    h, w = mask.shape; H, W = img_bgr.shape[:2]
    dx0, dy0, dx1, dy1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if dx1 <= dx0 or dy1 <= dy0: return img_bgr
    m = mask[dy0 - y:dy0 - y + (dy1 - dy0), dx0 - x:dx0 - x + (dx1 - dx0)].astype(np.float32) / 255 * float(alpha)
    under = img_bgr[dy0:dy1, dx0:dx1].astype(np.float32)[..., ::-1]            # RGB
    core = under[m > .75]
    if len(core) < 20: return lettering.compose(img_bgr, mask, x, y, COLOR, alpha=alpha)
    amb = np.median(core, axis=0); lum = float(amb @ _LUMA)
    lo, hi = np.percentile(core @ _LUMA, [25, 75]); light = 236 - hi > lo - 12
    if light:
        pig = np.clip(np.array([249, 245, 235], np.float32) + .16 * (amb - lum), 0, 255); op = INK_OPACITY + .10 - .14 * min(1., lum / 110)
    else:
        pig = .96 * np.array([8, 8, 10], np.float32) + .04 * amb; op = INK_OPACITY + .09
    a = (op * m)[..., None]
    out = img_bgr.copy(); reg = under + a * (pig - under)
    out[dy0:dy1, dx0:dx1] = np.clip(reg, 0, 255)[..., ::-1].astype(np.uint8)
    return out

def draw_credit(img, frame_index, cut_module):
    C = getattr(cut_module, 'CREDIT', None)
    if isinstance(C, str): C = dict(text=C)
    if not C or not C.get('text'): return img
    a = (frame_index - C.get('start', (getattr(cut_module, 'END', 0) or 0) - 50)) / max(1, C.get('fade', 18))
    if a <= 0: return img
    mask = lettering.draw_word(C['text'], int(C.get('size', 54) * .66), tracking=C.get('track', .04))   # size is the em, as in the reference
    ink = C.get('ink'); colour = tuple(int(round(v * 255)) for v in ink) if ink else COLOR                  # ink: RGB 0..1
    mh, mw = mask.shape
    x, y = C.get('x'), C.get('y')
    px, py = (int(x * W - mw / 2), int(y * H - mh / 2)) if x is not None else (W - mw - 48, H - mh - 48)
    return lettering.compose(img, mask, px, py, colour, alpha=min(1.0, a) * C.get('opacity', .8))
