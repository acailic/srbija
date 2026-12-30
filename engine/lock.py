# Adapted from github.com/zahT3/china (china-v5-claude/lock.py), MIT License, Copyright (c) 2026 zahT3.
# Changes for "Srbija": HINT emptied for the new plates; names starting with "plates" get the still-plate search window.
"""Find each plate's arc and solve the framing that puts every crest on the same line.
python3 engine/lock.py plates/uvac plates/zezelj [...]  -> lock.json + study/lock.jpg (yellow: detected arc, magenta: its vertex)
Plate arcs are fitted as y = c + t*u + s*u^2 with u in [-1, 1] across the plate width (fractions of plate height).
A name with a '/' is a path relative to the repo root without extension; a bare name lives in plates/.
The framing itself is solved by the renderer (v5b.framing semantics) from lock.json; solve() below is the reference form."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import json, sys
from pathlib import Path
import numpy as np, cv2 as cv
ROOT = Path(__file__).resolve().parents[1]
W, H = 1920, 1080
LINE = .505          # crest height on screen, fraction of H (Opus median .504)
AW, AH = 960, 540    # analysis size
U = np.linspace(-.97, .97, 97); COLS = np.rint((U + 1) / 2 * (AW - 1)).astype(int)
# Search windows (crest range as fraction of plate height, sag range) for plates whose strongest edge is not the arc.
# Add an entry only when detect() grabs the wrong edge, e.g. HINT['uvac'] = ((.38, .50), (.02, .30))
HINT = {
    'rakija2': ((.22, .40), (-.02, .45)),    # the far rim of the glass (a small arc across the glass), not the table edge
    'kovac': ((.3, .4), (.2, .8)),         # the forge's arch of light (a small arch on the right), not the anvil or the floor
    'uvac_wide': ((.3, .6), (-.05, .5)),      # the far bank of the wide meander, not the hill horizon
    'ajvar': ((.25, .60), (.02, .5)),         # the mound's top, not the table edge
    'kosarka': ((.15, .45), (-.02, .4)),       # the ball's trail, not the court
    'subotica': ((.15, .45), (-.02, .5)),      # the dome's lower rim
    'studenica': ((.0, .42), (.02, .6)),   # the dome itself, not the roofline below it
    'sargan': ((.15, .42), (-.02, .4)),   # the wide window took the lower stretch of the track; the loop's top is the arc
    'zezelj': ((.13, .19), (.05, .45)),   # the top edge of the main arch (the wide window took its lower edge, 0.05 H too low)
    'rakija4': ((.4, .6), (.28, .4)),   # the rim of the wide glass (the first window took the liquid's surface line) (the whole glass in frame: "the plum shot needs to be zoomed out"), not the table edge
}

def detect(img, crest=(.15, .85), sag=(-.05, .6)):
    b = cv.GaussianBlur(cv.resize(img, (AW, AH), interpolation=cv.INTER_AREA), (0, 0), 2.2).astype(np.float32) / 255
    lab = cv.cvtColor(b, cv.COLOR_RGB2Lab); lab[..., 0] *= 1.0
    g = np.linalg.norm(lab[4:] - lab[:-4], axis=2); g = np.pad(g, ((2, 2), (0, 0)))[:, COLS]
    g = g / np.maximum(np.percentile(g, 99.5, axis=0, keepdims=True), 3)
    C = np.arange(int(crest[0] * AH), int(crest[1] * AH)); S = np.arange(int(sag[0] * AH), int(sag[1] * AH), 2); T = np.arange(-50, 51, 5)
    best = None
    for c0 in range(0, len(C), 40):
        cc = C[c0:c0 + 40]
        Y = cc[:, None, None, None] + T[None, None, :, None] * U + S[None, :, None, None] * U ** 2
        Yi = np.clip(np.rint(Y).astype(int), 0, AH - 1); ok = (Y >= 0) & (Y < AH)
        sc = (np.minimum(g[Yi, np.arange(len(COLS))], 1.2) * ok).mean(-1) - .0004 * np.abs(T)[None, None, :]
        i = np.unravel_index(np.argmax(sc), sc.shape)
        if best is None or sc[i] > best[0]: best = (sc[i], cc[i[0]], S[i[1]], T[i[2]])
    sc, c, s, t = best
    # refine: per-column subpixel peak near the coarse curve, robust parabola fit
    yy = c + t * U + s * U ** 2; pts = []
    for j, (x, y0) in enumerate(zip(COLS, yy)):
        lo, hi = int(max(0, y0 - 6)), int(min(AH - 1, y0 + 6)); col = g[lo:hi + 1, j]
        if col.size < 3 or col.max() < .35: continue
        k = int(np.argmax(col)); pts.append((U[j], lo + k, col[k]))
    p = np.array(pts)
    for _ in range(3):
        A = np.stack([np.ones(len(p)), p[:, 0], p[:, 0] ** 2], 1); wts = p[:, 2]
        coef, *_ = np.linalg.lstsq(A * wts[:, None], p[:, 1] * wts, rcond=None)
        r = np.abs(A @ coef - p[:, 1]); keep = r < max(1.5, np.percentile(r, 80)); p = p[keep]
    c, t, s = coef / AH
    return dict(c=float(c), t=float(t), s=float(s), score=float(sc), n=int(len(p)))

def vertex(a):
    u = np.clip(-a['t'] / (2 * a['s']), -1, 1) if a['s'] > 1e-4 else 0.
    return float((u + 1) / 2), float(a['c'] + a['t'] * u + a['s'] * u * u)

def solve(a, pw, ph, sag_target, xv_target=.5, smin=None):
    """Scale and offset (screen px = s*plate px + off) so the vertex lands on (xv_target*W, LINE*H)."""
    xv, yv = vertex(a)
    k = a['s'] * ph / (pw / 2) ** 2                       # plate px^-1
    s_sag = k * W * W / (4 * sag_target * H)
    X0, Y0 = xv_target * W, LINE * H; px, py = xv * pw, yv * ph
    cover = max(X0 / max(px, 1), (W - X0) / max(pw - px, 1), Y0 / max(py, 1), (H - Y0) / max(ph - py, 1))   # vertex on the edge: no division by zero
    s = max(s_sag, cover * 1.003, smin or 0)
    return dict(scale=float(s), off=(float(X0 - s * px), float(Y0 - s * py)), sag_screen=float(k * W * W / (4 * s * H)), cover=float(cover), vertex=(xv, yv))

if __name__ == '__main__':
    names = sys.argv[1:] or list(HINT)
    if not names: sys.exit('usage: python3 engine/lock.py plates/<name> [...]   (no names given and HINT is empty)')
    old = json.loads((ROOT / 'lock.json').read_text()) if (ROOT / 'lock.json').exists() else {}
    tiles = []
    for n in names:
        im = cv.cvtColor(cv.imread(str(ROOT / (n + '.png') if '/' in n else ROOT / 'plates' / f'{n}.png')), cv.COLOR_BGR2RGB); ph, pw = im.shape[:2]
        cr, sg = HINT.get(n, ((.15, .85), (-.05, .6)))   # the wide window: our plates' arcs are whole shapes (bridge, dome, river loop), not thin horizon lines
        a = detect(im, cr, sg); old[n] = dict(arc=a, size=(pw, ph))
        t = cv.resize(im, (640, 360)); u = np.linspace(-1, 1, 640); y = (a['c'] + a['t'] * u + a['s'] * u * u) * 360
        cv.polylines(t, [np.stack([np.arange(640), y], 1).astype(np.int32)], False, (255, 230, 0), 2, cv.LINE_AA)
        xv, yv = vertex(a); cv.circle(t, (int(xv * 640), int(yv * 360)), 5, (255, 0, 255), -1)
        cv.putText(t, f"{n.split('/')[-1]} v({xv:.2f},{yv:.3f}) sag{a['s']:.3f} n{a['n']}", (6, 20), cv.FONT_HERSHEY_SIMPLEX, .55, (255, 255, 255), 2)
        tiles.append(t)
    (ROOT / 'lock.json').write_text(json.dumps(old, indent=1))
    rows = [np.hstack(tiles[i:i + 4] + [np.zeros((360, 640, 3), np.uint8)] * (4 - len(tiles[i:i + 4]))) for i in range(0, len(tiles), 4)]
    cv.imwrite(str(ROOT / 'study' / 'lock.jpg'), cv.cvtColor(np.vstack(rows), cv.COLOR_RGB2BGR), [cv.IMWRITE_JPEG_QUALITY, 85])
    for n in names:
        a = old[n]['arc']; xv, yv = vertex(a)
        print(f"{n:24} vertex ({xv:.3f}, {yv:.3f})  sag {a['s']:+.3f}  tilt {a['t']:+.3f}  score {a['score']:.3f}  n {a['n']}")
