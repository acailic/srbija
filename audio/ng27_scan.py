"""Numbers for the New Year takes: key, tempo and its steadiness, loudness per second (dB), low-band and percussive share.
.venv/bin/python audio/ng27_scan.py srecna1 srecna2 ..."""
import sys
from pathlib import Path
import numpy as np, librosa
import screen as S
for st in sys.argv[1:]:
    y, sr = librosa.load(Path(__file__).parents[1] / 'gen/audio' / f'{st}.mp3', sr=22050)
    h, p = librosa.effects.hpss(y)
    c = librosa.feature.chroma_cqt(y=h, sr=sr).mean(1)
    k = max(((np.corrcoef(np.roll(m, i), c)[0, 1], S.N[i] + n) for i in range(12) for m, n in ((S.MAJ, ' major'), (S.MIN, ' minor'))))
    t, b = librosa.beat.beat_track(y=y, sr=sr, units='time', start_bpm=112); d = np.diff(b)
    P = np.abs(librosa.stft(y)) ** 2; f = librosa.fft_frequencies(sr=sr)
    r = [round(20 * np.log10(np.sqrt((y[i:i + sr] ** 2).mean()) + 1e-6)) for i in range(0, len(y), sr)]
    on = librosa.onset.onset_detect(y=y, sr=sr, units='time')
    print(f'{st}: {len(y)/sr:.1f}s {k[1]} r={k[0]:.2f} {60/np.median(d):.1f} bpm jitter={d.std()/np.median(d):.3f} '
          f'first onset {on[0]:.2f} low<120Hz={P[f<120].sum()/P.sum():.3f} perc={(p**2).sum()/(y**2).sum():.3f}\n   rms/s {r}')
