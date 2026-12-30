# Arrangement architecture adapted from github.com/zahT3/china (china-v5-claude/audio/score_v11.py), MIT License, Copyright (c) 2026 zahT3.
"""Score of the Srbija pilot: Lyria solo takes cut note by note and stroke by stroke at their measured onsets, pitch-shifted by
resampling, placed on the picture's cuts and a beat grid, over a crossfaded gusle bed and a synthesized sub drone with
beat-synced swells; humanised tapan rolls, convolution reverb, soft-knee limiter, two-pass loudnorm.
Round 2 adds two optional voices: a trumpet holding the tonic from the bar before the title (4 beats) until the drop, and
a short violin phrase under the second tagline word. Every voice can be left out (--voices); one without a table or a take
is skipped with a note, and the arrangement goes on without it.
Usage (from the repository root):
    python3 audio/score.py --dump-template                # audio/onsets.json skeleton: fill it from fill_onsets.py / notes.py / strokes.py
    python3 audio/score.py [--cut cut_r3] [--voices frula,bell,tapan,gusle,trumpet,violin] [--onsets PATH] [--stems DIR] [--bpm 96] [--root D] [--out audio/score.wav]
Onset tables (seconds; midi null if unknown) are measured after the takes exist, never copied from an earlier version:
    {"frula1": {"notes": [[t_start, duration, midi], ...]},
     "bell1":  {"hits": [t, ...]},
     "tapan1": {"hits": [[t, "low"|"high"|"stick"], ...]},
     "gusle1": {"notes": [[t_start, duration, midi], ...]},
     "trumpet1": {"notes": ...}, "violin1": {"notes": ...}}
The chosen take of a stem is copied to gen/audio/<stem>1.mp3 and measured under that name (fill_onsets.py).
Timeline (frames/24; without --cut the r1 pilot constants, 264 frames): frula phrases over shots 1-5 and on to the title; the drum
stroke that punches shot 3 (36); tapan from shot 6 on the cuts; the bell from the shot before the last two (118) ringing to the
title; gusle bed from there; trumpet from the bar before the title; tapan roll 6.9-7.25 s; everything stops within 10 ms on the
title (174 = 7.25 s), one bell stroke on it; silence, then one low frula note 32 frames later (206); soft swells under the tagline
words (198, 218, 238), the violin under the second (218); last bell at 238 ringing to END (11.0 s).
cut_r3 (14 shots, END 284): the bell and the bed from 156, the title at 172 (7.167 s), the low note at 204, the words at 198 / 226 /
254, the violin under 226, the last bell at 254, END 11.833 s. Output: 48 kHz stereo, exactly END, -14.8 LUFS, TP <= -1.3 dBTP.
"""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import argparse, json, re, subprocess as sp, sys
from pathlib import Path
import numpy as np, librosa
from scipy import signal

MELODY_DB,CADENCE_DB=-13,-15                 # the flute line over the body, its resolution under the tagline; the drums sit under it
DEFAULT_VOICES=('frula',)                      # the author (2026-12-30): "only the flute, a Šumadija tune, and only it through the whole video" — one take, no gap
SOLO_DB=-6                                     # the solo flute's level into the master (loudnorm sets the final loudness)
BELL_AT=5.5                                    # the one bell (the author: "the bells are too much — only at 5 or 6 s"): it rings from here to the title gate
SR=48000; FPS=24; END=264/FPS; N=int(round(END*SR)); T=np.arange(N)/SR
CUT=[f/FPS for f in (0,18,36,52,68,86,102,118,138,156,174,198,218,238)]
T_TITLE,T_RETURN,T_LAST_BELL=CUT[10],(174+32)/FPS,CUT[13]; TAG=CUT[11:14]
T_BOWL=CUT[7]                                   # the Blender bowl shot: the bell, the start of the gusle bed
def use_cut(name):
    """Take the timeline from a cut module (schedule(), END, TITLES): the title frame, the tagline words, the bowl shot."""
    global END,N,T,CUT,T_TITLE,T_RETURN,T_LAST_BELL,TAG,T_BOWL
    import importlib; m=importlib.import_module(name); rows=m.schedule()   # a module in cuts/, on sys.path since the bootstrap at the top
    CUT=[r['start']/FPS for r in rows]; END=m.END/FPS; N=int(round(END*SR)); T=np.arange(N)/SR
    T_TITLE=m.TITLES[0][1]/FPS; T_RETURN=(m.TITLES[0][1]+32)/FPS; T_LAST_BELL=m.TITLES[-1][1]/FPS; TAG=[t[1]/FPS for t in m.TITLES[1:]]
    bowl=next((r for r in rows if 'hero_frames' in str(r.get('src')) or 'rakija_frames' in str(r.get('src'))),None); T_BOWL=bowl['start']/FPS if bowl else CUT[len(rows)-5]   # no bowl shot: the shot before the title carries the bell and the bed
SCHEMA={'frula1':'notes','bell1':'hits','tapan1':'hits','gusle1':'notes','trumpet1':'notes','violin1':'notes'}
VOICE=['frula','bell','tapan','gusle','trumpet','violin']            # --voices names; each is the SCHEMA stem without its digit
MINOR=[0,2,3,5,7,8,10]; I_TARGET,TP_TARGET=-14.8,-1.3
STROKE=dict(low=.5,high=.3,stick=.12)             # seconds kept from each kind of tapan stroke
TRUMPET_DB,TRUMPET_PAN=-14,.12                    # the call into the title: slightly right
VIOLIN_DB,VIOLIN_PAN=-18,-.2                      # the phrase under the second tagline word: left
BPM=96.
def beat(n):                                      # beat 2 is the stroke that punches shot 3 (frame 36)
    return CUT[2]-2*60/BPM+n*60/BPM
def ramped_beats(bpm_gain=16):
    """Beat times with the tempo rising toward the title (the reference: 116 -> 124 -> 137 BPM, the title on a beat).
    Beat 2 keeps its place (it punches shot 3); from there the periods shrink as the title nears."""
    global beat
    b0=CUT[2]-2*60/BPM; ns=np.arange(-12,41); ts=np.zeros(len(ns)); i0=int(np.where(ns==0)[0][0]); ts[i0]=b0
    t=b0
    for i in range(i0+1,len(ns)):
        t+=60/(BPM+bpm_gain*np.clip(t/max(T_TITLE,1e-6),0,1)); ts[i]=t
    t=b0
    for i in range(i0-1,-1,-1):
        t-=60/BPM; ts[i]=t
    beat=lambda n: float(np.interp(n,ns,ts))
def amp(db):return 10**(np.asarray(db,dtype=float)/20)
def env(nodes):return amp(np.interp(T,*zip(*nodes)))[:,None]
def hz(m):return 440*2**((m-69)/12)
def low(x,hz_,o=3):return signal.sosfilt(signal.butter(o,hz_,fs=SR,output='sos'),x,axis=0)
def high(x,hz_,o=2):return signal.sosfilt(signal.butter(o,hz_,'high',fs=SR,output='sos'),x,axis=0)

def load_stem(p):                                 # any sample rate -> 48 kHz mono
    return np.asarray(librosa.load(p,sr=SR,mono=True)[0],dtype=np.float64)
def norm(x):                                      # unit peak of the 10 ms RMS, so a dB gain means the same for every stroke
    n=480;r=np.sqrt(np.mean(x[:len(x)//n*n].reshape(-1,n,*x.shape[1:])**2,axis=(1,*range(2,x.ndim+1))));return x/(r.max()+1e-9)
def fade(x,fin=.005,fout=.03):
    y=x.copy();L=len(y);a=min(L,max(1,round(fin*SR)));b=min(L,max(1,round(fout*SR)))
    y[:a]*=np.linspace(0,1,a);y[-b:]*=np.linspace(1,0,b)**2;return y
def tune(x,semi):                                 # resampling: the clip becomes `semi` semitones smaller or larger
    if not semi:return x
    return np.interp(np.arange(0,len(x)-1,2**(semi/12)),np.arange(len(x)),x)
def cut(x,t_src,dur,semi=0):                      # the stroke from its measured onset, 3 ms early; dur s after the shift
    i=max(0,round((t_src-.003)*SR));j=min(len(x),i+round(dur*2**(semi/12)*SR)+2)
    return norm(tune(x[i:j],semi))[:round(dur*SR)] if j-i>=64 else np.zeros(round(dur*SR))
def put(bus,x,t_src,dur,t_dst,db_,semi=0,pan=0):  # into the mix at t_dst: 5 ms fade in, 30 ms fade out
    c=fade(cut(x,t_src,dur,semi));i=round(t_dst*SR);n=min(len(bus)-i,len(c))
    if n>0:bus[i:i+n]+=c[:n,None]*amp(db_)*np.sqrt([1-pan,1+pan])
def stereo_room(src,seed,decay=1.8,send_db=-14):
    """a synthesised hall: exponentially decaying noise low-passed at 4.6 kHz, 23 ms pre-delay, decorrelated L/R, wet -14 dB"""
    rng=np.random.default_rng(seed);t=np.arange(round(SR*decay*7))/SR;y=np.empty_like(src)
    for c in range(2):
        ir=low(rng.normal(size=len(t)),4600)*np.exp(-t/decay);ir[:round(SR*.023)]=0;ir/=np.linalg.norm(ir)
        y[:,c]=signal.fftconvolve(src[:,c],ir)[:len(src)]
    return y*amp(send_db)
def loop(x,a,b,start,end,xf=.9,seed=7):
    """a continuous bed from x[a:b]: random chunks joined with equal-power crossfades of xf s, laid from start to end"""
    rng=np.random.default_rng(seed);out=np.zeros(N);src=x[round(a*SR):round(b*SR)];L=len(src);t=round(start*SR)
    f=max(2,min(round(xf*SR),L//6));fi=np.sin(np.linspace(0,np.pi/2,f));fo=np.cos(np.linspace(0,np.pi/2,f))
    while t<round(end*SR) and L>4*f:
        n=int(rng.uniform(.55,.85)*L);s=int(rng.uniform(0,L-n));c=src[s:s+n].copy();c[:f]*=fi;c[-f:]*=fo
        m=min(N-t,n);out[t:t+m]+=c[:m];t+=n-f
    return out
def limit(x,knee=.5,ceil=.70):                    # soft knee sample by sample at 4x, so no peak hides between the samples
    y=signal.resample_poly(x,4,1,axis=0);a=np.abs(y)
    y=np.sign(y)*np.where(a<=knee,a,knee+(ceil-knee)*np.tanh((a-knee)/(ceil-knee)))
    return signal.resample_poly(y,1,4,axis=0)[:len(x)]

FF=['ffmpeg','-hide_banner','-nostats','-f','f32le','-ar',str(SR),'-ac','2','-i','pipe:0']
def loudness(x=None,path=None):
    cmd=(FF if x is not None else ['ffmpeg','-hide_banner','-nostats','-i',str(path)])+['-af',f'loudnorm=I={I_TARGET}:TP={TP_TARGET}:print_format=json','-f','null','-']
    r=sp.run(cmd,input=None if x is None else np.ascontiguousarray(x,dtype='<f4').tobytes(),stderr=sp.PIPE,check=True)
    return json.loads(re.findall(r'\{[^{}]*\}',r.stderr.decode())[-1])
def master(mix,out):
    raw=loudness(mix);lim=limit(mix*amp(I_TARGET-float(raw['input_i'])));m=loudness(lim)
    ln=(f'loudnorm=I={I_TARGET}:TP={TP_TARGET}:LRA=11:measured_I={m["input_i"]}:measured_TP={m["input_tp"]}:measured_LRA={m["input_lra"]}'
        f':measured_thresh={m["input_thresh"]}:offset={m["target_offset"]}:linear=true')
    sp.run(FF+['-af',f'{ln},aresample={SR},atrim=end_sample={N},apad=whole_len={N}','-ar',str(SR),'-c:a','pcm_s24le','-y',str(out)],
           input=lim.astype('<f4').tobytes(),stderr=sp.PIPE,check=True)
    fin=loudness(path=out)
    for name,d in (('raw mix',raw),('limited',m),('master',fin)):
        print(f'{name:9s} {float(d["input_i"]):6.1f} LUFS   TP {float(d["input_tp"]):5.1f} dBTP   LRA {float(d["input_lra"]):4.1f}')

def dump_template(path):
    if path.exists():sys.exit(f'{path} exists; not overwriting filled tables')
    path.parent.mkdir(parents=True,exist_ok=True)
    sk={s:{k:[]} for s,k in SCHEMA.items()}
    sk['_readme']=['seconds; midi = note number, null if unknown. Fill from audio/notes.py (notes), audio/strokes.py (hits), audio/pick.py (key).',
                   'frula1.notes [start, duration, midi]: the lowest note returns after the title; bell1.hits: strike times, best first;',
                   'tapan1.hits [time, low|high|stick]; gusle1.notes [start, duration, midi]: the bowed notes, the bed is cut from between the first and the last;',
                   'trumpet1.notes [start, duration, midi]: the longest note at the tonic is held into the title; violin1.notes: a 2-4 note bowed phrase goes under the second tagline word.']
    path.write_text(json.dumps(sk,indent=1));print(f'wrote {path}')
def load_onsets(path,stems,voices=None):
    """The tables and takes of the wanted voices (default: every voice that has a table); a voice without a table or a take is skipped with a note."""
    if not path.exists():sys.exit(f'onsets: {path} not found; run  python3 audio/score.py --dump-template  and fill it from fill_onsets.py / notes.py / strokes.py')
    on=json.loads(path.read_text());out={}
    for v in VOICE if voices is None else voices:
        stem=next((s for s in SCHEMA if s.rstrip('0123456789')==v),None);key=SCHEMA.get(stem);rows=(on.get(stem,{}).get(key) or []) if stem else []
        if not rows:print(f"skip '{v}': no '{key or '?'}' table in {path} (measure the take: audio/fill_onsets.py)");continue
        p=next((stems/f'{stem}{e}' for e in ('.mp3','.wav') if (stems/f'{stem}{e}').exists()),None)
        if p is None:print(f"skip '{v}': missing stem {stems/(stem+'.mp3')}");continue
        rows=[r if isinstance(r,list) else [r] for r in rows] if stem=='tapan1' else rows   # a tapan hit may be a bare time
        out[stem]=dict(audio=load_stem(p),**{key:rows})
    return out

def build_solo(on):
    """The flute alone, one take, continuous: from its first note to the last note that ends before the film's last frames,
    no gate on the title, no silence (the author: "there is a weird pause in the sound"). A 60 ms fade in, 300 ms out."""
    F=on.get('frula1');notes=[r for r in F['notes'] if len(r)>2 and r[2] is not None] if F else []
    mix=np.zeros((N,2));ev=[]
    if not notes:return mix,ev,dict(root=None)
    t0=notes[0][0];t_start=CUT[0]+.04;last=None
    for r in notes:
        if r[0]+r[1]-t0<=END-.12-t_start:last=r
    if last is None:last=notes[0]
    A=F['audio'];iv=librosa.effects.split(A,top_db=40,frame_length=2048,hop_length=480)   # the sounding stretches, measured on the audio: a long breath inside a note's tail is a hole too
    pad=round(.12*SR);pieces=[A[max(0,a_-pad):min(len(A),b_+pad)] for a_,b_ in iv if b_>a_]
    src=np.concatenate(pieces) if pieces else A[:0];src=src[:round((END-.12-t_start)*SR)]
    seg=fade(norm(src),.06,.3)
    t_=np.arange(len(seg))/SR+t_start                                        # the shape a take is given at the mix: a hair under at the start, a lift
    shape=np.interp(t_,[t_start,t_start+1.5,T_TITLE-.3,T_TITLE+1.2,T_TITLE+3.5,END-.7,END-.05],[-1.5,0.,0.,1.5,0.,-3.,-8.])   # under the words, a settle at the end
    seg=seg*amp(shape);i=round(t_start*SR);n=min(N-i,len(seg))
    mix[i:i+n]+=seg[:n,None]*amp(SOLO_DB)
    mix+=stereo_room(mix,21,1.6,-22)                                         # a room: the take is a close, dry recording
    ev.append(('frula solo',round(t_start,3),'to',round(t_start+len(seg)/SR,3),'stretches',len(pieces),'rests closed',max(0,len(pieces)-1)))

    return mix,ev,dict(root=int(notes[-1][2])%12,sub_hz=0.,gusle_shift=0)

def build(on,bpm,root_given):
    global BPM;BPM=bpm;ev=[];root=None if root_given is None else root_given%12
    F,B,D,G,TP,VN=(on.get(s) for s in ('frula1','bell1','tapan1','gusle1','trumpet1','violin1'))   # a voice left out is None
    notes=F['notes'] if F else [];pitched=[r for r in notes if len(r)>2 and r[2] is not None]
    others=[r for s in (G,TP,VN) if s for r in s['notes'] if len(r)>2 and r[2] is not None]      # the other pitched voices, for the key when there is no flute
    if root is None:root=int(min(pitched,key=lambda r:r[2])[2])%12 if pitched else int(np.median([r[2] for r in others]))%12 if others else 9   # the flute's lowest note names the key
    lown=min(pitched or notes,key=lambda r:(r[2] if pitched else 0,-r[1])) if notes else None   # the lowest note: the one that returns after the title
    sub=hz(root+60) if root_given is not None else hz(lown[2]) if pitched else hz(int(np.median([r[2] for r in others]))) if others else 55.   # the key's root, or the flute's lowest note
    while sub>=110:sub/=2                         # the root two or more octaves under the flute, inside 55-110 Hz
    melo,drum,bell,brass=np.zeros((N,2)),np.zeros((N,2)),np.zeros((N,2)),np.zeros((N,2))
    def semi(deg,m):return ((root+MINOR[deg%7]-m+6)%12)-6               # the shift that carries midi m to the wanted scale degree
    def in_scale(m):return min((semi(d,m) for d in range(7)),key=lambda s:(abs(s),s))   # the nearest scale tone; a tie flattens (C#->C, F#->F, B->Bb over D)
    cadence=None                                       # the melody's last notes, for the tagline
    if F and pitched:
        # The melody is the take's longest continuous run of notes, played as Lyria phrased it — a line, not one note a cut
        # (the author on the note-a-cut score: "I don't like the music, fix the tune"). It runs from the first frame to the
        # last note that ends before the title, cut on a note boundary; its last two notes come back under the tagline.
        runs_=[];cur=[]
        for r in pitched:
            if cur and r[0]-(cur[-1][0]+cur[-1][1])>.25:runs_.append(cur);cur=[]
            cur.append(r)
        if cur:runs_.append(cur)
        run=max(runs_,key=lambda c:sum(r[1] for r in c))
        t0=run[0][0];t_start=CUT[0]+.10;last=None
        for r in run:
            if r[0]+r[1]-t0<=T_TITLE-.4-t_start:last=r
        if last is None:last=run[0]
        put(melo,F['audio'],t0,last[0]+last[1]-t0,t_start,MELODY_DB,0,.1)
        ev.append(('frula melody',round(t_start,3),'to',round(t_start+last[0]+last[1]-t0,3),'notes',run.index(last)+1,'of',len(run)))
        a=run[-2][0];b=run[-1][0]+run[-1][1];slot=END-.25-T_RETURN;rate=max(1.,(b-a)/slot)
        seg=librosa.effects.time_stretch(F['audio'][round(a*SR):round(b*SR)],rate=rate)[:round(slot*SR)]
        sh=semi(0,run[-1][2]);seg=tune(seg,sh) if sh else seg           # the last note lands on the tonic
        cadence=(norm(fade(seg,.05,.4)),sh,rate)
    hits=D['hits'] if D else [];kinds={k:[h[0] for h in hits if len(h)>1 and h[1]==k] for k in STROKE};count={}
    def tapan(bus,t,kind,db_,pan=0):
        pool=kinds[kind] or [h[0] for h in hits];j=count.get(kind,0);count[kind]=j+1
        put(bus,D['audio'],pool[j%len(pool)],STROKE[kind],t,db_,0,pan);ev.append(('tapan',kind,round(t,3),'db',round(db_,1)))
    if D:
        tapan(drum,CUT[2],'low',-11)                                                     # the punch on shot 3, under the melody
        stroke_cuts=[i for i in range(5,len(CUT)-4)]; lv=[-15,-16,-19,-14,-13,-17,-15,-16]   # strokes on every cut from shot 6 to the shot before the title
        for j,i in enumerate(stroke_cuts): tapan(drum,CUT[i],'low',lv[j%8])
        nb=int((T_TITLE-.4-CUT[5])/(60/BPM))+2
        for b in range(-4,nb):
            tb=beat(b); \
            (tapan(drum,tb,'high',-25,.12 if b%2 else -.12) if (CUT[5]<tb<T_TITLE-.4 and all(abs(tb-c)>.08 for c in CUT[5:stroke_cuts[-1]+1])) else None)
        fast0=CUT[-6] if len(CUT)>=6 else T_TITLE-1.2                                   # the fast section: eighth notes on the high drum, rising
        tf=fast0
        while tf<T_TITLE-.4:
            if all(abs(tf-c)>.06 for c in CUT): tapan(drum,tf,'high',-24+10*(tf-fast0)/max(T_TITLE-.4-fast0,1e-6),.1 if int(tf*8)%2 else -.1)
            tf+=30/BPM
        rng=np.random.default_rng(3);t=T_TITLE-.35;j=0                                   # the roll into the title: closing up, growing, humanised
        while t<T_TITLE-.03:
            u=(t-(T_TITLE-.35))/.35
            tapan(drum,t+rng.uniform(-.008,.008),'stick' if kinds['stick'] else 'high',-20+9*u+rng.uniform(-2,2),(-.15,.15)[j%2])
            t+=np.interp(u,[0,1],[.115,.055]);j+=1
    if B:put(bell,B['audio'],B['hits'][0],T_TITLE-BELL_AT,BELL_AT,-16,0,-.05);ev.append(('bell',BELL_AT,-16))  # the one bell, on the basketball shot; the gate at the title ends it
    if TP:                                   # one call into the title: the tonic held from a bar (4 beats) before the drop; the gate at the title ends it
        tn=[r for r in TP['notes'] if len(r)>2 and r[2] is not None]
        if tn:
            nb=int(np.argmin([abs(beat(b)-T_TITLE) for b in range(-12,41)]))-12;t_call=beat(nb-2);dur=T_TITLE-t_call   # two beats: the flute's line ends first, the trumpet answers
            r=min([r for r in tn if r[1]>=dur-.05] or tn,key=lambda r:(abs(semi(0,r[2])),-r[1]));s=semi(0,r[2])   # long enough for the bar, nearest the tonic, the longest
            if r[1]<dur:t_call=T_TITLE-r[1];dur=r[1]       # no note fills the bar: the longest one, ending on the title
            put(brass,TP['audio'],r[0],dur,t_call,TRUMPET_DB,s,TRUMPET_PAN);ev.append(('trumpet',round(t_call,3),'deg',0,'midi',r[2]+s,'dur',round(dur,2),'shift',s,'db',TRUMPET_DB))
    # sub drone: the key's root with a faint octave; every beat is a swell
    sine=lambda f,ph=0:np.sin(2*np.pi*f*T+ph);osc=(sine(sub)+amp(-20)*sine(2*sub,1.1))[:,None]*np.ones((1,2))
    head=env([(0,-90),(CUT[4],-60),(CUT[5],-40),(CUT[5]+.35*(T_TITLE-CUT[5]),-37),(CUT[5]+.6*(T_TITLE-CUT[5]),-35),(T_TITLE,-35),(T_TITLE+.001,-90)])*(T<T_TITLE)[:,None]
    tail=env([(0,-90),(T_RETURN-.05,-90),(T_RETURN+.45,-37),(TAG[2],-35),(END-.05,-36),(END,-90)])*(T>=T_RETURN-.05)[:,None]
    bb=np.arange(-12,24);ph=np.interp(T,[beat(b) for b in bb],bb);pulse=(1-(1-amp(-6))*(.5-.5*np.cos(2*np.pi*ph)))[:,None]
    # gusle bed: crossfaded chunks of its bowed notes, retuned to the root, brightening toward the title; again under the tagline
    if G:
        gn=G['notes'];gm=[r[2] for r in gn if len(r)>2 and r[2] is not None];gs=((root-int(np.median(gm)))%12) if gm else 0;gs=gs-12 if gs>6 else gs
        src=tune(G['audio'],gs);a=max(0.,gn[0][0])*2**(-gs/12);b=min(len(src)/SR,(gn[-1][0]+gn[-1][1]))*2**(-gs/12)
        bed=loop(src,a,b,CUT[2],T_TITLE,.9,7)+loop(src,a,b,T_RETURN-.05,END,.9,8);w=np.clip((T-CUT[2])/(T_TITLE-CUT[2]),0,1)   # the quiet bed under the whole flute line, from the third cut
        bed=((low(bed,2600)*(1-w)+bed*w)*norm(bed))[:,None]*env([(0,-90),(CUT[2],-60),(CUT[2]+.4,-31),(CUT[2]+.6*(T_TITLE-CUT[2]),-27),(T_TITLE,-27),(T_TITLE+.001,-90),
                                                                (T_RETURN-.05,-90),(T_RETURN+.45,-34),(TAG[2],-32),(END-.05,-33),(END,-90)])
    else:gs=0;bed=np.zeros((N,2))
    pre=(melo+drum+bell+brass+bed+osc*head*pulse);g=np.clip((T_TITLE-T)/.01,0,1)[:,None];pre*=g   # everything stops within 10 ms on the title frame
    room=stereo_room(pre,11)*g
    post=osc*tail*pulse+bed*(T>=T_RETURN)[:,None]
    if cadence:                                       # the tune resolves under the tagline words, the tonic as the film ends
        seg,sh,rate=cadence;i=round(T_RETURN*SR);n=min(N-i,len(seg));post[i:i+n]+=seg[:n,None]*amp(CADENCE_DB)*np.sqrt([.95,1.05]);ev.append(('frula cadence',round(T_RETURN,3),'rate',round(rate,2),'shift',sh,'db',CADENCE_DB))
    elif F:put(post,F['audio'],lown[0],min(lown[1]+.1,2.),T_RETURN,-16,0,.05);ev.append(('low note',round(T_RETURN,3),'midi',lown[2] if pitched else None))
    if VN and not cadence:                   # a bowed phrase under the second word only when the flute does not resolve there (one melody at a time)
        vn=[r for r in VN['notes'] if len(r)>2 and r[2] is not None];win=(TAG[2]-TAG[1])+.05;best=None
        for i in range(len(vn)):
            for k in (4,3,2):
                run=vn[i:i+k]
                if len(run)<k or run[-1][0]+run[-1][1]-run[0][0]>win or min(r[1] for r in run)<.15 or any(run[j+1][0]-run[j][0]-run[j][1]>.12 for j in range(k-1)):continue
                sh=[in_scale(r[2]) for r in run];key=(-k,sum(abs(s) for s in sh),run[0][0]-run[-1][0]-run[-1][1],i)
                if best is None or key<best[0]:best=(key,run,sh)
        if best:
            for r,s in zip(best[1],best[2]):
                put(post,VN['audio'],r[0],r[1],TAG[1]+r[0]-best[1][0][0],VIOLIN_DB,s,VIOLIN_PAN);ev.append(('violin',round(TAG[1]+r[0]-best[1][0][0],3),'midi',r[2]+s,'dur',r[1],'shift',s,'db',VIOLIN_DB))
        else:print("violin: no 2-4 note phrase fits inside the word; nothing placed")
    room+=stereo_room(post,12)
    mix=pre+room+post;f=round(.06*SR);mix[-f:]*=np.linspace(1,0,f)[:,None]
    return mix,ev,dict(root=root,sub_hz=round(sub,2),gusle_shift=gs)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description='Score of the Srbija pilot from solo takes and measured onsets.')
    ap.add_argument('--onsets',default='audio/onsets.json');ap.add_argument('--stems',default='gen/audio');ap.add_argument('--bpm',type=float,default=96); ap.add_argument('--no-ramp',action='store_true',help='keep the tempo flat (no acceleration toward the title)')
    ap.add_argument('--out',default='audio/score.wav');ap.add_argument('--dump-template',action='store_true')
    ap.add_argument('--root',help="key root as a note name (default: the frula's lowest note)")
    ap.add_argument('--cut',help='cut module whose schedule(), END and TITLES set the timeline (default: the r1 pilot constants)')
    ap.add_argument('--voices',help=f"comma-separated from {','.join(VOICE)} (default: {DEFAULT_VOICES} — the author: \"only the flute and something quiet, no drumming\"; tapan, trumpet, violin are opt-in); one without a table or a take is skipped with a note")
    a=ap.parse_args()
    if a.cut: use_cut(a.cut)
    if not a.no_ramp: ramped_beats()
    if a.dump_template:dump_template(Path(a.onsets));sys.exit()
    voices=[v.strip() for v in a.voices.split(',') if v.strip()] if a.voices else list(DEFAULT_VOICES)
    if voices:
        bad=[v for v in voices if v not in VOICE]
        if bad:sys.exit(f"unknown voice(s) {bad}; choose from {VOICE}")
    on=load_onsets(Path(a.onsets),Path(a.stems),voices)
    if not on:sys.exit('no voice has both a table and a take; nothing to build')
    solo=bool(on) and all(k.startswith('frula') for k in on)   # the flute alone (its table is frula1) plays its tune straight through; anything else is the arrangement
    mix,ev,info=build_solo(on) if solo else build(on,a.bpm,None if a.root is None else int(librosa.note_to_midi(a.root))%12)
    for e in ev:print(*e)
    print(f"key root pc {info['root']}, sub {info['sub_hz']} Hz, gusle shifted {info['gusle_shift']} st")
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);master(mix,out);print(f'wrote {out} ({N/SR:.3f} s)')
