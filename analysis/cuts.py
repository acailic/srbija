# Ported from github.com/zahT3/china (china-v5-claude/analysis/cuts.py), MIT License, Copyright (c) zahT3; measurement logic only.
# Changes for "Srbija": driven by our cut table (schedule()) and the rendered film instead of china-reference/analysis/shots.json;
# the arc is lock.detect's (analysis/arccheck.py's search windows); only the cut-to-cut line, L*, colour and motion measurements.
"""What happens to the eye at every cut of a rendered film: the arc line, brightness, colour and motion on both sides.
python3 analysis/cuts.py out/<film>.mp4 --cut cut_r3 [--tol-line .02] [--tol-L 10] [--out study/cuts-<cut>.md]
For every cut (shot i -> i+1), on the last frame of i (before) and the first of i+1 (after):
  apex, Δapex   apex y of the arc (lock.detect), fractions of H, and the jump across the cut (教程 §2: medians 0.7-1.7 %)
  L*, L*up      mean L* of the frame and of the field above the arc; Δ = after - before (§2: the upper field flips, median 35-37)
  ΔE            distance between the two frames' mean Lab colours (ΔE76)
  px/frame      DIS flow at 480x270 over the last 4 pairs of i and the first 4 of i+1: analysis/cadence.py's statistic on its
                textured pixels (mean speed of the fastest tenth, Sobel above the 70th percentile), push included, px/frame;
                dir = angle of their mean vector where they share a direction (0 right, 90 down), · when the vectors cancel
Flags: LINE |Δapex| > --tol-line; FLAT |ΔL*up| < --tol-L (no brightness flip); JUMP motion ratio (larger / smaller) > 3.
The same table goes to --out as markdown. Exit code 1 if any cut is LINE."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import sys, importlib, argparse
from pathlib import Path
import numpy as np, cv2 as cv
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / 'analysis'): sys.path.insert(0, str(p))
sys.dont_write_bytecode = True
import lock
from arccheck import WINDOWS
W, H = 480, 270
DIS = cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
NOISE, COHERENT = .3, .3   # px/frame below which DIS reads compression noise (the JUMP ratio's floor); a direction counts only when the
                            # fastest tenth share it (|mean vector| >= COHERENT * mean speed): a push is radial and its vectors cancel

def arc(img, row):
    cr, sg = WINDOWS.get(row.get('plate') or row.get('clip') or '', ((.15, .85), (-.05, .6)))
    return lock.detect(cv.cvtColor(img, cv.COLOR_BGR2RGB), cr, sg)

def label(r): return r.get('plate') or r.get('clip') or (r.get('src') or r['kind']).split('/')[-1]

def lab_stats(small, a):
    """Mean L* of the frame and of the rows above the arc, and the mean Lab colour (OpenCV Lab of a float image: L* 0-100)."""
    lab = cv.cvtColor(small.astype(np.float32) / 255, cv.COLOR_BGR2Lab); u = 2 * np.arange(W) / (W - 1) - 1
    m = np.arange(H)[:, None] < (a['c'] + a['t'] * u + a['s'] * u * u)[None, :] * H
    return float(lab[..., 0].mean()), float(lab[..., 0][m].mean()) if m.any() else float(lab[..., 0].mean()), lab.reshape(-1, 3).mean(0)

def step(a, b):
    """analysis/cadence.py's statistic for one frame pair, on its textured pixels (Sobel above the 70th percentile): the fastest
    tenth's mean speed (px/frame) and their mean vector. Flat skies are left out: DIS wanders there under a push."""
    f = DIS.calc(a, b, None); mag = np.hypot(f[..., 0], f[..., 1]); tex = np.hypot(cv.Sobel(a, cv.CV_32F, 1, 0), cv.Sobel(a, cv.CV_32F, 0, 1))
    tex = tex > np.percentile(tex, 70); sel = tex & (mag > np.percentile(mag[tex], 90))
    return float(mag[sel].mean()), f[sel].mean(0)

def mean_step(steps, ks):
    ks = [k for k in ks if k in steps]
    if not ks: return float('nan'), np.zeros(2)
    return float(np.mean([steps[k][0] for k in ks])), np.mean([steps[k][1] for k in ks], 0)

def direction(v, m): return f'{np.degrees(np.arctan2(v[1], v[0])):.0f}' if m >= NOISE and np.hypot(*v) >= COHERENT * m else '·'

def emit(hdr, table, align, out, note=''):
    w = [max(len(x) for x in col) for col in zip(hdr, *table)]
    for r in [hdr] + table: print('  '.join((x.rjust(i) if al == 'r' else x.ljust(i)) for x, i, al in zip(r, w, align)).rstrip())
    md = ([note, ''] if note else []) + ['| ' + ' | '.join(hdr) + ' |', '|' + '|'.join('---:' if al == 'r' else '---' for al in align) + '|'] + ['| ' + ' | '.join(r) + ' |' for r in table]
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text('\n'.join(md) + '\n'); print('->', out)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mp4'); ap.add_argument('--cut', default='cut'); ap.add_argument('--tol-line', type=float, default=.02)
    ap.add_argument('--tol-L', type=float, default=10, dest='tol_L'); ap.add_argument('--out')
    a = ap.parse_args()
    cut = importlib.import_module(a.cut); rows = cut.schedule(); starts = [r['start'] for r in rows]
    out = Path(a.out) if a.out else ROOT / 'study' / f'cuts-{a.cut}.md'
    need = {r['end'] - 1 for r in rows[:-1]} | set(starts[1:])     # the last frame of every shot but the last, the first of every shot but the first
    cap = cv.VideoCapture(str(a.mp4))
    if not cap.isOpened(): sys.exit(f'cannot open {a.mp4}')
    g, small, arcs, steps = [], {}, {}, {}
    k = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        s = cv.resize(f, (W, H), interpolation=cv.INTER_AREA); g.append(cv.cvtColor(s, cv.COLOR_BGR2GRAY))
        if k in need: arcs[k] = arc(f, next(r for r in rows if r['start'] <= k < r['end'])); small[k] = s
        if k and k not in starts: steps[k] = step(g[k - 1], g[k])    # the pair (k-1, k) lies inside one shot
        k += 1
    cap.release(); n_frames = k
    print(f'{a.mp4}: {n_frames} frames read, {len(rows)} shots, cut={a.cut}, line {lock.LINE}, tol-line {a.tol_line}, tol-L {a.tol_L:g}')
    if n_frames != rows[-1]['end']: print(f'warning: the cut table ends at frame {rows[-1]["end"]}, the film has {n_frames}')
    hdr = ['cut', 'shots', 'apex y b→a', 'Δapex', 'L* b→a', 'ΔL*', 'L*up b→a', 'ΔL*up', 'ΔE', 'px/frame b→a', 'dir° b→a', 'flags']
    table = []
    for A, B in zip(rows, rows[1:]):
        k = B['start']; yA, yB = lock.vertex(arcs[k - 1])[1], lock.vertex(arcs[k])[1]
        LA, upA, labA = lab_stats(small[k - 1], arcs[k - 1]); LB, upB, labB = lab_stats(small[k], arcs[k])
        mb, vb = mean_step(steps, range(max(A['start'] + 1, k - 4), k)); ma, va = mean_step(steps, range(k + 1, min(k + 5, B['end'])))
        ratio = max(ma, mb) / max(min(ma, mb), NOISE)
        flags = [n for n, bad in (('LINE', abs(yB - yA) > a.tol_line), ('FLAT', abs(upB - upA) < a.tol_L), ('JUMP', ratio > 3)) if bad]
        table.append([str(k), f"{A['shot']}→{B['shot']} {label(A)}→{label(B)}", f'{yA:.3f}→{yB:.3f}', f'{yB - yA:+.3f}',
                      f'{LA:.0f}→{LB:.0f}', f'{LB - LA:+.0f}', f'{upA:.0f}→{upB:.0f}', f'{upB - upA:+.0f}', f'{np.linalg.norm(labB - labA):.1f}',
                      f'{mb:.2f}→{ma:.2f}', f'{direction(vb, mb)}→{direction(va, ma)}', ' '.join(flags) or '—'])
    emit(hdr, table, 'rllrrrrrrrrl', out, f'{a.mp4}, cut {a.cut}, {n_frames} frames. b→a = before → after the cut; L*up = above the arc. Flags: LINE |Δapex| > {a.tol_line}; '
        f'FLAT |ΔL*up| < {a.tol_L:g}; JUMP motion ratio > 3 (sides below {NOISE} px/frame count as {NOISE}). px/frame = fastest tenth of the textured pixels '
        f'(cadence.py\'s mask), push included. dir°: 0 right, 90 down, · = no shared direction (below {NOISE} px/frame, or the vectors cancel).')
    n = {f: sum(f in r[-1] for r in table) for f in ('LINE', 'FLAT', 'JUMP')}
    print(f"{len(table)} cuts: {n['LINE']} LINE, {n['FLAT']} FLAT, {n['JUMP']} JUMP")
    sys.exit(1 if n['LINE'] else 0)

if __name__ == '__main__': main()
