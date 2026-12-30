# Code-made shots: the painting that gets wet, and the forge

Two shots made in code on the reference's rule that only what naturally moves, moves: a flat picture is never bent. Both carry a
convex arc with its apex on the 50.5 % line, and both are deterministic: any frame renders identically on its own.

## 1. The wash, `tools/wash.py`: a Nadežda Petrović landscape gets wet on the cut

    .venv/bin/python tools/wash.py dl/petrovic.jpg study/wash     # 24 graded PNGs 1920x1080 in about 35 s, and study/wash-test.jpg

**Provenance.** "Kosovski božuri" (Kosovo peonies), 1913, Nadežda Petrović (1873-1915). Wikimedia Commons, <https://commons.wikimedia.org/wiki/File:Kosovski_bo%C5%BEuri.jpg>, licence there `{{PD-Art|PD-old-100-expired}}`, "Public domain": the author died in 1915, and a faithful reproduction of a 2-D work adds no rights. Downloaded 2026-12-29 as `dl/petrovic.jpg` (3261 x 2565 JPEG, 2.07 MB, SHA-1 `488b74cd7e4827cc2e99b7d41b5a9ff2a083868c`); `dl/` is gitignored, so fetch the file again elsewhere. Of Petrović's landscapes on Commons 1600 px or wider this is the only one whose ridge gives the film's detector a convex arc (*Brdski predeo* and *Zeleni predeo* have rounder hills but are 1428 and 1565 px wide); Uroš Predić has no landscape there.

**Frame 0, the framing.** `lock.detect` runs on 16:9 windows of the painting; a fixed-point loop sizes each window so that the apex of its strongest convex edge sits at (0.6, 0.505) (the window's height follows the apex's distance from the painting's top), and `lock.solve` gives the affine, the renderer's cover math. The detector's choice is the crest of the shadowed hill right of centre (the skyline of the painting is a saddle: left hill, dark mound, lit flank). Window x 1373, y 0, 1466 x 825 px, shown at 1.325x (LANCZOS4): the dry sky above the line, the dark hill and the lit green-pink flank below it. On the finished frame the apex reads (0.646, 0.506), sag 0.09, score 0.43.

**The wet, frames 1-23 (t = j / 23).** Everything below the arc is measured from it: `dist`, the px below the ridge, roughened by three seeded noise octaves (cells 96 x 24 px, +-42 px, so the front's fingers run downward; 18 x 18, +-11 px; 5 x 5, +-3 px) at 35 % amplitude on the ridge and 100 % from 150 px below it; above the ridge nothing happens. The front travels `640 * t^1.25` px, so it reaches the bottom of the frame on the last frames, and runs fastest through richly painted ground (the distance is stretched up to 1.5x where the paint is thin). A pixel's *age* is its distance behind the front, and every frame is a closed form of it:
- spread: four edge-preserving blurs of frame 0, sigma 3 / 6 / 10 / 15 px (x 0.8, y 1.3: the paint runs down), each a Gaussian refused where it would cross a colour edge above 0.30 (RGB norm), blended linearly by `smoothstep(age / 330)`: the brushwork dissolves, the big shapes stay;
- chroma: +30 % freshly wet (`exp(-age / 120)`), settling at -4 %; the chroma that spreading takes from complementary strokes is given back (up to 1.6x), so the hill deepens instead of greying;
- darkening: pale first (+8 % around age 35 px), then -16 % (`smoothstep(age / 260)`), and the wet edge darkest (-25 % within +-16 px of the front); the front is soft over 28 px.

Seed 7. The frames carry the film's grade (`grade.grade`, as the reference's wash did), so the cut shows them with `graded=True`. Measured: `lock.detect` on the written frame 0 gives apex y 0.5062 (546.7 px); frames 1, 12 and 23: 0.5062 / 0.5070 / 0.5072.

## 2. The forge, `engine/render_fx.py`, effect `forge`: sparks from the fire

**Plate.** `tools/prompts/kovac.json`, Qwen-Image on Model Studio, 2000 x 1125: `kovac_a` and `kovac_b`, $0.04 each ($0.08; the second was allowed because the first opening is narrow). `kovac_a` is kept as `plates/kovac.png`: its glowing opening is a clear round arch (apex 0.64 / 0.335 of the plate, 46 % of the width wide), the blacksmith a silhouette at the left. `kovac_b`'s arch spans the frame but its apex sits at 0.08 H, too high to frame (cover 2.9x). The plate needs a lock window, since the default one locks the forge's floor line at y 0.71: `HINT['kovac'] = ((.25, .45), (.3, .6))` finds the arch (vertex (0.542, 0.330), sag +0.346, tilt -0.058, score 0.22); framed at `xv` .5 it covers at 1.47x, and the fire bed falls on the bottom edge of the frame.

**The effect**, a port of the reference's `sparks` / `spark_pos` / `fx_tiehua`, with time `f = t * 24` frames (a shorter shot plays it proportionally faster; `FORGE_FRAMES`):
- two waves, 1800 sparks at the cut and 800 at frame 9.6, each leaving within 2.4 frames of its wave; direction normal about the vertical, sigma 0.55 rad (clipped to +-1.4), speed 40-170 px/frame (second wave x 0.8, wide angles up to +25 %), drag 0.87 per frame, gravity 3.2 f² px, life 7-17 frames, heat 0.75-1, width 0.5-1;
- position in closed form, `x = x0 + vx (1 - .87^f) / .13`, `y = y0 + vy (1 - .87^f) / .13 + 3.2 f²`; each spark a 1-px anti-aliased segment from f - 0.5 to f, drawn at three sub-times (-0.25, 0, +0.25) for motion blur, in one of three layers by temperature (heat x remaining life: above 0.70 yellow-white, 0.35-0.70 orange, below red-hot), value 120 x life^0.7 x width, dimmed to 35 % at 160 px from the fire; two Gaussian glows (sigma 5 px at 0.65; sigma 24 px at 0.45, blurred at quarter resolution); the fire flares at the anchor when a wave erupts (`exp(-f / 5)`, then `0.55 exp(-(f - 9.6) / 4)`);
- the anchor: the maximum of a blurred (sigma 36 px) orange-weighted luminance `(R - B) * luma` over the lower 60 % of the frame below the arc, here the fire bed at (0.584, 0.998); `FORGE_ANCHOR = (x, y)` in fractions of the frame overrides it;
- above the arc, nothing: the arc is `lock.detect` on the frame itself, with a window that admits only a convex edge whose apex is on the line (crest 0.45-0.56, sag >= 0.02), found once per picture and kept as a mask that zeros every spark layer and the flare.

Measured: 90 ms a frame (the first frame of a shot about 200 ms: arc and anchor are found once); 0 changed pixels above the arc; a frame renders identically out of order and after the caches are cleared; the six older effects are byte-identical to before. Through the renderer, as `cuts/cut_full.py` has the shot (14 frames, zoom 1.00 -> 1.03, punch 0.025), the apex reads 0.5059 / 0.5072 / 0.5047 at start, middle and end (arccheck's default window, tolerance 0.01); the wash shot reads 0.5068 / 0.5064 / 0.5063.

## In a cut

    (14, still('kovac', fx='forge', zoom=(1.0, 1.03)),                              # kind 'code': framed by lock.json, then apply_fx
    (24, dict(kind='frames', src='gen/wash', first=0, dy=0, graded=True)),       # the graded sequence, shown 1:1

`python3 engine/render_fx.py [plate] [wash dir]` writes `study/fx2-test.jpg`: the plate framed as the renderer's first frame (its lock.json entry, or without one the arch window above) with the forge at t = 0.1 / 0.5 / 0.9 and its cost per frame, over the six wash frames. `study/wash-test.jpg` is the wash alone: frames 0, 4, 8, 12, 18, 23 with the 50.5 % line.
