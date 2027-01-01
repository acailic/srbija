"""Longer r18 edit. Hold the Pobednik silhouette from 6.42 to 7.33 s."""
import cut_dyn16_r17 as base
from cut_dyn16_r17 import START, END, TITLES, CREDIT, TAGLINE, OUTPUT_SIZE
from cut_dyn12_r18 import build

LENGTHS = [32, 22, 20, 20, 20, 20, 20, 22, 22, 22, 26, 30, 30, 30, 68]
SHOTS = build(base, LENGTHS)


def schedule():
    return [dict(s, frames=n, end=s['start'] + n) for s, n in zip(SHOTS, LENGTHS, strict=True)]


def at(k):
    return next(i for i, s in enumerate(SHOTS) if s['start'] == k)
