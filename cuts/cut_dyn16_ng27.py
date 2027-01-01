"""ng27: the New Year greeting, a separate version of r21. The rampart reads "Srbija 2027" and the water "Srećna Nova godina".
It has its own happy score (audio/score_ng27.py), and the cuts sit on its attacks: 1-4 frames from r21's. The last chord
lands on 372 with "Srbija 2027". The last shot runs 28 frames longer, to the end of its take (96 frames)."""
import copy
import cut_dyn16_r21 as base
from cut_dyn16_r21 import START, TAGLINE, OUTPUT_SIZE

END = 432
STARTS = [0, 30, 56, 74, 98, 117, 139, 153, 171, 193, 218, 244, 275, 306, 336]
LENGTHS = [b - a for a, b in zip(STARTS, STARTS[1:] + [END])]
SHOTS = copy.deepcopy(base.SHOTS)
for sh, a in zip(SHOTS, STARTS, strict=True): sh['start'] = a
SHOTS[8]['inp'] = 22 - (LENGTHS[8] - 1)      # as in r20: the shot ends with the ball in the rim, clip frame 22
TITLES = tuple((w, a, b) for w, a, b in zip(TAGLINE, STARTS[12:], STARTS[13:] + [372])) + ((base.TITLES[3][0], 372, END, 120),)
SIDE_TITLE = dict(base.SIDE_TITLE, row=('2027', 372, END, 120))
CREDIT = (dict(base.CREDIT, text='Srećna Nova godina', start=382, size=92, y=.875, opacity=.94, track=.04),
          dict(base.CREDIT, start=402, size=36, y=.95))
assert LENGTHS[-1] == 96 and SHOTS[8]['clip'] == 'r19_kosarka'


def schedule():
    return [dict(s, frames=n, end=s['start'] + n) for s, n in zip(SHOTS, LENGTHS, strict=True)]


def at(k):
    return next(i for i, s in enumerate(SHOTS) if s['start'] == k)
