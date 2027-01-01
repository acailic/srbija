"""ng27v: the New Year greeting with fireworks (engine/fireworks.py). Petrovaradin falls into dusk, so the sparks can glow and the
words turn light. The first burst opens on 372, with the last chord and "Srbija 2027". Everything else is ng27."""
import copy
import cut_dyn16_ng27 as base
from cut_dyn16_ng27 import START, END, TITLES, SIDE_TITLE, CREDIT, TAGLINE, OUTPUT_SIZE, LENGTHS

SHOTS = copy.deepcopy(base.SHOTS)
GOLD, RED, BLUE, WHITE = (1, .70, .28), (1, .20, .20), (.30, .50, 1), (1, .95, .88)
SHOTS[14]['fireworks'] = dict(water=.833, dusk=(.86, 1.), full=372, bursts=(
    (372, .520, .170, .20, GOLD), (379, .270, .165, .16, RED), (385, .770, .175, .16, BLUE), (393, .400, .130, .14, WHITE),
    (399, .640, .150, .17, GOLD), (406, .170, .170, .15, BLUE), (411, .860, .160, .15, RED), (417, .520, .160, .21, GOLD), (423, .330, .140, .15, WHITE)))


def schedule():
    return [dict(s, frames=n, end=s['start'] + n) for s, n in zip(SHOTS, LENGTHS, strict=True)]


def at(k):
    return next(i for i, s in enumerate(SHOTS) if s['start'] == k)
