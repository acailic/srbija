"""cut_r3: the original's measured rules applied to r2 (教程.md §§2, 7, 9):
- The upper half is one field of colour: a soft `dof` blurs what lies above the arc on the busy shots (Uvac, Šargan,
  confluence, Fruška) so the arc reads inside 0.2 s.
- Only what naturally moves, moves (the author of "China": "you want it to be real"): no embers on a fortress with no
  fire (Golubac, Kopaonik), the water trails on Uvac down to 35 %; steam and mist stay.
- Shots longer than 0.6 s move: a firmer push on every still (zoom 1.00 -> 1.05); the title sits over a Wan clip of the
  wheat in the wind, as the original's title sat over its terrace.
Timeline, TITLES, END and CREDIT as in cut_r2 (14 shots, END 284)."""
import copy
import cut_r2
from cut_r2 import TITLES, START, END, CREDIT, at, TAGLINE

SHOTS = copy.deepcopy(cut_r2.SHOTS)

for r in cut_r2.schedule():
    s = SHOTS[r['shot'] - 1]; p = s.get('plate')
    if s['kind'] in ('still', 'code'): s['zoom'] = (1.0, 1.05)
    if p in ('uvac', 'sargan', 'confluence', 'fruska'): s['dof'] = 2.5          # calm the upper half
    if p in ('golubac', 'kopaonik'): s['fx'] = None                               # embers without a fire are "fake"
    if p == 'uvac': s['fx_amount'] = .35

# the title over moving wheat: the Wan clip retimed 30 -> 24 fps, its crest held on the line (analysis/framefit.py)
_title = next(s for s in SHOTS if s.get('plate') == 'plain')
_title.update(kind='frames', src='gen/retimed/plain', first=0, dy=4, dy_end=4, graded=True, sharpen=.35, vpush=.02)

def schedule():
    rows = []
    for i, s in enumerate(SHOTS):
        b = SHOTS[i + 1]['start'] if i + 1 < len(SHOTS) else END
        rows.append(dict(s, shot=i + 1, end=b, frames=b - s['start']))
    return rows

if __name__ == '__main__':
    for r in schedule():
        print(r['shot'], r['start'], r['frames'], r['kind'], r.get('plate'), r.get('clip'), r.get('src'), 'dof' if r.get('dof') else '', r.get('fx') or '')
    rows = schedule(); assert len(rows) == 14 and rows[-1]['end'] == END
    print('self-check ok: END', END, 'titles', [t[1] for t in TITLES])
