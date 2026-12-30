"""Propose dy / dy_end for 'frames' shots from a bare (--nofx) render, like tune_dc.py does dc for stills.
    .venv/bin/python analysis/tune_dy.py out/measureF-silent.mp4 --cut cut_full [--apply]
Reads analysis/arccheck.py's start / last apex per frames shot and shifts dy / dy_end by (LINE - apex) * H."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import argparse, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mp4'); ap.add_argument('--cut', default='cut_full'); ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    out = subprocess.run([sys.executable, str(ROOT/'analysis/arccheck.py'), a.mp4, '--cut', a.cut, '--sheet', '/tmp/tune-dy.jpg'],
                         capture_output=True, text=True).stdout
    rows = {int(m.group(2)): (float(m.group(4)), float(m.group(6)), m.group(7)) for m in
            re.finditer(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(PASS|FAIL)', out, re.M)}
    import importlib; m = importlib.import_module(a.cut)
    props = {}
    for sh in m.SHOTS:
        if sh['kind'] != 'frames' or sh['start'] not in rows: continue
        y0, y1, res = rows[sh['start']]
        d0, d1 = round((.505 - y0) * 1080), round((.505 - y1) * 1080)
        dy, dye = sh.get('dy', 0), sh.get('dy_end', sh.get('dy', 0))
        print(f"shot {sh['shot']:>2} {str(sh.get('src')):<28} start {y0:.3f} last {y1:.3f} {res}  dy {dy:+.0f}->{dy + d0:+.0f}  dy_end {dye:+.0f}->{dye + d1:+.0f}")
        if res == 'FAIL': props[sh['start']] = (dy + d0, dye + d1)
    if a.apply and props:
        p = ROOT/'cuts'/f'{a.cut}.py'; s = p.read_text()
        if '# dy tuning' in s: s = s[:s.index('# dy tuning')]
        lines = [f"SHOTS[at({k})].update(dy={v[0]:.0f}, dy_end={v[1]:.0f})   # {next(s2.get('src') for s2 in m.SHOTS if s2['start'] == k)}\n" for k, v in props.items()]
        p.write_text(s.rstrip('\n') + '\n\n# dy tuning: analysis/tune_dy.py on a --nofx render\n' + ''.join(lines)); print('-> applied to', p)
    print(out.strip().splitlines()[-1])

if __name__ == '__main__':
    main()
