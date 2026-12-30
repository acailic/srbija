"""cut_dyn: the 8-second cut — 15 shots, 208 frames, every shot in real motion (the author: "shorter, only dynamic,
don't spend it all"). Six new Veo 3.1 lite clips (Uvac, kolo, EXIT, Tara, Kopaonik, Petrovaradin) join the paid ones
(Šargan, Žeželj, Tesla), the rakija, the painting wash and the wheat; on 2026-12-30 Drina (a dark mound, nothing to read),
the forge (too dark to read) and Đerdap (a hill with a hut under a white sky) left out: the forge's slot to the
basketball's real arc, Đerdap's to Studenica's dome
under the title. Native 24 fps from Veo: no retime. Tail: title 24, words 16 / 16 / 18."""
import copy
import cut_short as S
from cut_short import TAGLINE

START, END = 0, 200
TITLES = ((TAGLINE[0], 102, 118), (TAGLINE[1], 118, 134), (TAGLINE[2], 134, 150), ('Srbija \U0001F1F7\U0001F1F8', 176, END, 120))   # the sign-off: the word with the flag emoji beside it, on the last picture
CREDIT = dict(S.CREDIT, start=END - 18, fade=8)
_by = {s.get('plate'): s for s in S.SHOTS}
KOSARKA = dict(kind='still', plate='kosarka', dc=0.0, xv=.5, sag=.15, smax=1.25)   # the ball at the top of its glowing trail: a real arc
_by['kosarka'] = KOSARKA
_by['studenica'] = dict(kind='still', plate='studenica', dc=0.0, xv=.5, sag=.15, smax=1.25)   # the dome at golden hour: Đerdap's plate was a hill with a hut
VEO = ('uvac', 'sargan', 'kolo', 'exit', 'tara', 'kopaonik', 'petrovaradin', 'golubac', 'zezelj', 'tesla', 'kosarka', 'studenica')   # the last three were Wan clips made from the over-zoomed first frames
BODY = [(10, 'uvac'), (12, 'sargan'), (8, 'studenica'), (10, 'golubac'),   # the potter's clip opened on an abstract clay close-up: replaced by the fortress over the Danube
        (8, 'kolo'),                                        # kolo (sunset) before the rakija (interior): the light of one day
        (12, 'src:rakija_frames'), (10, 'zezelj'), (10, 'kosarka'), (10, 'tesla'), (12, 'src:wash')]   # EXIT out everywhere: the author found its frame unreadable
TAIL = [(24, 'plain'), (16, 'tara'), (16, 'kopaonik'), (42, 'petrovaradin')]   # the last picture carries the sign-off: no cut to a card (the author: "no interruption")
assert sum(n for n, _ in BODY) == 102 and sum(n for n, _ in TAIL) == 98
_src = {}
for s in S.SHOTS:
    if s.get('src'): _src['src:' + s['src'].rstrip('/').split('/')[-1]] = s
SHOTS = []
for n, key in BODY + TAIL:
    s = copy.deepcopy(_src[key] if key.startswith('src:') else _by[key]); s['_n'] = n
    if s.get('plate') in VEO:                                   # the new clips: 1280x720 at 24 fps, played directly
        s.update(kind='video', clip=s['plate'], first=f"gen/first/{s['plate']}.png", inp=0, vz=None, vpush=.05, fx=None, zoom=(1.0, 1.0), sharpen=True,   # vpush .05: the clips themselves barely move (analysis/motion.py), the camera carries them
                 src=None, dy=0, dy_end=0, graded=False, dof=None)
    if s.get('plate') == 'kosarka': s['inp'] = 16            # the clip opens on the ball starting to rise: show the arc being drawn
    SHOTS.append(s)
t = 0
for s in SHOTS:
    s['start'] = t; t += s.pop('_n')
for i, s in enumerate(SHOTS): s['shot'] = i + 1
for s in SHOTS[11:]: s['shade'] = {'plain': .8, 'tara': .65, 'kopaonik': .65, 'petrovaradin': .6}.get(s['plate'])   # the four word shots; the card has none

def at(k): return next(i for i, s in enumerate(SHOTS) if s['start'] == k)

def schedule():
    rows = []
    for i, s in enumerate(SHOTS):
        b = SHOTS[i + 1]['start'] if i + 1 < len(SHOTS) else END
        rows.append(dict(s, shot=i + 1, end=b, frames=b - s['start']))
    return rows

if __name__ == '__main__':
    for r in schedule():
        print(r['shot'], r['start'], r['frames'], r['kind'], r.get('plate'), r.get('clip'), r.get('src'))
    rows = schedule(); assert len(rows) == 14 and rows[-1]['end'] == END and rows[10]['start'] == 102
    moving = sum(r['frames'] for r in rows if r['kind'] in ('video', 'frames'))
    print(f'self-check ok: 14 shots, the last with the sign-off, END {END}; moving {moving}/{END} = {100 * moving / END:.0f} %')
# the potter's shot is gone (see BODY); the rakija was re-rendered with the camera at 0.40 m so the whole glass fits: no shift
for s in SHOTS:
    if s.get('src') == 'blender/rakija_frames': s.update(dy=0, dy_end=0, zoom=(1.0, 1.03))
# the rakija: the Blender glass read as a 3D render (the author: "there are much better rakija images"); a photoreal
# Gemini plate (rakija2) with the far rim as the arc, locked (HINT) and fitted (dc), animated by a Veo clip ($0.20)
for s in SHOTS:
    if s.get('src') == 'blender/rakija_frames' or s.get('plate') in ('rakija2', 'rakija3', 'rakija4'):
        s.update(kind='video', clip='rakija4', plate='rakija4', first='gen/first/rakija4.png', src=None, dy=0, dy_end=0, graded=False,
                 zoom=(1.0, 1.0), sharpen=True, dc=0.0, dof=None, vpush=0, fx=None, punch=0, smax=1.08)   # rakija4: no push, the foot stays in frame: the whole glass in frame (the author: zoomed out)

# extended plates (analysis/extend_plates.py): every plate whose apex sat high is continued with sky, so the framing
# zooms at most 1.25x — the author: "some images seem too zoomed and aren't shown in full". The clips get new first
# frames from the extended canvas (gen/first); dc values (fractions of the plate height) are rescaled to it.
import json as _json
_LOCK = _json.loads((__import__('pathlib').Path(__file__).resolve().parents[1] / 'lock.json').read_text())
def _ext(s):
    p = s.get('plate')
    if p and ('plates_ext/' + p) in _LOCK:
        if s.get('dc'): s['dc'] *= _LOCK[p]['size'][1] / _LOCK['plates_ext/' + p]['size'][1]
        s['plate'] = 'plates_ext/' + p
        s.setdefault('smax', 1.25)                     # the picture in full: at most a 25 % zoom on the extended canvas; a shot may ask for wider (the rakija: 1.05)
    if s.get('kind') == 'video' and s.get('plate', '').startswith('plates_ext/') and s.get('clip'):
        s['first'] = 'gen/first/' + s['clip'] + '.png'   # only a video shot starts from that image; a 'frames' shot keeps first = 0, the index into its PNG sequence
    return s
SHOTS = [_ext(s) for s in SHOTS]
