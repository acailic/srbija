"""Procedural code animation for the still shots of "Srbija" (1920x1080, 24 fps, hard cuts).

apply_fx(img_bgr, name, t, seed) returns a NEW uint8 BGR frame with one gentle effect layered on the
photograph, the way the "China" film (zahT3) drew its gong ripples, ink stroke, light trails, sparks,
embers, steam and thermal drift in code.  Everything is a closed-form function of the shot progress
t in [0, 1] (0 on the first frame, ~1 on the last): no state is kept between calls and all randomness
comes from np.random.default_rng(seed), so any frame renders independently and identically.

    water   shot 1   Uvac meanders        thin cyan-white light-trails running along the river curves
    gold    shot 4   Saint Sava dome      a warm light sweep crossing the dome, slow floating dust motes
    steam   shot 6   Saragan locomotive   soft wisps rising from the chimney
    embers  shot 7   Golubac fortress     sparks drifting up, a faint warm glow along the bottom edge
    mist    shot 9   Fruska Gora          wide, soft fog bands crossing the middle of the frame
    ink     shot 13  Subotica synagogue   an indigo ink stroke drawing itself above the arc
    forge   the blacksmith's forge (plate kovac): two waves of sparks from the fire, a port of the reference's tiehua sparks

Unknown names return the input unchanged.  Every effect is an additive/screen/multiply blend with soft
Gaussian falloffs, kept faint enough that the arc (apex at 50.5 % of the height) stays readable.
The forge is the one effect that reads the picture it is given, on every frame: the arc (lock.detect) is a keep-out line, and
the sparks start at the fire, the brightest warm blob below that line."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import sys
from functools import lru_cache
from pathlib import Path
import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lock                                                 # the film's arc detector: above the arc nothing is drawn

TAU = 2 * np.pi
GOLD = np.float32([60, 170, 255]) / 255            # BGR
INK = np.float32([.22, .11, .07])                  # BGR: deep indigo-black
STEAM = np.float32([.92, .96, 1.])                 # BGR: warm white
EMBER_COLS = (np.float32([.15, .12, .75]), np.float32([.25, .5, 1.]), np.float32([.6, .85, 1.]))   # red, orange, yellow-hot
FORGE_COLS = (np.float32([.05, .22, .95]), np.float32([.16, .55, 1.]), np.float32([.55, .86, 1.]))  # BGR: red-hot, orange, yellow-white, by temperature
FORGE_FRAMES = 24          # the spark physics is counted in frames of a 24-frame shot; a shorter shot plays it proportionally faster
FORGE_ANCHOR = None        # (x, y) as fractions of the frame where the sparks start; None = found in the picture (see _forge_geometry)
FORGE_WINDOW = ((.49, .52), (.15, .4))   # lock.detect's window on a framed frame: a convex edge with its apex on the line, +- 0.015 H


@lru_cache(None)
def _grid(H, W):
    return np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))


def _screen(img, lay, alpha=1.0):
    """Photographic screen, 1 - (1 - img)(1 - lay).  `lay` is (H, W) or (H, W, 3) in [0, 1]."""
    l = np.clip(lay * np.float32(alpha), 0, 1)
    return 1 - (1 - img) * (1 - l if l.ndim == 3 else l[..., None])


def _add(img, lay, alpha=1.0):
    """Additive light (sparks, glows)."""
    return img + (lay if lay.ndim == 3 else lay[..., None]) * np.float32(alpha)


def _soft_blob(buf, x, y, sx, sy, amp, ang=0.0):
    """Add a tilted elliptical Gaussian (sigmas sx, sy in px) to a single-channel float buffer."""
    c, s = np.cos(ang), np.sin(ang)
    r = int(3 * max(sx, sy)) + 2
    cx0, cy0 = max(0, int(x) - r), max(0, int(y) - r)
    cx1, cy1 = min(buf.shape[1], int(x) + r + 1), min(buf.shape[0], int(y) + r + 1)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    u = np.arange(cx0, cx1, dtype=np.float32) - x
    v = np.arange(cy0, cy1, dtype=np.float32) - y
    a = c * u[None, :] + s * v[:, None]
    b = -s * u[None, :] + c * v[:, None]
    buf[cy0:cy1, cx0:cx1] += (amp * np.exp(-(a * a / (2 * sx * sx) + b * b / (2 * sy * sy)))).astype(np.float32)


def _fx_water(img, t, seed):
    """Thin light-trails running along sum-of-sine meander curves in the lower 40 % of the frame."""
    H, W = img.shape[:2]
    rng = np.random.default_rng(seed)
    XX, _ = _grid(H, W)
    xs = np.arange(0, W + 4, 4, dtype=np.float32)
    lay = np.zeros((H, W), np.float32)
    for _ in range(int(rng.integers(5, 8))):
        yc = H * rng.uniform(.64, .97)
        a1, a2 = rng.uniform(18, 48), rng.uniform(6, 18)
        f1, f2 = rng.uniform(.6, 1.2), rng.uniform(1.4, 2.6)
        p1, p2 = rng.uniform(0, TAU, 2)
        curve = lambda x: yc + a1 * np.sin(TAU * f1 * x / W + p1) + a2 * np.sin(TAU * f2 * x / W + p2)
        ys = curve(xs)
        x0, v, tail = W * rng.uniform(-.25, .75), W * rng.uniform(.22, .5), W * rng.uniform(.22, .42)
        head = x0 + v * t
        m = (xs <= min(head, W)) & (xs >= head - tail)
        if m.sum() < 2:
            continue
        seg = np.zeros((H, W), np.uint8)
        cv2.polylines(seg, [np.stack([xs[m] * 4, ys[m] * 4], 1).astype(np.int32)], False, 255, 2, cv2.LINE_AA, shift=2)
        fall = np.clip((head - XX) / tail, 0, 1) ** .7           # 1 at the head, fading to nothing at the tail's end
        lay += seg.astype(np.float32) / 255 * fall
        if 0 <= head <= W:
            _soft_blob(lay, head, float(curve(head)), 5, 5, .9)   # the bright head
    soft = cv2.GaussianBlur(lay, (0, 0), 1.1) * 1.3 + cv2.GaussianBlur(lay, (0, 0), 6) * .55
    return _screen(img, soft[..., None] * np.float32([1, .95, .86]), .85)


def _fx_gold(img, t, seed):
    """A warm light sweep crossing the dome band from left to right, with a few floating dust motes."""
    H, W = img.shape[:2]
    XX, YY = _grid(H, W)
    rng = np.random.default_rng(seed)
    xc = W * (-.4 + 1.8 * t)                                     # enters from off-frame left, leaves right
    sweep = np.exp(-((XX + .25 * (YY - H * .27) - xc) / (W * .15)) ** 2 / 2) * np.exp(-((YY - H * .27) / (H * .17)) ** 2 / 2)
    out = _screen(img, sweep[..., None] * GOLD, .5)
    n = int(rng.integers(8, 13))
    x0 = rng.uniform(.08, .92, n) * W
    y0 = rng.uniform(.1, .44, n) * H
    ph = rng.uniform(0, TAU, (3, n))
    dr, tw = rng.uniform(12, 28, n), rng.uniform(1.5, 4, n)
    motes = np.zeros((H, W), np.float32)
    for i in range(n):
        x = x0[i] + dr[i] * np.sin(TAU * .7 * t + ph[0, i])
        y = y0[i] - 20 * t + 6 * np.cos(TAU * .5 * t + ph[1, i])
        lit = .3 + .7 * np.exp(-abs(x - xc) / (W * .25))          # motes catch the light as the sweep passes
        _soft_blob(motes, x, y, 3., 3., .5 * lit * (.55 + .45 * np.sin(TAU * tw[i] * t + ph[2, i])))
    return _add(out, motes[..., None] * np.float32([1, .95, .85]))


def _fx_steam(img, t, seed):
    """Soft wisps rising ~120 px from the chimney (x 45-55 %, y 55-65 %), each on its own life cycle."""
    H, W = img.shape[:2]
    rng = np.random.default_rng(seed)
    n = int(rng.integers(10, 15))
    x0, y0 = W * rng.uniform(.45, .55, n), H * rng.uniform(.55, .65, n)
    per, ph = rng.uniform(.7, 1.3, n), rng.uniform(0, 1, n)
    vx, rise = rng.uniform(-40, 50, n), rng.uniform(95, 150, n)
    s_l, s_w = rng.uniform(28, 46, n), rng.uniform(14, 24, n)
    amp, p2 = rng.uniform(.2, .36, n), rng.uniform(0, TAU, n)
    lay = np.zeros((H, W), np.float32)
    for i in range(n):
        u = (t / per[i] + ph[i]) % 1.                            # fraction of this wisp's life
        x = x0[i] + vx[i] * u * per[i] + 10 * np.sin(TAU * 1.3 * u + p2[i])
        y = y0[i] - rise[i] * u
        g = 1 + 1.2 * u                                           # the puff widens as it climbs
        ang = np.arctan2(-rise[i], vx[i]) + .2 * np.sin(TAU * u + p2[i])
        _soft_blob(lay, x, y, s_l[i] * g, s_w[i] * g, amp[i] * np.sin(np.pi * u) ** .8, ang)
    return _screen(img, cv2.GaussianBlur(lay, (0, 0), 6)[..., None] * STEAM, .55)


def _fx_embers(img, t, seed):
    """Small sparks rising from the lower third, orange to red as they age, flickering; warm glow at the bottom."""
    H, W = img.shape[:2]
    _, YY = _grid(H, W)
    rng = np.random.default_rng(seed)
    n = int(rng.integers(40, 61))
    x0, y0 = rng.uniform(.03, .97, n) * W, rng.uniform(.72, 1., n) * H
    per, ph = rng.uniform(.7, 1.3, n), rng.uniform(0, 1, n)
    rise, vx = rng.uniform(.22, .5, n) * H, rng.uniform(-50, 50, n)
    wob, wf, p2 = rng.uniform(5, 16, n), rng.uniform(1., 3., n), rng.uniform(0, TAU, n)
    fl_f, p3 = rng.uniform(1.5, 5., n), rng.uniform(0, TAU, n)       # cycles per shot; stays well under Nyquist on a 16-frame shot
    amp, size = rng.uniform(.6, 1.1, n), rng.uniform(1.4, 2.4, n)
    layers = [np.zeros((H, W), np.float32) for _ in EMBER_COLS]
    for i in range(n):
        u = (t / per[i] + ph[i]) % 1.
        x = x0[i] + vx[i] * u * per[i] + wob[i] * np.sin(TAU * wf[i] * u + p2[i])
        y = y0[i] - rise[i] * u + .4 * wob[i] * np.cos(TAU * wf[i] * u + p2[i])
        flick = .55 + .45 * np.sin(TAU * fl_f[i] * t + p3[i])
        _soft_blob(layers[min(2, int(u / .35))], x, y, size[i], size[i], amp[i] * np.sin(np.pi * u) ** .5 * flick)
    lay = sum(L[..., None] * c for L, c in zip(layers, EMBER_COLS))
    out = _add(_add(img, lay), cv2.GaussianBlur(lay, (0, 0), 4), .5)
    out = _add(out, cv2.GaussianBlur(lay, (0, 0), 14), .25)
    glow = np.exp(-(H - YY) / 55)[..., None] * np.float32([.5, .32, .12])
    return _add(out, glow, .12 + .04 * np.sin(TAU * 1.5 * t + 1.))


def _fx_mist(img, t, seed):
    """Four to six wide fog bands (y 45-65 %): heavily blurred noise fields drifting sideways at different speeds."""
    H, W = img.shape[:2]
    _, YY = _grid(H, W)
    rng = np.random.default_rng(seed)
    lay = np.zeros((H, W), np.float32)
    S, M = 6, 160                                                 # noise at 1/S resolution, M px of margin
    for _ in range(int(rng.integers(4, 7))):
        yc, th = H * rng.uniform(.47, .63), rng.uniform(28, 62)
        amp, v, p = rng.uniform(.12, .18), rng.uniform(-120, 120), rng.uniform(0, TAU)
        nz = rng.normal(0, 1, (H // S + 2, W // S + 2 * M // S)).astype(np.float32)
        nz = cv2.resize(cv2.GaussianBlur(nz, (0, 0), 40 / S, sigmaY=14 / S), (W + 2 * M, H + 2 * S), interpolation=cv2.INTER_CUBIC)[:H]   # streaky, wind-blown
        off = int(round(M + v * t))
        nz = nz[:, off:off + W]
        nz /= nz.std() + 1e-6
        env = np.exp(-((YY - yc - 8 * np.sin(TAU * t + p)) / th) ** 2 / 2)
        lay += env * np.clip(.35 + .6 * nz, 0, 1) * amp * (1 + .15 * np.sin(TAU * t + p))
    lay = .28 * (1 - np.exp(-lay / .28))                          # soft cap so the arc keeps its contrast
    return _screen(img, lay[..., None] * np.float32([1, .98, .94]))


def _fx_ink(img, t, seed):
    """An indigo ink-wash stroke along a gentle curve (y 37-43 %) that draws itself left to right."""
    H, W = img.shape[:2]
    XX, _ = _grid(H, W)
    rng = np.random.default_rng(seed)
    yc = H * rng.uniform(.37, .43)
    a1, a2 = H * rng.uniform(.02, .035), H * rng.uniform(.005, .012)
    f1, f2 = rng.uniform(.6, 1., 2)
    p1, p2 = rng.uniform(0, TAU, 2)
    T = W * rng.uniform(.011, .017)
    xs = np.arange(0, W + 4, 4, dtype=np.float32)
    ys = yc + a1 * np.sin(TAU * f1 * xs / W + p1) + a2 * np.sin(TAU * f2 * xs / W + p2)
    head = -T + (W + 2 * T) * (1 - (1 - t) ** 1.7)                # ease-out: the brush starts fast, then settles
    n = int(np.searchsorted(xs, head))
    if n < 2:
        return img
    width = lambda s: T * (.4 + .6 * np.sin(np.pi * s) ** .6) * (.85 + .15 * np.sin(TAU * 5.3 * s + p1))   # pressure
    mask = np.zeros((H, W), np.uint8)
    for k in range(n - 1):
        w = max(1, round(width(xs[k] / W)))
        cv2.line(mask, (int(xs[k] * 4), int(ys[k] * 4)), (int(xs[k + 1] * 4), int(ys[k + 1] * 4)), 255, w, cv2.LINE_AA, shift=2)
    hx = min(head, W)
    cv2.circle(mask, (int(hx * 4), int(np.interp(hx, xs, ys) * 4)), int(width(hx / W) * 4 * .62), 255, -1, cv2.LINE_AA, shift=2)   # wet tip
    M = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 6)
    inner = cv2.GaussianBlur(np.clip((M - .55) * 2.5, 0, 1), (0, 0), 5)
    edge = np.clip(M - inner, 0, 1) * (.45 + .55 * np.exp(-np.abs(XX - head) / (W * .08)))   # darkest at the still-wet tip
    g = cv2.resize(rng.normal(0, 1, (H // 16 + 1, W // 16 + 1)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    g = cv2.GaussianBlur(g, (0, 0), 2)
    grain = np.clip(1 + .18 * g / (g.std() + 1e-6), .6, 1.15)      # uneven paper take-up
    a = np.clip((.42 * M + .16 * edge) * grain, 0, .65)
    return img * (1 - a[..., None] * (1 - INK))


# ---- forge: sparks from the fire, a port of the reference's sparks / spark_pos / fx_tiehua (china-v5-claude/v5b.py), MIT, zahT3
def _forge_geometry(img):
    """(keep-out mask, anchor x, anchor y) of this frame, a pure function of the picture.  The arc: lock.detect on the frame itself,
    through FORGE_WINDOW, which admits only a convex edge whose apex is on the line (every shot is framed that way), as a mask that is
    0 above it; without such an edge the line itself is the ceiling, which lies above the true arc everywhere.  The anchor: the
    centroid of the brightest blob of a blurred, orange-weighted luminance over the lower 60 % of the frame below the arc, i.e. the
    fire; FORGE_ANCHOR overrides it."""
    H, W = img.shape[:2]
    xs = np.arange(W, dtype=np.float32); u = xs / (W / 2) - 1
    arc = np.full(W, lock.LINE * H, np.float32)
    try:
        a = lock.detect(np.ascontiguousarray(img[..., ::-1] * 255 + .5).astype(np.uint8), *FORGE_WINDOW)
        if abs(lock.vertex(a)[1] - lock.LINE) <= .015 and a['s'] > 0:
            arc = ((a['c'] + a['t'] * u + a['s'] * u * u) * H).astype(np.float32)
    except IndexError:                                                               # no edge to lock: the line itself
        pass
    mask = ((np.arange(H, dtype=np.float32)[:, None] >= arc[None, :]) * 255).astype(np.uint8)
    if FORGE_ANCHOR:
        return mask, FORGE_ANCHOR[0] * W, FORGE_ANCHOR[1] * H
    s = 4                                                                           # the search runs at a quarter resolution
    sm = cv2.resize(img, (W // s, H // s), interpolation=cv2.INTER_AREA)
    b, g, r = sm[..., 0], sm[..., 1], sm[..., 2]
    warm = cv2.GaussianBlur(np.clip(r - b, 0, 1) * (.2126 * r + .7152 * g + .0722 * b), (0, 0), 9)   # a blob of fire, not a point
    roof = np.maximum(.4 * H, np.interp(np.arange(W // s) * s, xs, arc)) / s          # rows above the lower 60 % and above the arc
    warm[np.arange(H // s, dtype=np.float32)[:, None] < roof[None, :]] = 0
    w2 = np.clip(warm - .5 * warm.max(), 0, None) ** 2                                    # the brightest blob, weighted towards its centre
    wsum = float(w2.sum())
    if wsum > 0:                                                                    # its centroid: a smooth function of the picture, so it drifts with a push
        ax, ay = (w2 * np.arange(W // s, dtype=np.float32)).sum() / wsum, (w2 * np.arange(H // s, dtype=np.float32)[:, None]).sum() / wsum
    else:
        ax, ay = np.unravel_index(int(np.argmax(warm)), warm.shape)[::-1]
    return mask, float(ax * s + s / 2), float(ay * s + s / 2)


@lru_cache(None)
def _sparks(seed):
    """Two waves, 1800 sparks at the cut and 800 at frame 9.6, kept as one set of arrays: each spark's departure time (within 2.4
    frames of its wave), offset from the anchor, direction normal about the vertical (sigma .55 rad), speed of 40-170 px/frame (the
    second wave x .8, wide angles a little faster), life of 7-17 frames, heat and width.  Seeded: the same for every frame."""
    rng = np.random.default_rng(seed)
    waves = []
    for t0, n, spd in ((0., 1800, 1.), (9.6, 800, .8)):
        ang = np.clip(rng.normal(0, .55, n), -1.4, 1.4)
        waves.append((t0 + rng.uniform(0, 2.4, n) ** 1.5, ang, rng.uniform(40, 170, n) * spd * (1 + .25 * np.abs(ang))))
    b, ang, sp = (np.concatenate(k) for k in zip(*waves))
    return dict(b=b, dx=rng.normal(0, 6, len(b)), dy=rng.normal(0, 4, len(b)), vx=np.sin(ang) * sp, vy=-np.cos(ang) * sp,
                life=rng.uniform(7, 17, len(b)), heat=rng.uniform(.75, 1., len(b)), w=rng.uniform(.5, 1., len(b)))


def _spark_pos(s, t, ax, ay):
    """Closed form in t: the sparks' position t frames after their wave began, from the anchor (ax, ay), with drag (0.87 of the
    speed kept per frame) and gravity (3.2 t^2 px).  tt is each spark's age, 0 before it departs."""
    tt = np.maximum(t - s['b'], 0.); dr = (1 - .87 ** tt) / (1 - .87)
    return ax + s['dx'] + s['vx'] * dr, ay + s['dy'] + s['vy'] * dr + 3.2 * tt * tt, tt


def _fx_forge(img, t, seed):
    """Sparks from the fire: each a short anti-aliased segment drawn at three sub-times (motion blur), coloured in three steps by its
    temperature as it ages, dimming with its life and with distance from the fire; two Gaussian glows; a flare at the anchor when a
    wave erupts.  Nothing is drawn above the arc."""
    H, W = img.shape[:2]
    mask, ax, ay = _forge_geometry(img)
    f = t * FORGE_FRAMES
    s = _sparks(int(seed))
    layers = [np.zeros((H, W), np.uint8) for _ in FORGE_COLS]
    for sub in (-.25, 0., .25):
        x1, y1, tt = _spark_pos(s, f + sub, ax, ay); x0, y0, _ = _spark_pos(s, f + sub - .5, ax, ay)
        fade = np.clip(1 - tt / s['life'], 0, 1) ** .7
        band = np.digitize(s['heat'] * np.clip(1 - tt / (s['life'] * .9), 0, 1), (.35, .7))   # yellow-white, orange, red-hot by temperature
        v = 120 * fade * s['w'] * np.clip(np.hypot(x1 - ax, y1 - ay) / 160, .35, 1)
        idx = np.nonzero((tt > 0) & (tt < s['life']) & (v >= 6))[0]
        X0, Y0, X1, Y1 = ((k[idx] * 4).astype(int).tolist() for k in (x0, y0, x1, y1))
        V, B = v[idx].astype(int).tolist(), band[idx].tolist()
        for k in range(len(idx)):
            cv2.line(layers[B[k]], (X0[k], Y0[k]), (X1[k], Y1[k]), V[k], 1, cv2.LINE_AA, shift=2)
    m = mask.astype(np.float32) * np.float32(1 / 255)
    light = np.tensordot(np.stack(layers).astype(np.float32) * np.float32(1.6 / 255) * m, np.stack(FORGE_COLS), axes=([0], [0]))   # nothing above the arc
    burst = np.exp(-max(f, 0) / 5.) + .55 * np.exp(-max(f - 9.6, 0) / 4.) * (f > 9.6)   # the fire flares when a wave erupts
    flare = np.zeros((H, W), np.float32)
    _soft_blob(flare, ax, ay - 10, 60, 60, .18 * burst + .05); _soft_blob(flare, ax, ay - 12, 8, 8, .35 * burst + .06)
    q = (W // 4, H // 4)                                                      # the wide glow is blurred at a quarter resolution: sigma 6 there is 24 px here
    wide = cv2.resize(cv2.GaussianBlur(cv2.resize(light, q, interpolation=cv2.INTER_AREA), (0, 0), 6), (W, H), interpolation=cv2.INTER_LINEAR)
    return _add(_add(img, light) + (flare * m)[..., None] * np.float32([.12, .45, 1.]), cv2.GaussianBlur(light, (0, 0), 5) * .65 + wide * .45)


_FX = dict(water=_fx_water, gold=_fx_gold, steam=_fx_steam, embers=_fx_embers, mist=_fx_mist, ink=_fx_ink, forge=_fx_forge)


def apply_fx(img_bgr: np.ndarray, name: str, t: float, seed: int = 0) -> np.ndarray:
    """Return a new uint8 BGR frame: `img_bgr` with effect `name` at shot progress `t` in [0, 1].  Never modifies `img_bgr`."""
    fn = _FX.get(name) if isinstance(name, str) else None
    if fn is None:
        return img_bgr.copy()
    img = img_bgr.astype(np.float32) * np.float32(1 / 255)
    out = fn(img, float(np.clip(t, 0, 1)), int(seed))
    return (np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)


if __name__ == '__main__':
    #   python3 engine/render_fx.py [plate] [wash dir]   ->  study/fx2-test.jpg
    # The plate (plates/<name>.png) framed and graded as the renderer's first frame would show it, from lock.json or, without an
    # entry, a search window for a round arch; the forge at t = .1 / .5 / .9 with its cost per frame, then the wash frames.
    import json, time
    import render
    name, wash = (sys.argv[1:3] + ['kovac', 'gen/wash'])[:2]
    render.LOCK = json.loads(Path('lock.json').read_text()) if Path('lock.json').exists() else {}
    if name not in render.LOCK:
        im = cv2.imread(f'plates/{name}.png'); ph, pw = im.shape[:2]
        render.LOCK[name] = dict(arc=lock.detect(np.ascontiguousarray(im[..., ::-1]), (.25, .45), (.3, .6)), size=(pw, ph))
    render.ROWS = [dict(shot=1, start=0, end=24, frames=24, kind='code', plate=name, fx='forge', zoom=(1, 1), drift=(0, 0), punch=0, at=(.5, .505))]
    base = cv2.cvtColor(render.grade.to8(render.picture(0, 0, 0.)), cv2.COLOR_RGB2BGR)
    _, ax, ay = _forge_geometry(base.astype(np.float32) * np.float32(1 / 255))
    tiles = []
    for t in (.1, .5, .9):
        t0 = time.perf_counter(); f = apply_fx(base, 'forge', t); ms = 1000 * (time.perf_counter() - t0)
        tile = cv2.resize(f, (960, 540), interpolation=cv2.INTER_AREA); y = round(lock.LINE * 540)
        cv2.line(tile, (0, y), (959, y), (0, 255, 255), 1); cv2.putText(tile, f'forge t={t}  {ms:.0f} ms', (8, 26), cv2.FONT_HERSHEY_SIMPLEX, .8, (255, 255, 255), 2)
        tiles.append(tile)
    rows = [np.hstack(tiles)]; fs = sorted(Path(wash).glob('*.png')); wt = []
    for j in (0, 4, 8, 12, 18, 23):
        tile = cv2.resize(cv2.imread(str(fs[j])), (480, 270), interpolation=cv2.INTER_AREA) if j < len(fs) else np.zeros((270, 480, 3), np.uint8)
        cv2.line(tile, (0, round(lock.LINE * 270)), (479, round(lock.LINE * 270)), (0, 255, 255), 1)
        cv2.putText(tile, f'wash {j:02d}', (6, 20), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 2); wt.append(tile)
    rows.append(np.hstack(wt))
    cv2.imwrite('study/fx2-test.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(f'study/fx2-test.jpg: forge on {name}, anchor ({ax / 1920:.3f}, {ay / 1080:.3f}) of the frame; wash from {wash}')


# ---- r2.1: natural movers for the stills (every shot moves; nothing bends a flat picture)
def _sky(img, t, seed):
    """Clouds drift slowly across the sky (the upper 45 % of the frame, feathered): a horizontal remap of the sky texture,
    ±14 px over the shot, with a faint brightness swell. Below the arc nothing moves."""
    h, w = img.shape[:2]; xs = np.arange(w, dtype=np.float32)[None, :]; ys = np.arange(h, dtype=np.float32)[:, None]
    m = np.clip((.45 * h - ys) / (.18 * h), 0, 1).astype(np.float32)                 # 1 at the top, 0 below ~45 %
    dx = (14 * np.sin(2 * np.pi * t) * m).astype(np.float32)
    gx = (xs + dx).astype(np.float32); gy = np.repeat(ys, w, 1).astype(np.float32)
    out = cv2.remap(img, gx, gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    out = out + out * (.03 * np.sin(2 * np.pi * t + 1)) * m[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)

def _lights(img, t, seed):
    """Stage beams sweeping across the night sky: four additive cones from the bottom edge, rotating slowly, magenta and blue."""
    h, w = img.shape[:2]; out = img.astype(np.float32); rng = np.random.default_rng(seed)
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    for i in range(4):
        ox = w * (.2 + .2 * i) + 40 * np.sin(2 * np.pi * t + i); ang = -np.pi / 2 + .35 * np.sin(2 * np.pi * t + 1.3 * i)
        d = np.abs((xs - ox) * np.cos(ang) - (ys - h) * np.sin(ang)); along = (-(xs - ox) * np.sin(ang) - (ys - h) * np.cos(ang))
        beam = np.exp(-(d / 90) ** 2) * np.clip(along / (h * .9), 0, 1) ** 1.2 * (along > 0)
        col = np.array([200, 90, 255] if i % 2 else [255, 160, 60], np.float32)
        out += beam[..., None] * col * (.10 + .05 * np.sin(2 * np.pi * t + i))
    return np.clip(out, 0, 255).astype(np.uint8)

def _glitter(img, t, seed):
    """Water glitter in the lower 45 %: 160 sparkles that twinkle (sine at per-sparkle frequency) and drift with the current."""
    h, w = img.shape[:2]; out = img.astype(np.float32); rng = np.random.default_rng(seed)
    n = 160; x0 = rng.uniform(0, w, n); y0 = rng.uniform(.58 * h, h, n); ph = rng.uniform(0, 2 * np.pi, n); f = rng.uniform(1.5, 4, n); r = rng.uniform(1.2, 3.2, n)
    x = (x0 + 18 * t) % w; y = y0 + 3 * np.sin(2 * np.pi * t + ph); a = np.clip(np.sin(2 * np.pi * f * t + ph), 0, 1) ** 3 * .9
    for xi, yi, ai, ri in zip(x, y, a, r):
        x0i, y0i = int(xi), int(yi); rr = int(ri + 2)
        ys_, xs_ = np.mgrid[max(0, y0i - rr):min(h, y0i + rr + 1), max(0, x0i - rr):min(w, x0i + rr + 1)]
        g = np.exp(-((xs_ - xi) ** 2 + (ys_ - yi) ** 2) / (2 * ri ** 2)) * ai * 160
        out[ys_, xs_] += g[..., None] * np.array([210, 230, 255], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

_FX.update(sky=_sky, lights=_lights, glitter=_glitter)
