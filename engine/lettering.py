"""Rasterize the film's words with macOS Times into anti-aliased masks (for titles.py and the renderer's credit).
height_px is the CAPITAL height (height of 'H'); words with and without ascenders or diacritics keep the same scale.
Rendering is 4x supersampled and box-filtered down. Times carries š/đ/č/ć/ž out of the box; hand-coded glyph masters
are a later upgrade.
API:
    draw_word(text, height_px, tracking=0.02, weight=0.0) -> uint8 mask (H, W), 0..255, cropped to the ink + 4 px margin
    draw_credit(text, height_px)                              -> same, a little more tracking
    compose(img_bgr, mask, x, y, color_rgb=(235,228,210), alpha=1.0) -> new BGR frame with the mask blended at top-left (x, y)"""
import numpy as np, cv2 as cv
from PIL import Image, ImageDraw, ImageFont

FONT_PATH = '/System/Library/Fonts/Supplemental/Baskerville.ttc'   # macOS system font: an elegant, warm text face with robust hairlines (Didot's vanish after compression)
SS = 4  # supersampling factor

def _cap_height(font):
    return -font.getbbox("H", anchor="ls")[1]

def draw_word(text, height_px, tracking=0.02, weight=0.0, stroke=0):
    """stroke: extra thickness in px (the reference draws its tagline words with a 4-px stroke at a 400-px em, ~1 %)."""
    ref = ImageFont.truetype(FONT_PATH, 200)
    size = max(8, int(round(height_px * SS * 200 / _cap_height(ref))))
    font = ImageFont.truetype(FONT_PATH, size)
    track = tracking * height_px * SS
    def kerned_advance(i):                                     # pair kerning, as the reference's _credit does it
        ch, nxt = text[i], text[i + 1] if i + 1 < len(text) else None
        return font.getlength(ch) + (font.getlength(ch + nxt) - font.getlength(ch) - font.getlength(nxt) if nxt else 0)
    widths = [kerned_advance(i) for i in range(len(text))]
    asc, desc = font.getmetrics()
    total = int(sum(widths) + track * max(0, len(text) - 1)) + size
    img = Image.new("L", (total, asc + desc + size), 0)
    d = ImageDraw.Draw(img)
    x = size // 2; baseline = size // 2 + asc
    for ch, w in zip(text, widths):
        d.text((x, baseline), ch, font=font, fill=255, anchor="ls", stroke_width=stroke, stroke_fill=255)
        x += w + track
    m = np.asarray(img)
    if weight > 0:
        k = int(round(weight * SS)) * 2 + 1
        m = cv.dilate(m, cv.getStructuringElement(cv.MORPH_ELLIPSE, (k, k)))
    ys, xs = np.where(m > 8)
    if len(ys) == 0: return np.zeros((1, 1), np.uint8)
    pad = 4 * SS
    y0, y1 = max(0, ys.min() - pad), min(m.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(m.shape[1], xs.max() + pad + 1)
    out = cv.resize(m[y0:y1, x0:x1], (max(1, (x1 - x0) // SS), max(1, (y1 - y0) // SS)), interpolation=cv.INTER_AREA)
    return out.astype(np.uint8)

def draw_word_w(text, width_px, tracking=0.02, weight=0.0):
    """A word sized by its INK WIDTH (px), as the reference sizes its titles; the cap height follows."""
    probe = draw_word(text, 100, tracking=tracking, weight=weight)
    return draw_word(text, max(8, int(round(100 * width_px / probe.shape[1]))), tracking=tracking, weight=weight)

def draw_credit(text, height_px):
    return draw_word(text, height_px, tracking=0.04)

def compose(img_bgr, mask, x, y, color_rgb=(235, 228, 210), alpha=1.0):
    h, w = mask.shape; H, W = img_bgr.shape[:2]
    sx0, sy0 = max(0, -x), max(0, -y)
    dx0, dy0, dx1, dy1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if dx1 <= dx0 or dy1 <= dy0: return img_bgr
    m = mask[sy0:sy0 + (dy1 - dy0), sx0:sx0 + (dx1 - dx0)].astype(np.float32) / 255 * float(alpha)
    out = img_bgr.copy()
    reg = out[dy0:dy1, dx0:dx1].astype(np.float32)
    col = np.array(color_rgb[::-1], np.float32)[None, None, :]
    out[dy0:dy1, dx0:dx1] = np.clip(reg * (1 - m[..., None]) + col * m[..., None], 0, 255).astype(np.uint8)
    return out

if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description='Render one word as a white-on-black mask PNG.')
    ap.add_argument('--text', required=True); ap.add_argument('--out', required=True); ap.add_argument('--height', type=int, default=150, help='capital height in px')
    a = ap.parse_args(); m = draw_word(a.text, a.height)
    cv.imwrite(a.out, m); print(f'{a.out}: {m.shape[1]}x{m.shape[0]} px')
