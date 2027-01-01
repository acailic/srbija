"""Local edition of the dyn16 cut.

Same treatment as cut_dyn12_local -- Kalemegdan shot after zezelj, per-clip
corrections, punch off on video shots -- reusing its build(), with dyn16 lengths.
"""

import cut_dyn16 as base
from cut_dyn16 import START, END, TITLES, TAGLINE, CREDIT  # re-exported for the renderer

from cut_dyn12_local import build

# Frame count of each shot, in order: the 14 base shots with the new Kalemegdan
# shot (index 7) counted in.  Sums to 404 = END - START.
LENGTHS = [22] * 11 + [34, 30, 30, 68]

SHOTS = build(base, LENGTHS)


def schedule():
    """Frame plan: one entry per shot holding the shot, its length and its end frame."""
    return [dict(s, frames=n, end=s['start'] + n)
            for s, n in zip(SHOTS, LENGTHS, strict=True)]


def at(k):
    """Index into SHOTS of the shot that starts at frame k."""
    return next(i for i, s in enumerate(SHOTS) if s['start'] == k)
