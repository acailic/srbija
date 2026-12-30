"""cut_dyn12: the 12-second all-motion cut — the author found the 8-second cut too fast, then some shots too short.
Ten moving shots (cut_dyn minus EXIT) at 16–20 frames each, none under 0.67 s; tail 32 / 22 / 20 / 44. No new generation:
the clips (Veo 96 frames, Wan retimed 120) are long enough."""
import copy
import cut_dyn as D
from cut_dyn import TAGLINE

START, END = 0, 316
TITLES = (('Srbija', 174, 206), (TAGLINE[0], 206, 228), (TAGLINE[1], 228, 248), (TAGLINE[2], 248, 292), ('Srbija \U0001F1F7\U0001F1F8', 292, END, 120))
CREDIT = dict(D.CREDIT, start=END - 16, fade=10)
LENGTHS = [18, 18, 18, 16, 18, 16, 16, 16, 18, 20, 32, 22, 20, 68]   # no shot under 16 frames; the last picture 68 frames: the word, then the sign-off with the flag (the author: "no interruption, the flag only as an emoji beside the word")
assert sum(LENGTHS) == 316
SHOTS = [copy.deepcopy(s) for s in D.SHOTS if 'exit' not in (s.get('plate') or '')]   # EXIT stays in the one-second cut; here 11 shots at 16-20 frames
t = 0
for s, n in zip(SHOTS, LENGTHS):
    s['start'] = t; t += n
# the word shots: the clips are 96 frames; 22–24 frames fit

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
    rows = schedule(); assert len(rows) == 14 and rows[-1]['end'] == END and rows[10]['start'] == 174
    for s_ in SHOTS[14:]: s_['zoom'] = (1.0, 1.06)      # a slow push under the last word
    print('self-check ok: 14 shots, the last with the sign-off, END', END)
