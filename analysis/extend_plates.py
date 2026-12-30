"""Extend plates whose arc apex sits high, so the framing never zooms past 1.25x (the author: "some images seem too zoomed
and aren't shown in full"). A plate with its apex at 0.19 of the height needs a 2.6x cover scale to put that apex on the
50.5 % line; instead the picture is given more sky: the top rows are continued upwards as a mirrored, heavily blurred,
slowly fading extension (the same below the bottom edge if needed), and the arc is re-registered in the new canvas.
    python3 analysis/extend_plates.py [--max 1.25] [name ...]      -> plates_ext/<name>.png + lock.json entries
Without names: every plate in plates/ (bare lock.json name) whose cover scale exceeds --max."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import argparse, json, sys
from pathlib import Path
import numpy as np, cv2 as cv
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import lock

def sky(edge_rows, n, seed):
    """A continuation of the plate's edge colour: the per-column mean of the edge rows, smoothed across x, with a gentle
    vertical gradient and soft noise — no mirrored shapes in the sky."""
    pw = edge_rows.shape[1]
    edge = edge_rows.mean(0)
    edge = cv.GaussianBlur(edge[None, :, :], (0, 0), sigmaX=pw / 12)[0]
    g = np.linspace(0, 1, n)[:, None, None]
    base = edge[None, :, :] * (1 - .06 * g) + 255 * .04 * g           # a hair lighter further from the edge
    rng = np.random.default_rng(seed)
    noise = cv.GaussianBlur(rng.normal(0, 1, (n, pw)).astype(np.float32), (0, 0), 6)[:, :, None] * 2.5
    return np.clip(base + noise, 0, 255).astype(np.float32)

def extend(img, arc, size, max_scale):
    pw, ph = size; a = dict(arc); xv, yv = lock.vertex(a)
    Y0 = lock.LINE * lock.H
    need_top = max(0., Y0 / max_scale - yv * ph)            # plate px missing above the apex
    need_bot = max(0., (lock.H - Y0) / max_scale - (ph - yv * ph))
    if need_top < 1 and need_bot < 1: return None
    pad_t, pad_b = int(np.ceil(need_top)), int(np.ceil(need_bot))
    rgb = cv.cvtColor(img, cv.COLOR_BGR2RGB).astype(np.float32)
    out = np.zeros((ph + pad_t + pad_b, pw, 3), np.float32)
    out[pad_t:pad_t + ph] = rgb
    if pad_t:
        out[:pad_t] = sky(rgb[:min(ph, 24)], pad_t, 7)
        k = min(60, pad_t)                                   # feather the seam towards the picture's own top rows
        for i in range(k):
            w = (1 - i / k) ** 1.5
            out[pad_t - k + i] = out[pad_t - k + i] * (1 - w) + rgb[:1][0] * w
    if pad_b:
        out[pad_t + ph:] = sky(rgb[-min(ph, 24):], pad_b, 8)[::-1]
        k = min(24, pad_b)
        for i in range(k):
            w = (1 - i / k) ** 1.5
            out[pad_t + ph + k - 1 - i] = out[pad_t + ph + k - 1 - i] * (1 - w) + rgb[-1:][0] * w
    ph2 = out.shape[0]
    a2 = dict(a); a2['c'] = (a['c'] * ph + pad_t) / ph2; a2['t'] = a['t'] * ph / ph2; a2['s'] = a['s'] * ph / ph2
    return cv.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv.COLOR_RGB2BGR), a2

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='*'); ap.add_argument('--max', type=float, default=1.25)
    a = ap.parse_args()
    L = json.loads((ROOT / 'lock.json').read_text())
    names = a.names or [k for k in L if '/' not in k]          # bare names live in plates/
    (ROOT / 'plates_ext').mkdir(exist_ok=True)
    for n in names:
        v = L[n]; w, h = v['size']; sol = lock.solve(v['arc'], w, h, .15)
        if sol['cover'] <= a.max: continue
        img = cv.imread(str(ROOT / 'plates' / f'{n}.png'))
        r = extend(img, v['arc'], v['size'], a.max)
        if not r: continue
        out, a2 = r; stem = 'plates_ext/' + n
        cv.imwrite(str(ROOT / f'{stem}.png'), out)
        L[stem] = dict(arc=a2, size=[w, out.shape[0]])
        print(f"{n:<16} cover {sol['cover']:.2f} -> {lock.solve(a2, w, out.shape[0], .15)['cover']:.2f}  (+{out.shape[0] - h}px sky)  {stem}")
    (ROOT / 'lock.json').write_text(json.dumps(L, indent=1))

if __name__ == '__main__':
    main()
