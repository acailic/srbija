"""Code shot: a Nadežda Petrović landscape gets wet on the cut ("only what naturally moves, moves": the picture itself never bends).
    .venv/bin/python tools/wash.py dl/petrovic.jpg gen/wash   ->  gen/wash/000.png ... 023.png (1920x1080) and study/wash-test.jpg
Frame 0 is the painting, framed so that a convex ridge of its hills has its apex on the 50.5 % line: lock.detect looks for the arc on
16:9 windows of the painting, a fixed-point loop sizes each window (its height follows the apex's distance from the top) and
lock.solve gives the exact affine (cover math, as the renderer's framing).  From frame 1 on, the paint below the arc gets wet:
a ragged front runs down from the ridge; behind it the colours spread (an edge-preserving blur whose radius grows with the wet
age), first gain chroma, then darken and settle; the front itself carries a darker wet edge.  Above the arc nothing moves.
Deterministic: the front's noise fields come from one seed, every frame is a closed form of t.  The frames carry the film's grade
(grade.py), so a cut shows them with graded=True.
Painting: "Kosovski božuri" (1913), Nadežda Petrović (1873-1915), public domain, Wikimedia Commons (docs/code-shots.md)."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import sys
from pathlib import Path
import numpy as np, cv2 as cv
ROOT = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import lock, grade

W, H, N = 1920, 1080, 24
LINE = lock.LINE
XV = .6                                   # where the ridge's apex sits across the frame
SIG = (3, 6, 10, 15)                      # px: how far the paint has spread at full depth, in four steps (slightly further down than across)
FRONT = 640                               # px the wet front travels below the arc over the shot (the lower half is 420-535 px tall)
LUMA = np.float32([.2126, .7152, .0722])


def ss(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def detect(img):
    """lock.detect on an RGB picture; a window with no edge to lock (all sky) returns None instead of failing."""
    try:
        return lock.detect(img)
    except IndexError:
        return None


def quality(a):
    return a['score'] * min(max(a['s'], 0) / .08, 1)                 # a strong edge that is really convex


def find_frame(p8, p):
    """Frame 0 (RGB float): the 16:9 window of painting p (p8 the same as uint8 for the detector) whose strongest convex edge has
    its apex at (XV, LINE), and that edge as lock.detect reads it on the finished frame."""
    pw = p.shape[1]; cand = {}
    for xc in (.25, .5, .75):                                       # three seeds across the painting; each converges to the arc it sees
        x0, w = xc * pw - XV * pw * .45, pw * .45
        for _ in range(8):
            w = int(np.clip(round(w), 320, pw)); h = int(round(w * 9 / 16)); x0 = int(np.clip(round(x0), 0, pw - w))
            a = detect(p8[:h, x0:x0 + w])
            if a is None:
                break
            xv, yv = lock.vertex(a)
            if abs(yv - LINE) < .02 and a['s'] > .03: cand[(x0, w)] = a   # a window whose arc already sits on the line
            w2 = yv * h / LINE * 16 / 9                             # the window that puts this apex on the line, at the same place across
            x02 = x0 + xv * w - XV * w2
            if abs(w2 - w) < 2 and abs(x02 - x0) < 2: break
            x0, w = x02, w2
    best = None
    for (x0, w), a in cand.items():
        h = int(round(w * 9 / 16))
        sol = lock.solve(a, w, h, .15, lock.vertex(a)[0])           # cover math, as the renderer's framing: the apex exactly on the line
        M = np.float32([[sol['scale'], 0, sol['off'][0]], [0, sol['scale'], sol['off'][1]]])
        f0 = cv.warpAffine(p[:h, x0:x0 + w], M, (W, H), flags=cv.INTER_LANCZOS4, borderMode=cv.BORDER_REFLECT)
        a2 = detect((np.clip(f0, 0, 1) * 255 + .5).astype(np.uint8))   # the arc as the film's detector reads the finished frame
        if a2 is not None and abs(lock.vertex(a2)[1] - LINE) <= .015 and (best is None or quality(a2) > best[0]):
            best = (quality(a2), f0, a2, dict(window=(x0, 0, w, h), scale=sol['scale']))
    if best is None: sys.exit('no convex ridge of the painting could be framed with its apex on the line')
    return best[1], best[3], best[2]


def spreads(img):
    """The dry picture plus four edge-preserving blurs: a Gaussian, reaching further down than across (paint runs), that is
    refused where it would cross a strong colour edge, so the big shapes stay while the brushwork dissolves."""
    out = [img]
    for s in SIG:
        b = cv.GaussianBlur(img, (0, 0), sigmaX=s * .8, sigmaY=s * 1.3)
        d = np.linalg.norm(b - img, axis=2)
        out.append(img + (b - img) * np.exp(-(d / .3) ** 2)[..., None])
    return out


def wet(img, L, t, D):
    """Frame at progress t.  D = (below, travel): a pixel's roughened distance below the arc (negative: above the ridge, dry) and
    the px the front must travel to reach it.  Behind the front the paint spreads, darkens and settles."""
    below, travel = D
    age = np.where(below < 0, -1e3, FRONT * t ** 1.25 - travel)        # px behind the front; negative is still dry
    m = ss(age / 28)[..., None]                                        # the soft front
    k = ss(age / 330) * (len(L) - 1)                                   # 0 .. 4: the blur radius grows with the wet age
    spread = np.zeros_like(img)
    for l, Ll in enumerate(L):
        spread += Ll * np.clip(1 - np.abs(k - l), 0, 1)[..., None]    # linear blend of the two neighbouring levels
    out = img * (1 - m) + spread * m
    g = (out @ LUMA)[..., None]
    c = np.linalg.norm(img - (img @ LUMA)[..., None], axis=2) / np.maximum(np.linalg.norm(out - g, axis=2), .02)   # spreading greys complementary strokes: the chroma is given back
    out = g + (out - g) * np.clip(c, 1, 1.6)[..., None]
    chroma = 1 + .3 * np.exp(-np.maximum(age, 0) / 120) - .04 * ss(age / 300)   # fresh wet paint is more saturated, then settles
    out = g + (out - g) * (1 + (chroma - 1) * m[..., 0])[..., None]
    dark = 1 + .08 * np.exp(-((age - 35) / 45) ** 2) - .16 * ss(age / 260) - .25 * np.exp(-(age / 16) ** 2)   # pale first, deep behind, darkest at the wet edge
    return out * (1 - (1 - dark) * m[..., 0])[..., None]


def main(src, out):
    rng = np.random.default_rng(7)
    p8 = cv.cvtColor(cv.imread(src), cv.COLOR_BGR2RGB); p = p8.astype(np.float32) / 255
    f0, info, a = find_frame(p8, p); xv, yv = lock.vertex(a)
    print(f"window x{info['window'][0]} y0 {info['window'][2]}x{info['window'][3]} of {p.shape[1]}x{p.shape[0]}, scale {info['scale']:.3f}, "
          f"ridge sag {a['s']:+.3f} score {a['score']:.3f}; apex on frame 0 ({xv:.3f}, {yv:.4f}) {'ok' if .49 <= yv <= .52 else 'OFF THE LINE'}")
    L = spreads(f0)
    def noise(sx, sy, amp):                                            # a field of cells sx by sy px, amp px high
        n = rng.normal(0, 1, (H // sy + 2, W // sx + 2)).astype(np.float32)
        return cv.resize(n, (W, H), interpolation=cv.INTER_CUBIC) * amp
    XX, YY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    u = XX / (W / 2) - 1; arc = (a['c'] + a['t'] * u + a['s'] * u * u) * H
    lab = cv.cvtColor(np.ascontiguousarray(f0), cv.COLOR_RGB2Lab)
    pig = np.clip((1 - lab[..., 0] / 100) * .7 + np.hypot(lab[..., 1], lab[..., 2]) / 130, 0, 1)   # how richly an area is painted
    dist = YY - arc                                                    # px below the ridge
    below = dist + (noise(96, 24, 42) + noise(18, 18, 11) + noise(5, 5, 3)) * (.35 + .65 * ss(dist / 150))   # the ragged front: fingers run down; slight at the ridge, full further down
    D = (below, below * (1 + .5 * (1 - pig)))                          # the water runs fastest through richly painted ground
    out.mkdir(parents=True, exist_ok=True)
    for j in range(N):
        img = grade.grade(f0 if j == 0 else wet(f0, L, j / (N - 1), D), soften=False)   # graded here, as the reference's wash was: the cut says graded=True
        cv.imwrite(str(out / f'{j:03d}.png'), cv.cvtColor((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8), cv.COLOR_RGB2BGR))
    tiles = []
    for j in (0, 4, 8, 12, 18, 23):
        t = cv.resize(cv.imread(str(out / f'{j:03d}.png')), (480, 270), interpolation=cv.INTER_AREA); y = round(LINE * 270)
        cv.line(t, (0, y), (479, y), (0, 255, 255), 1); cv.putText(t, f'{j:02d}', (6, 20), cv.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 2)
        tiles.append(t)
    sheet = out.parent / f'{out.name}-test.jpg'
    cv.imwrite(str(sheet), np.hstack(tiles), [cv.IMWRITE_JPEG_QUALITY, 88])
    a0 = detect(cv.cvtColor(cv.imread(str(out / '000.png')), cv.COLOR_BGR2RGB)); y0 = lock.vertex(a0)[1]
    print(f'wrote {N} frames to {out} and {sheet}; lock.detect on the written frame 0: apex y {y0:.4f} ({y0 * H:.1f} px), '
          f"{'on the line' if .49 <= y0 <= .52 else 'OFF THE LINE'}")


if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit('usage: python3 tools/wash.py <painting.jpg> <out dir>   (paths relative to the repo root, e.g. dl/petrovic.jpg gen/wash)')
    main(sys.argv[1], Path(sys.argv[2]))
