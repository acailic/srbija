"""The cuts of a cut table against the flute's note events in a rendered film's own audio:
.venv/bin/python analysis/music_cuts.py out/Srbija-r18-16-720p.mp4 --cut cut_dyn16_r19 [--tol 2] [--detector flux]
Decodes the audio to mono 22050 Hz (audio/notes.py's ffmpeg line), finds the note events, maps each to a
frame (round(t * 24)), and for every internal cut (the start of every shot but the first) prints the nearest
event, its distance in frames and whether it is within --tol; summary "n of m cuts within ±tol frames";
exit 1 when a cut is out. Every cut is cross-checked with the flute's loudness: 5 ms RMS windows printed as
dBFS at frames -3..+3, with the biggest step.
Two detectors:
  flux (default)  librosa's onset detection on the STFT flux above 1 kHz, its own peak pick, each peak
                  backtracked to the local minimum before it (the ear places the note start on the rise).
                  On a solo frula the tonguing and the breath live above 1 kHz, so this fires on every
                  articulation: attacks, same-pitch re-tongues and the release edge into a breath.
  pyin            note starts, audio/notes.py's segmentation of the pYIN f0 track: a run starts at the
                  first voiced frame (prob >= .35), holds while voiced >= .20 within .8 semitone of its
                  median, counts when >= .09 s. One start per pitch run, so re-articulations merge and
                  legato slides count as starts.
Why flux by default: broadband flux smears a release into its held tone, and pYIN's pitch runs fire on legato
slides the ear does not hear as new notes, so neither tracks what the author cuts on; the 1 kHz+ band does
(both are kept behind --detector so a claim can be re-measured either way)."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import sys, argparse, importlib, subprocess as sp
from pathlib import Path
import numpy as np, librosa
ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
SR, HOP = 22050, 256   # audio/notes.py's decode and pYIN grid: ffmpeg -> mono f32le at 22050 Hz, hop 256
FPS = 24               # the film's rate (AGENTS.md); an event at t seconds sits on frame round(t * 24)
WIN = int(SR * .005)   # the cross-check: one 5 ms RMS window per printed frame

def audio(mp4):
    cmd = ['ffmpeg', '-v', 'error', '-i', str(mp4), '-ar', str(SR), '-ac', '1', '-f', 'f32le', '-']
    return np.frombuffer(sp.check_output(cmd), '<f4').astype(float)

def flux_onsets(y):
    """The articulations: spectral flux above 1 kHz (tonguing, breath), librosa's own peak pick, each
    peak backtracked to the local minimum before it."""
    oenv = librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP, fmin=1000)
    return librosa.onset.onset_detect(onset_envelope=oenv, sr=SR, hop_length=HOP, units='time', backtrack=True)

def pyin_onsets(y):
    """Note starts, audio/notes.py's segmentation of the pYIN f0 track (its thresholds, unchanged)."""
    f0, vf, vp = librosa.pyin(y, fmin=110, fmax=1600, sr=SR, hop_length=HOP, frame_length=2048, fill_na=np.nan)
    m = librosa.hz_to_midi(f0); fps = SR / HOP
    out, j, n = [], 0, len(m)
    while j < n:
        if not np.isfinite(m[j]) or vp[j] < .35: j += 1; continue
        k = j
        while k + 1 < n and np.isfinite(m[k + 1]) and vp[k + 1] >= .2 and abs(m[k + 1] - np.median(m[j:k + 1])) < .8: k += 1
        if (k - j) / fps >= .09: out.append(j / fps)
        j = k + 1
    return out

def rms_db(y, frame):
    """5 ms RMS at the frame's centre, dBFS."""
    c = int(frame / FPS * SR); seg = y[max(0, c - WIN // 2): c - WIN // 2 + WIN]
    return 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-9)

def label(r): return r.get('plate') or r.get('clip') or (r.get('src') or r['kind']).split('/')[-1]

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mp4'); ap.add_argument('--cut', default='cut')
    ap.add_argument('--tol', type=float, default=2)
    ap.add_argument('--detector', choices=('flux', 'pyin'), default='flux')
    a = ap.parse_args()
    cut = importlib.import_module(a.cut); rows = cut.schedule()
    y = audio(a.mp4)
    events = sorted(round(t * FPS) for t in (flux_onsets if a.detector == 'flux' else pyin_onsets)(y))
    print(f'{a.mp4}: {len(y) / SR:.3f} s of audio (the table ends at frame {rows[-1]["end"]} = {rows[-1]["end"] / FPS:.3f} s), '
          f'{len(rows)} shots, cut={a.cut}, detector={a.detector}, tol ±{a.tol:g} frames')
    if abs(len(y) / SR - rows[-1]['end'] / FPS) > .5 / FPS:
        print('warning: the audio and the cut table are not the same length')
    print(f'{len(events)} note events at frames: {" ".join(map(str, events))}')
    table = []
    for A, B in zip(rows, rows[1:]):
        k = B['start']
        e = min(events, key=lambda v: abs(v - k)); d = e - k
        prof = [rms_db(y, k + j) for j in range(-3, 4)]                    # dBFS at the frames k-3 .. k+3
        steps = [abs(prof[i + 1] - prof[i]) for i in range(len(prof) - 1)]
        s = int(np.argmax(steps))                                          # the biggest RMS step, in frame pairs
        table.append([str(k), f"{A['shot']}→{B['shot']} {label(A)}→{label(B)}", f'{k / FPS:.3f}',
                      f'{e} @ {e / FPS:.3f}', f'{d:+d}', 'within' if abs(d) <= a.tol else 'OUT',
                      ' '.join(f'{v:.1f}' for v in prof) + f'  step {s - 3}→{s - 2} ({max(steps):.1f} dB)'])
    hdr = ['cut', 'shots', 't s', 'event', 'dist', '±tol', 'rms dBFS, frames -3..+3']
    w = [max(len(x) for x in col) for col in zip(hdr, *table)]
    for r in [hdr] + table: print('  '.join(x.rjust(i) if al == 'r' else x.ljust(i) for x, i, al in zip(r, w, 'rrrrrll')).rstrip())
    n = sum(r[5] == 'within' for r in table)
    print(f'{n} of {len(table)} cuts within ±{a.tol:g} frames')
    sys.exit(0 if n == len(table) else 1)

if __name__ == '__main__': main()
