"""The readability gate — every shot must be understood at a glance (the reference: readable in 0.2 s), before the author sees it.
    python3 analysis/readability.py out/<bare render>.mp4 --cut cut_dyn16 [--sheet study/readability-<cut>.jpg]
Born from two shots the author could not read: the potter's clip opened on an abstract clay close-up (its first frame did
not match the plate), and the Blender rakija was framed so close that the glass was cut off at the bottom.
Per shot, on a bare (--nofx) render, three automatic checks and one sheet for the eye:
  dark    mean luma below 55 — information only (night shots are dark by design; the eye decides)
  START   a clip whose first frame differs from the arc-locked first frame it was made from (gen/first/<clip>.png):
          mean abs diff > 28 — the clip begins somewhere else (an abstract close-up, a different crop).
          Apply a planned reframe to the reference too. Also report the raw difference for those shots.
  edge    a Blender / frames shot whose foreground touches the bottom or a side edge (a standing glass does, by design;
          a cut-off object does too — the eye tells them apart on the sheet)
The sheet shows four frames of every shot (start, 1/3, 2/3, end) with the 50.5 % line: the author's eye is the last judge."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import argparse, importlib, json, sys
from pathlib import Path
import numpy as np, cv2 as cv
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import lock, grade

def frames_at(cap, ks):
    out = []
    for k in ks:
        cap.set(cv.CAP_PROP_POS_FRAMES, int(k)); ok, f = cap.read(); out.append(f if ok else None)
    return out

def fg_bbox(img):
    """Foreground = pixels far from the wall colour (the top-left corner); returns the bbox or None."""
    bg = img[8:40, 8:40].reshape(-1, 3).mean(0)
    d = np.linalg.norm(img.astype(np.float32) - bg, axis=2)
    m = d > 45
    ys, xs = np.where(m)
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) > 500 else None

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mp4'); ap.add_argument('--cut', default='cut_dyn16'); ap.add_argument('--sheet', default=None)
    a = ap.parse_args(); m = importlib.import_module(a.cut); cap = cv.VideoCapture(a.mp4)
    if not cap.isOpened(): sys.exit(f'cannot open {a.mp4}')
    H = int(cap.get(cv.CAP_PROP_FRAME_HEIGHT)); W = int(cap.get(cv.CAP_PROP_FRAME_WIDTH))
    lockj = json.loads((ROOT / 'lock.json').read_text()) if (ROOT / 'lock.json').exists() else {}
    tiles = []; fails = 0
    print(f"{'shot':>4} {'start':>5} {'frames':>6}  {'luma':>5}  {'start-vs-plate':>14}  {'fg box':>18}  flags")
    for r in m.schedule():
        ks = [r['start'], r['start'] + (r['frames'] - 1) // 3, r['start'] + 2 * (r['frames'] - 1) // 3, r['end'] - 1]
        fr = frames_at(cap, ks); fr = [f for f in fr if f is not None]
        if not fr: continue
        luma = float(np.mean([f.mean() for f in fr])); flags = []
        if luma < 55: flags.append('dark')          # information only: night shots are dark by design; the eye decides
        start_diff = None
        p = r.get('plate')
        ref = ROOT / r.get('first', '') if r.get('first') else None            # the arc-locked first frame the clip was made from
        if r['kind'] == 'video' and ref and ref.exists():
            f0 = cv.imread(str(ref)); f0 = cv.resize(f0, (W, H)) if f0.shape[:2] != (H, W) else f0
            if (r.get('vz') or r.get('margin_scale')) and (W, H) == (1920, 1080):
                import render
                raw = grade.to8(grade.print_(f0[:, :, ::-1].astype(np.float32) / 255))
                print(f"     shot {r['shot']} before planned reframe: {cv.absdiff(fr[0], raw[:, :, ::-1]).mean():.1f}")
                f0 = cv.warpAffine(f0, render.video_matrix(r, 0, 0), (W, H),
                                    flags=cv.INTER_LANCZOS4, borderMode=cv.BORDER_REFLECT)
            f0 = cv.cvtColor(grade.to8(grade.print_(cv.cvtColor(f0, cv.COLOR_BGR2RGB).astype(np.float32) / 255)), cv.COLOR_RGB2BGR)   # the first frame as the film prints it
            start_diff = float(np.abs(fr[0].astype(np.float32) - f0).mean())
            if start_diff > 28: flags.append('START')
        box = None
        if r['kind'] == 'frames' and r.get('src') and 'blender' in str(r['src']):
            box = fg_bbox(fr[len(fr) // 2])
            if box and (box[3] >= H - 3 or box[0] <= 2 or box[2] >= W - 3): flags.append('edge')   # information: a tabletop scene touches the bottom by design; the eye judges the sheet
        fails += 'START' in flags   # 'dark' and 'edge' are information; the eye judges the sheet
        print(f"{r['shot']:>4} {r['start']:>5} {r['frames']:>6}  {luma:5.0f}  {('%.0f' % start_diff) if start_diff is not None else '-':>14}  {str(box) if box else '-':>18}  {' '.join(flags)}")
        if a.sheet:
            for k, f in zip(ks[:len(fr)], fr):
                t = cv.resize(f, (320, 180)); cv.line(t, (0, 91), (319, 91), (0, 255, 255), 1)
                cv.putText(t, f"{r['shot']} {k}", (4, 16), cv.FONT_HERSHEY_SIMPLEX, .45, (0, 255, 255), 1); tiles.append(t)
    cap.release()
    if a.sheet and tiles:
        while len(tiles) % 4: tiles.append(np.zeros((180, 320, 3), np.uint8))
        cv.imwrite(a.sheet, np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]), [cv.IMWRITE_JPEG_QUALITY, 85])
        print('sheet:', a.sheet)
    print(f'{fails} shot(s) flagged')
    sys.exit(1 if fails else 0)

if __name__ == '__main__':
    main()
