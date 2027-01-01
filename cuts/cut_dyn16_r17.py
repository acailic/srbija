"""Longer edit using the same first frames and takes as cut_dyn12_r17."""
import cut_dyn16 as base
from cut_dyn16 import START, END, TITLES, TAGLINE, CREDIT
from cut_dyn12_r17 import build, OUTPUT_SIZE

LENGTHS = [22] * 11 + [34, 30, 30, 68]
SHOTS = build(base, LENGTHS)


def schedule():
    return [dict(s, frames=n, end=s['start'] + n) for s, n in zip(SHOTS, LENGTHS, strict=True)]


def at(k):
    return next(i for i, s in enumerate(SHOTS) if s['start'] == k)
