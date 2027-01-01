out/Srbija-r20-16-720p.mp4, cut cut_dyn16_r20. local = share of textured pixels with residual motion > 0.6 px after removing the fitted scale, rotation and translation (measure.similarity); camera = largest of zoom, pan, rotation, % of width per second. STILL = local median < 0.05; rule (教程 §2): shots of 14+ frames (0.6 s) must move, stills last <= 0.56 s. The verdict is on the local fraction only; the reference's own moving flag also counted a camera move above 0.35 %/s, under which every shot with a push moves.

| shot | start | frames | s | picture | kind | camera %/s | local median | local min–max | verdict | rule |
|---:|---:|---:|---:|---|---|---:|---:|---:|---|---|
| 1 | 0 | 31 | 1.29 | plates_r17/uvac | video | 2.5 | 0.026 | 0.02–0.03 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 2 | 31 | 23 | 0.96 | plates_r17/sargan | video | 2.7 | 0.136 | 0.13–0.18 | MOVING |  |
| 3 | 54 | 21 | 0.88 | plates_r17/studenica | video | 1.2 | 0.017 | 0.00–0.03 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 4 | 75 | 19 | 0.79 | plates_r17/golubac | video | 5.0 | 0.089 | 0.04–0.17 | MOVING |  |
| 5 | 94 | 23 | 0.96 | plates_r17/kolo | video | 0.6 | 0.043 | 0.00–0.17 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 6 | 117 | 22 | 0.92 | plates_r17/rakija4 | video | 0.0 | 0.002 | 0.00–0.02 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 7 | 139 | 16 | 0.67 | plates_r17/zezelj | video | 1.1 | 0.019 | 0.02–0.04 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 8 | 155 | 21 | 0.88 | r18_pobednik | frames | 3.3 | 0.077 | 0.06–0.09 | MOVING |  |
| 9 | 176 | 15 | 0.62 | plates_r17/kosarka | video | 0.0 | 0.041 | 0.02–0.06 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 10 | 191 | 28 | 1.17 | plates_r17/tesla | video | 0.3 | 0.106 | 0.07–0.19 | MOVING |  |
| 11 | 219 | 23 | 0.96 | r18_bozuri | frames | 11.6 | 0.002 | 0.00–0.00 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 12 | 242 | 34 | 1.42 | plates_r17/plain | video | 1.6 | 0.084 | 0.02–0.24 | MOVING |  |
| 13 | 276 | 30 | 1.25 | plates_r17/tara | video | 1.9 | 0.063 | 0.05–0.08 | MOVING |  |
| 14 | 306 | 30 | 1.25 | plates_r17/kopaonik | video | 1.3 | 0.000 | 0.00–0.01 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 15 | 336 | 68 | 2.83 | plates_r17/petrovaradin | video | 0.9 | 0.014 | 0.01–0.07 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
