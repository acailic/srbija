# Adapted from github.com/zahT3/china (china-v5-claude/analysis/measure.py), MIT License, Copyright (c) 2026 zahT3.
# Changes for "Srbija": only the generic measurements kept (arc line in a frame, camera similarity between frames); the
# reference-film plumbing (films()/run(), china-reference paths) removed.
"""Measure the arc line in a frame and the camera motion between frames.
arc(img): BGR uint8 frame at 480x270 -> crest, sag, tilt, vertex (fractions of W/H), support.
similarity(prev, cur): two grayscale frames -> (scale, rotation, tx, ty, residual p75 px, moving fraction).
Used by tools/clipcheck.py to follow a generated clip's arc frame by frame."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import numpy as np, cv2 as cv
from pathlib import Path
W, H = 480, 270

def load(path):
    cap = cv.VideoCapture(str(path)); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv.resize(f, (W, H), interpolation=cv.INTER_AREA))
    return fr

ys, xs = np.mgrid[4:H - 4:6, 4:W - 4:6]
xc, yc = (xs - W / 2).ravel().astype(np.float64), (ys - H / 2).ravel().astype(np.float64)
def similarity(prev, cur):
    """Fit x'=a x-b y+tx, y'=b x+a y+ty to dense flow. Returns (scale, rot, tx, ty, residual p75 px, moving fraction)."""
    f = cv.calcOpticalFlowFarneback(prev, cur, None, .5, 4, 21, 3, 7, 1.5, 0)
    u = f[ys, xs, 0].ravel().astype(np.float64); v = f[ys, xs, 1].ravel().astype(np.float64)
    gx = cv.Sobel(prev, cv.CV_32F, 1, 0); gy = cv.Sobel(prev, cv.CV_32F, 0, 1)
    tex = np.hypot(gx, gy)[ys, xs].ravel().astype(np.float64)
    w = np.clip(tex / (np.percentile(tex, 60) + 1e-6), 0, 1)
    if w.sum() < 20: return (1, 0, 0, 0, 0, 0)
    n = len(u); A = np.zeros((2 * n, 4)); A[:n, 0] = xc; A[:n, 1] = -yc; A[:n, 2] = 1; A[n:, 0] = yc; A[n:, 1] = xc; A[n:, 3] = 1
    b = np.concatenate([xc + u, yc + v]); ww = np.concatenate([w, w])
    for _ in range(4):
        p, *_ = np.linalg.lstsq(A * ww[:, None], b * ww, rcond=None)
        r = A @ p - b; rr = np.hypot(r[:n], r[n:])
        k = np.median(rr[w > .3]) * 2 + .3
        wr = np.clip(k / np.maximum(rr, 1e-6), 0, 1); ww = np.concatenate([w * wr, w * wr])
    a, bb, tx, ty = p; s = np.hypot(a, bb)
    m = w > .3
    res = np.percentile(rr[m], 75) if m.any() else 0
    return (s, np.arctan2(bb, a), tx, ty, res, float(np.mean(rr[m] > .6)) if m.any() else 0)

# arc search grid
U = np.linspace(-.96, .96, 61)
COLS = np.rint((U + 1) / 2 * (W - 1)).astype(int)
CREST = np.arange(int(.12 * H), int(.90 * H))
SAG = np.arange(-6, int(.62 * H), 3)
TILT = np.arange(-30, 31, 5)
def arc(img):
    b = cv.GaussianBlur(img, (0, 0), 1.6).astype(np.float32)
    lab = cv.cvtColor(b / 255, cv.COLOR_BGR2Lab)
    g = np.linalg.norm(lab[3:] - lab[:-3], axis=2); g = np.pad(g, ((2, 1), (0, 0)))
    g = g[:, COLS]; g = g / np.maximum(g.max(axis=0, keepdims=True), 4)
    Y = CREST[:, None, None, None] + TILT[None, None, :, None] * U + SAG[None, :, None, None] * U ** 2
    Yi = np.clip(np.rint(Y).astype(int), 0, H - 1)
    inside = ((Y >= 0) & (Y < H)).astype(np.float32)
    sc = (g[Yi, np.arange(len(COLS))] * inside).mean(-1)
    sc = sc - .0006 * np.abs(TILT)[None, None, :]
    i = np.unravel_index(np.argmax(sc), sc.shape)
    c, s, t = CREST[i[0]], SAG[i[1]], TILT[i[2]]
    uv = np.clip(-t / (2 * s), -1, 1) if s > 0 else 0.
    return dict(crest=float(c / H), sag=float(s / H), tilt=float(t / H), vertex_x=float((uv + 1) / 2), vertex_y=float((c + t * uv + s * uv * uv) / H), support=float(sc[i]))

def above_below(img, a):
    y = (a['crest'] + a['tilt'] * np.linspace(-1, 1, W) + a['sag'] * np.linspace(-1, 1, W) ** 2) * H
    yy = np.arange(H)[:, None]; m = yy < y[None, :]
    lab = cv.cvtColor(img.astype(np.float32) / 255, cv.COLOR_BGR2Lab)
    up = lab[m].mean(0) if m.any() else lab.mean((0, 1)); dn = lab[~m].mean(0) if (~m).any() else lab.mean((0, 1))
    return up.tolist(), dn.tolist()
