out/Srbija-r18-16-720p.mp4, cut cut_dyn16_r18. local = share of textured pixels with residual motion > 0.6 px after removing the fitted scale, rotation and translation (measure.similarity); camera = largest of zoom, pan, rotation, % of width per second. STILL = local median < 0.05; rule (教程 §2): shots of 14+ frames (0.6 s) must move, stills last <= 0.56 s. The verdict is on the local fraction only; the reference's own moving flag also counted a camera move above 0.35 %/s, under which every shot with a push moves.

| shot | start | frames | s | picture | kind | camera %/s | local median | local min–max | verdict | rule |
|---:|---:|---:|---:|---|---|---:|---:|---:|---|---|
| 1 | 0 | 32 | 1.33 | plates_r17/uvac | video | 2.6 | 0.027 | 0.02–0.03 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 2 | 32 | 22 | 0.92 | plates_r17/sargan | video | 2.6 | 0.020 | 0.01–0.08 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 3 | 54 | 20 | 0.83 | plates_r17/studenica | video | 1.3 | 0.002 | 0.00–0.00 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 4 | 74 | 20 | 0.83 | plates_r17/golubac | video | 3.3 | 0.001 | 0.00–0.01 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 5 | 94 | 20 | 0.83 | plates_r17/kolo | video | 0.7 | 0.004 | 0.00–0.01 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 6 | 114 | 20 | 0.83 | plates_r17/rakija4 | video | 0.8 | 0.000 | 0.00–0.00 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 7 | 134 | 20 | 0.83 | plates_r17/zezelj | video | 1.0 | 0.014 | 0.01–0.02 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 8 | 154 | 22 | 0.92 | r18_pobednik | frames | 3.8 | 0.077 | 0.05–0.09 | MOVING |  |
| 9 | 176 | 22 | 0.92 | plates_r17/kosarka | video | 0.0 | 0.029 | 0.02–0.03 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 10 | 198 | 22 | 0.92 | plates_r17/tesla | video | 0.4 | 0.104 | 0.06–0.20 | MOVING |  |
| 11 | 220 | 26 | 1.08 | r18_bozuri | frames | 11.9 | 0.002 | 0.00–0.00 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 12 | 246 | 30 | 1.25 | plates_r17/plain | video | 1.4 | 0.016 | 0.00–0.04 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 13 | 276 | 30 | 1.25 | plates_r17/tara | video | 2.5 | 0.001 | 0.00–0.01 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 14 | 306 | 30 | 1.25 | plates_r17/kopaonik | video | 1.4 | 0.000 | 0.00–0.01 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
| 15 | 336 | 68 | 2.83 | plates_r17/petrovaradin | video | 0.9 | 0.017 | 0.01–0.06 | STILL | VIOLATION: still and >= 14 frames (0.6 s) |
