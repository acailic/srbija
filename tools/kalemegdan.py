"""Composite the local Wan flock over the sharp locked frame, clear of Pobednik.

.venv/bin/python tools/wan_local.py gen/first/kalemegdan.png tools/prompts/kalemegdan_wan.txt gen/video/kalemegdan_wan.mp4 --width 1024 --height 576 --frames 25 --steps 16
.venv/bin/python tools/kalemegdan.py
"""
from pathlib import Path
import subprocess

import cv2 as cv
import numpy as np


def main():
    plate = cv.imread('gen/first/kalemegdan.png')
    cap = cv.VideoCapture('gen/video/kalemegdan_wan.mp4')
    ok, first = cap.read()
    if not ok or first.shape[:2] != (576, 1024) or plate.shape[:2] != (1080, 1920):
        raise ValueError('Check framing and remeasure the flock mask')
    # The blue channel separates silhouettes from the dark blue sky.
    sky = first[:300, :, 0].astype(np.float32)
    base = plate.astype(np.float32)
    dst = Path('gen/video/kalemegdan.mp4')
    tmp = dst.with_suffix('.tmp.mp4')
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-s', '1920x1080',
           '-pix_fmt', 'bgr24', '-r', '24', '-i', '-', '-c:v', 'libx264', '-crf', '12',
           '-pix_fmt', 'yuv420p', str(tmp)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for i in range(1, 25):
            ok, frame = cap.read()
            if not ok:
                raise ValueError('Incomplete Wan clip')
            if i < 3:  # skip the first two frames as the flock appears
                continue
            density = sky - frame[:300, :, 0].astype(np.float32)
            matte = np.clip((density - 10) / np.maximum(sky - 18, 42), 0, 1)
            matte *= np.clip((sky - 48) / 22, 0, 1)
            matte[283:] = 0
            # A single fixed translation for the sequence preserves wing motion.
            matte = cv.warpAffine(matte, np.float32([[1.875, 0, -194], [0, 1.875, -68]]),
                                  (1920, 1080), flags=cv.INTER_LINEAR)
            out = base * (1 - .92 * matte[..., None])
            proc.stdin.write((out + .5).astype(np.uint8).tobytes())
    cap.release()
    if proc.returncode:
        raise RuntimeError('Encoding failed')
    tmp.replace(dst)


if __name__ == '__main__':
    main()
