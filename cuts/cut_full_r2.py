"""cut_full_r2: dynamics, by the reference's numbers (教程.md §2): 63 % of "China" is real motion; shots ≥ 0.6 s must move,
stills stay ≤ 0.56 s, and the body accelerates into a fast section before the title (5–6 frames a shot).
- Fast section before the wash: motor, EXIT, košarka, suncokret, kolo, Guča, tenis at 6 frames each (42; was 76).
- The freed frames go to what moves: Uvac loop +4, Đerdap +4, Drina +4, lončar +4, rakija +2, wash +6, Fruška +4, Studenica +2.
- Still camera: push 1.00 → 1.10 on every still of 10 frames or more, a 12-px drift on the landscapes, punch .03 into
  each shot of the fast section; natural effects stronger (steam 70 %, water 60 %, mist on Tara and Kopaonik too)."""
import copy
import cut_full
from cut_full import TITLES, START, END, CREDIT, TAGLINE

SHOTS = copy.deepcopy(cut_full.SHOTS)
FAST = {'motor', 'exit', 'kosarka', 'sunflower', 'kolo', 'guca', 'tenis'}
GAIN = {'uvac': 4, 'derdap': 4, 'fruska': 4, 'studenica': 2}
_seq = {'drina': 4, 'loncar': 4, 'rakija': 6, 'wash': 6}
for s in SHOTS:
    p = s.get('plate')
    if p in FAST: s['frames_delta'] = 6 - (s.get('_len') or 0)
# lengths come from the current schedule
_rows = cut_full.schedule()
for r in _rows:
    s = SHOTS[r['shot'] - 1]; L = r['frames']
    p = s.get('plate'); src = str(s.get('src'))
    if p in FAST: new = 6
    elif p in GAIN: new = L + GAIN[p]
    elif any(k in src for k in _seq): new = L + next(v for k, v in _seq.items() if k in src)
    else: new = L
    s['_new'] = new
assert sum(s['_new'] for s in SHOTS) == 576, sum(s['_new'] for s in SHOTS)
t = 0
for s in SHOTS:
    s['start'] = t; t += s['_new']
    p = s.get('plate')
    if s['kind'] in ('still', 'code') and s['_new'] >= 10:
        s['zoom'] = (1.0, 1.10)
        if p in ('uvac', 'derdap', 'confluence', 'fruska', 'tara', 'psenica'): s['drift'] = (12, 0)
    if p in ('motor', 'exit', 'kosarka', 'sunflower', 'kolo', 'guca', 'tenis'): s['punch'] = .03; s['zoom'] = (1.0, 1.08)
    if p == 'sargan': s['fx_amount'] = .70
    if p == 'uvac': s['fx_amount'] = .60
    if p in ('tara', 'kopaonik'): s['fx'] = 'mist'; s['fx_amount'] = .5; s['kind'] = 'code'   # the engine draws fx only on 'code' shots
# titles: the tail starts where the body ends (frames 436 -> now the same total, so the tail start is unchanged only if the body sums to 436)
_body = sum(s['_new'] for s in SHOTS[:32]); assert _body == 436, _body
for s in SHOTS: s.pop('_new', None); s.pop('frames_delta', None)

def at(k): return next(i for i, s in enumerate(SHOTS) if s['start'] == k)

def schedule():
    rows = []
    for i, s in enumerate(SHOTS):
        b = SHOTS[i + 1]['start'] if i + 1 < len(SHOTS) else END
        rows.append(dict(s, shot=i + 1, end=b, frames=b - s['start']))
    return rows

if __name__ == '__main__':
    for r in schedule():
        print(r['shot'], r['start'], r['frames'], r['kind'], r.get('plate'), r.get('src'), r.get('fx') or '', r['zoom'][1])
    rows = schedule(); assert len(rows) == 36 and rows[-1]['end'] == END and rows[32]['start'] == 436
    print('self-check ok: 36 shots, END', END, 'tail at', rows[32]['start'])
