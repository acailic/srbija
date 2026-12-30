"""Fill audio/onsets.json for the chosen takes with the same measurements strokes.py / notes.py print.
    python3 -I audio/fill_onsets.py frula5 bell5 tapan3 gusle3 trumpet1 violin1
frula/gusle/trumpet/violin -> notes [start, duration, midi] (pyin, as audio/notes.py); bell -> hits [t] and tapan -> hits [t, kind]
(onset_detect + the stroke features of audio/strokes.py: kind = stick/high/low by centroid and ring)."""
import json, sys
from pathlib import Path
import numpy as np, librosa
HERE = Path(__file__).resolve().parent; SR = 22050; HOP = 256

def load(p): return librosa.load(p, sr=SR, mono=True)[0]

def notes(y):
    f0, vf, vp = librosa.pyin(y, fmin=110, fmax=1600, sr=SR, hop_length=HOP, frame_length=2048, fill_na=np.nan)
    m = librosa.hz_to_midi(f0); fps = SR / HOP; out = []; j = 0; n = len(m)
    while j < n:
        if not np.isfinite(m[j]) or vp[j] < .35: j += 1; continue
        k = j
        while k + 1 < n and np.isfinite(m[k + 1]) and vp[k + 1] >= .2 and abs(m[k + 1] - np.median(m[j:k + 1])) < .8: k += 1
        if (k - j + 1) / fps >= .09: out.append([round(j / fps, 3), round((k - j + 1) / fps, 3), int(round(float(np.median(m[j:k + 1]))))])
        j = k + 1
    return out

def hits(y, kinds=False):
    on = librosa.onset.onset_detect(y=y, sr=SR, hop_length=HOP, units='time', delta=.1, backtrack=False)
    out = []
    for i, t in enumerate(on):
        nxt = on[i + 1] if i + 1 < len(on) else len(y) / SR
        a = int(t * SR); w = y[a:int(min(nxt, t + 3) * SR)]
        if len(w) < int(.06 * SR): continue
        pk = np.abs(w[:int(.05 * SR)]).max()
        if pk < np.abs(y).max() * .05: continue                      # ignore faint clicks
        if kinds:
            c = float(librosa.feature.spectral_centroid(y=w[:int(.15 * SR)], sr=SR).mean())
            out.append([round(float(t), 3), 'stick' if c > 1500 else ('high' if c > 700 else 'low')])
        else: out.append(round(float(t), 3))
    return out

if __name__ == '__main__':
    if '-h' in sys.argv[1:] or '--help' in sys.argv[1:]: print(__doc__); sys.exit(0)   # usage only: onsets.json is not touched
    p = HERE / 'onsets.json'; data = json.loads(p.read_text()) if p.exists() else {}
    for take in sys.argv[1:]:
        stem = take.rstrip('0123456789'); src = next((HERE.parent / 'gen' / 'audio').glob(take + '.*mp3'), None) or next((HERE.parent / 'gen' / 'audio').glob(take + '.*wav'))
        y = load(src)
        if stem in ('frula', 'gusle', 'trumpet', 'violin'):
            rows = notes(y); data[take] = {'notes': rows}; print(f'{take}: {len(rows)} notes, midi {min(r[2] for r in rows) if rows else "-"}..{max(r[2] for r in rows) if rows else "-"}')
        elif stem == 'bell':
            rows = hits(y); data[take] = {'hits': rows}; print(f'{take}: {len(rows)} strikes')
        else:
            rows = hits(y, kinds=True); data[take] = {'hits': rows}; print(f'{take}: {len(rows)} strokes', {k: sum(1 for r in rows if r[1] == k) for k in ('low', 'high', 'stick')})
    data.pop('_readme', None)
    p.write_text(json.dumps(data, indent=1)); print('->', p)
