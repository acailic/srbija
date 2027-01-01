"""r19: the author's timing (the cuts on the flute notes of the r18 audio, analysis/music_cuts.py measures
them), the playback rates, the three takes task B2 accepted and a place label per shot. The shots are r18's
(cut_dyn12_r18.build on cut_dyn16_r17); only the controller's decisions on top of them change."""
import cut_dyn16_r17 as base
from cut_dyn16_r17 import START, END, TITLES, CREDIT, TAGLINE, OUTPUT_SIZE
from cut_dyn12_r18 import build

LENGTHS = [31, 23, 21, 19, 23, 22, 16, 21, 22, 21, 23, 34, 30, 30, 68]      # sum 404
SHOTS = build(base, LENGTHS)

# The controller's decisions (task B2's measurements, .superpowers/sdd/task-B2-report.md). A rate plays the
# take that many times faster; every walk stays inside the 96-frame r17 takes (last frame inp+(frames-1)*rate
# = 44, 42, 84, 87, 66, 87, 87 <= 95, the renderer warns past 95). The accepted new takes play at rate 1 and
# keep the r17 first frame: its lock entry supplies the arc (the kosarka camera is locked, the rim ring holds
# y 543 through f20, so the first frame's entry holds at inp 10 exactly as r17's inp 46 did). Uvac, Tesla and
# Petrovaradin stay as r18; the two rejected zezelj retries stay rejected (the boat enters at f25-27).
RATES = {2: 2, 4: 2, 5: 3, 7: 3, 12: 2, 13: 3, 14: 3}
NEW_TAKES = {3: ('r19_studenica', 0), 6: ('r19_rakija4', 0), 9: ('r19_kosarka', 10)}
PLACES = ['Uvac', 'Šarganska osmica', 'Studenica', 'Golubac', 'Kolo', 'Rakija od šljive',
          'Žeželjev most, Novi Sad', 'Pobednik, Beograd', 'Košarka', 'Nikola Tesla',
          'Nadežda Petrović, „Kosovski božuri“', 'Vojvodina', 'Tara', 'Kopaonik', 'Petrovaradin']
for sh in SHOTS:
    if sh['shot'] in RATES: sh['rate'] = RATES[sh['shot']]
    if sh['shot'] in NEW_TAKES:
        clip, inp = NEW_TAKES[sh['shot']]
        sh['clip'], sh['first'], sh['inp'] = clip, 'gen/first/%s.png' % clip.replace('r19_', 'r17_'), inp
    sh['place'] = dict(text=PLACES[sh['shot'] - 1])
SHOTS[14]['place']['end'] = 372    # gone when the sign-off word starts at 372, 14 frames before the credit


def schedule():
    return [dict(s, frames=n, end=s['start'] + n) for s, n in zip(SHOTS, LENGTHS, strict=True)]


def at(k):
    return next(i for i, s in enumerate(SHOTS) if s['start'] == k)


if __name__ == '__main__':
    rows = schedule()
    for r in rows:
        print(r['shot'], r['start'], r['frames'], r['kind'], r.get('plate'), r.get('clip'), r.get('src'))
    starts = [0, 31, 54, 75, 94, 117, 139, 155, 176, 198, 219, 242, 276, 306, 336]
    pob = rows[7]
    assert len(rows) == 15 and [r['start'] for r in rows] == starts, 'the 15 starts'
    assert rows[-1]['end'] == END == 404 and sum(LENGTHS) == 404
    assert pob['start'] <= 168 < pob['end'], 'Pobednik covers frame 168'
    assert [r['start'] for r in rows[-3:]] == [t[1] for t in TITLES[:3]], 'the tagline words at 276/306/336'
    assert [r['place']['text'] for r in rows] == PLACES, 'the 15 place texts in order'
    assert rows[14]['place']['end'] == 372 and all('end' not in r['place'] for r in rows[:14]), 'the label ends at 372'
    assert [r.get('rate') for r in rows] == [None, 2, None, 2, 3, None, 3, None, None, None, None, 2, 3, 3, None], 'the rates'
    assert all((r.get('rate') or 1) == 1 or r['inp'] + (r['frames'] - 1) * r['rate'] <= 95 for r in rows), 'the frame budget'
    assert [r.get('clip') for r in rows] == ['r18_uvac', 'r17_sargan', 'r19_studenica', 'r17_golubac', 'r17_kolo',
                                             'r19_rakija4', 'r17_zezelj', None, 'r19_kosarka', 'r17_tesla', None,
                                             'r17_plain', 'r17_tara', 'r17_kopaonik', 'r17_petrovaradin'], 'the takes'
    assert rows[8]['inp'] == 10 and rows[2]['inp'] == 0 and rows[5]['inp'] == 0, 'the new takes start where decided'
    print('self-check ok: 15 shots, END 404, Pobednik 155-175 covers frame 168, the tagline words at TITLES[:3], '
          'the places, the rates with the budget <= 95, the three new takes')
