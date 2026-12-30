"""Contact sheet of the plate candidates with the detected arc, plus the numbers behind the pick.
    python3 analysis/candidates.py            -> study/candidates.jpg + a table on stdout
    python3 analysis/candidates.py uvac zezelj   -> only these subjects
    python3 analysis/candidates.py --jobs tools/prompts/stills_phase2.json [names…]
                                             -> study/phase2-candidates.jpg + study/phase2-candidates.md (table + recommendation)
    python3 analysis/candidates.py --jobs tools/prompts/stills_phase2b.json --out-prefix phase2-candidates-b
                                             -> study/phase2-candidates-b.jpg + study/phase2-candidates-b.md (--out-prefix: the basename under
                                                study/; default <stem>-candidates from the jobs file, stills_ dropped)
For every subject in the jobs file (keys <name>_a, <name>_b, <name>_c…; default tools/prompts/stills_candidates.json) the found
plates are measured with lock.detect (default search window), drawn 640x360 with the yellow arc and the magenta vertex, and
listed: vertex (x, y as fractions), sag, tilt, score, support n, and the cover scale: lock.solve(a, w, h, .15)['scale'],
the scale the plate is shown at once its apex is put on 0.505 (about 1.0 = no upscale).
'pick' copies the chosen candidate to plates/<name>.png:
    python3 analysis/candidates.py --pick uvac=a zezelj=b
The recommendation (markdown only) favours, per candidate: score >= OK_SCORE, vertex y in OK_Y (a high apex forces a
2-3x upscale), sag in OK_SAG, and no second competing convex edge; the last is judged by eye on the sheet and recorded
in JUDGE, because the detector only sees the one edge it locked."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import json, sys, shutil, argparse
from pathlib import Path
import numpy as np, cv2 as cv
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import lock

DEFAULT_JOBS = 'tools/prompts/stills_candidates.json'
OK_SCORE, OK_Y, OK_SAG = .4, (.35, .60), (.05, .5)
WINDOW = {   # candidate -> (crest range, sag range) for lock.detect, when the default window grabs the wrong edge (by eye on the sheet)
    'gracanica_a': ((.02, .2), (.1, .6)),     # the dome's roofline (apex 0.21), not the drum line below it
    'kalemegdan_a': ((.3, .5), (.05, .4)),    # the hill's skyline, not the deeper curve the wide window took
    'avala_a': ((.3, .5), (.05, .4)),         # the hill's skyline
    'tenis_a': ((.0, .2), (.3, .9)),          # the ball's trail at the very top, not the net line
    'tenis_b': ((.08, .25), (.3, .9)),        # the ball's trail, not the net's top band
}
JUDGE = {      # candidate -> why it is put behind the other despite the numbers (a second competing convex edge, a curve that is not the motif)
    'rakija_a': "the locked curve is the liquid line in the glass, flat; the rim is a small ellipse, not a full-width arc",
    'rakija_b': "the locked curve is the round table's far edge behind the glass; the rim is an ellipse rising about 0.16 H above it",
    'kolo_b': "the hill's dark dome under the dancers is a strong second convex edge",
}
ADVICE = {     # subject -> what to do when no candidate is clean
    'drina': "The rock is a near-semicircle: b frames at about 1.1x with the shot's sag raised to 0.45 in the cut table, else regenerate from further off so the rock is a shallower curve.",
    'exit': "Both arches sit high (apex 0.25 / 0.28): regenerate with the top of the arch at the vertical centre, or accept a 1.9x upscale on a.",
    'sunflower': "a has the right motif (the disc's top) but the petals push its apex to 0.28: regenerate with the head lower; b is a whole flower on a flat horizon.",
    'cilim': "b is the right shape with its apex at 0.24 (cover 2.0x): regenerate with more of the medallion below, so its top lands at the centre.",
    'motor': "a is the better casing (apex 0.31, sag 0.43): regenerate from a three-quarter angle with the motor lower in the frame.",
    'tenis': "b is the right picture (the ball at the apex of one clean trail) but the trail is high (0.16) and nearly a semicircle: regenerate with a flatter trail peaking at the vertical centre.",
    'orao': "Both birds hold their wings flat, so their top edge is a straight line: regenerate with the vulture banking, seen from below, wings in a clear upward arc.",
    'rakija': "The glass rim is an ellipse in both, so the arc fell on the table (b) or the liquid line (a): regenerate with the camera level with the rim and the glass filling the width, or take b as the table's edge.",
}
NOTE = {       # candidate -> remark on the pick (a softer second edge, what rises above the apex)
    'gracanica_b': "the dome's own roofline is the arc; the cross rises about 0.07 H above it",
    'drina_b': "the rock is a near-semicircle, so 3.4x at the 0.15 sag target but about 1.1x with the shot's sag raised to 0.45",
    'kalemegdan_b': "the Pobednik column rises about 0.18 H above the apex as a thin spike; the wall's lit lower edge below is straight",
    'avala_b': "the tower rises about 0.14 H above the apex; the mist band under the hill is a soft second convex edge",
    'guca_b': "the arc is the trumpet's top line with the sun on it, not the bell's rim; the bell stands at the right as a second convex edge",
    'kolo_a': "the grass line under the dancers is a softer second convex edge",
    'exit_a': "a dome of pink and white beams over the river; b is one clean arch of light but rounder (sag 0.59, scale 3.76)",
    'sunflower_a': "the disc's top is the arc; the petals above push the apex up",
    'cilim_b': "the medallion's top edge is the arc, a pointed dome; only its apex sits at 0.24",
    'loncar_b': "the wheel's rim below the hands is a soft second convex edge",
    'motor_a': "the casing's round end seen side-on makes the arc deep; a three-quarter angle would flatten it",
    'tenis_b': "one clean glowing trail with the ball at its apex, but high (0.16) and nearly a semicircle",
    'orao_a': "wings held flat: their top edge is a straight line, not an arc",
    'rafting_a': "the mist band above the crest is a diffuse second edge",
}

def subjects(jobs_path):
    jobs = json.loads((ROOT / jobs_path).read_text())
    out = {}
    for k in jobs:
        name, _, cand = k.rpartition('_')
        out.setdefault(name, []).append(cand)
    return out

def measure(path, window=None):
    im = cv.cvtColor(cv.imread(str(path)), cv.COLOR_BGR2RGB)
    a = lock.detect(im, *window) if window else lock.detect(im)
    return im, a, lock.vertex(a)

def checks(a, yv):
    return {'score': a['score'] >= OK_SCORE, 'y': OK_Y[0] <= yv <= OK_Y[1], 'sag': OK_SAG[0] <= a['s'] <= OK_SAG[1]}

def rank(row):   # better first: more criteria met, not judged out, higher score, apex nearer the centre, smaller upscale
    ok = sum(row['ok'].values())
    return (-ok, row['key'] in JUDGE, -row['a']['score'], abs(row['yv'] - .5), row['scale'])

def verdict(rows):
    """One recommendation line for a subject from its measured candidates; names the better one even when neither passes."""
    if not rows: return 'no plate found'
    best, other = min(rows, key=rank), max(rows, key=rank)
    def why(r):
        f = [k for k, v in r['ok'].items() if not v]
        text = (f"{r['cand']}: score {r['a']['score']:.2f}, vertex ({r['xv']:.2f}, {r['yv']:.2f}), sag {r['a']['s']:.2f}, "
                f"cover {r['cover']:.2f}, scale {r['scale']:.2f} - " + ('passes' if not f else f"fails {', '.join(f)}"))
        return text + (f"; {JUDGE.get(r['key']) or NOTE.get(r['key'])}." if r['key'] in JUDGE or r['key'] in NOTE else '.')
    clean = all(best['ok'].values()) and best['key'] not in JUDGE
    head = f"**{best['cand']}** - {why(best)}" if clean else f"**{best['cand']}**, not clean - {why(best)}"
    tail = f" Other: {why(other)}" if other is not best else ''
    return head + tail + ('' if clean else ' ' + ADVICE.get(best['name'], 'Regenerate with the apex near the vertical centre, or accept the upscale.'))

def sheet(names, jobs_path, md_path):
    subs = subjects(jobs_path)                      # the candidates of each subject are the suffixes in the jobs file (_a, _b, _c, _d…)
    if names: subs = {n: subs.get(n, ['a', 'b']) for n in names}
    tiles, lines, recs = [], [], []
    cands = sorted({c for v in subs.values() for c in v})
    print(f"{'plate':<14}{'vertex x':>9}{'vertex y':>9}{'sag':>8}{'tilt':>7}{'score':>7}{'n':>5}   arc at 0.505 after framing: cover scale (sag 0.15)")
    lines += [f"# Plate candidates - measured ({jobs_path})", "",
              "Sheet: `study/" + md_path.with_suffix('.jpg').name + "`. Numbers from `lock.detect` (default search window, or `WINDOW` in "
              "`analysis/candidates.py` where the wide window took the wrong edge); vertex x and y as fractions of the plate, sag as a fraction of "
              "the height. `cover` = the smallest scale that puts the vertex on 0.505 and still fills the frame (1.0 = no upscale); "
              "`scale` = `lock.solve(a, w, h, .15)['scale']`, what the renderer uses at the default sag target of 0.15.", "",
              f"Favoured: score >= {OK_SCORE}, vertex y {OK_Y[0]}-{OK_Y[1]}, sag {OK_SAG[0]}-{OK_SAG[1]}, no second competing convex edge.", "",
              "| plate | vertex x | vertex y | sag | tilt | score | n | cover | scale | score ok | y ok | sag ok | note |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, cands in subs.items():
        rows = []
        for c in cands:
            p = ROOT / 'plates' / f'{name}_{c}.png'
            if not p.exists():
                print(f"{name}_{c:<10} missing"); continue
            im, a, (xv, yv) = measure(p, WINDOW.get(f'{name}_{c}'))
            sol = lock.solve(a, im.shape[1], im.shape[0], .15)
            print(f"{name}_{c:<10}{xv:9.3f}{yv:9.3f}{a['s']:8.3f}{a['t']:7.3f}{a['score']:7.3f}{a['n']:5d}   {sol['cover']:.2f}  scale {sol['scale']:.2f}")
            ok = checks(a, yv); rows.append(dict(name=name, cand=c, key=f'{name}_{c}', a=a, xv=xv, yv=yv, cover=sol['cover'], scale=sol['scale'], ok=ok))
            note = JUDGE.get(f'{name}_{c}') or NOTE.get(f'{name}_{c}') or ''
            lines.append(f"| {name}_{c} | {xv:.3f} | {yv:.3f} | {a['s']:.3f} | {a['t']:+.3f} | {a['score']:.3f} | {a['n']} | {sol['cover']:.2f} | "
                         f"{sol['scale']:.2f} | " + " | ".join('yes' if v else 'no' for v in ok.values()) + f" | {note} |")
            t = cv.resize(im, (640, 360)); u = np.linspace(-1, 1, 640); y = (a['c'] + a['t'] * u + a['s'] * u * u) * 360
            cv.polylines(t, [np.stack([np.arange(640), y], 1).astype(np.int32)], False, (255, 230, 0), 2, cv.LINE_AA)
            cv.circle(t, (int(xv * 640), int(yv * 360)), 5, (255, 0, 255), -1)
            cv.putText(t, f"{name}_{c}  v({xv:.2f},{yv:.2f}) sag {a['s']:.2f}", (6, 20), cv.FONT_HERSHEY_SIMPLEX, .55, (255, 255, 255), 2)
            tiles.append(t)
        if rows: recs.append(f"- {name}: {verdict(rows)}")
        while len(tiles) % 2: tiles.append(np.zeros((360, 640, 3), np.uint8))
    if tiles:
        rows = [np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]
        pad = np.zeros((360, 640, 3), np.uint8)
        while rows[-1].shape[1] < 2560: rows[-1] = np.hstack([rows[-1], pad])
        cv.imwrite(str(md_path.with_suffix('.jpg')), cv.cvtColor(np.vstack(rows), cv.COLOR_RGB2BGR), [cv.IMWRITE_JPEG_QUALITY, 85])
        print('->', md_path.with_suffix('.jpg'))
    if md_path.name != 'candidates.md':
        lines += ["", f"## Recommendation ({' or '.join(cands) or 'a or b'})", ""] + recs
        md_path.write_text("\n".join(lines) + "\n")
        print('->', md_path)
        print("\n".join(recs))

def pick(pairs):
    for p in pairs:
        name, cand = p.split('=')
        src, dst = ROOT / 'plates' / f'{name}_{cand}.png', ROOT / 'plates' / f'{name}.png'
        if not src.exists(): sys.exit(f'missing {src}')
        shutil.copyfile(src, dst); print(f'{name}: {cand} -> plates/{name}.png')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('names', nargs='*', help='only these subjects (default: every subject in the jobs file)')
    ap.add_argument('--jobs', default=DEFAULT_JOBS, help=f'jobs file (default {DEFAULT_JOBS}); study/<stem>-candidates.jpg/.md')
    ap.add_argument('--out-prefix', help='basename of the outputs under study/ (study/<prefix>.jpg and .md); default: '
                                        '<stem>-candidates from the jobs file, a leading stills_ dropped')
    ap.add_argument('--pick', nargs='+', metavar='name=<candidate>', help='copy the chosen candidate to plates/<name>.png')
    a = ap.parse_args()
    if a.pick: pick(a.pick)
    else:
        stem = Path(a.jobs).stem
        stem = stem[len('stills_'):] if stem.startswith('stills_') else stem   # stills_phase2 -> phase2, stills_candidates -> candidates
        sheet(a.names, a.jobs, ROOT / 'study' / (f'{a.out_prefix}.md' if a.out_prefix else
                                                 'candidates.md' if stem == 'candidates' else f'{stem}-candidates.md'))
