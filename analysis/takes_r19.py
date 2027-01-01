# Task B2 (r19): how much would each candidate shot move? For every r19 subject the script walks the frames
# the r19 shot would show -- the old take (r17_<name>; uvac also r18_uvac) at the r17 in-point at rates 1-3,
# and the new r19_<name> at rate 1 from frame 0 -- and on every consecutive pair reports measure.similarity's
# local fraction: the share of textured pixels that move more than 0.6 px against the fitted camera move
# (the global zoom, pan and rotation are fitted and removed first, so a push is not counted as motion).
# python3 analysis/takes_r19.py
# Prints one table: subject, take, rate, inp, pairs measured of the shot's pairs, last clip frame used,
# the local fraction's median and min-max, and a note when the walk runs past frame 95 (the takes are 96
# frames, 0..95: such a rate cannot serve the shot whole and only pairs inside the clip are measured).
# The brief's rule reads the median as the motion statistic: an old take's best speed is the largest local
# median among the rates that fit in 95 frames and keep the arc (analysis/edges_r17 measure, separate run).
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts'), str(_ROOT / 'analysis')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import sys
from pathlib import Path
import numpy as np, cv2 as cv
sys.dont_write_bytecode = True
import measure
import cut_dyn12_r17
ROOT = Path(__file__).resolve().parents[1]
# r19 shot lengths (task-B2 brief); the old takes each subject is measured against; the takes are 96 frames.
LENGTHS = dict(kosarka=22, tara=30, zezelj=16, studenica=21, rakija4=22, uvac=31)
OLDS = {n: ['r17_' + n] for n in LENGTHS}
OLDS['uvac'] = ['r17_uvac', 'r18_uvac']
RETRIES = {'uvac': ['r19_uvac2'], 'zezelj': ['r19_zezelj2']}   # the task-B2 retries, measured like a new take
_last = 95                                                 # the takes' last frame index
_cache = {}
def frames(take):
    if take not in _cache:
        cap = cv.VideoCapture(str(ROOT / 'gen' / 'video' / f'{take}.mp4')); g = []
        while True:
            ok, f = cap.read()
            if not ok: break
            g.append(cv.cvtColor(cv.resize(f, (measure.W, measure.H), interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY))
        cap.release(); _cache[take] = g
    return _cache[take]
rows = []
for name, n in LENGTHS.items():
    walks = [(t, r, cut_dyn12_r17.IN_POINTS.get(name, 0)) for t in OLDS[name] for r in (1, 2, 3)]
    walks.append(('r19_' + name, 1, 0))                    # the new take at rate 1 from frame 0
    walks += [(t, 1, 0) for t in RETRIES.get(name, [])]    # a retried take is measured like a new take
    for take, rate, inp in walks:
        ks = [inp + j * rate for j in range(n)]            # the clip frames the r19 shot would show
        pairs = [(ks[j], ks[j + 1]) for j in range(n - 1)] # consecutive pairs inside the shot
        fr = frames(take)
        stop = min(_last, len(fr) - 1)                     # a walk also stops at the clip's own last frame
        inside = [(a, b) for a, b in pairs if b <= stop and a <= stop]
        loc = [measure.similarity(fr[a], fr[b])[5] for a, b in inside]
        note = f'runs past {_last}: shot would need frame {ks[-1]}' if ks[-1] > _last else ''
        if ks[-1] > len(fr) - 1: note = (note + '; ' if note else '') + f'clip ends at {len(fr) - 1}'
        rows.append([name, take, str(rate), str(inp), f'{len(inside)}/{len(pairs)}', str(ks[-1]),
                     f'{np.median(loc):.3f}' if loc else '—', f'{min(loc):.2f}–{max(loc):.2f}' if loc else '—', note])
hdr = ['subject', 'take', 'rate', 'inp', 'pairs', 'last frame', 'local median', 'min–max', 'note']
w = [max(len(x) for x in col) for col in zip(hdr, *rows)]
for r in [hdr] + rows: print('  '.join((x.rjust(i) if j > 4 else x.ljust(i)) for j, (x, i) in enumerate(zip(r, w))))
print('local fraction: share of textured pixels moving > 0.6 px against the fitted camera move (measure.similarity,'); 
print('480x270 grey); median over the pairs of the frames the r19 shot would show. Best old speed = largest local')
print('median among rates that fit in 95 frames and keep the arc; new take runs at rate 1, inp 0.')
