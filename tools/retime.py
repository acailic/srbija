# Adapted from github.com/zahT3/china (china-v5-claude/gen/retime.py), MIT License, Copyright (c) 2026 zahT3.
# Changes for "Srbija": colour helpers come from the standalone grade module instead of v5b.
"""Remove a clip's cadence problem and resample it to even 24 fps steps.
Seedance (default): its 24 fps output is a 30 fps render with every fifth frame dropped, so the motion jumps twice as
far on every fourth frame. Each frame gets its true time in 30 fps units, then frames are rebuilt at even 24 fps steps by
bidirectional DIS optical-flow interpolation.
    python3 tools/retime.py <clip> <first> <count> [jump_phase]   ->  gen/retimed/<clip>/000.png ... (1920x1080, graded)
jump_phase: n % 4 of the frame n whose step n -> n+1 is the double one (measured with analysis/cadence.py);
-1 means a native 30 fps clip with no dropped frames (Wan 3.0 outputs 30 fps): every step is 1 and the script is a plain
30 -> 24 fps resample (5 s = 150 frames in, 120 out)."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import sys
from pathlib import Path
import numpy as np, cv2 as cv
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import grade
if len(sys.argv) < 4: sys.exit('usage: python3 tools/retime.py <clip> <first> <count> [jump_phase]   -> gen/retimed/<clip>/000.png ... (1920x1080, graded)')
name, first, count = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); jp = int(sys.argv[4]) if len(sys.argv) > 4 else 1
cap = cv.VideoCapture(str(ROOT / 'gen' / 'video' / f'{name}.mp4')); F = []
while True:
    ok, f = cap.read()
    if not ok: break
    F.append(f)
if not F: sys.exit(f'no frames in gen/video/{name}.mp4 (run from the repo root; the clip must exist)')
h, w = F[0].shape[:2]
s = {first: 0.}
n = first
while s[n] < (count - 1) * 1.25 + 1e-6 and n + 1 < len(F):
    s[n + 1] = s[n] + (1. if jp < 0 else (2. if n % 4 == jp else 1.)); n += 1
G = [cv.cvtColor(f, cv.COLOR_BGR2GRAY) for f in F]
dis = cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
cache = {}
def fl(a, b):
    if (a, b) not in cache: cache[(a, b)] = dis.calc(G[a], G[b], None)
    return cache[(a, b)]
out = ROOT / 'gen' / 'retimed' / name; out.mkdir(parents=True, exist_ok=True)
for t in range(count):
    u = t * 1.25
    n = max(k for k in s if s[k] <= u + 1e-9)
    if abs(s[n] - u) < 1e-6: im = F[n].astype(np.float32) / 255
    else:
        a = (u - s[n]) / (s[n + 1] - s[n])
        fa = fl(n, n + 1); fb = fl(n + 1, n)
        wa = cv.remap(F[n].astype(np.float32), gx - a * fa[..., 0], gy - a * fa[..., 1], cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
        wb = cv.remap(F[n + 1].astype(np.float32), gx - (1 - a) * fb[..., 0], gy - (1 - a) * fb[..., 1], cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)
        im = ((1 - a) * wa + a * wb) / 255
    im = cv.resize(cv.cvtColor(im.astype(np.float32), cv.COLOR_BGR2RGB), (1920, 1080), interpolation=cv.INTER_CUBIC)
    im = grade.grade(np.clip(im, 0, 1), soften=False)
    cv.imwrite(str(out / f'{t:03d}.png'), cv.cvtColor(grade.to8(im), cv.COLOR_RGB2BGR))
print('source times', {k: v for k, v in s.items()}, 'wrote', count)
