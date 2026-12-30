"""Suggest dy / dy_end for a 'frames' shot from the retimed sequence itself, with the same detector analysis/arccheck.py uses.
    python3 analysis/framefit.py <src_dir> <count> [first]
Prints the apex y (fraction of H) of the first, middle and last frame of the shot window and the dy / dy_end (px at 1080p)
that put them on the 50.5 % line. Positive dy moves the picture down (engine/render.py frames_picture)."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import sys
from pathlib import Path
import numpy as np, cv2 as cv
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import lock
LINE = lock.LINE

def apex_y(path):
    im = cv.cvtColor(cv.imread(str(path)), cv.COLOR_BGR2RGB)
    return lock.vertex(lock.detect(im))[1]

if __name__ == '__main__':
    src, count = sys.argv[1], int(sys.argv[2]); first = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    fs = sorted(p for p in (ROOT / src).iterdir() if p.suffix == '.png')
    idx = sorted({first, (first + count - 1) // 2, first + count - 1})
    ys = {i: apex_y(fs[min(i, len(fs) - 1)]) for i in idx}
    H = cv.imread(str(fs[0])).shape[0]
    for i in idx: print(f'frame {i:3d}  apex y {ys[i]:.3f}  ({(ys[i] - LINE) * H:+.0f} px from the line)')
    print(f'dy={round((LINE - ys[idx[0]]) * H)}  dy_end={round((LINE - ys[idx[-1]]) * H)}')
