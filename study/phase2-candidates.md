# Plate candidates - measured (gen/prompts/stills_phase2.json)

Sheet: `study/phase2-candidates.jpg`. Numbers from `lock.detect` (default search window, or `WINDOW` in `analysis/candidates.py` where the wide window took the wrong edge); vertex x and y as fractions of the plate, sag as a fraction of the height. `cover` = the smallest scale that puts the vertex on 0.505 and still fills the frame (1.0 = no upscale); `scale` = `lock.solve(a, w, h, .15)['scale']`, what the renderer uses at the default sag target of 0.15.

Favoured: score >= 0.4, vertex y 0.35-0.6, sag 0.05-0.5, no second competing convex edge.

| plate | vertex x | vertex y | sag | tilt | score | n | cover | scale | score ok | y ok | sag ok | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gracanica_a | 0.521 | 0.208 | 0.784 | -0.066 | 0.173 | 20 | 2.34 | 5.02 | no | no | no |  |
| gracanica_b | 0.503 | 0.589 | 0.159 | -0.002 | 0.863 | 66 | 1.15 | 1.16 | yes | yes | yes | the dome's own roofline is the arc; the cross rises about 0.07 H above it |
| drina_a | 0.510 | 0.375 | 0.583 | -0.023 | 0.588 | 40 | 1.29 | 3.73 | yes | yes | no |  |
| drina_b | 0.507 | 0.369 | 0.523 | -0.014 | 0.619 | 38 | 1.32 | 3.35 | yes | yes | no | the rock is a near-semicircle, so 3.4x at the 0.15 sag target but about 1.1x with the shot's sag raised to 0.45 |
| kalemegdan_a | 0.526 | 0.377 | 0.377 | -0.039 | 0.396 | 24 | 1.29 | 2.41 | no | yes | yes |  |
| kalemegdan_b | 0.507 | 0.384 | 0.112 | -0.003 | 1.013 | 83 | 1.26 | 1.27 | yes | yes | yes | the Pobednik column rises about 0.18 H above the apex as a thin spike; the wall's lit lower edge below is straight |
| avala_a | 0.491 | 0.452 | 0.261 | +0.009 | 0.367 | 24 | 1.07 | 1.67 | no | yes | yes |  |
| avala_b | 0.481 | 0.390 | 0.242 | +0.019 | 0.866 | 48 | 1.24 | 1.55 | yes | yes | yes | the tower rises about 0.14 H above the apex; the mist band under the hill is a soft second convex edge |
| guca_a | 0.500 | 0.199 | -0.000 | +0.012 | 0.198 | 7 | 2.43 | 2.44 | no | no | no |  |
| guca_b | 0.508 | 0.454 | 0.171 | -0.006 | 0.459 | 32 | 1.07 | 1.09 | yes | yes | yes | the arc is the trumpet's top line with the sun on it, not the bell's rim; the bell stands at the right as a second convex edge |
| kolo_a | 0.476 | 0.529 | 0.179 | +0.017 | 0.792 | 60 | 1.01 | 1.14 | yes | yes | yes | the grass line under the dancers is a softer second convex edge |
| kolo_b | 0.479 | 0.473 | 0.320 | +0.027 | 0.597 | 39 | 1.03 | 2.04 | yes | yes | yes | the hill's dark dome under the dancers is a strong second convex edge |
| exit_a | 0.499 | 0.250 | 0.318 | +0.001 | 0.823 | 49 | 1.94 | 2.03 | yes | no | yes | a dome of pink and white beams over the river; b is one clean arch of light but rounder (sag 0.59, scale 3.76) |
| exit_b | 0.494 | 0.277 | 0.587 | +0.014 | 0.690 | 46 | 1.75 | 3.76 | yes | no | no |  |
| sunflower_a | 0.514 | 0.285 | 0.484 | -0.027 | 0.635 | 42 | 1.70 | 3.10 | yes | no | yes | the disc's top is the arc; the petals above push the apex up |
| sunflower_b | 0.500 | 0.638 | -0.029 | +0.022 | 0.384 | 28 | 1.31 | 1.32 | no | no | no |  |
| rakija_a | 0.515 | 0.467 | 0.059 | -0.003 | 0.454 | 42 | 1.04 | 1.04 | yes | yes | yes | the locked curve is the liquid line in the glass, flat; the rim is a small ellipse, not a full-width arc |
| rakija_b | 0.516 | 0.381 | 0.284 | -0.018 | 0.752 | 44 | 1.27 | 1.82 | yes | yes | yes | the locked curve is the round table's far edge behind the glass; the rim is an ellipse rising about 0.16 H above it |
| cilim_a | 0.504 | 0.148 | 0.609 | -0.011 | 0.555 | 47 | 3.28 | 3.90 | yes | no | no |  |
| cilim_b | 0.508 | 0.241 | 0.480 | -0.015 | 0.689 | 54 | 2.01 | 3.07 | yes | no | yes | the medallion's top edge is the arc, a pointed dome; only its apex sits at 0.24 |
| loncar_a | 0.524 | 0.275 | 0.247 | -0.024 | 0.440 | 36 | 1.76 | 1.77 | yes | no | yes |  |
| loncar_b | 0.501 | 0.352 | 0.244 | -0.001 | 0.753 | 52 | 1.38 | 1.56 | yes | yes | yes | the wheel's rim below the hands is a soft second convex edge |
| motor_a | 0.502 | 0.308 | 0.430 | -0.004 | 0.514 | 42 | 1.57 | 2.75 | yes | no | yes | the casing's round end seen side-on makes the arc deep; a three-quarter angle would flatten it |
| motor_b | 0.505 | 0.295 | 0.589 | -0.012 | 0.399 | 27 | 1.65 | 3.77 | no | no | no |  |
| tenis_a | 0.505 | 0.099 | 0.623 | -0.014 | 0.164 | 5 | 4.90 | 4.92 | no | no | no |  |
| tenis_b | 0.527 | 0.156 | 0.880 | -0.095 | 0.448 | 39 | 3.11 | 5.63 | yes | no | no | one clean glowing trail with the ball at its apex, but high (0.16) and nearly a semicircle |
| orao_a | 0.500 | 0.390 | -0.059 | -0.022 | 0.388 | 32 | 1.24 | 1.25 | no | yes | no | wings held flat: their top edge is a straight line, not an arc |
| orao_b | 0.500 | 0.373 | -0.040 | +0.017 | 0.276 | 22 | 1.30 | 1.30 | no | yes | no |  |
| rafting_a | 0.499 | 0.386 | 0.397 | +0.001 | 0.733 | 57 | 1.26 | 2.54 | yes | yes | yes | the mist band above the crest is a diffuse second edge |
| rafting_b | 0.529 | 0.281 | 0.313 | -0.037 | 0.464 | 38 | 1.73 | 2.01 | yes | no | yes |  |

## Recommendation (a or b)

- gracanica: **b** - b: score 0.86, vertex (0.50, 0.59), sag 0.16, cover 1.15, scale 1.16 - passes; the dome's own roofline is the arc; the cross rises about 0.07 H above it. Other: a: score 0.17, vertex (0.52, 0.21), sag 0.78, cover 2.34, scale 5.02 - fails score, y, sag.
- drina: **b**, not clean - b: score 0.62, vertex (0.51, 0.37), sag 0.52, cover 1.32, scale 3.35 - fails sag; the rock is a near-semicircle, so 3.4x at the 0.15 sag target but about 1.1x with the shot's sag raised to 0.45. Other: a: score 0.59, vertex (0.51, 0.38), sag 0.58, cover 1.29, scale 3.73 - fails sag. The rock is a near-semicircle: b frames at about 1.1x with the shot's sag raised to 0.45 in the cut table, else regenerate from further off so the rock is a shallower curve.
- kalemegdan: **b** - b: score 1.01, vertex (0.51, 0.38), sag 0.11, cover 1.26, scale 1.27 - passes; the Pobednik column rises about 0.18 H above the apex as a thin spike; the wall's lit lower edge below is straight. Other: a: score 0.40, vertex (0.53, 0.38), sag 0.38, cover 1.29, scale 2.41 - fails score.
- avala: **b** - b: score 0.87, vertex (0.48, 0.39), sag 0.24, cover 1.24, scale 1.55 - passes; the tower rises about 0.14 H above the apex; the mist band under the hill is a soft second convex edge. Other: a: score 0.37, vertex (0.49, 0.45), sag 0.26, cover 1.07, scale 1.67 - fails score.
- guca: **b** - b: score 0.46, vertex (0.51, 0.45), sag 0.17, cover 1.07, scale 1.09 - passes; the arc is the trumpet's top line with the sun on it, not the bell's rim; the bell stands at the right as a second convex edge. Other: a: score 0.20, vertex (0.50, 0.20), sag -0.00, cover 2.43, scale 2.44 - fails score, y, sag.
- kolo: **a** - a: score 0.79, vertex (0.48, 0.53), sag 0.18, cover 1.01, scale 1.14 - passes; the grass line under the dancers is a softer second convex edge. Other: b: score 0.60, vertex (0.48, 0.47), sag 0.32, cover 1.03, scale 2.04 - passes; the hill's dark dome under the dancers is a strong second convex edge.
- exit: **a**, not clean - a: score 0.82, vertex (0.50, 0.25), sag 0.32, cover 1.94, scale 2.03 - fails y; a dome of pink and white beams over the river; b is one clean arch of light but rounder (sag 0.59, scale 3.76). Other: b: score 0.69, vertex (0.49, 0.28), sag 0.59, cover 1.75, scale 3.76 - fails y, sag. Both arches sit high (apex 0.25 / 0.28): regenerate with the top of the arch at the vertical centre, or accept a 1.9x upscale on a.
- sunflower: **a**, not clean - a: score 0.63, vertex (0.51, 0.28), sag 0.48, cover 1.70, scale 3.10 - fails y; the disc's top is the arc; the petals above push the apex up. Other: b: score 0.38, vertex (0.50, 0.64), sag -0.03, cover 1.31, scale 1.32 - fails score, y, sag. a has the right motif (the disc's top) but the petals push its apex to 0.28: regenerate with the head lower; b is a whole flower on a flat horizon.
- rakija: **b**, not clean - b: score 0.75, vertex (0.52, 0.38), sag 0.28, cover 1.27, scale 1.82 - passes; the locked curve is the round table's far edge behind the glass; the rim is an ellipse rising about 0.16 H above it. Other: a: score 0.45, vertex (0.51, 0.47), sag 0.06, cover 1.04, scale 1.04 - passes; the locked curve is the liquid line in the glass, flat; the rim is a small ellipse, not a full-width arc. The glass rim is an ellipse in both, so the arc fell on the table (b) or the liquid line (a): regenerate with the camera level with the rim and the glass filling the width, or take b as the table's edge.
- cilim: **b**, not clean - b: score 0.69, vertex (0.51, 0.24), sag 0.48, cover 2.01, scale 3.07 - fails y; the medallion's top edge is the arc, a pointed dome; only its apex sits at 0.24. Other: a: score 0.56, vertex (0.50, 0.15), sag 0.61, cover 3.28, scale 3.90 - fails y, sag. b is the right shape with its apex at 0.24 (cover 2.0x): regenerate with more of the medallion below, so its top lands at the centre.
- loncar: **b** - b: score 0.75, vertex (0.50, 0.35), sag 0.24, cover 1.38, scale 1.56 - passes; the wheel's rim below the hands is a soft second convex edge. Other: a: score 0.44, vertex (0.52, 0.28), sag 0.25, cover 1.76, scale 1.77 - fails y.
- motor: **a**, not clean - a: score 0.51, vertex (0.50, 0.31), sag 0.43, cover 1.57, scale 2.75 - fails y; the casing's round end seen side-on makes the arc deep; a three-quarter angle would flatten it. Other: b: score 0.40, vertex (0.50, 0.29), sag 0.59, cover 1.65, scale 3.77 - fails score, y, sag. a is the better casing (apex 0.31, sag 0.43): regenerate from a three-quarter angle with the motor lower in the frame.
- tenis: **b**, not clean - b: score 0.45, vertex (0.53, 0.16), sag 0.88, cover 3.11, scale 5.63 - fails y, sag; one clean glowing trail with the ball at its apex, but high (0.16) and nearly a semicircle. Other: a: score 0.16, vertex (0.51, 0.10), sag 0.62, cover 4.90, scale 4.92 - fails score, y, sag. b is the right picture (the ball at the apex of one clean trail) but the trail is high (0.16) and nearly a semicircle: regenerate with a flatter trail peaking at the vertical centre.
- orao: **a**, not clean - a: score 0.39, vertex (0.50, 0.39), sag -0.06, cover 1.24, scale 1.25 - fails score, sag; wings held flat: their top edge is a straight line, not an arc. Other: b: score 0.28, vertex (0.50, 0.37), sag -0.04, cover 1.30, scale 1.30 - fails score, sag. Both birds hold their wings flat, so their top edge is a straight line: regenerate with the vulture banking, seen from below, wings in a clear upward arc.
- rafting: **a** - a: score 0.73, vertex (0.50, 0.39), sag 0.40, cover 1.26, scale 2.54 - passes; the mist band above the crest is a diffuse second edge. Other: b: score 0.46, vertex (0.53, 0.28), sag 0.31, cover 1.73, scale 2.01 - fails y.
