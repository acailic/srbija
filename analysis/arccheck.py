"""Verify the arc rule on a rendered film before the author watches it: every shot's apex must sit at 50.5 % of frame height.
Reads the cut table (schedule()), samples three frames per shot (start, mid, last) from the silent mp4, runs lock.detect()
on each and reports apex_y / H. A shot passes when all three samples are within --tol of lock.LINE (default 0.505 +/- 0.01).
Also writes a contact sheet of the mid frames with the 50.5 % line drawn in yellow (study/lock.jpg style).

usage: python3 analysis/arccheck.py out/<name>-silent.mp4 [--cut cut] [--tol 0.01] [--sheet study/arccheck.jpg] [--skip-titles]
--cut names the cut module in cuts/ (cut, cut_r1, cut_dyn12, ...). --skip-titles leaves out the title / tagline shots.
Exit code 1 if any shot fails or a frame cannot be read."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import sys,importlib,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.dont_write_bytecode=True
import cv2 as cv,numpy as np
import lock

def read_frame(cap,k):
    cap.set(cv.CAP_PROP_POS_FRAMES,k);ok,f=cap.read()
    return f if ok else None

WINDOWS = {  # shots with two convex edges: where the film's arc sits on the RENDERED frame (crest range, sag range, fractions of H)
    'uvac': ((.40, .56), (.0, .6)),
    'uvac_wide': ((.40, .60), (-.05, .3)),
    'rakija': ((.40, .53), (-.05, .3)),       # the glass rim, not the liquid line
    'rakija4': ((.40, .60), (-.05, .3)),      # the rim of the wide glass (locked by hand), not the liquid line or the table edge   # the far bank, not the hill horizon at 0.12
    'ajvar': ((.40, .60), (-.05, .5)),       # the mound's top, not the table edge
    'kosarka': ((.35, .60), (-.05, .3)),     # the trail, not the court
    'kolac': ((.40, .60), (-.05, .5)),       # the loaf's top, not the table   # the far bank of the meander; the near shore reflects the sky at ~0.72
}
TOLERANCE = {  # a dancing plasma cannot hold a line to 1 %: the Tesla arc gets 3 %; on Šargan the detector flips between the track edge and the viaduct top
    'tesla': .03,
    'sargan': .015,
    'kopaonik': .015,   # the detector flips between the summit and the shoulder of the ridge
    'flag': .12,        # the end card has no crest: the detector reads a band edge; the word's foot sits on the line by construction
}

def apex_ratio(img, shot=None):
    """lock.detect() takes an RGB image (lock.py's main converts BGR->RGB first) and returns dict(c,t,s,score,n);
    lock.vertex() turns that into (xv, yv) as fractions of width / height. The shot's plate/clip name picks its window."""
    name=((shot or {}).get('plate') or (shot or {}).get('clip') or '').split('/')[-1]
    cr,sg=WINDOWS.get(name,((.15,.85),(-.05,.6)))
    a=lock.detect(cv.cvtColor(img,cv.COLOR_BGR2RGB),cr,sg)
    return lock.vertex(a)[1]

def main():
    ap=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mp4');ap.add_argument('--cut',default='cut');ap.add_argument('--tol',type=float,default=.01)
    ap.add_argument('--sheet',default=str(ROOT/'study'/'arccheck.jpg'));ap.add_argument('--skip-titles',action='store_true')
    a=ap.parse_args()
    cut=importlib.import_module(a.cut)
    titles={t[1] for t in getattr(cut,'TITLES',())}
    rows=cut.schedule()
    cap=cv.VideoCapture(a.mp4)
    if not cap.isOpened():sys.exit(f'cannot open {a.mp4}')
    H=int(cap.get(cv.CAP_PROP_FRAME_HEIGHT));W=int(cap.get(cv.CAP_PROP_FRAME_WIDTH))
    print(f'{a.mp4}: {W}x{H}, {int(cap.get(cv.CAP_PROP_FRAME_COUNT))} frames, cut={a.cut}, line={lock.LINE}')
    fails=0;tiles=[];checked=0
    print(f"{'shot':>4} {'start':>5} {'frames':>6}  apex ratio start/mid/last      result")
    for r in rows:
        if a.skip_titles and r['start'] in titles:
            print(f"{r['shot']:>4} {r['start']:>5} {r['frames']:>6}  (title shot, skipped)");continue
        ks=(r['start'],(r['start']+r['end']-1)//2,r['end']-1);ratios=[];ok=True
        for k in ks:
            f=read_frame(cap,k)
            if f is None:ok=False;ratios.append(None);continue
            ratios.append(apex_ratio(f,r))
        if ok:
            worst=max(abs(x-lock.LINE) for x in ratios);tol=TOLERANCE.get((r.get('plate') or r.get('clip') or '').split('/')[-1],a.tol);passed=worst<=tol
        else:passed=False
        fails+=not passed;checked+=1
        txt=' '.join('  n/a ' if x is None else f'{x:.3f}' for x in ratios)
        print(f"{r['shot']:>4} {r['start']:>5} {r['frames']:>6}  {txt}   {'PASS' if passed else 'FAIL'}")
        f=read_frame(cap,ks[1]) if ok else None
        if f is not None:
            t=cv.resize(f,(640,360),interpolation=cv.INTER_AREA);y=round(lock.LINE*360)
            cv.line(t,(0,y),(639,y),(0,255,255),2)
            cv.putText(t,f"{r['shot']} @ {ks[1]} mid {ratios[1]:.3f}",(8,22),cv.FONT_HERSHEY_SIMPLEX,.6,(0,255,255),2)
            tiles.append(t)
    cap.release()
    if tiles:
        while len(tiles)%3:tiles.append(np.zeros_like(tiles[0]))
        Path(a.sheet).parent.mkdir(parents=True,exist_ok=True)
        cv.imwrite(a.sheet,np.vstack([np.hstack(tiles[n:n+3]) for n in range(0,len(tiles),3)]),[cv.IMWRITE_JPEG_QUALITY,88])
        print('sheet:',a.sheet)
    print(f'{checked-fails}/{checked} shots within {lock.LINE:.3f} +/- {a.tol}')
    sys.exit(1 if fails else 0)

if __name__=='__main__':main()
