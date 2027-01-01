"""r18 readability pass. Prepare with tools/uvac_mist.py and tools/details_r18.py."""
import copy

import cut_dyn12_r17 as base
from cut_dyn12_r17 import START, END, TITLES, CREDIT, TAGLINE, OUTPUT_SIZE

LENGTHS = [30, 16, 14, 14, 14, 16, 14, 14, 16, 14, 26, 18, 22, 20, 68]


def build(original, lengths):
    shots = copy.deepcopy(original.SHOTS)
    assert shots[0]['clip'] == 'r17_uvac'
    assert shots[7]['clip'] == 'r17_kalemegdan'
    assert shots[10]['src'] == 'gen/wash'
    shots[0].update(clip='r18_uvac', vpush=.015)
    for index, name in ((7, 'pobednik'), (10, 'bozuri')):
        shots[index] = dict(kind='frames', src='gen/retimed/r18_' + name,
                            first=0, dy=0, graded=False, shot=index+1)
    start = original.START
    for shot, length in zip(shots, lengths, strict=True):
        shot['start'] = start
        start += length
    assert start == original.END
    assert [s['start'] for s in shots[-3:]] == [t[1] for t in original.TITLES[:3]]
    return shots


SHOTS = build(base, LENGTHS)


def schedule():
    return [dict(s, frames=n, end=s['start'] + n) for s, n in zip(SHOTS, LENGTHS, strict=True)]


def at(k):
    return next(i for i, s in enumerate(SHOTS) if s['start'] == k)
