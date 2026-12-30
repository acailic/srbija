# Cut <-> onset

Onsets: librosa onset_strength / onset_detect (mono 22050 Hz, hop 64, delta 0.05, no backtracking). Distance = nearest onset − cut in frames at 24 fps (+ = after the cut); covered = within one frame (41.7 ms). Reference (教程.md §9: score23 on the V9.9 picture): 32 of 33 cuts covered; below 60 Hz −22 dB at the title (Opus).

## audio/score-r3.wav — cut_r3 (14 shots, END 284, title frame 172)

**11 of 13 cuts within one frame.** Title: +0.3 frames (+11 ms).

| cut frame | s | nearest onset s | frames | ms | covered |
|---:|---:|---:|---:|---:|:---:|
| 18 | 0.750 | 0.758 | +0.2 | +8 | yes |
| 36 | 1.500 | 1.506 | +0.2 | +6 | yes |
| 52 | 2.167 | 2.191 | +0.6 | +25 | yes |
| 68 | 2.833 | 2.844 | +0.3 | +11 | yes |
| 86 | 3.583 | 3.593 | +0.2 | +10 | yes |
| 104 | 4.333 | 4.348 | +0.4 | +15 | yes |
| 120 | 5.000 | 5.021 | +0.5 | +21 | yes |
| 138 | 5.750 | 5.764 | +0.3 | +14 | yes |
| 156 | 6.500 | 6.510 | +0.2 | +10 | yes |
| 172 | 7.167 | 7.178 | +0.3 | +11 | yes |
| 198 | 8.250 | 7.178 | -25.7 | -1072 | **no** |
| 226 | 9.417 | 10.597 | +28.3 | +1180 | **no** |
| 254 | 10.583 | 10.597 | +0.3 | +14 | yes |

Loudness at the title (frame 172, 7.167 s): RMS of the 0.5 s before -7.3 dBFS; the stroke on the title frame -6.8 dBFS; the quietest 50 ms after it -27.4 dBFS at +0.93 s; fall 20.1 dB. Below 60 Hz: -19.2 -> -45.4 dBFS (at +0.76 s), fall 26.2 dB.

## audio/score-r3b.wav — cut_r3 (14 shots, END 284, title frame 172)

**12 of 13 cuts within one frame.** Title: +0.5 frames (+20 ms).

| cut frame | s | nearest onset s | frames | ms | covered |
|---:|---:|---:|---:|---:|:---:|
| 18 | 0.750 | 0.758 | +0.2 | +8 | yes |
| 36 | 1.500 | 1.506 | +0.2 | +6 | yes |
| 52 | 2.167 | 2.188 | +0.5 | +22 | yes |
| 68 | 2.833 | 2.844 | +0.3 | +11 | yes |
| 86 | 3.583 | 3.593 | +0.2 | +10 | yes |
| 104 | 4.333 | 4.348 | +0.4 | +15 | yes |
| 120 | 5.000 | 5.004 | +0.1 | +4 | yes |
| 138 | 5.750 | 5.767 | +0.4 | +17 | yes |
| 156 | 6.500 | 6.510 | +0.2 | +10 | yes |
| 172 | 7.167 | 7.187 | +0.5 | +20 | yes |
| 198 | 8.250 | 8.522 | +6.5 | +272 | **no** |
| 226 | 9.417 | 9.436 | +0.5 | +19 | yes |
| 254 | 10.583 | 10.597 | +0.3 | +14 | yes |

Loudness at the title (frame 172, 7.167 s): RMS of the 0.5 s before -7.8 dBFS; the stroke on the title frame -8.2 dBFS; the quietest 50 ms after it -29.0 dBFS at +0.93 s; fall 21.2 dB. Below 60 Hz: -20.8 -> -47.1 dBFS (at +0.76 s), fall 26.3 dB.

