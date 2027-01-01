"""Fresh 24 fps takes for the 15-shot edit. Prepare with tools/prepare_video.py.

Only the timing, titles, credit and the local painting carry over. Source offsets,
stabilisation and crops measured on earlier clips do not apply to new takes.
"""
import copy
import cut_dyn12 as base
from cut_dyn12 import START, END, TITLES, TAGLINE, CREDIT

OUTPUT_SIZE = (1280, 720)

LENGTHS = [16, 16, 16, 16, 16, 18, 16, 16, 16, 18, 18, 24, 22, 20, 68]
# Source scale (screen pixels per source pixel), horizontal apex, camera push.
# The aperture preserves the base of the glass, the net and both coil terminals.
FRAMING = {
    'uvac':         (1.25, .50, .030),
    'sargan':       (1.59, .50, .018),
    'studenica':    (1.05, .50, .035),
    'golubac':      (1.01, .50, .025),
    'kolo':         (1.02, .47, .010),
    'rakija4':      ( .90, .50, .000),
    'zezelj':       ( .775,.50, .022),
    'kalemegdan':   (1.00, .50, .028),
    'kosarka':      (1.02, .49, .000),
    'tesla':        ( .98, .50, .015),
    'plain':        ( .94, .55, .020),
    'tara':         (1.035,.50, .024),
    'kopaonik':     (1.03, .53, .024),
    'petrovaradin': (1.00, .50, .035),
}
# Shared in-points on the new 96-frame Veo takes. Catch the linked step,
# the moving reflection on the upper arch and the ball just before contact.
IN_POINTS = dict(studenica=16, golubac=6, kolo=18, zezelj=42, kalemegdan=8, kosarka=46)
WORDS = {
    'tara': dict(title_lift=95),
    'kopaonik': dict(title_lift=22, shade=.15),
    'petrovaradin': dict(title_x=.278, title_scale=.83),
}


def build(original, lengths):
    shots = copy.deepcopy(original.SHOTS)
    assert shots[6]['clip'] == 'zezelj'
    shots.insert(7, dict(clip='kalemegdan'))
    start = original.START
    for number, (shot, length) in enumerate(zip(shots, lengths, strict=True), 1):
        if shot.get('src') != 'gen/wash':
            name = shot.get('clip') or shot['plate']
            scale, xv, push = FRAMING[name]
            clip = 'r17_' + name
            shot.clear()
            # A small target sag lets smax select the measured aperture.
            shot.update(kind='video', clip=clip, first=f'gen/first/{clip}.png',
                        plate='plates_r17/' + name, xv=xv, smax=scale, sag=.005,
                        inp=IN_POINTS.get(name, 0), vpush=push, zoom=(1., 1. + push), **WORDS.get(name, {}))
        shot.update(shot=number, start=start)
        start += length
    assert start == original.END
    assert [s['start'] for s in shots[-3:]] == [t[1] for t in original.TITLES[:3]]
    return shots


SHOTS = build(base, LENGTHS)


def schedule():
    return [dict(s, frames=n, end=s['start'] + n) for s, n in zip(SHOTS, LENGTHS, strict=True)]


def at(k):
    return next(i for i, s in enumerate(SHOTS) if s['start'] == k)
