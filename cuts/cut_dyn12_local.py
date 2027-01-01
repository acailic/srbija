"""Local edition of the dyn12 cut.

Keeps the base shots in order, inserts a new Kalemegdan shot right after zezelj,
applies small per-clip corrections, turns punch off on all video shots and
re-times everything.  build() here is shared with cut_dyn16_local.
"""

import copy

import cut_dyn12 as base
from cut_dyn12 import START, END, TITLES, TAGLINE, CREDIT  # re-exported for the renderer

# Frame count of each shot, in order: the 14 base shots with the new Kalemegdan
# shot (index 7) counted in.  Sums to 316 = END - START.
LENGTHS = [16, 16, 16, 16, 16, 18, 16, 16, 16, 18, 18, 24, 22, 20, 68]

# The one new shot.
KALEMEGDAN = dict(kind='video', plate='plates_ext/kalemegdan', clip='kalemegdan',
                  first='gen/first/kalemegdan.png', inp=0, vpush=.045, gamma=.78, smax=1.25)

# Per-clip tweaks, keyed by shot['clip'].
CLIP_OVERRIDES = {
    'petrovaradin': dict(inp=24, vpush=.04, title_x=.275, title_scale=.79, shade=0.0),
    'tara': dict(shade=0, title_lift=84),
    'kopaonik': dict(inp=48, shade=.18, title_lift=56),
    'sargan': dict(inp=12, vz=dict(s=1.26, ay=.505), vpush=.035),
    'rakija4': dict(margin_scale=.87, vpush=.015),
    'zezelj': dict(vz=dict(s=1.085, ay=.505), vpush=.025, follow_y=1.96),
}


def build(original, lengths):
    """Build the local shot list from a base cut module.

    Deep-copies original.SHOTS, inserts the Kalemegdan shot after zezelj, applies
    the per-clip overrides, sets punch=0 on every video shot and lays out 1-based
    shot numbers and 0-based start frames from `lengths`.
    """
    shots = copy.deepcopy(original.SHOTS)
    assert len(shots) == 14
    assert shots[6].get('clip') == 'zezelj'          # the new shot goes right after it
    shots.insert(7, dict(KALEMEGDAN))
    for shot in shots:
        shot.update(copy.deepcopy(CLIP_OVERRIDES.get(shot.get('clip'), {})))
        if shot.get('kind') == 'video':
            shot['punch'] = 0
    start = 0
    for number, (shot, frames) in enumerate(zip(shots, lengths, strict=True), 1):
        shot['shot'] = number
        shot['start'] = start
        start += frames
    assert start == original.END - original.START, f'{start} frames != END - START'
    assert [s['start'] for s in shots[-3:]] == [row[1] for row in original.TITLES[:3]], \
        'last 3 shot starts must land on the first 3 titles'
    return shots


SHOTS = build(base, LENGTHS)


def schedule():
    """Frame plan: one entry per shot holding the shot, its length and its end frame."""
    return [dict(s, frames=n, end=s['start'] + n)
            for s, n in zip(SHOTS, LENGTHS, strict=True)]


def at(k):
    """Index into SHOTS of the shot that starts at frame k."""
    return next(i for i, s in enumerate(SHOTS) if s['start'] == k)
