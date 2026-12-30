# Measurement logic ported from github.com/zahT3/china (china-v5-claude/audio/v11/cuts.py), MIT License, Copyright (c) 2026 zahT3.
"""Does each picture cut get a stroke?   python3 audio/cuts.py <wav> [<wav> ...] [--cut cut_r3] [--out study/music-cuts.md]
For every cut of the cut table (the start of every shot after the first): the nearest onset in the score, its distance in
frames at 24 fps (+ = after the cut) and in ms. A cut is covered when an onset falls within one frame (41.7 ms).
At the title: the RMS of the 0.5 s before the title frame against the quietest 50 ms after it, before the music returns
(32 frames later, as in audio/score.py), broadband and below 60 Hz, as the fall in dB; also the level of the stroke on the
title frame itself. Onsets: librosa onset_strength / onset_detect on the mono 22050 Hz mix, hop 64, delta 0.05, no backtracking.
The reference's measured facts (教程.md §9: score23 on the V9.9 picture; the low band on Opus, the film the cut was learned
from): 32 of 33 cuts within one frame of an onset; below 60 Hz -22 dB at the title.
Markdown goes to --out (default study/music-cuts.md), one section per wav."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import argparse, importlib, sys
from pathlib import Path
import numpy as np, librosa, subprocess as sp
from scipy import signal
SR=22050; HOP=64; FPS=24; DELTA=.05; ONE_FRAME=1000/FPS; RETURN_FRAMES=32   # the low note returns 32 frames after the title (score.py)

def load(p):
    return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(p),'-ar',str(SR),'-ac','1','-f','f32le','-']),'<f4').astype(float)
def onsets(y):
    e=librosa.onset.onset_strength(y=y,sr=SR,hop_length=HOP)
    return librosa.onset.onset_detect(onset_envelope=e,sr=SR,hop_length=HOP,units='time',delta=DELTA,backtrack=False)
def db(x):return 10*np.log10(np.mean(x**2)+1e-12)
def title_fall(y,t,ret):
    """RMS in dBFS per band: the 0.5 s before the title, the 50 ms on the title frame, and the quietest 50 ms before the return."""
    bands={'all':y,'<60 Hz':signal.sosfiltfilt(signal.butter(4,60,'low',fs=SR,output='sos'),y)}
    a,b=int((t-.5)*SR),int((t-.02)*SR);n=int(.05*SR);c=int(t*SR);d=int(min(t+1.,ret)*SR)-n
    out={}
    for k,x in bands.items():
        r=10*np.log10(signal.fftconvolve(x**2,np.ones(n)/n,mode='valid')+1e-12);j=c+int(np.argmin(r[c:d]))   # every 50 ms window, sample by sample
        out[k]=dict(before=db(x[a:b]),strike=db(x[c:c+n]),after=float(r[j]),at=j/SR-t)
    return out

def measure(path,cuts,title,ret):
    y=load(path);on=onsets(y);rows=[]
    for c in cuts:
        t=c/FPS;d=(on[np.argmin(np.abs(on-t))]-t)*1000;rows.append(dict(frame=c,t=t,onset=float(on[np.argmin(np.abs(on-t))]),ms=float(d),ok=abs(d)<=ONE_FRAME))
    return rows,title_fall(y,title/FPS,ret/FPS),len(y)/SR

if __name__=='__main__':
    ap=argparse.ArgumentParser(description='Distance from every picture cut to the nearest onset of the score, and the fall at the title.')
    ap.add_argument('wav',nargs='+'); ap.add_argument('--cut',default='cut_r3',help='cut module whose schedule() and TITLES give the cuts and the title frame')
    ap.add_argument('--out',default='study/music-cuts.md',help='markdown report (one section per wav)')
    a=ap.parse_args()
    m=importlib.import_module(a.cut)   # a module in cuts/, on sys.path since the bootstrap at the top
    starts=[r['start'] for r in m.schedule()];cuts=sorted(starts)[1:];title=int(m.TITLES[0][1]);ret=title+RETURN_FRAMES
    md=['# Cut <-> onset','',
        f'Onsets: librosa onset_strength / onset_detect (mono {SR} Hz, hop {HOP}, delta {DELTA}, no backtracking). Distance = nearest onset − cut '
        f'in frames at {FPS} fps (+ = after the cut); covered = within one frame ({ONE_FRAME:.1f} ms). Reference (教程.md §9: score23 on the V9.9 picture): '
        f'32 of 33 cuts covered; below 60 Hz −22 dB at the title (Opus).','']
    for p in a.wav:
        rows,fall,dur=measure(Path(p),cuts,title,ret);ok=sum(r['ok'] for r in rows);ti=[i for i,r in enumerate(rows) if r['frame']==title][0]
        print(f'{Path(p).name}: {ok} of {len(rows)} cuts within one frame; title {rows[ti]["ms"]/ONE_FRAME:+.1f} frames; {dur:.3f} s')
        print('   '+' '.join(f'{r["frame"]}:{r["ms"]/ONE_FRAME:+.1f}({r["ms"]:+.0f}ms)' if r['ok'] else f'[{r["frame"]}:{r["ms"]/ONE_FRAME:+.1f}({r["ms"]:+.0f}ms)]' for r in rows))
        f=fall['all'];l=fall['<60 Hz']
        print(f'   title {title}: RMS before {f["before"]:.1f} dBFS, stroke {f["strike"]:.1f} dBFS, quietest after {f["after"]:.1f} dBFS at +{f["at"]:.2f} s -> fall {f["before"]-f["after"]:.1f} dB; '
              f'below 60 Hz {l["before"]:.1f} -> {l["after"]:.1f} dBFS at +{l["at"]:.2f} s, fall {l["before"]-l["after"]:.1f} dB')
        md+=[f'## {p} — {a.cut} ({len(starts)} shots, END {m.END}, title frame {title})','',
            f'**{ok} of {len(rows)} cuts within one frame.** Title: {rows[ti]["ms"]/ONE_FRAME:+.1f} frames ({rows[ti]["ms"]:+.0f} ms).','',
            '| cut frame | s | nearest onset s | frames | ms | covered |','|---:|---:|---:|---:|---:|:---:|']
        md+=[f'| {r["frame"]} | {r["t"]:.3f} | {r["onset"]:.3f} | {r["ms"]/ONE_FRAME:+.1f} | {r["ms"]:+.0f} | {"yes" if r["ok"] else "**no**"} |' for r in rows]
        md+=['',f'Loudness at the title (frame {title}, {title/FPS:.3f} s): RMS of the 0.5 s before {f["before"]:.1f} dBFS; the stroke on the title frame '
             f'{f["strike"]:.1f} dBFS; the quietest 50 ms after it {f["after"]:.1f} dBFS at +{f["at"]:.2f} s; fall {f["before"]-f["after"]:.1f} dB. '
             f'Below 60 Hz: {l["before"]:.1f} -> {l["after"]:.1f} dBFS (at +{l["at"]:.2f} s), fall {l["before"]-l["after"]:.1f} dB.','']
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text('\n'.join(md)+'\n');print(f'-> {out}')
