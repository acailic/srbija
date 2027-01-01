"""Quiet firework sounds for the greeting, made by code from the bursts in cuts/cut_dyn16_ng27v.py and laid under the score:
a soft distant thump and a thin crackle per burst, panned to where it opens, two frames behind the light.
.venv/bin/python audio/fireworks_sfx.py [gain_db]   -> gen/audio/score_ng27v.wav (needs gen/audio/score_ng27.wav)"""
import subprocess as sp
import sys
from pathlib import Path
import numpy as np
from scipy import signal

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / 'cuts'))
import cut_dyn16_ng27v as cut

SR, FPS = 48000, 24
GAIN = float(sys.argv[1]) if len(sys.argv) > 1 else -15.      # peak of the loudest burst, dBFS
IN, OUT = R / 'gen/audio/score_ng27.wav', R / 'gen/audio/score_ng27v.wav'
music = np.frombuffer(sp.check_output(['ffmpeg', '-v', 'error', '-i', IN, '-ar', str(SR), '-ac', '2', '-f', 'f32le', '-']), '<f4').reshape(-1, 2)
n = len(music); fx = np.zeros((n + 4 * SR, 2))


def band(x, lo, hi): return signal.sosfilt(signal.butter(2, (lo, hi), 'band', fs=SR, output='sos'), x)


bursts = cut.SHOTS[14]['fireworks']['bursts']
for at, x, _, radius, _ in bursts:
    rng = np.random.default_rng(at); t = np.arange(int(1.6 * SR)) / SR
    thump = np.sin(2 * np.pi * (48 * t + 34 * .06 * (1 - np.exp(-t / .06)))) * np.exp(-t / .16)     # 82 -> 48 Hz
    body = band(rng.standard_normal(len(t)), 110, 900) * np.exp(-t / .13) * 1.6                    # what small speakers can play
    pops = np.zeros(len(t))
    for s in rng.uniform(.28, 1.25, 45): pops[int(s * SR)] = rng.uniform(.2, 1) * (1.35 - s) * rng.choice((-1, 1))
    crackle = band(np.convolve(pops, np.exp(-np.arange(300) / 45) * rng.standard_normal(300))[:len(t)], 2200, 7500) * .5
    s = (thump + body) * np.minimum(1, t / .004) + crackle
    s = signal.sosfilt(signal.butter(1, 5200, fs=SR, output='sos'), s) * (radius / .2) * (1. if at == 372 else .7)
    a = (.5 + (x - .5) * .6) * np.pi / 2; i = int((at + 2) / FPS * SR)
    fx[i:i + len(t)] += np.outer(s, (np.cos(a), np.sin(a)))
room = np.random.default_rng(7).standard_normal((int(.9 * SR), 2)) * np.exp(-np.arange(int(.9 * SR)) / SR / .22)[:, None]
wet = np.stack([signal.fftconvolve(fx[:, c], room[:, c])[:len(fx)] for c in (0, 1)], 1)             # open air over water
fx = (fx + wet * .25 * np.abs(fx).max() / np.abs(wet).max())[:n]
fade = np.clip((n - np.arange(n)) / (.7 * SR), 0, 1)[:, None]
fx *= fade * 10 ** (GAIN / 20) / np.abs(fx).max()
mix = (music + fx).astype('<f4')
sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', OUT], input=mix.tobytes(), check=True)
db = lambda v: 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9)
for a, b in ((15.5, 16), (16, 16.5), (16.5, 17), (17, 17.5), (17.5, 18)):
    q = slice(int(a * SR), int(b * SR)); print(f'{a:4}-{b:4} s  music {db(music[q]):6.1f} dB   fireworks {db(fx[q]):6.1f} dB')
print('before the first burst identical:', bool(np.abs(mix[:int(374 / 24 * SR)] - music[:int(374 / 24 * SR)]).max() < 1e-6), ' peak', round(20 * np.log10(np.abs(mix).max()), 1), 'dBFS')
