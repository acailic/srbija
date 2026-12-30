"""cut_dyn16: the author's next note — "one second a shot". The 15 moving shots of cut_dyn at 24 frames each (15 s),
the tail a little longer so the words can be read: title 36, Tek 30, se 30, otkriva 32 -> 392 frames (16.3 s).
Text by the reference's rule (titles.py): Times regular, no contour, a small title, tagline words that grow, the foot on the arc."""
import copy
import cut_dyn as D
from cut_dyn import TAGLINE

START, END = 0, 416
TITLES = (('Srbija', 264, 300), (TAGLINE[0], 300, 330), (TAGLINE[1], 330, 360), (TAGLINE[2], 360, 392), ('Srbija \U0001F1F7\U0001F1F8', 392, END, 120))
CREDIT = dict(D.CREDIT, start=END - 18, fade=12)
LENGTHS = [24] * 11 + [36, 30, 30, 56]
assert sum(LENGTHS) == 416 and len(D.SHOTS) == 15
SHOTS = copy.deepcopy(D.SHOTS)
t = 0
for s, n in zip(SHOTS, LENGTHS):
    s['start'] = t; t += n

def at(k): return next(i for i, s in enumerate(SHOTS) if s['start'] == k)

def schedule():
    rows = []
    for i, s in enumerate(SHOTS):
        b = SHOTS[i + 1]['start'] if i + 1 < len(SHOTS) else END
        rows.append(dict(s, shot=i + 1, end=b, frames=b - s['start']))
    return rows

if __name__ == '__main__':
    for r in schedule():
        print(r['shot'], r['start'], r['frames'], r['kind'], r.get('plate'), r.get('clip'), r.get('src'))
    rows = schedule(); assert len(rows) == 15 and rows[-1]['end'] == END and rows[11]['start'] == 264
    print('self-check ok: 15 shots at 1 s, the last with the sign-off, END', END)
