"""Check the ambiguous landmarks on finished r17 previews at 720p.
Run from the repo root with .venv/bin/python analysis/edges_r17.py.
The sample columns refer only to these takes. Use alongside arccheck.py.
"""
import importlib
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'cuts'))
import first_r17
import lock


def uvac(ref, current):
    # Track the riverbank through moving mist relative to its initial fit.
    mask = np.zeros_like(ref)
    mask[320:400, 460:820] = 255
    points = cv.goodFeaturesToTrack(ref, 200, .005, 6, mask=mask)
    dst, status, err = cv.calcOpticalFlowPyrLK(ref, current, points, None, winSize=(19, 19))
    keep = (status[:, 0] == 1) & (err[:, 0] < 10)
    matrix, inliers = cv.estimateAffinePartial2D(points[keep], dst[keep])
    if matrix is None or inliers.sum() < 50:
        raise ValueError('Uvac bank tracking lost')
    # The initial frame measured 362 px in both cuts.
    return matrix[1] @ [640, 362, 1]


def measure(name, image, ref):
    gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY).astype(float)

    def edge(lo, hi, xs, sign=1):
        cols = [gray[lo:hi, x:x+4].mean(1) for x in xs]
        return np.median([np.argmax(sign * (q[3:] - q[:-3])) + lo + 1.5 for q in cols])

    if name == 'uvac':
        return uvac(ref, gray.astype(np.uint8))
    if name == 'sargan':
        return edge(315, 395, [410, 420, 430])
    if name == 'rakija4':
        return edge(326, 382, [600, 608, 616])
    if name == 'zezelj':
        return edge(315, 394, [625, 640, 655], -1)
    if name == 'tesla':
        return np.median(gray[250:460, 590:690].argmax(0)) + 250
    if name == 'kosarka':
        return edge(325, 391, [607, 615, 623, 631, 638])
    if name == 'kopaonik':
        # Begin below the word "se", above the summit.
        cols = [image[347:415, x:x+4].mean(1) for x in range(655, 705, 4)]
        return min(347 + first_r17.first_edge(np.linalg.norm(c-c[0], axis=1), 38) for c in cols)
    windows = {'tara': ((.45, .58), (.20, .42)), 'studenica': ((.38, .60), (.40, .80))}
    limits = windows.get(name, ((.40, .60), (-.02, .61)))
    return lock.vertex(lock.detect(image[:, :, ::-1], *limits))[1] * 720


def check(n):
    cut = importlib.import_module(f'cut_dyn{n}_r17')
    cap = cv.VideoCapture(str(ROOT / f'out/Srbija-r17-{n}-720p.mp4'))
    if (cap.get(3), cap.get(4), cap.get(5), cap.get(7)) != (1280, 720, 24, cut.END):
        raise ValueError('Expected the full 720p preview')
    failed = []
    for sh in cut.schedule():
        name = sh.get('clip', 'wash').removeprefix('r17_')
        ys = []
        for k in [sh['start'], (sh['start'] + sh['end'] - 1)//2, sh['end'] - 1]:
            cap.set(cv.CAP_PROP_POS_FRAMES, k)
            ok, image = cap.read()
            if not ok:
                raise ValueError(f'Cannot read frame {k}')
            if not ys:
                ref = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
            ys.append(measure(name, image, ref))
        passed = np.all(np.abs(np.array(ys)/720 - lock.LINE) <= .01)
        print(n, name, np.round(ys, 1), 'PASS' if passed else 'CHECK', flush=True)
        if not passed:
            failed.append(name)
    cap.release()
    return failed


if __name__ == '__main__':
    sys.exit(bool(check(12) + check(16)))
