"""cut_r4: the measured review of r3 (study/r3-review.md) applied.
- Cuts must flip light (the reference: ΔL* ≈ 35 at a cut). The body's cuts already do (median 57); the tail did not:
  plain→tara +13, tara→petrovaradin −3. So the tagline's backdrops swap: "od" over the dark Kopaonik dusk,
  "viđenog" over the golden Petrovaradin hill — bright, dark, golden — and the title's shade deepens (.65 → .8).
- Detail budget: tara (Laplacian 2669) and confluence (2278) were busier than the reference's rejected draft (1970):
  a firmer dof above the arc (3.0 / 3.5). The arc is a weak figure where it spans under 40 % of the width (golubac,
  uvac, sargan) — kept, these are silhouette arcs.
- Motion: every still pushes a little more (zoom 1.00 → 1.07); the Wan clips and Tesla stay as they are.
Timeline, TITLES, END and CREDIT as in cut_r3."""
import copy
import cut_r3
from cut_r3 import TITLES, START, END, CREDIT, at, TAGLINE

SHOTS = copy.deepcopy(cut_r3.SHOTS)
_rows = cut_r3.schedule()
_by_plate = {s.get('plate'): s for s in SHOTS}
_od = next(s for s in SHOTS if s['start'] == 226); _od.update(plate='kopaonik', fx=None, shade=.65)
_vi = next(s for s in SHOTS if s['start'] == 254); _vi.update(plate='petrovaradin', fx=None, shade=.6)
for s in SHOTS:
    if s['kind'] in ('still', 'code'): s['zoom'] = (1.0, 1.07)
    if s.get('plate') == 'tara': s['dof'] = 3.0
    if s.get('plate') == 'confluence': s['dof'] = 3.5
    if s['start'] == 172: s['shade'] = .8           # the title shot darker, so the cut into Tara flips

def schedule():
    rows = []
    for i, s in enumerate(SHOTS):
        b = SHOTS[i + 1]['start'] if i + 1 < len(SHOTS) else END
        rows.append(dict(s, shot=i + 1, end=b, frames=b - s['start']))
    return rows

if __name__ == '__main__':
    for r in schedule():
        print(r['shot'], r['start'], r['frames'], r['kind'], r.get('plate'), r.get('src'), 'shade', r.get('shade', 0), 'dof', r.get('dof', 0))
    rows = schedule(); assert len(rows) == 14 and rows[-1]['end'] == END
    print('self-check ok: END', END, 'titles', [t[1] for t in TITLES])
