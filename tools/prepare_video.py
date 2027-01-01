"""Offline r17 preparation. Run .venv/bin/python tools/prepare_video.py at repo root.

Rebuild plates_r17, render isolated first frames and export two alternative job
lists in out/. No network or API key. The cuts share a single set of takes.
"""
import json
import sys
from pathlib import Path

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'engine'))
import render
import lock
from cut_dyn12_r17 import FRAMING

# End of unobstructed sky/wall in source pixels. Keep all geometry below
# this row rigid. Do not replicate the old band of blurred edge pixels.
HEADROOM = dict(sargan=145, studenica=155, golubac=255, rakija4=230, zezelj=204,
                kalemegdan=217, kosarka=142, tesla=228, tara=205,
                kopaonik=105, petrovaradin=180)
# Tone before the model sees the frame. Protect warm skies from the print
# shoulder and open shadows on the night exteriors.
TONE = dict(uvac=(.91, 1.), sargan=(.94, 1.), studenica=(1., .94),
            golubac=(.91, .94), rakija4=(.94, 1.), zezelj=(.86, 1.),
            kalemegdan=(.74, 1.), kosarka=(.72, 1.), tesla=(.86, 1.),
            tara=(1., .935), kopaonik=(.91, 1.), petrovaradin=(.93, .93))


# Measured on the original plates. The global detector follows the train's
# lower ledge, a mountain shoulder and a fringe of light respectively.
# Pixel coordinates and curvature are specific to the current source files.
CREST = {'sargan': (880, 284), 'kopaonik': (1011, 133), 'tesla': (1252, 314)}


def extend_top(img, head, extra):
    # Continuous monotone mapping. At the join y=head, dy/drow=1.
    t = np.arange(head + extra, dtype=np.float32) / (head + extra)
    rows = head * t * (.75 + .25 * t ** (4 * extra / head))
    top = cv.remap(img, *np.meshgrid(np.arange(img.shape[1], dtype=np.float32), rows),
                   cv.INTER_CUBIC, borderMode=cv.BORDER_REPLICATE)
    return np.vstack((top, img[head:]))


def prepare(name, scale):
    entry = render.locked(name)
    w, h = entry['size']
    img = cv.imread(str(render.path(name)))
    if img is None or img.shape != (h, w, 3):
        raise ValueError(f'{name}: check source and remeasure lock')
    arc = dict(entry['arc'])
    if name in CREST:
        x, y = CREST[name]
        u = 2*x/w - 1
        arc = dict(c=y/h + arc['s']*u*u, t=-2*arc['s']*u, s=arc['s'],
                   note='Measured crest in tools/prepare_video.py')
    if name == 'rakija4':
        # The whole foot needs 50 px of table. Widen only the outermost
        # window and wall, preserving the glass and the fruit at 1:1.
        side = 80
        img = extend_top(img.transpose(1, 0, 2), 130, side)
        img = extend_top(img[::-1], 130, side)[::-1].transpose(1, 0, 2)
        arc['t'] *= (w + 2*side) / w
        arc['s'] *= ((w + 2*side) / w)**2
        w += 2*side
    _, y = lock.vertex(arc)
    extra = max(0, int(np.ceil(render.CY * 1.006 / scale - y * h)))
    if extra:
        img = extend_top(img, HEADROOM[name], extra)
        for k in ('c', 't', 's'):
            arc[k] = (arc[k] * h + (extra if k == 'c' else 0)) / (h + extra)
    gamma, gain = TONE.get(name, (1., 1.))
    lut = np.rint(255 * gain * (np.arange(256) / 255) ** gamma).astype(np.uint8)
    key = 'plates_r17/' + name
    if not cv.imwrite(str(render.path(key)), cv.LUT(img, lut)):
        raise OSError(key)
    render.LOCK[key] = dict(arc=arc, size=[w, h + extra])


def main():
    render.load('cut_dyn12_r17')
    shots = [s for s in render.ROWS if s['kind'] == 'video']
    if any((ROOT / 'gen/video' / (s['clip'] + '.mp4')).exists() for s in shots):
        sys.exit('Existing r17 takes found. Keep their measured first frames and locks.')
    (ROOT / 'plates_r17').mkdir(exist_ok=True)
    (ROOT / 'out').mkdir(exist_ok=True)
    prompts = ROOT / 'tools/prompts'
    wan = json.loads((prompts / 'videos.json').read_text())
    veo = json.loads((prompts / 'videos_or.json').read_text())
    jobs = {}
    for sh in shots:
        name = sh['plate'].split('/')[-1]
        scale = FRAMING[name][0]
        prepare(name, scale)
        if abs(render.framing(sh)[2]['scale'] - scale) > .001:
            raise ValueError(f'{name}: aperture crops the source more than planned')
        prompt = (veo.get(name) or wan[name])['prompt']
        jobs[sh['clip']] = dict(prompt=prompt, first=sh['first'], resolution='720p')
    render.first_frames(list(jobs))
    for key, job in jobs.items():
        img = cv.imread(str(ROOT / job['first']))
        _, apex = lock.vertex(render.locked(job['first'][:-4])['arc'])
        if img is None or img.shape != (1080, 1920, 3) or abs(apex - lock.LINE) > .0001:
            raise ValueError(f'{key}: invalid frame or lock')
    for provider, template in [('veo', veo['uvac']), ('wan', wan['plain'])]:
        data = {k: dict(v, model=template['model'], duration=template['duration']) for k, v in jobs.items()}
        path = ROOT / 'out' / f'jobs-r17-{provider}.json'
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
        print(path.relative_to(ROOT), len(data), 'jobs')


if __name__ == '__main__':
    main()
