"""cut_short: the 12-second cut with dynamics — 24 shots, 288 frames, 1920x1080 @ 24 fps, hard cuts, apex at 0.505.
Half the length of cut_full, twice the motion: ~49 % of the frames are real motion (7 Wan clips, the Blender rakija,
the forge sparks, the painting wash) against 16 % in the full cut; stills are 6–10 frames with a 10 % push and their
natural effects at full strength. The light of one day, compressed: dawn → day → golden → blue → night → the title."""
import copy
import cut_full_r2 as F
from cut_full_r2 import TITLES as _T, CREDIT as _C, TAGLINE

START, END = 0, 288
TITLES = (('Srbija', 208, 232), (TAGLINE[0], 232, 250), (TAGLINE[1], 250, 268), (TAGLINE[2], 268, END))
CREDIT = dict(_C, start=END - 14, fade=10)

# (length, key) — key = plate name or 'src:<dir name>'
BODY = [
    (6, 'uvac_wide'), (10, 'uvac'), (10, 'src:derdap'), (10, 'src:drina'), (12, 'sargan'),
    (10, 'sava_dome'), (6, 'kalemegdan'), (12, 'src:confluence'), (14, 'src:loncar'), (6, 'ajvar'),
    (16, 'src:rakija_frames'), (10, 'fruska'), (10, 'golubac'), (10, 'studenica'), (6, 'kolo'),
    (14, 'src:zezelj'), (12, 'kovac'), (14, 'src:tesla'), (6, 'exit'), (14, 'src:wash'),
]
TAIL = [(24, 'plain'), (18, 'tara'), (18, 'kopaonik'), (20, 'petrovaradin')]
assert sum(n for n, _ in BODY) == 208 and sum(n for n, _ in TAIL) == 80

_by = {}
for s in F.SHOTS:
    if s.get('plate'): _by[s['plate']] = s
    if s.get('src'): _by['src:' + s['src'].rstrip('/').split('/')[-1]] = s
SHOTS = []
for n, key in BODY + TAIL:
    s = copy.deepcopy(_by[key]); s['start'] = 0; s['_n'] = n
    if s['kind'] in ('still', 'code'):
        s['zoom'] = (1.0, 1.10); s['punch'] = .02
    if s.get('plate') == 'uvac': s['fx_amount'] = .8
    if s.get('plate') == 'sargan': s['fx_amount'] = .8
    SHOTS.append(s)
t = 0
for s in SHOTS:
    s['start'] = t; t += s.pop('_n')
for i, s in enumerate(SHOTS): s['shot'] = i + 1
for s in SHOTS[20:]:
    s['shade'] = {'plain': .8, 'tara': .65, 'kopaonik': .65, 'petrovaradin': .6}[s['plate']]

def at(k): return next(i for i, s in enumerate(SHOTS) if s['start'] == k)

def schedule():
    rows = []
    for i, s in enumerate(SHOTS):
        b = SHOTS[i + 1]['start'] if i + 1 < len(SHOTS) else END
        rows.append(dict(s, shot=i + 1, end=b, frames=b - s['start']))
    return rows

if __name__ == '__main__':
    for r in schedule():
        print(r['shot'], r['start'], r['frames'], r['kind'], r.get('plate'), r.get('src'), r.get('fx') or '')
    rows = schedule(); assert len(rows) == 24 and rows[-1]['end'] == END and rows[20]['start'] == 208
    moving = sum(r['frames'] for r in rows if r['kind'] == 'frames' or r.get('fx') in ('forge',))
    print(f'self-check ok: 24 shots, END {END}; real motion {moving}/{END} = {100 * moving / END:.0f} %')

# r2.1 — 100 % motion: every still gets its natural mover (clouds above the arc, mist, steam, river glitter, stage beams,
# the gold light), nothing bends a flat picture; the camera pushes harder. Measured with analysis/motion.py.
_FX21 = {'uvac_wide': 'sky,water', 'uvac': 'water,sky', 'sargan': 'steam,sky', 'sava_dome': 'gold,sky', 'kalemegdan': 'glitter,sky',
         'ajvar': 'steam', 'fruska': 'mist,sky', 'golubac': 'glitter,sky', 'studenica': 'sky', 'kolo': 'sky', 'exit': 'lights',
         'tara': 'mist,sky', 'kopaonik': 'mist,sky', 'petrovaradin': 'glitter,sky'}
for s in SHOTS:
    p = s.get('plate')
    if p in _FX21:
        s['fx'] = _FX21[p]; s['kind'] = 'code'; s['fx_amount'] = 1.0
    if s['kind'] == 'code': s['zoom'] = (1.0, 1.15); s['punch'] = max(s.get('punch', 0), .02)
