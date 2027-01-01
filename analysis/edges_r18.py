"""Edge check for the r18 previews: the r17 measurements on the shots both edits share, plus the two reframed subjects.
Run from the repo root with .venv/bin/python analysis/edges_r18.py [12|16|19|20].
With no argument (or 12|16) it is r18, unchanged from when only r18 existed: cut_dyn12_r18 and cut_dyn16_r18
against out/Srbija-r18-{n}-720p.mp4. `19` and `20` run the same measurements on r19 and r20: cut_dyn16_r19, cut_dyn16_r20 (only in
the long cut) against out/Srbija-r{19,20}-16-720p.mp4; the name normalisation also strips `r19_` and `r20_`, so the
new takes measure under their subject's r17 window.
"""
import importlib
import sys

import cv2 as cv
import numpy as np

import edges_r17 as base   # puts cuts/ on the import path
import lock


def crest(gray):
    """Rampart crest beside the column: sky above, dark wall below."""
    cols = [gray[330:400, x:x+4].mean(1) for x in (560, 580, 600, 680, 700, 720)]
    return np.median([np.argmax(q[:-3] - q[3:]) + 331.5 for q in cols])


def check(v):
    r = f'r{v}' if str(v) in ('19', '20') else 'r18'   # the version asked for; no argument stays r18
    n = 16 if r != 'r18' else int(v)         # r19 and r20 exist only in the long cut
    cut = importlib.import_module(f'cut_dyn{n}_{r}')
    cap = cv.VideoCapture(str(base.ROOT / f'out/Srbija-{r}-{n}-720p.mp4'))
    if (cap.get(3), cap.get(4), cap.get(5), cap.get(7)) != (1280, 720, 24, cut.END):
        raise ValueError('Expected the full 720p preview')
    failed = []
    for sh in cut.schedule():
        name = (sh.get('clip') or sh['src'].split('/')[-1]).removeprefix('r17_').removeprefix('r18_').removeprefix('r19_').removeprefix('r20_')
        if name == 'bozuri':
            print(n, name, 'not measured: the painted dome is placed on the line by tools/details_r18.py')
            continue
        ys, ref = [], None
        for k in [sh['start'], (sh['start'] + sh['end'] - 1)//2, sh['end'] - 1]:
            cap.set(cv.CAP_PROP_POS_FRAMES, k)
            ok, image = cap.read()
            if not ok:
                raise ValueError(f'Cannot read frame {k}')
            gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
            ref = gray if ref is None else ref
            ys.append(crest(gray.astype(float)) if name == 'pobednik' else base.measure(name, image, ref))
        passed = np.all(np.abs(np.array(ys)/720 - lock.LINE) <= .01)
        print(n, name, np.round(ys, 1), 'PASS' if passed else 'CHECK', flush=True)
        if not passed:
            failed.append(name)
    cap.release()
    return failed


if __name__ == '__main__':
    sys.exit(bool(sum((check(n) for n in (sys.argv[1:] or ['12', '16'])), [])))
