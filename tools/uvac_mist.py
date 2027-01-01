"""Local 720p r18 composite using the existing Uvac take. Run from repo root.
The measured banks below belong to r17_uvac only. Transport the mist through
the river channel while the two rocky headlands occlude it at different depths.
"""
from pathlib import Path
import subprocess

import cv2 as cv
import numpy as np

W, H, N = 1280, 720, 32
X, Y = np.meshgrid(np.arange(W // 2, dtype='f') * 2, np.arange(H // 2, dtype='f') * 2)


def field(rng, width, height):
    """Continuous turbulent density, sampled at different depths and scales."""
    result = np.zeros_like(X)
    for j, weight in enumerate((1, .68, .44, .27, .16, .09)):
        grid = rng.standard_normal((height << j, width << j), dtype='f')
        result += weight * cv.resize(grid, result.shape[::-1], interpolation=cv.INTER_CUBIC)
    return (result - result.mean()) / result.std()


def sample(field, x, y):
    return cv.remap(field, x * .5, y * .5, cv.INTER_LINEAR, borderMode=cv.BORDER_REFLECT)


def channel(points):
    matte = cv.fillPoly(np.zeros((H, W), 'f'), [np.int32(points)], 1)
    return cv.GaussianBlur(matte, (0, 0), 5.5)


# Keep the lit shoreline and the reflected sky visible below the near band.
NEAR = channel([(0,578),(110,516),(220,459),(338,405),(470,371),(614,350),
                (706,331),(753,348),(691,392),(567,437),(473,478),(350,570),(0,730)])
FAR = channel([(523,142),(1140,120),(1160,211),(1030,259),(850,298),
               (748,342),(670,386),(631,354),(580,295)])
RNG = np.random.default_rng(1408)
LAYERS = [(field(RNG, 11, 15), field(RNG, 8, 11), field(RNG, 6, 8))
          for _ in range(5)]


def mist(t, near):
    # x follows the river, h is height above it in projection. Shear in the
    # flow and evolving eddies let the wisps break up as they round the bend.
    if near:
        h = Y - (588 - .49 * X + .00027 * X**2)
        envelope = np.exp(-((X - 260)/390)**4)
        speed, depth, thickness = 139, .52, 41
    else:
        h = Y - (302 - .105 * (X - 600))
        envelope = np.exp(-((X - 800)/300)**4)
        speed, depth, thickness = 92, .43, 32
    density = np.zeros_like(X)
    for i, (noise, hwind, vwind) in enumerate(LAYERS):
        z = i - 2
        u = X - speed * (1 + z*.072 - .12*np.tanh(h/33)) * t
        v = 330 + 1.95 * h + z * 16
        dx = sample(hwind, u + 34*t, v - 12*t)
        dy = sample(vwind, u - 22*t, v + 21*t)
        cloud = sample(noise, u + dx*12, v + dy*14 + t*10)
        column = np.exp(-((h + dy*9 + z*5 + 3*t)/thickness)**2)
        density += column * np.maximum(0, cloud + .34)**1.45
    alpha = 1 - np.exp(-density * envelope * depth / len(LAYERS))
    return cv.resize(alpha, (W, H), interpolation=cv.INTER_LINEAR) * (NEAR if near else FAR)


def main():
    source = Path('gen/video/r17_uvac.mp4')
    target = source.with_name('r18_uvac.mp4')
    cap = cv.VideoCapture(str(source))
    if (cap.get(3), cap.get(4), cap.get(5)) != (W, H, 24):
        raise ValueError('Expected the r17 Uvac 720p take at 24 fps')
    cmd = ['ffmpeg','-y','-v','error','-f','rawvideo','-s','1280x720','-pix_fmt','bgr24',
           '-r','24','-i','-','-an','-c:v','libx264','-crf','11','-pix_fmt','yuv420p',str(target)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for k in range(N):
            ok, frame = cap.read()
            if not ok:
                raise ValueError(f'Missing frame {k}')
            # Follow the measured camera motion of the cliffs in the source.
            zoom = 1 + .00055*k
            transform = np.float32([[zoom, 0, -.30*k], [0, zoom, -.04*k]])
            picture = frame.astype('f')
            for near, light in [(False, (203, 189, 198)), (True, (190, 169, 180))]:
                a = cv.warpAffine(mist(k / 24, near), transform, (W, H))
                picture += (np.float32(light) - picture) * a[..., None]
            pipe.stdin.write(np.rint(picture).astype('uint8').tobytes())
    cap.release()
    if pipe.returncode:
        raise RuntimeError('Could not encode the mist pass')


if __name__ == '__main__':
    main()
