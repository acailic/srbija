"""Local 720p r20 composite: mist drifting over the Tara rock face, on the existing r17 take. Run from repo root.
The Veo takes of Tara hold still. The bank below belongs to r17_tara only. The crest, the pines and the sky stay
clear, so the arc and the word above it are untouched. Turbulence and sampling come from tools/uvac_mist.py.
"""
from pathlib import Path
import subprocess

import cv2 as cv
import numpy as np

from uvac_mist import H, LAYERS, N, W, X, Y, sample

# The rock face, 45 px or more under the measured crest line.
FACE = cv.fillPoly(np.zeros((H, W), 'f'), [np.int32([
    (0, 660), (130, 570), (300, 505), (450, 450), (590, 425), (740, 450), (900, 505),
    (1050, 570), (1180, 625), (1280, 670), (1280, 720), (0, 720)])], 1)
FACE = cv.GaussianBlur(FACE, (0, 0), 14)


def bank(t, centre, tilt, thickness, speed, depth, seed):
    """One layer of mist; centre is its height at x=640, tilt its slope, speed in px/s."""
    h = Y - (centre + tilt * (X - 640))
    density = np.zeros_like(X)
    for i, (noise, hwind, vwind) in enumerate(LAYERS):
        z = i - 2
        u = X - speed * (1 + z * .08 - .12 * np.tanh(h / 40)) * t + seed
        v = 330 + 1.7 * h + z * 16
        dx = sample(hwind, u + 34 * t, v - 12 * t)
        dy = sample(vwind, u - 22 * t, v + 21 * t)
        cloud = sample(noise, u + dx * 14, v + dy * 16 + t * 10)
        column = np.exp(-((h + dy * 12 + z * 6) / thickness) ** 2)
        density += column * np.maximum(0, cloud + .30) ** 1.45
    alpha = 1 - np.exp(-density * depth / len(LAYERS))
    return cv.resize(alpha, (W, H), interpolation=cv.INTER_LINEAR) * FACE


def main():
    source = Path('gen/video/r17_tara.mp4')
    target = source.with_name('r20_tara.mp4')
    cap = cv.VideoCapture(str(source))
    if (cap.get(3), cap.get(4), cap.get(5)) != (W, H, 24):
        raise ValueError('Expected the r17 Tara 720p take at 24 fps')
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-s', '1280x720', '-pix_fmt', 'bgr24',
           '-r', '24', '-i', '-', '-an', '-c:v', 'libx264', '-crf', '11', '-pix_fmt', 'yuv420p', str(target)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for k in range(N):
            ok, frame = cap.read()
            if not ok:
                raise ValueError(f'Missing frame {k}')
            t = k / 24
            picture = frame.astype('f')
            for args, light in [((535, .05, 46, 150, .62, 0), (196, 205, 218)),
                                ((640, -.04, 58, 215, .85, 310), (205, 214, 228))]:
                a = bank(t, *args)
                picture += (np.float32(light) - picture) * a[..., None]
            pipe.stdin.write(np.rint(picture).astype('uint8').tobytes())
    cap.release()
    if pipe.returncode:
        raise RuntimeError('Could not encode the mist pass')


if __name__ == '__main__':
    main()
