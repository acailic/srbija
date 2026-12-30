"""The end card's plate: the Serbian tricolour as three flat bands, 1920x1080, so the renderer treats it like any plate
(a flat, hand-locked arc: no crest, no zoom).    python3 tools/flag.py   -> plates/flag.png + lock.json entry 'flag'"""
import json, sys
from pathlib import Path
import numpy as np, cv2 as cv
ROOT = Path(__file__).resolve().parents[1]
RED, BLUE, WHITE = (198, 54, 60), (12, 64, 118), (255, 255, 255)          # RGB, the flag's law: red over blue over white, 2:3
img = np.zeros((1080, 1920, 3), np.uint8)
img[:360], img[360:720], img[720:] = RED, BLUE, WHITE
cv.imwrite(str(ROOT / 'plates' / 'flag.png'), cv.cvtColor(img, cv.COLOR_RGB2BGR))
L = json.loads((ROOT / 'lock.json').read_text())
L['flag'] = dict(arc=dict(c=.58, t=0., s=0., score=0., n=0, note='a flat card: the "crest" at 0.58 lifts the bands 81 px so the word sits whole in the blue band'), size=[1920, 1080])
(ROOT / 'lock.json').write_text(json.dumps(L, indent=1))
print('plates/flag.png + lock.json: flag (flat arc)')
