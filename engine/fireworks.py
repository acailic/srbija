"""Dusk and fireworks over one shot, drawn by code. The row's `fireworks` dict:
    bursts  ((frame, x, y, radius, colour), ...)  film frame of the burst, centre and radius as fractions of W and H, RGB 0..1
    water   the waterline as a fraction of H (below it: glitter instead of the fireworks themselves)
    dusk    (from, to) strength of the dusk at the shot's start and at `full` (a film frame)
apply(img_bgr_uint8, k, row) -> BGR uint8. The sky mask is read from the picture itself (bright sky, dark land), so the
sparks go behind the land. Every burst is seeded by its frame: the same frame always renders the same."""
import cv2 as cv
import numpy as np

W, H = 1920, 1080
LUMA = np.float32([.2126, .7152, .0722])
LIFE, RISE, DRAG = 34, 15, .13          # frames a spark lives, frames a rocket climbs, the air's drag per frame
SS = 4                                  # cv.line's fractional bits


def _smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _line(layer, p, q, colour, width):
    f = 1 << SS
    cv.line(layer, (int(p[0] * f), int(p[1] * f)), (int(q[0] * f), int(q[1] * f)), tuple(map(float, colour)), width, cv.LINE_AA, SS)


def _sparks(k, bursts):
    """The light of all rockets and bursts at film frame k, RGB float, unbounded."""
    layer = np.zeros((H, W, 3), np.float32)
    for n, (at, x, y, radius, colour) in enumerate(bursts):
        age = k - at
        c = np.float32([x * W, y * H]); colour = np.float32(colour)
        if -RISE <= age < 0:                                                # the rocket: a short tail that slows towards the burst
            def rocket(a): u = 1 - (-a / RISE); return c + np.float32([(1 - u) * 26 * (-1) ** n, (1 - u) ** 2 * .42 * H])
            for i in range(5):
                _line(layer, rocket(max(-RISE, age - i * .7)), rocket(max(-RISE, age - (i + 1) * .7)), np.float32([1, .78, .45]) * .8 * (1 - i / 5), 2)
        if not 0 <= age < LIFE: continue
        rng = np.random.default_rng(1000 + at)
        count = 120
        ang = rng.uniform(0, 2 * np.pi, count); z = rng.uniform(-1, 1, count)           # a sphere seen from the front
        v = np.stack([np.cos(ang), np.sin(ang)], 1) * np.sqrt(1 - z * z)[:, None] * rng.uniform(.88, 1.06, count)[:, None] * radius * H
        life = rng.uniform(.62, 1., count) * LIFE; tw = rng.uniform(0, 6.28, count)
        def where(a): a = max(a, 0.); return c + v * (1 - np.exp(-DRAG * a)) / (1 - np.exp(-DRAG * LIFE)) + np.float32([0, .055 * a * a])
        pts = [where(age + .6 - i * 1.1) for i in range(6)]
        for j in range(count):
            left = 1 - age / life[j]
            if left <= 0: continue
            glow = left ** .55 * (1 if age < 14 else .65 + .35 * np.sin(tw[j] + age * 1.9))
            hot = np.clip(1 - age / 7, 0, 1); col = colour * (1 - hot) + np.float32([1, .96, .86]) * hot
            for i in range(5): _line(layer, pts[i][j], pts[i + 1][j], col * glow * (1 - i / 5) * 1.5, 3 if i < 2 else 2)
        if age < 5: cv.circle(layer, (int(c[0]), int(c[1])), 22, tuple(map(float, np.float32([1, .93, .8]) * (1 - age / 5) * 1.6)), -1, cv.LINE_AA)
    half = cv.resize(layer, (W // 4, H // 4), interpolation=cv.INTER_AREA)
    bloom = cv.GaussianBlur(half, (0, 0), 4) * .9 + cv.GaussianBlur(half, (0, 0), 22) * 1.3
    return layer + cv.resize(bloom, (W, H), interpolation=cv.INTER_LINEAR)


def apply(img, k, row):
    P = row['fireworks']; water = P['water'] * H
    rgb = img[..., ::-1].astype(np.float32) / 255
    lum = rgb @ LUMA
    a, b = P['dusk']; dusk = a + (b - a) * float(_smooth(k, row['start'], P['full']))
    yy = np.arange(H, dtype=np.float32)[:, None]
    sky = _smooth(cv.GaussianBlur(lum, (0, 0), 1.2), .30, .48) * (yy < water)
    far = np.where(yy < water, yy / water, 1 - .8 * (yy - water) / (H - water))             # 1 at the horizon, on both sides of it
    near = _smooth(far, .30, 1.)[..., None]
    tint = np.float32([.085, .115, .27]) * (1 - near) + np.float32([.62, .30, .26]) * near   # night blue above, the last light below
    night = tint * (.25 + .95 * lum[..., None] ** 1.6) * _smooth(lum, .02, .5)[..., None] + rgb * np.float32([.66, .68, .84]) * (1 - _smooth(lum, .1, .5))[..., None]
    out = rgb * (1 - dusk) + night * dusk
    light = _sparks(k, P['bursts'])
    if light.any():
        flash = light[:int(water)].mean((0, 1))
        glitter = cv.resize(cv.GaussianBlur(cv.resize(light[:int(water)].max(0, keepdims=True), (W // 4, 1), interpolation=cv.INTER_AREA), (0, 0), 14), (W, 1))
        ripple = np.random.default_rng(k // 2).random((H // 4, W // 24), dtype=np.float32)
        ripple = _smooth(cv.resize(ripple, (W, H), interpolation=cv.INTER_CUBIC), .45, .95)[..., None]
        fall = np.clip(1 - (yy - water) / (H - water), 0, 1)[..., None] * (yy >= water)[..., None]
        add = light * sky[..., None] + glitter * ripple * fall * .30 + rgb * (1 - sky[..., None]) * flash * 5
        out = 1 - (1 - np.clip(out, 0, 1)) * np.exp(-1.25 * add)                            # light on film: it saturates, never clips
    return (np.clip(out, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8)
