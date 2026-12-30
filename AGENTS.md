# AGENTS.md: making "Srbija"

These instructions are for the AI agent (Claude Code, Codex, Qoder) working in this repository. The goal is a Serbian analog of zahT3's 24-second film *China*: every shot carries a convex arc whose apex lands at 50.5% of the frame height ("the arc is the horizon"), every cut is a hard cut, 1920×1080 at 24 fps. The pilot is 14 shots, 264 frames, 11 s; the full film is 36 shots, 576 frames, 24 s. The released film is the 12-second cut, `cuts/cut_dyn12.py`: 14 shots, 292 frames. The pipeline below documents the pilot, and every later cut was made with the same steps.

Generated assets are not in the repo; everything is regenerated and will differ from any earlier version, so every asset-tuned parameter must be re-measured.

The command lines below are the contract between the scripts. If a script's header disagrees with this file, the header wins and this file is fixed in the same commit.

## Rules

3. **Keys only from the environment.** `DASHSCOPE_API_KEY` (Alibaba Cloud Model Studio: Qwen-Image stills, Wan 3.0 video; optional `DASHSCOPE_WORKSPACE_ID` and `DASHSCOPE_REGION` — the key and the endpoint must share the region) and `OPENROUTER_API_KEY` (Lyria). Never print them, never write them into a file, a log or a commit. If one is missing, stop and name the variable.
4. **Send a third party only what the step needs.** Prompts, and for the video model the first frames. Nothing else from the author's machine is uploaded.
5. **Downloads ask first.** Give the file name, the source and the size. Reference films are not needed; do not download them.
6. **Blender scenes only from `blender/*.py`.** Never edit a `.blend` by hand.
7. **Never edit `cuts/cut.py` after the pilot is locked.** Tune in a new file beside it, `cuts/cut_r1.py`, `cuts/cut_r2.py`…, as `SHOTS=copy.deepcopy(cut.SHOTS)`: keep `TITLES`, `START`, `END` and `CREDIT` from the module above and change only the shots that need it.
8. **Measure after every step** with the commands under *Acceptance*. Don't guess, and never hand the author an unmeasured version.
9. **Keep attribution.** The end credit is `CREDIT = "@acailic"` until the author confirms the handle. The README credits zahT3's *China* for the workflow and code, and Anthropic's Opus 5.5 launch film for the cutting approach and the arc-as-horizon idea. The tagline words are our own; never copy *There's / more to / discover*.
10. **Watching and listening belong to the author.** You cannot watch at normal speed with sound, and you cannot hear. At every **STOP**, hand over the image or the numbers and wait for an answer.
11. **When the author describes a feeling, measure first.** Measure how the reference achieves it, explain the mechanism in numbers, and only then change anything. Don't add the effect literally.
12. **Pick subjects that already have the arc.** Don't force the shape with prompts: a landscape bent into a dome looks fake, and a line left to wander becomes a slope that cannot hand over at the cut. Silhouettes only, no recognisable faces.
13. **Every shot must be read at a glance — the readability gate.** Before a render reaches the author, run `python3 analysis/readability.py out/<name>-silent.mp4 --cut <cut> --sheet study/readability-<cut>.jpg` and look at the sheet yourself: a clip must start on the composition of its first frame (not an abstract close-up), a Blender or frames shot must keep the whole object in frame (nothing cut at the bottom or the sides), and a dark shot must still show its subject. Born from two shots the author could not read (the potter's clay close-up, the cropped rakija glass). Fix the shot (different start frame, camera further back, another plate) before the author watches.

## Repository and environment

- All commands run from the repository root, and every script is named by its directory: `python3 engine/render.py …`, `python3 engine/lock.py …`, `python3 tools/retime.py …`. A cut table is named by its module, never by its path (`--cut cut_dyn12`); the entry points put `cuts/` on the import path themselves. `python3` in this file means the venv, `.venv/bin/python` (Python 3.11, made with uv; never the system Python or pip). Dependencies are in `pyproject.toml`.
- Layout, four groups: `engine/` is the film's engine — `engine/lock.py` (the arc detector, writes `lock.json`), `engine/render.py` (the renderer), `engine/titles.py`, `engine/lettering.py`, `engine/render_fx.py` (the code animation) and `engine/grade.py` (the colour print); `cuts/` holds every cut table — `cuts/cut.py` (the locked pilot), `cuts/cut_r1.py` … `cuts/cut_r4.py`, `cuts/cut_full.py`, `cuts/cut_full_r2.py`, `cuts/cut_short.py`, `cuts/cut_dyn.py`, `cuts/cut_dyn12.py`, `cuts/cut_dyn16.py`; `tools/` holds the generation and retiming code — `tools/dashscope.py`, `tools/orvideo.py`, `tools/orimage.py`, `tools/retime.py`, `tools/fillgaps.py`, `tools/evenspeed.py`, `tools/clipcheck.py`, `tools/wash.py` — with the job files in `tools/prompts/` and the ledger of every paid call at `tools/ledger.jsonl`; `gen/` holds only generated data, `gen/first/`, `gen/video/` and `gen/retimed/`. `lock.json` stays at the repository root.
- `blender` means `/Applications/Blender.app/Contents/MacOS/Blender` (5.1.2, Cycles). Homebrew's 5.3.1 is not used, for parity with the reference.
- ffmpeg 9.1. The credit line uses `/System/Library/Fonts/Times.ttc`; on another system ask the author which Times to use, because the glyphs change.
- If the renderer fails to load a library on macOS, try `DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib`.
- Create the directories the scripts do not create themselves: `mkdir -p out study plates gen/first gen/video gen/retimed gen/audio`.
- `.env` holds the keys and is gitignored; `setup_wizard.sh` writes it and, with `--smoke`, runs the free quote of the plate batch (nothing is spent; real generation always needs `--yes`).

## Before starting, the author provides

1. `DASHSCOPE_API_KEY` (Alibaba Cloud Model Studio, https://modelstudio.console.alibabacloud.com/ → API Key) and `OPENROUTER_API_KEY` (https://openrouter.ai/keys), entered through `setup_wizard.sh`, never pasted into chat. Optional: `DASHSCOPE_WORKSPACE_ID`, `DASHSCOPE_REGION` (default ap-southeast-1).
2. The tagline: three words in Serbian Latin, one per word shot. **Decided by the author (2026-12-30): *Tek / se / otkriva*** — "Srbija, tek se otkriva", the reference's promise ("there's more to discover") said as a claim; set once in `cuts/cut.py` (`TAGLINE`), every cut inherits it. Seen and set aside: *Više / od / viđenog* (a literal translation, lifeless), *Zemlja / koja / diše*, *Moraš / da / vidiš*, *Srce / na / dlanu*, *Otkrij / je / prvi*, *Sve / još / čeka*, *Svet / tek / saznaje*, *Sve / tek / dolazi* (the sheets `study/tagline3.jpg`, `study/print.jpg`).
3. Confirmation of the credit handle (`@acailic`). A chosen word that needs š, đ, č, ć or ž means `engine/lettering.py` needs masters for those glyphs (fallback: Times).

## Pilot pipeline

Shots (start + length): 1 Uvac meanders 0+18 · 2 Žeželj bridge 18+18 · 3 Tesla coil 36+16 · 4 Saint Sava dome 52+16 · 5 Đerdap 68+18 · 6 Šargan Eight 86+16 · 7 Golubac 102+16 · 8 Blender bowl 118+20 · 9 Fruška Gora 138+18 · 10 Sava–Danube confluence 156+18 · 11 title *Srbija* over the Vojvodina plain 174+24 · 12–14 tagline words on Tara, the Subotica synagogue dome and Kopaonik 198+20, 218+20, 238+26. Video shots: 2, 3, 5, 10. Match cuts: 2→3, 4→5, 8→9. The music stops on the title frame (174); one low flute note returns about 32 frames later.

1. **Read the cut table.** The tables live in `cuts/`; this one-liner adds the directory to the path itself, while `--cut` on the engine's and the analysis scripts' commands takes the bare module name. Must print 14 rows; the last shot starts at frame 238 and is 26 frames long.
   ```bash
   python3 -c "import sys; sys.path.insert(0, 'cuts'); import cut; [print(r['shot'],r['start'],r['frames'],r['kind'],r.get('plate'),r.get('clip'),r.get('src')) for r in cut.schedule()]"
   ```
2. **Blender bowl reference.** One frame of the Zlakusa bowl; the rim is the arc. Check that the rim is convex with its apex near the middle of the width.
   The bowl left the film in r2 and `blender/hero.py` is not in the repository: skip this step and step 9 unless you write a scene of your own (`blender/rakija.py` is a working example).
3. **Plate candidates.** Two per subject, quoted first.
   ```bash
   python3 tools/dashscope.py quote tools/prompts/stills_candidates.json plates   # free: all 26 candidates
   python3 tools/dashscope.py image tools/prompts/stills_candidates.json plates <names…> --yes
   ```
   Measure and sheet them (free): `python3 analysis/candidates.py` → `study/candidates.jpg` with the detected arc on every candidate and a table (vertex x/y, sag, score, cover scale). The author picks; `python3 analysis/candidates.py --pick uvac=a zezelj=b …` copies the chosen ones to `plates/<name>.png`.
   **STOP:** `study/candidates.jpg` and the table; the author picks.
4. **Lock, pass 1.** `engine/lock.py` measures the arc in each plate, merges the result into `lock.json` and writes `study/lock.jpg`. Plate names are bare (`plates/uvac.png` is `uvac`), so lock.json keys match `cuts/cut.py`. Always list the names; with no arguments it runs every name in `HINT` and fails on a missing image. The yellow line must sit on the real arc; if it grabbed the wrong one, give that plate a search window in `HINT` and run again.
   ```bash
   python3 engine/lock.py <names…>
   ```
   **STOP:** `study/lock.jpg`.
5. **Lettering and hand plates, then lock pass 2.** `engine/lettering.py` draws the glyph masters for *Srbija* and the three tagline words (diacritics only if the chosen words need them). Hand-composed plates (the title over the plain, framed stills) put the apex at 50.5% using the offsets computed from `lock.json`.
   ```bash
   python3 engine/lettering.py --text "Srbija" --out study/lettering-title.png
   python3 engine/lettering.py --text "<word>" --out study/lettering-tag<i>.png   # i = 1..3
   python3 engine/lock.py <hand plates…>
   ```
   **STOP:** the lettering and the new `study/lock.jpg`.
6. **Cut table and first frames.** Create `cuts/cut_r1.py` per rule 7 with no parameter changes yet. Render the first frame of each video shot at the shot's framing; its apex must be at 50.5%, otherwise change that shot's `dc`, `xv`, `sag`, `smax` in `cuts/cut_r1.py` and redo the frame. From here these four parameters are fixed for the video shots and the per-frame shots: the clip's arc comes from the first frame, and the lettering follows the same arc.
   ```bash
   python3 engine/render.py --cut cut_r1 --first <clips…>   # -> gen/first/<clip>.png + its exact arc in lock.json
   ```
   The first frame's arc is written to `lock.json` by this step (the plate's arc through the same affine, never detected: on a first frame the detector flips to a shoulder). A video shot without a lock entry gets no arc and its word falls back to the middle of the frame — `screen_arc(shot)` returning None is a bug, not a style.
   **STOP:** all first frames.
7. **Clips.** Generate each video shot from its first frame, quoted first.
   ```bash
   python3 tools/dashscope.py quote tools/prompts/videos.json gen/video <clips…>
   python3 tools/dashscope.py video tools/prompts/videos.json gen/video <clips…> --resolution 720P --yes
   ```
8. **Judder and retime.** For every clip: `analysis/cadence.py` and `tools/clipcheck.py`, which writes `study/clip-<clip>.jpg` (the arc's distance from the line). Retime only what the measurement shows as a visible step. The phase passed to `tools/retime.py` and `tools/fillgaps.py` is the cadence phase minus one (mod 4); the reference got this wrong once and shipped it. Measure again after every retime, `fillgaps` and `evenspeed`: the phase ratio must be 0.9–1.1. Wan 3.0 clips are native 30 fps (cadence.py reports them even): resample each with `python3 tools/retime.py <clip> <first> <count> -1` (the `-1` means no dropped frames) and use the result. A retimed shot becomes `kind='frames'` with `src` pointing at `gen/retimed/<clip>/`, `first=0, dy=0`.
   ```bash
   python3 analysis/cadence.py gen/video/<clip>.mp4
   python3 tools/clipcheck.py <clip>
   ```
9. **Blender hero (shot 8).** Historical, see step 2: 20 frames of the slow turn, written to `blender/hero_frames/`.
10. **Retune and sheet.** Tune `cuts/cut_r1.py` against the new assets: `inp` (clip frame the shot starts on), `vz` (zoom about the anchor), `dy` (per-frame shot shift), `vpush` (slow push), and `dc`, `xv`, `sag`, `smax` for stills and code shots. Then the sheet: one frame from the middle of each shot, the 50.5% scale on the left.
    ```bash
    python3 engine/render.py --cut cut_r1 --sheet 9 27 44 60 77 94 110 128 147 165 186 208 228 251   # -> study/<cut>-sheet.jpg
    ```
    **STOP:** `study/<cut>-sheet.jpg`.
11. **Silent render.**
    ```bash
    python3 engine/render.py --cut cut_r1 --name r1   # -> out/r1-silent.mp4, out/timeline-r1.json
    ```
    Run the *Acceptance* checks. **STOP:** the author watches.
12. **Music and mux.** Quote Lyria: 4 stems (frula, church bell, tapan, gusle), about 30–45 takes at $0.04, hard cap $3. Generate solo takes (ensemble prompts do not work; about one take in three is usable), look through each take with `audio/pick.py`, measure the hits with `audio/strokes.py` and the melody onsets with `audio/notes.py`, then write `audio/onsets.json` from these measurements (`python3 audio/score.py --dump-template` writes the skeleton; the file is committed because it documents the measurement), never from an earlier version. The arrangement itself (drop on the title frame, the low note 32 frames later, tapan rolls, gusle bed, sub-drone, reverb, −14.8 LUFS) is `audio/score.py`; its gains and note choices need the author's ear once real takes exist.
    ```bash
    python3 audio/lyria_request.py --clip audio/prompts/<stem>.txt <stem><n> --out gen/audio
    python3 audio/score.py --dump-template   # once: audio/onsets.json skeleton, then fill it from the measurements
    python3 audio/score.py   # -> audio/score.wav, 48 kHz stereo, 11.0 s, -14.8 LUFS / TP -1.3
    ffmpeg -v error -y -i out/r1-silent.mp4 -i audio/score.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart out/Srbija-r1.mp4
    ```
    **STOP:** the author listens.
13. **Sign-off.** After any fix, measure the whole film again (*Acceptance*) before handing it back. **STOP:** the author signs off.
14. **Log.** One line in the *Versions* table of `docs/workflow-log.md` (version, date, frames, what changed, cost) and every expense in its *Costs* table. Save anything done by hand as a script, or write its parameters down.

## Acceptance

The agent measures these itself. The author judges the picks, the lock, the first frames, the sheet, the pace and the score.

- Silent film is 1920×1080, 24 fps, 264 frames (576 for the full film):
  ```bash
  ffprobe -v error -select_streams v -count_frames -show_entries stream=width,height,r_frame_rate,nb_read_frames -of csv=p=0 out/r1-silent.mp4
  ```
- Every shot's apex at 0.505H ± 0.01H: `python3 analysis/arccheck.py out/r1-silent.mp4` prints the apex per shot and fails outside the band. Also by eye: `study/lock.jpg` (plates), `study/clip-*.jpg` (clips), `study/<cut>-sheet.jpg` (the film).
- No judder: `python3 analysis/cadence.py <clip>` on every retimed clip; phase ratio 0.9–1.1.
- Loudness: `ffmpeg -i out/Srbija-r1.mp4 -af loudnorm=print_format=json -f null -` gives −14.8 LUFS ± 0.3 integrated and true peak ≤ −1.3 dBTP.
- `out/timeline-r1.json`: the 14 shot starts match `cut_r1.schedule()`.
- A fix to any clip or shot means measuring it again, and the whole film again after the mix.

## Costs (pilot, Alibaba Cloud Model Studio international; `tools/dashscope.py quote` prints the live numbers from its PRICES table — verify them on the Model Studio pricing page before every batch)

Unit prices as of 2026-12; the quote before each charge is what counts. Each item generated once, no retries, unless said.

| Item | Unit price | Pilot | Full film |
|---|---|---|---|
| Qwen-Image 3.0 Pro (Model Studio) | $0.04 / image up to 2,250,000 px (1k tier), $0.075 above (2k tier) | 8 hero candidates at 2560×1440 ≈ $0.60 + 18 at 2000×1125 ≈ $0.72 → $1.32 | ~26 subjects × 2 ≈ $2.6 |
| Wan 3.0 `wan3.0-video` (Model Studio) | $0.05 / $0.10 / $0.20 per second at 480P / 720P / 1080P; `-prime` $0.068 / $0.14 / $0.28 | 4 clips × 5 s at 720P ≈ $2.00 (the Singapore free quota of 30 s may cover them; the quote does not count it) | 14 clips ≈ $7 |
| Lyria clip (OpenRouter) | $0.04 / clip | deferred by the author: the pilot renders silent until an `OPENROUTER_API_KEY` is provided | 30–45 takes ≈ $1.20–1.80, cap $3 |

Pilot ≈ $3.30 (plates $1.32 + video $2.00, music deferred); the full film ≈ $10–20 more. Model ids on the author's workspace, checked 2026-12-29: `qwen-image-3.0-pro`, `wan3.0-video`, `wan3.0-video-prime` exist; `qwen-image`, `qwen-image-3.0`, `qwen-image-2.1-*` and `wan2.x` do not.
