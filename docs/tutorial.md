# Making *Srbija*: the pilot, step by step

*Srbija* is a short film about Serbia. In every shot a convex arc crests on one line, at 50.5 % of the frame height; every cut is a hard cut, so the eye follows that line through the film. Author: Aleksandar Ilic (`@acailic`).

This tutorial and the code record the pilot, versions r1 to r3, made on 2026-12-29 with a coding agent under the author's judgment; the cut-off is r3 as muxed at 19:12, and what came after is only named. Every number is followed by the file it comes from; *re-run* marks what was run again for this tutorial on the files as they stand. What has to be regenerated is in [EXCLUDED.md](../EXCLUDED.md); the general workflow is [docs/general-workflow.md](../general-workflow.md); every shot of r3 is in [shots.md](shots.md).

## The film as it stands (r3)

| Item | Value | Source |
|---|---|---|
| Format | 11.83 s, 284 frames, 24 fps, 1920×1080 (*re-run*: ffprobe) | `out/r3-silent.mp4`; `END = 284` in `cuts/cut_r2.py` |
| Shots | 14 shots, 13 hard cuts; no Blender shot | `cuts/cut_r3.py` |
| Titles | *Srbija* 172–198, *Više* 198–226, *od* 226–254, *viđenog* 254–284; credit `@acailic` fades in from frame 268 over 12 frames | `TITLES`, `CREDIT` in `cuts/cut_r2.py` |
| Shot sources | Wan 3.0 clips as frame sequences 5 (shots 2, 5, 9, 10, 11); code shots with an effect 4 (water, gold, steam, mist); stills 5 (shots 7, 8, 12, 13, 14, three of them typed `code` with no effect) | `cuts/cut_r3.py` |
| Arc rule | 13 of 14 shots pass `analysis/arccheck.py` on the bare render; Kopaonik reads 0.448 at mid-shot (*re-run*) | `out/measure3-silent.mp4` |
| Score | four Lyria 3 solo takes, cut at measured onsets and arranged by `audio/score.py`; 96 → 112 BPM; everything stops on the title frame | `audio/score.py`, `audio/onsets.json` |
| Loudness | −14.80 LUFS, true peak −2.29 dBTP (*re-run*) | `ffmpeg -af loudnorm` on `out/Srbija-r3.mp4` |
| Release | not published: `export.sh r3` has made `release/Srbija-r3-1080p.mp4`, `release/Srbija-r3-720p.mp4` and `docs/contact-sheet.jpg`; there is no GitHub Release and the repository is private | `export.sh`, `release/` |
| Spent | $4.86: plates $1.48, clips $2.50, takes $0.88 (*re-run*: sum of the paid ledger lines) | `tools/ledger.jsonl`, `audio/ledger.jsonl` |

## Who did what

- **The author** chose the subject and the reference, made every decision in the *Decisions* list of `docs/workflow-log.md` and every note kept in the docstrings of the cut tables, picked the plates and approved every expense.
- **The agent** (Qoder) wrote the code, prompts, measurements, generation calls, renders and the arrangement in this repository; the version lines are in the commit log of 2026-12-29.
- **Borrowed**: the workflow and fifteen modules are adapted from zahT3's *China* (listed under *Setup* in `docs/workflow-log.md`); the cutting approach and the arc-as-horizon idea come from Anthropic's Opus 5.5 launch film, as *China* credits it (`README.md`). No footage or sound of either is used.

## 1. The idea

A Serbian analog of *China*: first a pilot of 14 shots, 264 frames, 11 s, then a full film of 36 shots, 576 frames, 24 s (`docs/workflow-log.md`, *Decisions*; the full list is a draft in `docs/full-film-shotlist.md`). The rule came with the reference: one convex arc in every shot, its apex on one line, hard cuts only (`AGENTS.md`).

The motifs are nature, landmarks and science: the Uvac meanders, the Žeželj bridge, a Tesla coil, Saint Sava, Đerdap, the Šargan Eight, Golubac, a Zlakusa pottery bowl, Fruška Gora, the Sava–Danube confluence, the Vojvodina plain, Tara, Subotica and Kopaonik; silhouettes only, no recognisable faces (`docs/workflow-log.md`, *Decisions*).

The end carries the title *Srbija* and a tagline of three words in Serbian Latin, one a shot: **Više / od / viđenog**, confirmed by the author out of five candidates; the credit is `@acailic` (`docs/workflow-log.md`, *Decisions*; `TAGLINE` and `CREDIT` in `cuts/cut.py`).

What can be taken from it: fix one formal constraint for the whole film, then ask of every shot only one thing, whether its own shape carries the arc.

## 2. What was measured

We did not measure the reference films. The numbers are *China*'s, from its measurement of the Opus 5.5 and Fable 5.2 launch films (`教程.md` §2 in the reference repository), and they are background only:

| Metric | Opus | Fable | *China* V5 | The rule it became there |
|---|---:|---:|---:|---|
| Interquartile range of the apex height (% of frame height) | 1.7 | 1.6 | 5.2 | every apex on one line, 50.5 % |
| Shots with formed objects in the upper half | 3 % | 10 % | 58 % | one field of colour above the arc |
| Light change across a cut, median ΔL* | 37 | 35 | 16 | the light flips at the cut |
| High-frequency detail (Laplacian variance at 480p) | 803 | 75 | 1970 | little detail; readable in 0.2 s |

What we built from them:

- The line: `LINE = .505` in `engine/lock.py` (its comment: Opus median .504). The framer puts the arc's vertex at 50 % of the width and on that line (`engine/render.py`, `framing`).
- The checker: `analysis/arccheck.py` reads a silent film, samples three frames a shot (first, middle, last), runs `lock.detect` on each and passes the shot when all three apexes are within ±0.01 of the line. Per-subject tolerances are written in `TOLERANCE` with their reason: Tesla 3 % (a dancing plasma), Šargan and Kopaonik 1.5 % (the detector flips between two edges); Uvac has its own search window in `WINDOWS`.
- On our films (*re-run*): r1 and r2 pass 14/14 within ±0.01 (`out/measure-silent.mp4`, `out/measure2-silent.mp4`); r3 passes 13/14 (`out/measure3-silent.mp4`), see §12.
- Two of the reference's rules were applied only in r3 (`cuts/cut_r3.py`): the upper half calmed by `dof`, and only what naturally moves, moves. The ΔL* rule was not applied: our cuts follow the light of one day instead (`cuts/cut_r2.py`).

## 3. Plates

- The tool is `tools/dashscope.py` on Alibaba Cloud Model Studio. The jobs are `tools/prompts/stills_candidates.json` (30 jobs, keys `<name>_a` and `<name>_b`) and `tools/prompts/stills.json` (15 jobs, one a subject); the id `qwen-image` in the files is sent as `qwen-image-3.0-pro` (`ALIASES` in `tools/dashscope.py`).
- The price is $0.04 an image up to 2,250,000 px and $0.075 above (`PRICES` in `tools/dashscope.py`, checked on the Model Studio page on 2026-12-29). Two sizes: 2560×1440 for four subjects (Uvac, Žeželj, Tesla, the plain), 2000×1125 for the rest.
- Two candidates a subject, from the same prompt and without a seed: 26 images for 13 subjects, $1.32 (8 × $0.075 + 18 × $0.04). Petrovaradin and Studenica came later, two each, $0.16 (`tools/ledger.jsonl`). A first call under the id `qwen-image-3.0` failed with "Model not exist" and was not billed.
- The agent's own ImageGen tool was tried first and refused with HTTP 403 / code 112, no image credits on the plan (`AGENTS.md`, step 3).
- The sheet: `analysis/candidates.py` draws the detected arc on every candidate, `study/candidates.jpg`, and prints vertex x and y, sag, tilt, score and the cover scale each would need (*re-run*: `fruska_b` 0.514 / 0.238, sag 0.220, score 0.975, cover 2.04; `subotica_b` score 0.362).
- The picks (`plates/<name>.png` is byte-identical to the chosen candidate): uvac a, zezelj b, tesla a, sava_dome b, derdap a, sargan b, golubac b, fruska b, confluence b, plain a, tara b, subotica b, kopaonik b; petrovaradin b, studenica b.
- Every prompt still ends with the composition sentence ("a single dominant convex curve spanning most of the frame width, its highest point near the vertical centre of the image"). That is the practice *China* warns about; it passed here because the subjects were arcs already, and it failed once (§4).

## 4. The lock

`engine/lock.py` finds each plate's arc as a parabola and `engine/render.py` frames it. Our change: the default search window is wide, "our plates' arcs are whole shapes (bridge, dome, river loop), not thin horizon lines" (`engine/lock.py`), and `HINT` holds the two windows we had to set:

- `'sargan': ((.15, .42), (-.02, .4))`, the loop's top, not the lower stretch of the track. Without it the detector sat at vertex y 0.574; with it 0.307 (*re-run*; `lock.json`).
- `'studenica': ((.0, .42), (.02, .6))`, the dome itself, not the roofline below it: 0.564 without, 0.256 with.

The vertex heights of the picked plates run from 0.188 (Đerdap) to 0.433 (the plain) of the plate height (`lock.json`); *China*'s ran from 0.342 to 0.583.

The framer scales by the larger of the cover scale and the scale at which the arc sags `sag` (0.15 of the height) at the frame edges, capped at `smax` 1.4, then moves the vertex onto the line (`engine/render.py`, `framing`).

The `dc` fits. On some plates the fitted arc sits below the visible apex, and `dc` lifts the arc used for framing (`cuts/cut_r1.py`): Tesla −0.0137 and Đerdap −0.0239, from re-detecting the apex on the first frames `gen/first/tesla.png` and `gen/first/derdap.png` (0.505 and 0.503, `lock.json`); Golubac −0.0086, proposed by `analysis/tune_dc.py` from the r1 bare render; Šargan 0.0, because the detector flips between the track edge and the viaduct top and 0 reads on the line by eye. On Petrovaradin the apex sits at `xv = .63`, right of centre, so the word clears the clock tower.

## 5. First frames and clips

- **First frames.** `python3 engine/render.py --cut cut_r1 --first <clips>` writes `gen/first/<clip>.png`, 1920×1080, the plate at the shot's framing, and prints where its apex lands. The step also writes each first frame's arc to `lock.json` exactly (the plate's arc through the same affine; the detector on a first frame flips to a shoulder, Kopaonik), so the renderer knows where the word sits: Žeželj 0.506, Tesla 0.505, Đerdap 0.503, confluence 0.507, the plain 0.505, Tara 0.505, Petrovaradin 0.505.
- **Clips.** Wan 3.0 image-to-video on Model Studio (`wan3.0-video`), 720P, 5 s, $0.10 a second, so $0.50 a clip (`tools/ledger.jsonl`): 1280×720 at a native 30 fps, 150 frames each (*re-run*: ffprobe on `gen/video/*.mp4`). The prompt names one action and locks the camera (`tools/prompts/videos.json`); the first frame goes inline as a data URI, `audio: false`, `prompt_extend: true` (`tools/dashscope.py`, `video_body`). Four clips on 2026-12-29 between 14:48 and 14:54, the fifth (the wheat under the title) at 18:51 for r3.
- 1080P, $0.20 a second, was declined for now by the author; every clip in `tools/ledger.jsonl` is 720P.
- **Retime.** `tools/retime.py <clip> <first> <count> -1`: `-1` means no dropped frames, so the script is a plain 30 → 24 fps resample (5 s: 150 frames in, 120 out) by bidirectional optical flow, graded and enlarged to 1920×1080 (`tools/retime.py`). It wrote `gen/retimed/<clip>/NNN.png`: 26 frames for Žeželj, Đerdap and the confluence, 24 for Tesla, 36 for the plain. `analysis/cadence.py` finds no drop judder to repair, because Wan's 30 fps is native.
- **The `dy` ramps.** The crest drifts through every clip, and `analysis/framefit.py` proposes the shift that keeps it on the line, one for the first frame and one for the last: Žeželj −1 → 40 px, Tesla 151 → 288 px, Đerdap 0 → 3 px, the confluence −1 → −4 px (`cuts/cut_r1.py`), the wheat 4 → 4 px (`cuts/cut_r3.py`). The clip shots are `kind='frames'`, `graded=True`, `sharpen=.35`, since the 720P frames are enlarged 1.5 times.

## 6. Code-made shots

`engine/render_fx.py` has six effects, every frame a pure function of the shot's progress `t`, with its randomness seeded. In r3 (`cuts/cut_r3.py`, `cuts/cut_r1.py`):

- **Water** on Uvac at 35 % (`fx_amount`): five to seven thin light-trails running along meander curves in the lower 40 % of the frame.
- **Gold** on Saint Sava: a warm sweep crossing the dome band from left to right, with eight to twelve dust motes that catch the light.
- **Steam** on Šargan at 45 %: at full strength the locomotive's steam buried the loop (`cuts/cut_r1.py`); ten to fifteen wisps rise 95–150 px from the chimney.
- **Mist** on Fruška Gora: four to six soft fog bands drifting at different speeds.
- **Embers off.** Golubac and Kopaonik carry none: "embers without a fire are 'fake'" (`cuts/cut_r3.py`). The ink stroke was switched off shot 13 in r1 already.
- **Depth of field** above the arc (`dof` 2.5) on Uvac, Šargan, the confluence and Fruška: sharp from the arc down, blurred up into the sky (`engine/render.py`, `still_base`). On the confluence, a frame shot, the key is set but has no effect.
- **The camera.** A push from 1.00 to 1.05 on every still and code shot (r2: 1.03 on the body), `vpush` .02 to .04 on the frame shots, `punch` .025 on shots 3, 7 and 10 (only still and code shots react to it), and a shade of .65 under each of the four words (`cuts/cut_r2.py`, `cuts/cut_r3.py`).

The principle kept from the reference: only what naturally moves, moves, and the picture itself is never warped (`engine/render_fx.py`).

## 7. The bowl

`blender/hero.py` builds the Zlakusa bowl from an empty scene, with a cream ornament drawn in numpy and plums beside it. The far rim is the arc: the camera is aimed so that the rim's apex lands at 50.5 % (`RIM_TARGET_Y`), 12° above, an 85 mm lens 0.76 m from the axis, a 10° orbit over the shot, 128 samples, Cycles on the GPU, AgX; 20 frames at 24 fps, about 20 s a frame (`blender/hero.py`; `docs/workflow-log.md`, *Setup*). `lock.detect` on frames 0, 10 and 19 gave the rim apex at 0.505, 0.505 and 0.504.

The bowl was made in the morning, reworked at 16:52 and 17:01 (a linen cloth, dark clay under a cream ornament, warm key light; the camera lowered to 12° so the ornament band stays in frame below the crest; commits `7ba999b`, `b747acc`), and r2 was re-rendered with it as shot 10, arccheck 14/14 (commit `29b74de`).

Then it went out at the author's wish: 13 shots, `END` 266 (commit `b8a0a4c`; `cuts/cut_r2.py`), and its slot went to the Studenica dome, 18 frames, `END` 284 (commit `3a583fb`). No shot of r3 reads `blender/hero_frames`; the twenty frames are still on disk.

## 8. Titles

- `engine/lettering.py` rasterises macOS Times (`/System/Library/Fonts/Times.ttc`) at four times the size and filters down; the height is the capital height in pixels. Times carries š, đ, č, ć and ž as it is; hand-coded glyph masters are not made.
- `engine/titles.py`: the title at 200 px and the tagline words at 128 px (r1 had 150 and 96; "the author found the r1 sizes hard to read"), a weight of 1.3 px of dilation, a 2 px dark contour at 75 % so a word reads over trees and ornament, cream ink (235, 228, 210), tracking .03, an 8-frame fade-in.
- Each word bends along its own shot's arc (`engine/render.py`, `screen_arc`): the mask is shifted column by column along the parabola, the tilt capped at 11° (`MAXTILT`). The title's box is centred 0.115 of the height above the arc, the words 0.095 (`LIFT_TITLE`, `LIFT_TAG`); a word wider than 0.7 of the width is scaled down. A shade of .65 darkens the plate under the ink (`cuts/cut_r2.py`).
- `TITLES = (('Srbija', 172, 198), ('Više', 198, 226), ('od', 226, 254), ('viđenog', 254, 284))`; `CREDIT`: `@acailic` from frame 268 over a 12-frame fade, 40 px, centred at 0.895 of the height, opacity .72 (`cuts/cut_r2.py`, kept by `cuts/cut_r3.py`). The variants tried are on `study/text-variants.jpg`.

## 9. The music

- **Takes.** Lyria 3 (`google/lyria-3-clip-preview`) through OpenRouter, $0.04 a take, a hard cap of $3 (`audio/lyria_request.py`). Four solo prompts, frula, church bell, tapan and gusle (`audio/prompts/*.txt`). Music was first deferred by the author (`AGENTS.md`, *Costs*) and then made: 24 calls, 22 with audio, $0.88 (`audio/ledger.jsonl`); two calls returned no audio and cost nothing.
- **The screen.** `audio/screen.py` writes one line a take into `study/lyria-takes.md`: length, peak and RMS, key, tuning, tempo, onsets a second, brightness, and the notes pYIN hears. By those numbers four takes were chosen, frula5, bell5, tapan3 and gusle3, and copied under the names `audio/score.py` loads, frula1, bell1, tapan1, gusle1 (identical MD5, *re-run*). The round-1 table is in commit `029ebd6`; the sheet now lists the round-2 takes, described in `docs/music-notes.md`.
- **Onsets.** `audio/fill_onsets.py` measures them into `audio/onsets.json`: 36 flute notes, 21 bell strikes, 21 drum strokes (low or high, by spectral centroid), 23 gusle notes.
- **The arrangement** (`audio/score.py --cut cut_r3`; the timeline comes from the cut module). A drum stroke punches shot 3 at frame 36; strokes fall on the cuts from shot 6; a quiet pulse marks the beats between them. The bell rings from frame 156, the shot before the title, up to the title; a sub drone sits on the flute's lowest note (D, midi 62) with a swell on every beat; a gusle bed is crossfaded from 6.5 s to the title and again under the tagline; a tapan roll closes up in the last 0.35 s before the title, 0.115 to 0.055 s apart, rising from −18 to −9 dB. Everything stops within 10 ms on the title frame, 172 (7.167 s). Then one bell stroke on the title (new in r3), the flute's low note returns at frame 204 (8.5 s), and the last bell at frame 254 (10.583 s) rings to the end. The beat grid starts at 96 BPM and reaches 112 at the title (`ramped_beats`, gain 16; `--no-ramp` keeps it flat). A synthesised hall, a soft-knee limiter and two-pass loudnorm end at −14.8 LUFS and a true peak of at most −1.3 dBTP; 48 kHz stereo, exactly as long as the film.
- **Measured** (*re-run*): −14.80 LUFS, −2.29 dBTP, LRA 5.2 on `out/Srbija-r3.mp4`.
- **Heard.** The agent cannot hear. It looked at `study/score-r2-envelope.jpg`; the author listens.

## 10. Versions

| Version | When, 2026-12-29 | Frames | What changed | Record |
|---|---|---|---|---|
| r1 | 15:20 | 264, 14 shots, 11.0 s | The pilot as planned in `cuts/cut.py`; Tesla and Đerdap first frames re-detected and `dc` set; four clips retimed and used as frame shots with `dy` ramps; Petrovaradin for shot 13; arccheck 14/14 on the bare render | `cuts/cut_r1.py`; commit `dcaef74` |
| r2, first cut | 16:38 | 286, 14 | The author's notes on r1: words bigger, bolder, with a contour and a shade, 28 / 28 / 30 frames each; the body in the order of one day's light (dawn, morning, day, golden hour, blue hour, night); a push on every shot; the Lyria takes screened | `cuts/cut_r2.py` at `029ebd6` |
| r2, bowl corrected | 17:10 | 286, 14 | The Zlakusa bowl rebuilt and r2 re-rendered with it as shot 10; arccheck 14/14; scored | commits `29b74de`, `a24323d` |
| r2, bowl out | 17:37 | 266, 13 | The bowl removed at the author's wish; the score follows the cut | commit `b8a0a4c` |
| r2 | 18:12 | 284, 14 | The bowl's slot goes to the Studenica dome; re-rendered, re-scored, re-muxed | commit `3a583fb` |
| r3 | 19:12 | 284, 11.83 s | The reference's rules: depth of field above the arc, no embers, water at 35 %, a push of 1.00 → 1.05 on every still, the title over a Wan clip of the wheat; a tempo ramp and a title stroke; arccheck 13/14 | `cuts/cut_r3.py`; commits `cca27db`, `06217df` |
| r3b | 21:00 | 284, 11.83 s | After the cut-off of this tutorial: the same picture, the score's round 2 with a trumpet and a violin voice (`audio/score.py --voices`); muxed | commit `af05236`; `docs/music-notes.md` |

## 11. Costs

| Item | Count | Unit price | Total | Source |
|---|---:|---:|---:|---|
| Qwen-Image 3.0 Pro, 2560×1440 (2k tier) | 8 | $0.075 | $0.60 | `tools/ledger.jsonl` |
| Qwen-Image 3.0 Pro, 2000×1125 (1k tier) | 22 | $0.04 | $0.88 | `tools/ledger.jsonl` |
| Wan 3.0, 720P, 5 s a clip | 5 | $0.10 a second | $2.50 | `tools/ledger.jsonl` |
| Lyria 3 clip, OpenRouter | 22 | $0.04 | $0.88 | `audio/ledger.jsonl` |
| **Total through r3** | 57 paid results | | **$4.86** | both ledgers, *re-run* |

The estimate in `AGENTS.md` was $3.32 (plates $1.32, four clips $2.00, music deferred). Blender, ffmpeg and the renders ran on the author's machine and cost nothing. After r3 the two ledgers kept growing, outside this account: 10 trumpet and violin takes ($0.40) and 30 plates for the full film ($1.20), so at 21:05 they read $6.46.

## 12. Not achieved yet

- **Kopaonik, shot 14.** Its summit reads 0.448 at mid-shot in r3, 5.7 % above the line (`analysis/arccheck.py`, *re-run*); r2 read 0.501. The 5 % push is the shot's only change between the two bare renders. It needs a `dc` from `analysis/tune_dc.py`, or a search window.
- **The full film**: 36 shots and 576 frames; `docs/full-film-shotlist.md` is a draft with open questions for the author.
- **The release**: the files are made (`release/`, by `export.sh r3`) but nothing is published, no GitHub Release, and the repository is private (`docs/workflow-log.md`, *Decisions*).
- **1080P clips**, declined for now; the 720P frames are enlarged 1.5 times and sharpened.
- **The author's listening and sign-off of r3** are not on record, and the *Versions* and *Costs* tables of `docs/workflow-log.md` are still empty; the version lines are in the commit log.
- **The bowl** is built and reworked, and unused.
- **The film was never watched** by the agent at normal speed with sound; pace and readability rest on measurements and on the author.
- **The reference films** were not measured by us; their numbers are *China*'s.
- **The lettering** is the system Times, without hand-coded masters, and the tagline exists in Serbian Latin only.

## Run it yourself

You need Python 3.11 in a venv (`pyproject.toml`), ffmpeg, Blender 5.1.2, Times on macOS, and the keys `DASHSCOPE_API_KEY` and `OPENROUTER_API_KEY` in `.env` (`setup_wizard.sh`). With new assets, follow `AGENTS.md` from the plates on and measure everything again. With the assets as they stand, r3 is four commands:

```bash
.venv/bin/python engine/render.py --cut cut_r3 --nofx --name measure3        # the bare framing: out/measure3-silent.mp4
.venv/bin/python analysis/arccheck.py out/measure3-silent.mp4 --cut cut_r3
.venv/bin/python engine/render.py --cut cut_r3 --name r3                     # out/r3-silent.mp4, out/timeline-r3.json
.venv/bin/python audio/score.py --cut cut_r3 --out audio/score-r3.wav
```

The mux is the `ffmpeg` line of step 12 in `AGENTS.md` with the r3 names; `./export.sh r3` makes the release files and `docs/contact-sheet.jpg`.
