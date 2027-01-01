"""cut_r2: the author's notes on r1.
- Text: bigger, bolder, a thin dark contour, a stronger shade; the tagline words get 28 / 28 / 30 frames instead of 20.
- Order: the body follows the light of one day — dawn (Uvac), morning (Đerdap), day (Šargan, Sava, confluence), golden
  hour (Fruška, Golubac), blue hour (Žeželj), night (Tesla), a warm interior (the bowl) — so each hard cut hands over to
  the next kind of light instead of jumping between them.
- Motion: every shot is a slow push-in in the same direction (zoom 1.00 -> 1.03, vpush .03); short punch accents on the
  cuts into shots 3, 7 and 9 (drum hits once the score exists).
Body frames 0–153 (13 shots: the Blender bowl is out at the author's wish); tail: title 26 frames (154), words 28 / 28 / 30 -> END 266 (11.1 s)."""
import copy
import cut_r1

START, END = 0, 284          # the bowl's slot holds the Studenica dome: body 172 frames, tail 26/28/28/30
TAGLINE = list(cut_r1.TAGLINE)
TITLES = (('Srbija', 172, 198), (TAGLINE[0], 198, 226), (TAGLINE[1], 226, 254), (TAGLINE[2], 254, END))
CREDIT = dict(cut_r1.CREDIT, start=END - 16, fade=12)

# r1 shot numbers in the order of the day; lengths stay as in r1 (sum 174 = the body)
ORDER = [1, 5, 6, 4, 10, 9, 7, 2, 3]           # Uvac, Đerdap, Šargan, Sava, confluence, Fruška, Golubac, Žeželj, Tesla (no bowl: the author asked for it out)
TAIL = [11, 12, 13, 14]
_by_shot = {s['shot']: s for s in cut_r1.SHOTS}
SHOTS = []
for pos, n in enumerate(ORDER + TAIL):
    s = copy.deepcopy(_by_shot[n])
    s['shot'] = pos + 1
    SHOTS.append(s)
_r1 = {r['shot']: r['frames'] for r in cut_r1.schedule()}   # lengths from r1
assert sum(_r1[n] for n in ORDER) == 154
# the bowl's slot (after Golubac) goes to the Studenica dome: a new still, 18 frames
STUDENICA = dict(shot=0, start=0, kind='still', plate='studenica', pivot=(.5, .5), at=(.5, .505), zoom=(1.0, 1.03), drift=(0, 0), punch=0,
                 dc=0., xv=.5, sag=.15, smax=1.4, upper='the dome against a golden sky', link='dome -> dome: Sava earlier, now marble at golden hour')
SHOTS = SHOTS[:7] + [STUDENICA] + SHOTS[7:]
LENGTHS = [_r1[n] for n in ORDER[:7]] + [18] + [_r1[n] for n in ORDER[7:]] + [_r1[n] for n in TAIL]
t = 0
for s, L in zip(SHOTS, LENGTHS):
    s['start'] = t; t += L
for i, s in enumerate(SHOTS): s['shot'] = i + 1
for i in range(11, 14): SHOTS[i]['start'] = [172, 198, 226, 254][i - 10]

def at(k): return next(i for i, s in enumerate(SHOTS) if s['start'] == k)

def schedule():
    rows = []
    for i, s in enumerate(SHOTS):
        b = SHOTS[i + 1]['start'] if i + 1 < len(SHOTS) else END
        rows.append(dict(s, shot=i + 1, end=b, frames=b - s['start']))
    return rows

# motion: one direction, a slow push on every shot; accents into shots 3, 7, 9
for r in schedule():
    s = SHOTS[r['shot'] - 1]
    if r['shot'] <= 10:
        if s['kind'] in ('still', 'code'): s['zoom'] = (1.0, 1.03)
        else: s['vpush'] = max(s.get('vpush') or 0, .03)
        s['punch'] = .025 if r['shot'] in (3, 7, 10) else 0
for n in (11, 12, 13, 14): SHOTS[n - 1]['shade'] = .65

if __name__ == '__main__':
    for r in schedule():
        print(r['shot'], r['start'], r['frames'], r['kind'], r.get('plate'), r.get('clip'), r.get('src'))
    rows = schedule()
    assert [r['start'] for r in rows][10:] == [172, 198, 226, 254] and rows[-1]['end'] == END and len(rows) == 14
    print('self-check ok: END', END, 'titles', [x[1] for x in TITLES], 'credit', CREDIT['start'])
