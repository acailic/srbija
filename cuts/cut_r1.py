"""cut_r1: the first tuned version of the pilot cut. SHOTS is a deep copy of cut.SHOTS (rule 7 in AGENTS.md):
tune here (inp, vz, vpush, dy, dc, xv, sag, smax, ...) against the regenerated assets, never in cut.py.
TITLES, START, END, CREDIT and at() come from cut.py unchanged.
    python3 cuts/cut_r1.py        # the table, one row per shot
"""
import copy
import cut
from cut import TITLES, TAGLINE, START, END, CREDIT, at

SHOTS = copy.deepcopy(cut.SHOTS)

def schedule():
    rows = []
    for i, s in enumerate(SHOTS):
        b = SHOTS[i + 1]['start'] if i + 1 < len(SHOTS) else END
        rows.append(dict(s, shot=i + 1, end=b, frames=b - s['start']))
    return rows

if __name__ == '__main__':
    for r in schedule():
        print(r['shot'], r['start'], r['frames'], r['kind'], r.get('plate'), r.get('clip'), r.get('src'))
# tuning: the fitted plate arc sits below the visible apex (glow / treetops); a negative dc lifts the arc used for framing so the visible apex lands on the line
SHOTS[at(36)].update(dc=-0.0137)   # tesla: re-detected apex of gen/first/tesla.png at 0.505
SHOTS[at(68)].update(dc=-0.0239)   # derdap: re-detected apex of gen/first/derdap.png at 0.505
# video shots become frame sequences: Wan 3.0 clips resampled 30 -> 24 fps by tools/retime.py (jump phase -1), graded there.
# dy / dy_end follow the crest, which drifts through each clip (measured with tools/clipcheck.py and analysis/arccheck.py).
for _clip, _start, _dy, _dy_end in [('zezelj', 18, -1, 40), ('tesla', 36, 151, 288), ('derdap', 68, 0, 3), ('confluence', 156, -1, -4)]:   # analysis/framefit.py
    SHOTS[at(_start)].update(kind='frames', src=f'gen/retimed/{_clip}', first=0, dy=_dy, dy_end=_dy_end, graded=True, sharpen=.35)   # 720P clips enlarged to 1080p
# shot 13: the ink stroke fought the dome's ornament; the dome carries the shot on its own
SHOTS[at(218)].update(fx=None)

# dc tuning: analysis/tune_dc.py on a --nofx render; the fitted plate arc is lifted so the visible apex lands on the line
SHOTS[at(86)].update(dc=+0.0000)   # sargan: the detector flips between the track edge and the viaduct top here; dc=0 reads 0.497, on the line by eye
SHOTS[at(102)].update(dc=-0.0086)   # golubac
# shot 13: the Subotica interior has no clean convex arc (the dome's rim is a U seen from the side); the author chose the Petrovaradin ramparts instead
SHOTS[at(218)].update(plate='petrovaradin', xv=.63, shade=.5)   # apex (the clock tower) right of centre so the word clears it; shade for contrast on the pale sky
SHOTS[at(86)].update(fx_amount=.45)   # the locomotive's steam at full strength buried the loop
