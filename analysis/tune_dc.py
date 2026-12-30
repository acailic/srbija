"""Propose dc for still/code shots from a bare (--nofx) render.
    .venv/bin/python analysis/tune_dc.py out/measure-silent.mp4 --cut cut_r1 [--apply]
Runs analysis/arccheck.py on the render, reads each still/code shot's mid apex, and prints the dc that brings it to
the line: dc += (yv - LINE) * H / (plate_h * framing scale). --apply rewrites the '# dc tuning' block of the cut file."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import argparse, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import lock

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mp4'); ap.add_argument('--cut', default='cut_r1'); ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    out = subprocess.run([sys.executable, str(ROOT/'analysis/arccheck.py'), a.mp4, '--cut', a.cut, '--sheet', '/tmp/tune-arccheck.jpg'],
                         capture_output=True, text=True).stdout
    rows = {}
    for m in re.finditer(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+(PASS|FAIL)', out, re.M):
        rows[int(m.group(2))] = (float(m.group(5)), m.group(7))
    import render   # engine/, on sys.path since the bootstrap at the top
    render.load(a.cut)
    props = {}
    for sh in render.ROWS:
        if sh['kind'] not in ('still', 'code') or sh['start'] not in rows: continue
        yv, res = rows[sh['start']]
        M, arc, info = render.framing(sh)
        ph = lock.LOCK[sh['plate']]['size'][1] if hasattr(lock, 'LOCK') else None
        if ph is None:
            import json; ph = json.loads((ROOT/'lock.json').read_text())[sh['plate']]['size'][1]
        d = (yv - lock.LINE) * render.H / (ph * info['scale'])
        print(f"shot {sh['shot']:>2} {sh['plate']:<10} mid apex {yv:.3f} {res}  scale {info['scale']:.2f}  dc {sh.get('dc', 0):+.4f} -> {sh.get('dc', 0) + d:+.4f}")
        if res == 'FAIL': props[sh['start']] = sh.get('dc', 0) + d
    if a.apply and props:
        p = ROOT/'cuts'/f'{a.cut}.py'; s = p.read_text()
        block = '# dc tuning: analysis/tune_dc.py on a --nofx render; the fitted plate arc is lifted so the visible apex lands on the line\n'
        lines = []
        for sh in render.ROWS:
            if sh['kind'] in ('still', 'code'):
                v = props.get(sh['start'], sh.get('dc', 0.0))
                if v: lines.append(f"SHOTS[at({sh['start']})].update(dc={v:+.4f})   # {sh['plate']}\n")
        if '# dc tuning' in s: s = s[:s.index('# dc tuning')]
        p.write_text(s.rstrip('\n') + '\n\n' + block + ''.join(lines)); print('-> applied to', p)
    print(out.strip().splitlines()[-1])

if __name__ == '__main__':
    main()
