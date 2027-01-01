"""r20: fixes on r19 after the check of the finished film.
Kosarka ends with the ball inside the rim (clip frame 22): later the Veo take throws it back out, a miss. The cut
moves to 191, on a flute note, and Tesla takes the freed frames. Tara gets a mist pass (tools/tara_mist.py).
Kopaonik returns to 1x: at 3x only the take's own camera drift sped up and the summit left the line.
Labels are light over a dark halo, except on Studenica."""
import copy

import cut_dyn16_r19 as base
from cut_dyn16_r19 import START, END, TITLES, CREDIT, TAGLINE, OUTPUT_SIZE

LENGTHS = [31, 23, 21, 19, 23, 22, 16, 21, 15, 28, 23, 34, 30, 30, 68]
SHOTS = copy.deepcopy(base.SHOTS)
start = START
for sh, n in zip(SHOTS, LENGTHS, strict=True):
    sh['start'] = start
    start += n
    if sh['shot'] != 3:                  # Studenica's pale stone carries the dark ink better (12.8:1)
        sh['place']['ink'] = 'light'
assert start == END
SHOTS[8]['inp'] = 8                      # frames 8-22: the ball drops into the rim on the last one
SHOTS[12].update(clip='r20_tara', rate=1)
SHOTS[13]['rate'] = 1
assert SHOTS[8]['clip'] == 'r19_kosarka' and SHOTS[8]['inp'] + LENGTHS[8] - 1 == 22
assert [s['start'] for s in SHOTS[-3:]] == [t[1] for t in TITLES[:3]]


def schedule():
    return [dict(s, frames=n, end=s['start'] + n) for s, n in zip(SHOTS, LENGTHS, strict=True)]


def at(k):
    return next(i for i, s in enumerate(SHOTS) if s['start'] == k)
