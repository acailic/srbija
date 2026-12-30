# Adapted from github.com/zahT3/china (china-v5-claude/v5b.py, functions grade and to8), MIT License, Copyright (c) 2026 zahT3.
# Changes for "Srbija": extracted into a standalone module shared by the retiming tools and the renderer.
"""The film's common colour print, applied to every frame whatever its source (plate, clip, Blender).
grade(img, soften=True): RGB float32 0..1 -> soft highlight shoulder, chroma soft-clip, optional slight soften.
to8(img): float 0..1 -> uint8."""
import numpy as np, cv2 as cv

def grade(img, soften=True):
    lab = cv.cvtColor(np.ascontiguousarray(img, np.float32), cv.COLOR_RGB2Lab)
    L = lab[..., 0] / 100
    L = np.where(L > .80, .80 + .20 * np.tanh((L - .80) / .20), L); lab[..., 0] = L * 100
    C = np.hypot(lab[..., 1], lab[..., 2]); Cm = 86.
    f = np.where(C > 1e-3, Cm * np.tanh(C * .97 / Cm) / np.maximum(C, 1e-3), 1.).astype(np.float32)
    lab[..., 1] *= f; lab[..., 2] *= f
    out = cv.cvtColor(lab, cv.COLOR_Lab2RGB)
    if soften: out = .6 * out + .4 * cv.GaussianBlur(out, (0, 0), .85)
    return np.clip(out, 0, 1)

# The print (the film's last step, on every frame whatever its source): the reference's soft shoulder and chroma soft-clip
# left the picture a little hazy and even; these three knobs give it depth. Set to taste in cuts/ or here.
VIBRANCE = .30   # lifts muted colours more than saturated ones (0 = off)
CONTRAST = .55   # a smooth S through the mid-tones, zero at black and white (0 = off)
WARM = .35       # split tone: warm highlights, cool shadows, in Lab (0 = off); .55 turned the skies orange (study/print.jpg)

def print_(img):
    """RGB float32 0..1 -> vibrance, a mid-tone S, a split tone. Called by render.finish, after the titles, before the bloom."""
    if not (VIBRANCE or CONTRAST or WARM): return img
    lab = cv.cvtColor(np.ascontiguousarray(img, np.float32), cv.COLOR_RGB2Lab)
    L = lab[..., 0] / 100
    if CONTRAST:
        lab[..., 0] = np.clip(L + CONTRAST * (L - .45) * 4 * L * (1 - L), 0, 1) * 100
    if VIBRANCE:
        C = np.hypot(lab[..., 1], lab[..., 2]); g = 1 + VIBRANCE * np.clip(1 - C / 95, 0, 1)
        lab[..., 1] *= g; lab[..., 2] *= g
    if WARM:
        hi = (L - .5) * 2                                   # -1 in the shadows, +1 in the highlights
        lab[..., 1] += WARM * hi * 6; lab[..., 2] += WARM * hi * 4
    return cv.cvtColor(lab, cv.COLOR_Lab2RGB)

def to8(img):
    return (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)
