out/Srbija-r19-16-720p.mp4, cut cut_dyn16_r19. local = share of textured pixels with residual motion > 0.6 px after removing the fitted scale, rotation and translation (measure.similarity); camera = largest of zoom, pan, rotation, % of width per second. STILL = local median < 0.05; rule (教程 §2): shots of 14+ frames (0.6 s) must move, stills last <= 0.56 s. The verdict is on the local fraction only; the reference's own moving flag also counted a camera move above 0.35 %/s, under which every shot with a push moves.

| shot | start | frames | s | picture | kind | camera %/s | local median | local min–max | verdict | rule |
|---:|---:|---:|---:|---|---|---:|---:|---:|---|---|
| 1 | 0 | 31 | 1.29 | plates_r17/uvac | video | 2.5 | 0.026 | 0.02–0.03 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 2 | 31 | 23 | 0.96 | plates_r17/sargan | video | 2.7 | 0.136 | 0.13–0.18 | MOVING |  |
| 3 | 54 | 21 | 0.88 | plates_r17/studenica | video | 1.2 | 0.018 | 0.00–0.04 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 4 | 75 | 19 | 0.79 | plates_r17/golubac | video | 5.0 | 0.089 | 0.04–0.17 | MOVING |  |
| 5 | 94 | 23 | 0.96 | plates_r17/kolo | video | 0.6 | 0.042 | 0.00–0.17 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 6 | 117 | 22 | 0.92 | plates_r17/rakija4 | video | 0.0 | 0.002 | 0.00–0.02 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 7 | 139 | 16 | 0.67 | plates_r17/zezelj | video | 1.1 | 0.020 | 0.02–0.04 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 8 | 155 | 21 | 0.88 | r18_pobednik | frames | 3.3 | 0.077 | 0.05–0.09 | MOVING |  |
| 9 | 176 | 22 | 0.92 | plates_r17/kosarka | video | 0.1 | 0.042 | 0.03–0.06 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 10 | 198 | 21 | 0.88 | plates_r17/tesla | video | 0.5 | 0.107 | 0.07–0.19 | MOVING |  |
| 11 | 219 | 23 | 0.96 | r18_bozuri | frames | 11.7 | 0.002 | 0.00–0.00 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 12 | 242 | 34 | 1.42 | plates_r17/plain | video | 1.6 | 0.083 | 0.01–0.24 | MOVING |  |
| 13 | 276 | 30 | 1.25 | plates_r17/tara | video | 4.0 | 0.001 | 0.00–0.01 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 14 | 306 | 30 | 1.25 | plates_r17/kopaonik | video | 1.8 | 0.005 | 0.00–0.42 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 15 | 336 | 68 | 2.83 | plates_r17/petrovaradin | video | 0.9 | 0.014 | 0.01–0.06 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
