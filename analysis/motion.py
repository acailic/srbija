# Ported from github.com/zahT3/china (china-v5-claude/analysis/motion.py), MIT License, Copyright (c) zahT3; measurement logic only.
# Changes for "Srbija": reads our cut table and the rendered film (the reference read the reference films and the V timelines and wrote
# motion.json); the per-frame series are summarised per shot and checked against the duration rule of 教程 §2. The flow is measure.similarity's
# (Farneback), the function the reference's motion.py called: DIS was tried and wanders in flat skies under a push (a still read 12 % moving).
"""Does something in the shot move on its own? Per frame pair the global camera move (scale, rotation, translation) is fitted to the
dense flow and removed (measure.similarity); the local fraction is the share of textured pixels that move more than 0.6 px against that fit.
python3 analysis/motion.py out/<film>.mp4 --cut cut_r3 [--out study/motion-<cut>.md]
Per shot: frames, the camera move (% of frame width per second: zoom, pan or rotation, whichever is largest), the local fraction's
median and range over the shot, and STILL (median < 0.05) / MOVING on the local fraction alone. The reference's rule (教程 §2): no shot
of 0.6 s or more (14 frames) is still, and stills last at most 0.56 s. Violations are marked. Cut frames are excluded: the pair across a
cut is not motion. The same table goes to --out as markdown."""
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
import measure
W, H, FPS = measure.W, measure.H, 24
STILL, LONG = .05, 14      # local fraction below which a shot is still; shots of this many frames (0.6 s) or more must move

def label(r): return r.get('plate') or r.get('clip') or (r.get('src') or r['kind']).split('/')[-1]

def emit(hdr, table, align, out, note=''):
    w = [max(len(x) for x in col) for col in zip(hdr, *table)]
    for r in [hdr] + table: print('  '.join((x.rjust(i) if al == 'r' else x.ljust(i)) for x, i, al in zip(r, w, align)).rstrip())
    md = ([note, ''] if note else []) + ['| ' + ' | '.join(hdr) + ' |', '|' + '|'.join('---:' if al == 'r' else '---' for al in align) + '|'] + ['| ' + ' | '.join(r) + ' |' for r in table]
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text('\n'.join(md) + '\n'); print('->', out)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mp4'); ap.add_argument('--cut', default='cut'); ap.add_argument('--out')
    a = ap.parse_args()
    cut = importlib.import_module(a.cut); rows = cut.schedule(); starts = {r['start'] for r in rows}
    out = Path(a.out) if a.out else ROOT / 'study' / f'motion-{a.cut}.md'
    cap = cv.VideoCapture(str(a.mp4))
    if not cap.isOpened(): sys.exit(f'cannot open {a.mp4}')
    cam = [[] for _ in rows]; loc = [[] for _ in rows]; prev = None; k = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        g = cv.cvtColor(cv.resize(f, (W, H), interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY)
        if k and k not in starts:
            i = next((j for j, r in enumerate(rows) if r['start'] <= k < r['end']), None)     # frames past the table's END belong to no shot
            if i is not None:
                s, rot, tx, ty, _, frac = measure.similarity(prev, g)
                cam[i].append(max(abs(np.log(s)) * FPS * 100, np.hypot(tx, ty) * FPS / W * 100, abs(np.degrees(rot)) * FPS)); loc[i].append(frac)
        prev = g; k += 1
    cap.release()
    if k != rows[-1]['end']: print(f'warning: the cut table ends at frame {rows[-1]["end"]}, the film has {k}')
    print(f'{a.mp4}: {k} frames read, {len(rows)} shots, cut={a.cut}; STILL = local median < {STILL}, every shot of {LONG}+ frames must move')
    hdr = ['shot', 'start', 'frames', 's', 'picture', 'kind', 'camera %/s', 'local median', 'local min–max', 'verdict', 'rule']
    table = []; bad = 0
    for r, c, l in zip(rows, cam, loc):
        if not l: verdict, rule, med, rng = 'n/a', 'no frame pair inside the shot', '—', '—'
        else:
            med = f'{np.median(l):.3f}'; rng = f'{min(l):.2f}–{max(l):.2f}'; still = np.median(l) < STILL
            verdict = 'STILL' if still else 'MOVING'
            if still and r['frames'] >= LONG: rule = f'VIOLATION: still and >= {LONG} frames ({LONG / FPS:.1f} s)'; bad += 1
            else: rule = 'still, <= 0.56 s: allowed' if still else ''
        table.append([str(r['shot']), str(r['start']), str(r['frames']), f"{r['frames'] / FPS:.2f}", label(r), r['kind'] + (f" fx={r['fx']}" if r.get('fx') else ''),
                      f'{np.median(c):.1f}' if c else '—', med, rng, verdict, rule])
    emit(hdr, table, 'rrrrllrrrll', out, f'{a.mp4}, cut {a.cut}. local = share of textured pixels with residual motion > 0.6 px after removing the fitted '
        f'scale, rotation and translation (measure.similarity); camera = largest of zoom, pan, rotation, % of width per second. STILL = local median < {STILL}; '
        f'rule (教程 §2): shots of {LONG}+ frames ({LONG / FPS:.1f} s) must move, stills last <= 0.56 s. The verdict is on the local fraction only; the reference\'s own '
        f'moving flag also counted a camera move above 0.35 %/s, under which every shot with a push moves.')
    print(f"{len(rows)} shots: {sum(r[9] == 'STILL' for r in table)} STILL, {sum(r[9] == 'MOVING' for r in table)} MOVING, {bad} violations of the {LONG / FPS:.1f} s rule")

if __name__ == '__main__': main()
