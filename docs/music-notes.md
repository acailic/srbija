# Music notes — the score of the pilot, rounds 1 and 2

Lyria 3 clip takes ($0.04 each) chosen by the screen, cut note by note at their measured onsets by `audio/score.py`.
Round 1 is `audio/score-r3.wav`, round 2 `audio/score-r3b.wav`; both on cut_r3 (14 shots, END 284, 11.833 s), key D (pc 2,
sub 73.4 Hz). Every number below is a measurement, not a judgement: the author listens and decides. `python3` here means the
venv's (`.venv/bin/python`; the Homebrew `python3` has no numpy). Screen: `python3 -I audio/screen.py trumpet violin`.

## Round 1 — four solo voices (22 takes with audio, $0.88)

Picked by the screen as the take with the cleanest key and the sparsest onsets, then copied to `<stem>1.mp3` and measured
(`fill_onsets.py`): frula5 (D major 0.93, 0.9 onsets/s), bell5 (F# major 0.80, 0.8 onsets/s, 1 s between strikes),
tapan3 (C minor 0.54, 0.8 onsets/s, the darkest at 391 Hz), gusle3 (F major 0.81, 0.3 onsets/s, 27.9 s voiced).
Arrangement: frula phrases on the shots before the title, the tapan punch on shot 3, tapan strokes on the cuts from shot 6,
a bell ringing from shot 10 into the title, a gusle bed, a tempo ramp 96 -> 112 BPM, a bell stroke on the title frame,
silence, one low D4 32 frames later, swells under the tagline, a last bell to the end.

## Round 2 — trumpet and violin (10 takes, $0.40; ledger total $1.28 of the $3 cap)

Prompts: `audio/prompts/trumpet.txt` (seeds 201-205), `audio/prompts/violin.txt` (seeds 211-215). The screen's notes column
is empty for them (`screen.py` knows only frula and gusle as pitched), so the notes were measured with the pyin of `fill_onsets.py`.

| take | key | tuning | tempo | onsets/s | brightness | notes (pyin) |
|---|---|---|---|---|---|---|
| trumpet1 | C major (0.82) | +45 c | 123 | 1.2 | 1985 Hz | 36 notes, median 0.19 s, longest 3.4 s; the first note slides C5 -> C#5 |
| trumpet2 | G# major (0.51) | +7 c | 123 | 1.2 | 2076 Hz | 39 notes, median 0.16 s, longest 4.2 s |
| trumpet3 | C major (0.85) | +46 c | 117 | 1.8 | 2415 Hz | 57 notes, median 0.15 s, high register to C6: the fastest take |
| trumpet4 | A minor (0.75) | +14 c | 112 | 1.4 | 2559 Hz | 43 notes, median 0.19 s, 6 notes >= 2 s, a steady background between notes |
| **trumpet5** | D minor (0.66) | −6 c | 117 | **0.6** | 2260 Hz | 23 notes, median 0.33 s, longest 4.4 s; D4 at 7.96 s held 3.3 s at −14.3 ± 0.5 dBFS (one dip to −17), −2 c |
| violin1 | C# minor (0.67) | +21 c | 120 | 0.7 | 2036 Hz | 27 notes, median 0.78 s |
| violin2 | A major (0.87) | +16 c | 117 | 1.2 | 2162 Hz | 24 notes, median 0.92 s |
| **violin3** | **D major (0.92)** | +13 c | 136 | 1.0 | 1843 Hz | 27 notes, median 0.64 s, range A3..D5, the darkest |
| violin4 | B minor (0.72) | +17 c | 112 | 1.2 | 2294 Hz | 33 notes, median 0.48 s |
| violin5 | E major (0.83) | +19 c | 136 | 2.8 | 2263 Hz | 21 notes, median 0.78 s: the densest, a fast take |

- **Trumpet: trumpet5** -> `gen/audio/trumpet1.mp3`. The sparsest take by twice (0.6 onsets/s; the others 1.2-1.8), the only one
  in the score's key (D minor), the cleanest tuning on the screen (−6 c; the others +7 to +46 c — the screen hears the two
  C-major takes a quarter tone sharp, and trumpet1's first note does slide C5 -> C#5), the longest held notes (median 0.33 s
  against 0.15-0.19 s). Its 4.4 s D4 at 7.96 s is the steadiest long note of all five: −14.3 ± 0.5 dBFS for 3.3 s, pitch within
  8 c. The cleanest key estimates (trumpet3 0.85, trumpet1 0.82) belong to the two densest takes, the opposite of a held note.
- **Violin: violin3** -> `gen/audio/violin1.mp3`. The cleanest key estimate (0.92, D major = the score's tonic), sparse (1.0
  onsets/s; only violin1 is sparser at 0.7, with a weak 0.67), the darkest (1843 Hz). violin5 is the densest take (2.8 onsets/s).

## Arrangement events (round 2, `audio/score.py --cut cut_r3` stdout; round 1 is the same minus trumpet and violin)

frula at 0.10 / 0.75 / 2.167 / 2.833 / 3.583 / 4.333 / 5.75 / 6.5 s (degrees 0, 3, 4, 2, 5, 4, 6, 7; −20 to −15 dB, shifts −1..+1);
tapan low at 1.5 (−8 dB, the punch on shot 3), 3.583, 4.333, 5.0, 5.75, 6.5 (−12 to −10 dB); tapan high pulse −22 dB on the beats
between; the roll into the title 6.81-7.106 s (−19 to −12 dB); bell from 6.5 s (−12 dB) ringing to the title;
**trumpet 4.994 s = frame 120, D4 (midi 62), 2.17 s, no shift, −14 dB, right (+0.12): beat 8, four beats before the title;**
title strike 7.167 s (frame 172, −9 dB); everything else stops within 10 ms there; low note D4 at 8.5 s (frame 204, −16 dB);
**violin 9.417 s G4 (0.28 s) and 9.742 s A4 (0.73 s), no shift, −18 dB, left (−0.2): under "od" (226-254);**
bell 10.583 s (frame 254, −14 dB) ringing to END. In the mix the 294 Hz band rises 15.6 dB over the call (0.7 dB right of left),
the 392 / 440 Hz bands about 42 dB under "od" (G4 1.2 dB left; the A4 peak sits at 439.5 Hz).

## Cut <-> onset (`python3 audio/cuts.py audio/score-r3.wav audio/score-r3b.wav --cut cut_r3` -> `study/music-cuts.md`)

13 cuts. Round 1: **11 within one frame** (bare: 198 and 226, the first two tagline words). Round 2: **12 of 13**, all +0.1 to
+0.5 frames (4-22 ms) after the cut; the title stroke +0.5 frames (+20 ms); the violin covers 226. Still bare: 198 ("Više"), by
design — the low note returns at 204. The reference (score23): 32 of 33. At the title, round 2: RMS of the 0.5 s before −7.8
dBFS, the stroke −8.2, the quietest 50 ms after −29.0 (at +0.93 s) -> a fall of 21.2 dB; below 60 Hz −20.8 -> −47.1 dBFS,
**26.3 dB** (Opus, the reference's measure: 22 dB). Round 1: 20.1 dB and 26.2 dB.

## Loudness (ffmpeg loudnorm on the masters)

Round 1: −14.8 LUFS, TP −3.0 dBTP, LRA 5.2. Round 2: **−14.81 LUFS, TP −3.04 dBTP, LRA 6.9** (target −14.8 ± 0.3, TP ≤ −1.3).
48 kHz, stereo, 24-bit, 11.833 s. The trumpet makes the raw mix 1.6 dB louder (−13.6 against −15.2 LUFS before mastering).

## What the author should listen for

1. The trumpet's D4 from frame 120 to the title: low and dark (294 Hz), under the frula's D5, with the sub three octaves below
   — three D's held into the drop. Too heavy? `TRUMPET_DB` in `audio/score.py` (−14; try −16).
2. The drop itself: the trumpet is cut in the middle of its note with everything else, in 10 ms. The bell's reverb tail keeps
   the gap at about −29 dBFS RMS rather than digital silence.
3. The violin under "od": G4 then a held A4, left, −18 dB — the loudest thing in the quiet tail. Too forward? `VIOLIN_DB`.
4. Tuning: trumpet D4 at −2 c, violin A4 at 439.5 Hz, frula within +10 c of A440 — listen for beating between the trumpet's D4
   and the gusle bed (its strongest line sits at 322 Hz, E4 −39 c).
5. The first tagline word (198) comes in over silence; the low note follows 6 frames later.
6. A/B: `audio/score-r3.wav` (round 1) against `audio/score-r3b.wav`. Either voice can be dropped: `--voices frula,bell,tapan,gusle`
   reproduces round 1 bit for bit; a voice without a table or a take is skipped with a note.
