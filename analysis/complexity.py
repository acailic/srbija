# Ported from github.com/zahT3/china (china-v5-claude/analysis/complexity.py), MIT License, Copyright (c) zahT3; measurement logic only.
# Changes for "Srbija": measured on the rendered film's middle frame per shot (the reference added Sobel/Canny/colourfulness/JPEG size
# to measures.json); the detail figure is the 教程 §2 Laplacian variance (Opus 803, Fable 75, a busy first draft 1970); arc from lock.detect.
"""Per-shot picture density, colour and the strength of the arc as a figure, on the rendered film.
python3 analysis/complexity.py out/<film>.mp4 --cut cut_r3 [--out study/complexity-<cut>.md]
Every shot at its middle frame, downscaled to 480x270:
  lapvar   variance of the Laplacian: high-frequency detail (教程 §2: Opus 803, Fable 75; "less detail, readable in 0.2 s")
  sat %    mean HSV saturation (0 = grey)
  hues     distinct hues: bins of a 16-bin hue histogram (OpenCV H 0-179) holding more than 2 % of the chromatic pixels (S >= 10 %)
  arc      lock.detect's score, its support n (columns of 97 with an edge) and score * n / 97: how strongly the arc reads as a figure
Sorted by lapvar, highest first; the top third of the shots is BUSY. The same table goes to --out as markdown."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import sys, importlib, argparse, math
from pathlib import Path
import numpy as np, cv2 as cv
ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / 'analysis'): sys.path.insert(0, str(p))
sys.dont_write_bytecode = True
import lock
from arccheck import WINDOWS
W, H = 480, 270

def arc(img, row):
    cr, sg = WINDOWS.get(row.get('plate') or row.get('clip') or '', ((.15, .85), (-.05, .6)))
    return lock.detect(cv.cvtColor(img, cv.COLOR_BGR2RGB), cr, sg)

def label(r): return r.get('plate') or r.get('clip') or (r.get('src') or r['kind']).split('/')[-1]

def density(small, full, row):
    g = cv.cvtColor(small, cv.COLOR_BGR2GRAY); hsv = cv.cvtColor(small, cv.COLOR_BGR2HSV)
    chroma = (hsv[..., 1] >= 26) & (hsv[..., 2] >= 20)                # S >= 10 % and not black: grey pixels have no hue worth counting
    hist = np.histogram(hsv[..., 0][chroma], bins=16, range=(0, 180))[0]
    a = arc(full, row)
    return dict(lap=float(cv.Laplacian(g, cv.CV_32F).var()), sat=float(hsv[..., 1].mean() / 2.55),
                hues=int((hist > .02 * hist.sum()).sum()) if chroma.any() else 0, score=a['score'], n=a['n'], strength=a['score'] * a['n'] / 97)

def emit(hdr, table, align, out, note=''):
    w = [max(len(x) for x in col) for col in zip(hdr, *table)]
    for r in [hdr] + table: print('  '.join((x.rjust(i) if al == 'r' else x.ljust(i)) for x, i, al in zip(r, w, align)).rstrip())
    md = ([note, ''] if note else []) + ['| ' + ' | '.join(hdr) + ' |', '|' + '|'.join('---:' if al == 'r' else '---' for al in align) + '|'] + ['| ' + ' | '.join(r) + ' |' for r in table]
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text('\n'.join(md) + '\n'); print('->', out)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mp4'); ap.add_argument('--cut', default='cut'); ap.add_argument('--out')
    a = ap.parse_args()
    cut = importlib.import_module(a.cut); rows = cut.schedule()
    titles = {t[1] for t in getattr(cut, 'TITLES', ())}
    out = Path(a.out) if a.out else ROOT / 'study' / f'complexity-{a.cut}.md'
    mids = {(r['start'] + r['end'] - 1) // 2: r for r in rows}
    cap = cv.VideoCapture(str(a.mp4))
    if not cap.isOpened(): sys.exit(f'cannot open {a.mp4}')
    found = []; k = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        if k in mids: found.append((mids[k], k, density(cv.resize(f, (W, H), interpolation=cv.INTER_AREA), f, mids[k])))
        k += 1
    cap.release()
    if k != rows[-1]['end']: print(f'warning: the cut table ends at frame {rows[-1]["end"]}, the film has {k}')
    print(f'{a.mp4}: {k} frames read, {len(found)}/{len(rows)} shots measured, cut={a.cut}; reference lapvar: Opus 803, Fable 75, busy first draft 1970')
    found.sort(key=lambda x: -x[2]['lap']); busy = {r['shot'] for r, _, _ in found[:math.ceil(len(found) / 3)]}
    hdr = ['#', 'shot', 'mid', 'frames', 'picture', 'lapvar', 'sat %', 'hues', 'arc score', 'n', 'strength', 'flag']
    table = [[str(i + 1), str(r['shot']), str(k), str(r['frames']), label(r) + (' (title)' if r['start'] in titles else ''), f"{d['lap']:.0f}", f"{d['sat']:.0f}",
              str(d['hues']), f"{d['score']:.3f}", str(d['n']), f"{d['strength']:.3f}", 'BUSY' if r['shot'] in busy else '']
             for i, (r, k, d) in enumerate(found)]
    emit(hdr, table, 'rrrrlrrrrrrl', out, f'{a.mp4}, cut {a.cut}: every shot at its middle frame, 480x270. Sorted by lapvar; BUSY = top third ({len(busy)} of {len(found)} shots). '
        'Reference (教程 §2): Opus 803, Fable 75. hues = 16-bin hue bins above 2 % of the chromatic pixels (S >= 10 %); strength = lock.detect score * n / 97.')
    print(f"{len(found)} shots, {len(busy)} BUSY (top third by lapvar): lapvar {found[0][2]['lap']:.0f} … {found[-1][2]['lap']:.0f}, median {np.median([d['lap'] for _, _, d in found]):.0f}")

if __name__ == '__main__': main()
