"""docs/preview.gif from a finished film: 480 px, 12 fps, silent, one palette for the whole film (a palette per frame doubles
the size). The palette keeps slots for the flag and the red sparks: they cover too few pixels to earn a colour on their own.
.venv/bin/python tools/preview_gif.py out/<film>.mp4 [docs/preview.gif]"""
import subprocess as sp
import sys
import tempfile
from pathlib import Path
import cv2 as cv
import numpy as np

src, out = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'docs/preview.gif'
BASE = 'fps=12,scale=480:-1:flags=lanczos,hqdn3d=3:3:6:6'
KEEP = 16
raw = sp.check_output(['ffmpeg', '-v', 'error', '-i', src, '-vf', BASE, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'])
px = np.frombuffer(raw, np.uint8).reshape(-1, 480 * 270, 3)[-48:].reshape(-1, 3)          # the last 4 s: the flag, the sparks
b, g, r = px.astype(int).T
red = px[(r > 120) & (r > 2.2 * g) & (r > 1.8 * b)].astype(np.float32)
with tempfile.TemporaryDirectory() as d:
    pal = f'{d}/p.png'
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', f'{BASE},palettegen=max_colors={(160 if len(red) >= KEEP else 176)}:stats_mode=full', '-frames:v', '1', pal], check=True)
    p = cv.imread(pal, cv.IMREAD_UNCHANGED)
    if len(red) >= KEEP:
        _, _, c = cv.kmeans(red, KEEP, None, (3, 30, .5), 2, cv.KMEANS_PP_CENTERS)
        p.reshape(-1, 4)[200:200 + KEEP] = np.c_[c, np.full(KEEP, 255)].round().astype(np.uint8)     # past the 160 in use
        cv.imwrite(pal, p)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-i', pal, '-lavfi', f'{BASE}[v];[v][1:v]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle', out], check=True)
print(f'{out}: {Path(out).stat().st_size / 1e6:.1f} MB, {len(red)} red pixels kept in {KEEP} slots')
