"""cut_full: the full film — 36 shots, 576 frames, 24 s, 1920x1080 @ 24 fps, hard cuts, every apex at 0.505.
Structure (docs/full-film-shotlist.md, revised): the body follows the light of one day.
  dawn→morning: uvac_wide, uvac, derdap, drina (clip), sargan, rafting, orao (clip)
  day:          sava, kalemegdan, avala, confluence, psenica, loncar (clip), cilim, kolac, ajvar, rakija (Blender)
  golden→dusk:  fruska, golubac, gracanica, studenica, kolo (clip), guca, tenis
  blue→night:   zezelj, kovac (code: forge sparks), motor, tesla, exit (clip), kosarka, sunflower, wash (code: a painting)
  tail:         plain (title over the wheat clip), tara, kopaonik, petrovaradin  — title 40, words 33 / 33 / 34
The pilot's shots keep their tuned values (cut_r4); the new stills use the defaults and get their dc from
analysis/tune_dc.py on the bare render; the clips get dy / dy_end from analysis/framefit.py after tools/retime.py."""
import copy
import cut_r4
from cut_r4 import TAGLINE

START, END = 0, 576
TITLES = (('Srbija', 436, 476), (TAGLINE[0], 476, 509), (TAGLINE[1], 509, 542), (TAGLINE[2], 542, END))
CREDIT = dict(cut_r4.CREDIT, start=END - 16, fade=12)

_pilot = {s.get('plate'): s for s in cut_r4.SHOTS if s['start'] < 172}
_tail = [s for s in cut_r4.SHOTS if s['start'] >= 172]

def still(plate, fx=None, **kw):
    d = dict(kind='code' if fx else 'still', plate=plate, pivot=(.5, .5), at=(.5, .505), zoom=(1.0, 1.05), drift=(0, 0), punch=0,
             dc=0., xv=.5, sag=.15, smax=1.4, upper='', link='')
    if fx: d['fx'] = fx
    d.update(kw); return d

def clip(name, **kw):
    d = dict(kind='frames', src=f'gen/retimed/{name}', first=0, dy=0, dy_end=0, graded=True, sharpen=.35, vpush=.03, pivot=(.5, .5), at=(.5, .505), zoom=(1.0, 1.0), drift=(0, 0), punch=0, upper='', link='')
    d.update(kw); return d

# (frames, shot) in order
BODY = [
    (10, still('uvac_wide', link='a map of the meanders before the loop')),
    (18, copy.deepcopy(_pilot['uvac'])),
    (18, copy.deepcopy(_pilot['derdap'])),
    (16, clip('drina', dy=2, dy_end=5, link='mist over the Drina house')),
    (16, copy.deepcopy(_pilot['sargan'])),
    (10, still('rafting', link='the bow wave as the arc')),
    (10, still('orao', dof=1.5, link='the vulture over the meanders; a clip once the video quota resets')),
    (16, copy.deepcopy(_pilot['sava_dome'])),
    (10, still('kalemegdan', dof=2.0)),
    (10, still('avala', dof=2.0)),
    (18, copy.deepcopy(_pilot['confluence'])),
    (8, still('psenica', link='noon: the wheat horizon')),
    (20, clip('loncar', dy=-1, dy_end=61, link='hands and clay')),
    (8, still('cilim', fx=None)),
    (8, still('kolac', link='the slava loaf')),
    (8, still('ajvar')),
    (22, dict(kind='frames', src='blender/rakija_frames', clip='rakija', first=0, dy=-6, graded=False, pivot=(.5, .5), at=(.5, .505), zoom=(1.0, 1.0), drift=(0, 0), punch=0, upper='the wall behind', link='the craft shot: a glass of rakija')),
    (18, copy.deepcopy(_pilot['fruska'])),
    (16, copy.deepcopy(_pilot['golubac'])),
    (10, still('gracanica', dof=2.0)),
    (18, copy.deepcopy(_pilot['studenica'])),
    (10, still('kolo', dof=1.5, link='dancers in silhouette at dusk')),
    (10, still('guca', dof=1.5)),
    (10, still('tenis', dof=1.5)),
    (18, copy.deepcopy(_pilot['zezelj'])),
    (14, still('kovac', fx='forge', zoom=(1.0, 1.03), link='sparks from the forge: fire that really moves')),
    (10, still('motor', dof=2.0)),
    (16, copy.deepcopy(_pilot['tesla'])),
    (16, still('exit', zoom=(1.0, 1.06), link='lights over the Danube; a clip once the quota resets')),
    (10, still('kosarka', dof=1.5)),
    (10, still('sunflower', dof=1.5, link='a sunflower head, its top on the line; Subotica had no true arc')),
    (24, dict(kind='frames', src='gen/wash', first=0, dy=0, graded=True, pivot=(.5, .5), at=(.5, .505), zoom=(1.0, 1.0), drift=(0, 0), punch=0, upper='the painting', link='Nadežda Petrović gets wet on the cut')),
]
assert sum(f for f, _ in BODY) == 436, sum(f for f, _ in BODY)
SHOTS = []
t = 0
for f, s in BODY + [(40, _tail[0]), (33, _tail[1]), (33, _tail[2]), (34, _tail[3])]:
    s = copy.deepcopy(s); s['start'] = t; t += f; SHOTS.append(s)
for i, s in enumerate(SHOTS): s['shot'] = i + 1
for s in SHOTS[32:]: s['shade'] = {'plain': .8, 'tara': .65, 'kopaonik': .65, 'petrovaradin': .6}[s.get('plate')]
# accents: the punches into the forge (26) and Tesla (28), as the drum hits
for n in (26, 28): SHOTS[n - 1]['punch'] = .025

def at(k): return next(i for i, s in enumerate(SHOTS) if s['start'] == k)

def schedule():
    rows = []
    for i, s in enumerate(SHOTS):
        b = SHOTS[i + 1]['start'] if i + 1 < len(SHOTS) else END
        rows.append(dict(s, shot=i + 1, end=b, frames=b - s['start']))
    return rows

if __name__ == '__main__':
    for r in schedule():
        print(r['shot'], r['start'], r['frames'], r['kind'], r.get('plate'), r.get('clip'), r.get('src'), r.get('fx') or '')
    rows = schedule(); assert len(rows) == 36 and rows[-1]['end'] == END and [r['start'] for r in rows][32:] == [436, 476, 509, 542]
    print('self-check ok: 36 shots, END', END, 'titles', [x[1] for x in TITLES])

# dc tuning: analysis/tune_dc.py on a --nofx render; the fitted plate arc is lifted so the visible apex lands on the line
SHOTS[at(62)].update(dc=+0.0030)   # sargan
SHOTS[at(188)].update(dc=-0.0113)   # kolac
SHOTS[at(244)].update(dc=-0.0086)   # golubac

# dy tuning: analysis/tune_dy.py on a --nofx render
SHOTS[at(160)].update(dy=-1, dy_end=80)   # gen/retimed/loncar
SHOTS[at(204)].update(dy=4, dy_end=-103)   # blender/rakija_frames
# by-eye dc: the motor's casing sits 2 % high, the EXIT arch 5 % high on the bare render
# final by-eye fits on the full render (study/arccheck-full.jpg): motor casing, EXIT arch, Kopaonik summit, the rakija rim
SHOTS[26].update(dc=-0.008)   # motor (shot 27): a negative dc brings the casing top down onto the line
SHOTS[28].update(dc=-0.012)   # exit (shot 29): interpolated between -0.011 (1 % high) and -0.014 (4 % low)
SHOTS[34].update(dc=-0.012)   # kopaonik (shot 35): the summit onto the line
SHOTS[16].update(dy=36, dy_end=36)   # rakija (shot 17): the rim onto the line
