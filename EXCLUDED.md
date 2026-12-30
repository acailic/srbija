# What is not in the repository

This repository holds the code, the prompts, the contact sheets and the documents. The generated material, the renders and the keys are not in git: `.gitignore` lists them, and a clone has none of them. All paths are relative to the repository root; sizes are those of the author's disk on 2026-12-30 and will differ elsewhere. How to rebuild the film is in [AGENTS.md](AGENTS.md); what each number cost is in [docs/workflow-log.md](docs/workflow-log.md) and in the two ledgers.

## Working sheets and the first Blender scene

Some documents and docstrings name measurement sheets that were not kept, such as `study/r3-review.md`, `study/motion-short.md`, `study/arccheck-full.jpg` and `study/text-variants.jpg`. They are outputs of the scripts in `analysis/`, not sources. `blender/hero.py`, the pottery bowl of the first pilot, is not here either: the bowl left the film in r2.

## Reference films

The two launch films that *China* measured (Anthropic's Opus 5.5 and Fable 5.2) are copyrighted, and we never downloaded them. The repository holds only the numbers *China* published from them (`教程.md` §2 of the reference repository, quoted in [docs/tutorial.md](docs/tutorial.md)), no frame and no sound of either, and no measurement of our own of them.

## Generated material and renders

| Not in git | Size | What it is | How it comes back |
|---|---:|---|---|
| `plates/`, `plates_ext/` | 358 + 84 MB | The plates: 15 picked ones named `<name>.png` and their candidates, the plates of the full film, and the plates extended with sky so no shot zooms past 1.25× (`plates_ext/`, from `analysis/extend_plates.py`) | `python3 tools/dashscope.py quote tools/prompts/stills_candidates.json plates`, then `image … --yes` with the names (`tools/orimage.py` for the Gemini plates); the author picks on `study/candidates.jpg`; `python3 analysis/candidates.py --pick uvac=a …` copies the picks; `python3 analysis/extend_plates.py` extends. New pictures differ: there is no seed |
| `gen/first/` | 57 MB | 24 first frames, 1920×1080, one per clip shot | `python3 engine/render.py --cut cut_rN --first <clips>`; the step writes each frame's arc to `lock.json` itself |
| `gen/video/` | 63 MB | 17 clips: Wan 3.0 from Model Studio (1280×720, 30 fps, 5 s) and Veo 3.1 lite through OpenRouter (1280×720, 24 fps, 4 s, 96 frames) | `python3 tools/dashscope.py video tools/prompts/videos.json gen/video <clips> --resolution 720P --yes`; `python3 tools/orvideo.py quote tools/prompts/videos_or.json gen/video <clips>` then `… --yes` |
| `gen/retimed/` | 348 MB | The Wan clips resampled to 24 fps as PNG sequences, graded, 1920×1080 | `python3 tools/retime.py <clip> <first> <count> -1` |
| `gen/wash/` | 87 MB | The painting wash, 24 frames of 1920×1080 (shot 11 of the 12-s cut) | `python3 tools/wash.py dl/petrovic.jpg gen/wash` |
| `gen/audio/` | 22 MB | The Lyria takes as MP3 with a `.txt` beside each (the model's text), 32 takes | `python3 -I audio/lyria_request.py --clip audio/prompts/<stem>.txt <stem><n> <seed>`; the chosen take is copied to `<stem>1.mp3` and measured (`audio/fill_onsets.py`) |
| `blender/rakija_frames/` | 41 MB | The Blender glass of rakija, 20 frames; no cut reads them since the photoreal plate and its Veo clip replaced it | `blender -b --factory-startup --python blender/rakija.py -- blender/rakija_frames 20` |
| `audio/*.wav`, `audio/*.mp3` | 3.3 MB each | The rendered scores, `out/scores/score-<cut>.wav` among them | `python3 audio/score.py --cut cut_rN --out out/scores/score-rN.wav` |
| `out/` | 484 MB | The silent masters, the bare renders for the gates, the muxed films and their 720p copies, the `timeline-*.json` | `python3 engine/render.py --cut cut_rN --name rN` (add `--nofx` for a bare one), then the `ffmpeg` mux of `AGENTS.md` step 12 |
| `release/` | 455 MB | `Srbija-<v>-1080p.mp4`, `Srbija-<v>-720p.mp4` of every released version | `./export.sh <v>`; these go to a GitHub Release, not to git |
| `dl/` | 2 MB | `petrovic.jpg`, the painting the wash shot is made from, chosen from public-domain results of a Wikimedia Commons search | Downloaded again with the author's consent |
| `.env` | 299 bytes | `DASHSCOPE_API_KEY`, `OPENROUTER_API_KEY` and the Model Studio options | The author's own; `./setup_wizard.sh` writes it. Never committed, never printed; `.env.example` shows the names |

What stays in git from the generated work: `lock.json` (the measured arcs of the plates and the exact arcs of the first frames), `audio/onsets.json` (the measured onsets), `tools/ledger.jsonl` and `audio/ledger.jsonl` (one line per paid call: request id, model, price; no keys), and the sheets in `study/` and `docs/contact-sheet.jpg`. They are records of measurements and decisions, not material: nothing is rendered from them.

## What a reproduction has to measure again

Generation has no seed (`tools/dashscope.py`, `tools/orvideo.py`, `audio/lyria_request.py`), so new plates, clips and takes differ from ours, and every value that was tuned to the old ones is wrong for the new ones:

- **The lock.** `lock.json` is rewritten by `python3 engine/lock.py <names>` for plates and by `--first` for first frames; the HINT windows in `engine/lock.py` (`rakija2`, `kovac`, `uvac_wide`, `ajvar`, `kosarka`, `subotica`, `studenica`, `sargan`) and the windows and tolerances in `analysis/arccheck.py` were set for our plates' edges and may fit no others.
- **`dc`, `xv`, `dy`.** The crest offsets in the cut tables came from re-detecting the apex on our first frames and from `analysis/tune_dc.py` and `analysis/tune_dy.py`; `xv = .63` on Kopaonik was chosen for our summit. A new clip drifts its own way, and a clip that cannot be held on the line by a shift needs a new first frame.
- **The onsets.** `audio/onsets.json` holds the notes and strokes of particular takes; new takes are measured again with `audio/fill_onsets.py`, `audio/notes.py`, `audio/strokes.py` and `audio/pick.py`. `audio/score.py` refuses to run on a missing table.
- **The retime counts and windows.** `tools/retime.py <clip> <first> <count> -1` assumes Wan's native 30 fps; another model's cadence is measured first (`analysis/cadence.py`).
- **The model ids and prices.** `PRICES` and `ALIASES` in `tools/dashscope.py`, `tools/orvideo.py` and `tools/orimage.py` were checked on 2026-12-30; an id that is retired stops the run, and the author chooses another (`AGENTS.md`, *Repository and environment*).
- **The font.** `engine/lettering.py` rasterises `/System/Library/Fonts/Supplemental/Baskerville.ttc` (a macOS system font); on another system the words need another Baskerville or a Times, and their shapes change with it.

## History

The public history is one commit of 2026-12-30: the version-by-version story, with every number, is in [docs/workflow-log.md](docs/workflow-log.md), and the rules it taught in [LESSONS.md](LESSONS.md).
