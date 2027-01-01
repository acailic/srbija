"""Measure edges in the rendered r17 PNGs, independently of their lock metadata.
The sample windows below are for this set of plates only. Recheck on new artwork.
"""
import json
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'engine'))
import lock


def first_edge(signal, threshold):
    hits = np.flatnonzero(signal > threshold)
    if not hits.size:
        raise ValueError('Expected landmark missing')
    return hits[0]


def measure(name, image):
    gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY).astype(float)
    if name == 'sargan':
        # Bright parapet on the left just before it passes behind the train.
        return min(440 + first_edge(gray[440:610, x:x+4].mean(1), 135)
                   for x in (560, 620, 655))
    if name == 'rakija4':
        # Outer lip of the rim above the liquid line.
        return np.median([480 + first_edge(gray[480:595, x:x+4].mean(1), 105)
                          for x in (900, 915, 930)])
    if name == 'kopaonik':
        # First colour change from blue sky to stone, across the summit.
        cols = [image[:, x:x+6].mean(1) for x in range(950, 1100, 10)]
        return 440 + min(first_edge(np.linalg.norm(c[440:650] - c[400], axis=1), 30)
                         for c in cols)
    if name == 'tesla':
        # Center of the white core, excluding the violet glow.
        return 490 + min(np.flatnonzero(gray[490:590, x:x+4].mean(1) > 225).mean()
                         for x in range(900, 1050, 20))
    # Exclude the parallel lower arch of the bridge.
    window = (.45, .548) if name == 'zezelj' else (.395, .615)
    arc = lock.detect(image[:, :, ::-1], window, (-.02, .75))
    return lock.vertex(arc)[1] * lock.H


def main():
    jobs = json.loads((ROOT / 'out/jobs-r17-veo.json').read_text())
    if len(jobs) != 14:
        sys.exit('Expected 14 video inputs')
    failed = []
    for key, job in jobs.items():
        image = cv.imread(str(ROOT / job['first']))
        if image is None or image.shape != (lock.H, lock.W, 3):
            sys.exit(f'{key}: missing or wrong dimensions')
        y = measure(key.removeprefix('r17_'), image)
        diff = y - lock.LINE * lock.H
        print(f'{key:20s} {y:6.1f} px   {y / lock.H:.4f} H   {diff:+5.1f} px')
        if not abs(diff) <= .01 * lock.H:
            failed.append(key)
    if failed:
        sys.exit(f'Review these frames: {failed}')


if __name__ == '__main__':
    main()
