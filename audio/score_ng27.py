"""The score of the New Year greeting (cuts/cut_dyn16_ng27.py): one Lyria take, srecnadur2 (G major, frula and tambura).
The tune starts on its own first beat (1.595 s) and is played 5.3 % faster, pitch kept, so its last chord (17.915 s) lands
with "Srbija 2027" at frame 372 (15.5 s) and rings to the end. -14.8 LUFS, AAC-ready wav.
.venv/bin/python audio/score_ng27.py   -> gen/audio/score_ng27.wav, 48 kHz stereo, 18.0 s"""
import json, re, subprocess as sp
from pathlib import Path
R = Path(__file__).resolve().parents[1]
SRC, OUT = R / 'gen/audio/srecnadur2.mp3', R / 'gen/audio/score_ng27.wav'
A, CHORD, HIT, DUR = 1.595, 17.915, 372 / 24, 432 / 24
rate = (CHORD - A) / HIT
base = f'atrim=start={A},asetpts=PTS-STARTPTS,aresample=48000,atempo={rate:.6f},atrim=end={DUR},afade=t=in:d=0.004,afade=t=out:st={DUR - .7}:d=0.7:curve=qsin'
r = sp.run(['ffmpeg', '-hide_banner', '-i', SRC, '-af', base + ',loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(re.search(r'\{[^{}]*\}\s*$', r[:r.rindex('}') + 1]).group())
gain = -14.8 - float(m['input_i'])
sp.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-af', f'{base},volume={gain}dB,alimiter=limit=0.8:level=0:attack=2:release=60', '-ar', '48000', '-ac', '2', OUT], check=True)
print(f'rate {rate:.4f}, source {m["input_i"]} LUFS / {m["input_tp"]} dBTP, gain {gain:+.2f} dB -> {OUT.relative_to(R)}')
