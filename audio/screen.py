"""One line per Lyria take, so the author knows what to listen to first.
    python3 -I audio/screen.py            -> every gen/audio/<stem>.mp3, plus a markdown table in study/lyria-takes.md
    python3 -I audio/screen.py frula gusle
Per take: seconds, peak / RMS (dBFS), key and tuning, tempo estimate, onsets per second, spectral centroid (brightness),
and for pitched stems the notes pyin hears (count, range in note names) — a take with no notes is noise or silence."""
import sys
from pathlib import Path
import numpy as np, librosa
from scipy import signal
HERE = Path(__file__).resolve().parent; SR = 22050
N = ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
MAJ = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]); MIN = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
PITCHED = {'frula', 'gusle', 'trumpet', 'violin'}

def load(p): return librosa.load(p, sr=SR, mono=True)[0]

def screen(path):
    y = load(path); dur = len(y) / SR
    rms = 20*np.log10(np.sqrt(np.mean(y**2)) + 1e-9); pk = 20*np.log10(np.abs(y).max() + 1e-9)
    h = librosa.effects.harmonic(y, margin=2); tun = float(librosa.estimate_tuning(y=h, sr=SR, bins_per_octave=36))
    C = librosa.feature.chroma_cqt(y=h, sr=SR, hop_length=512, bins_per_octave=36, tuning=tun); c = C.sum(1); c /= c.sum() + 1e-9
    ks = sorted([(float(np.corrcoef(c, np.roll(MAJ, k))[0, 1]), N[k]+' major') for k in range(12)] + [(float(np.corrcoef(c, np.roll(MIN, k))[0, 1]), N[k]+' minor') for k in range(12)], reverse=True)
    env = librosa.onset.onset_strength(y=y, sr=SR, hop_length=256); on = librosa.onset.onset_detect(onset_envelope=env, sr=SR, hop_length=256, units='time', delta=.08)
    tempo = float(np.atleast_1d(librosa.beat.beat_track(onset_envelope=env, sr=SR, hop_length=256)[0])[0])
    cen = float(np.median(librosa.feature.spectral_centroid(y=y, sr=SR)[0]))
    row = dict(dur=dur, pk=pk, rms=rms, key=ks[0][1], kc=ks[0][0], tun=tun*100, tempo=tempo, onps=len(on)/max(dur, .1), cen=cen, notes='')
    stem = path.stem.rstrip('0123456789')
    if stem in PITCHED:
        f0, vf, vp = librosa.pyin(y, fmin=110, fmax=1600, sr=SR, hop_length=256, frame_length=2048, fill_na=np.nan)
        m = librosa.hz_to_midi(f0); ok = np.isfinite(m) & (vp > .35) & (vf > .2)
        row['notes'] = f"{int(ok.sum()*256/SR*100)/100:.1f}s voiced, {N[int(np.nanmedian(m[ok])) % 12] if ok.any() else '-'}..{N[int(np.nanmax(m[ok])) % 12] if ok.any() else '-'}" if ok.any() else 'no pitched notes'
    return row

if __name__ == '__main__':
    if '-h' in sys.argv[1:] or '--help' in sys.argv[1:]: print(__doc__); sys.exit(0)   # usage only: nothing is measured or written
    stems = sys.argv[1:] or sorted({p.stem.rstrip('0123456789') for p in (HERE.parent/'gen'/'audio').glob('*.mp3')})
    rows = []
    for p in sorted((HERE.parent/'gen'/'audio').glob('*.mp3')):
        if p.stem.rstrip('0123456789') not in stems: continue
        r = screen(p); rows.append((p.name, r))
        print(f"{p.name:<12} {r['dur']:5.1f}s  pk {r['pk']:6.1f}  rms {r['rms']:6.1f}  {r['key']:<9} {r['kc']:.2f}  tuning {r['tun']:+4.0f}c  tempo {r['tempo']:5.0f}  onsets/s {r['onps']:.1f}  centroid {r['cen']:5.0f}  {r['notes']}")
    if not rows: sys.exit(f'no take in gen/audio matches {stems}; study/lyria-takes.md left as it is')   # never replace the listening sheet with an empty one
    md = ['# Lyria takes — listening sheet', '', 'Listen in `gen/audio/`. Numbers are a screen, not a judgement: the author picks what sounds right.', '',
          '| take | s | peak dBFS | rms dBFS | key | tuning | tempo | onsets/s | brightness | notes |', '|---|---|---|---|---|---|---|---|---|---|']
    for name, r in rows:
        md.append(f"| `{name}` | {r['dur']:.0f} | {r['pk']:.0f} | {r['rms']:.0f} | {r['key']} ({r['kc']:.2f}) | {r['tun']:+.0f} c | {r['tempo']:.0f} | {r['onps']:.1f} | {r['cen']:.0f} Hz | {r['notes']} |")
    (HERE.parent/'study'/'lyria-takes.md').write_text('\n'.join(md) + '\n'); print('-> study/lyria-takes.md')
