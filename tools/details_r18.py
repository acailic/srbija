"""Reframe two local r18 subjects at 720p. Preserve the dome and rampart crests."""
from pathlib import Path

import cv2 as cv
import numpy as np

SIZE = (1280, 720)
Y = .505 * SIZE[1]


def frame(image, x, y, scale):
    matrix = np.float32([[scale, 0, 640 - x*scale], [0, scale, Y - y*scale]])
    return cv.warpAffine(image, matrix, SIZE, flags=cv.INTER_LANCZOS4)


def save(name, k, image):
    folder = Path('gen/retimed') / name
    folder.mkdir(exist_ok=True)
    if not cv.imwrite(str(folder / f'{k:03d}.png'), image):
        raise OSError(name)


def church():
    # Centre the painted cupola. The original framing showed only the top of
    # the landscape, above the church. Leave the entire building and flowers.
    src = cv.imread('dl/petrovic.jpg')
    if src.shape[:2] != (2565, 3261):
        raise ValueError('Remeasure the original painting')
    for k in range(26):
        t = k / 25
        save('r18_bozuri', k, frame(src, 1835, 940, 1280 / (2700 - 320*t)))


def fortress():
    # Use the full-resolution original for the column. Keep the small flock
    # from the local take in the sky to the right of the bronze figure.
    source = cv.imread('plates/kalemegdan.png')
    if source.shape[:2] != (1125, 2000):
        raise ValueError('Remeasure the rampart')
    source = cv.LUT(source, np.rint(255*(np.arange(256)/255)**.73).astype('uint8'))
    cap = cv.VideoCapture('gen/video/kalemegdan_wan.mp4')
    ok, first = cap.read()
    if not ok or first.shape[:2] != (576, 1024):
        raise ValueError('Missing local Wan flock')
    sky = first[:283, :, 0].astype('f')
    for i in range(1, 25):
        ok, img = cap.read()
        if not ok:
            raise ValueError('Incomplete local take')
        if i < 3:
            continue
        k = i - 3
        base = frame(source, 1009, 431, 1.49 + .102*k/21)
        density = sky - img[:283, :, 0].astype('f')
        alpha = np.clip((density - 12) / np.maximum(sky - 18, 42), 0, 1)
        alpha *= np.clip((sky - 48) / 22, 0, 1)
        matrix = np.float32([[.95, 0, 620], [0, .95, -12]])
        matte = cv.warpAffine(alpha, matrix, SIZE)
        save('r18_pobednik', k, np.rint(base*(1 - .85*matte[..., None])).astype('uint8'))
    cap.release()


if __name__ == '__main__':
    church()
    fortress()
