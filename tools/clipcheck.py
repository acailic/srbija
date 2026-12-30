# Adapted from github.com/zahT3/china (china-v5-claude/gen/clipcheck.py), MIT License, Copyright (c) 2026 zahT3.
# Changes for "Srbija": imports the generic analysis/measure.py (arc only).
"""Contact sheet of a generated clip with the shared line, plus how far the arc drifts from frame 0.
python3 tools/clipcheck.py <clip> [<clip> ...] -> study/clip-<clip>.jpg"""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import sys,json
from pathlib import Path
import numpy as np,cv2 as cv
ROOT=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(ROOT/'analysis'))
import measure
if len(sys.argv) < 2: sys.exit('usage: python3 tools/clipcheck.py <clip> [<clip> ...] -> study/clip-<clip>.jpg')
measure.CREST=np.arange(int(.40*measure.H),int(.62*measure.H))
for name in sys.argv[1:]:
    cap=cv.VideoCapture(str(ROOT/'gen'/'video'/f'{name}.mp4'));fr=[]
    while True:
        ok,f=cap.read()
        if not ok:break
        fr.append(f)
    if not fr: sys.exit(f'no frames in gen/video/{name}.mp4 (run from the repo root; the clip must exist)')
    n=len(fr);pick=np.linspace(0,n-1,8).astype(int);tiles=[]
    ys=[]
    for j in range(0,n,4):
        a=measure.arc(cv.resize(fr[j],(480,270),interpolation=cv.INTER_AREA));ys.append((j,round(a['vertex_y'],3)))
    for j in pick:
        t=cv.resize(fr[j],(480,270),interpolation=cv.INTER_AREA);cv.line(t,(0,136),(480,136),(255,255,0),1)
        cv.putText(t,f'{name} {j}',(4,16),cv.FONT_HERSHEY_SIMPLEX,.45,(0,255,255),1);tiles.append(t)
    cv.imwrite(str(ROOT/'study'/f'clip-{name}.jpg'),np.vstack([np.hstack(tiles[:4]),np.hstack(tiles[4:])]),[cv.IMWRITE_JPEG_QUALITY,84])
    print(name,n,'frames',fr[0].shape[1],'x',fr[0].shape[0],'crest every 4 frames',[y for _,y in ys])
