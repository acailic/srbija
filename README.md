# Srbija

**A short film about Serbia, made by a coding agent. The author judges; the agent measures, writes, prompts, generates, renders and arranges the score.**

English | [Srpski](README.sr.md)

<img src="docs/preview.gif" alt="Srbija, the 18-second New Year 2027 greeting, silent preview" width="480">

*The preview is the New Year 2027 greeting (18 s, `cuts/cut_dyn16_ng27v.py`): the longer cut with place names, and fireworks drawn by code over Petrovaradin. Watch it with sound: [release v3.18](https://github.com/acailic/srbija/releases/tag/v3.18).*

**Watch.** The film is released, not committed: *Srbija*, the 12-second cut with its score, is [release v3.17](https://github.com/acailic/srbija/releases/tag/v3.17) — a 1080p and a 720p file, CC BY-NC 4.0, with notes on what changed. The earlier cuts sit beside it on [Releases](https://github.com/acailic/srbija/releases): one second a shot (v3.7), the 24-second full film (v1.1) and the 8-second cut (v3.0), each with its own notes.

The rule of the film: every shot carries a convex arc, and its apex lands on the same line, at 50.5 % of the frame height — the arc is the horizon. Every cut is a hard cut, so the arc of one shot hands over to the arc of the next, and the tagline *Tek / se / otkriva* rides on the arc of its shot. Fourteen shots, every one in real motion, and the sign-off *Srbija* with the flag beside it on the last picture: Uvac's meanders, the Šargan loop, Studenica's dome, Golubac, a glass of rakija, the kolo, the Žeželj bridge, a basketball drawing the arc in light, Tesla's arc, a painting wash, the plain under the title, Tara, Kopaonik, Petrovaradin.

## The cuts

The 12-second cut is the film (the author: shorter and dynamic, every shot readable at a glance). The one-second cut holds each shot for a second; the full film was the first complete version, stills with atmosphere among the moving shots; the 8-second cut was the first all-motion cut, and the author found it too fast. Every version is on [GitHub Releases](https://github.com/acailic/srbija/releases) with its notes; film and contact sheets are CC BY-NC 4.0.

## About

*Srbija* is 1920×1080 at 24 fps, made by a coding agent. The author only judges: says what he wants, picks the candidates, watches, approves every expense, listens and signs off. The agent does everything else: it measures the reference films, writes the prompts and the code, calls the generation models, renders, and arranges the score. A pilot of 14 shots, 11 seconds came first; then the full film of 36 shots, 24 seconds, and the 12-second all-motion cut of 14 shots, which is the film (the author: shorter and dynamic, every shot readable at a glance).

## Where to start

- [AGENTS.md](AGENTS.md): instructions for an agent — thirteen rules, the pipeline with its stops, acceptance commands and costs.
- [LESSONS.md](LESSONS.md): what the project learned, in 22 numbered rules with the file each lives in.
- [docs/workflow-log.md](docs/workflow-log.md): decisions, environment, one line per version, and what everything cost.
- [EXCLUDED.md](EXCLUDED.md): what is deliberately not in the repository and how it comes back.
- Licences: [LICENSE](LICENSE) (code, MIT), [LICENSE-DOCS.md](LICENSE-DOCS.md) (prompts and docs, CC BY 4.0), [LICENSE-FILM.md](LICENSE-FILM.md) (film, CC BY-NC 4.0).

## How it's made

- Stills: Qwen-Image on Alibaba Cloud Model Studio and Gemini image models on OpenRouter, two candidates per subject, the author picks; plates with a high apex are extended with sky by code so no shot zooms past 1.3×.
- Video: Veo 3.1 lite through OpenRouter (720p, native 24 fps) and Wan 3.0 on Model Studio (resampled to 24 fps by code), every clip generated from an arc-locked first frame the renderer made; a readability gate compares each clip's first frame with it.
- Text and code animation: the title and the tagline words are set in Baskerville by `engine/lettering.py`, bent on the arc, lit from the crest outward, their ink tinted by the plate; the painting wash is drawn by Python.
- Score: Lyria (via OpenRouter) generates solo takes; the music is one take of a Šumadija kolo tune on solo frula, played straight through the film with no gap (`audio/score.py`, `build_solo`); the arranged version with bell, gusle and drums stays in the code as an option.
- Assembly: `engine/render.py` and ffmpeg, hard cuts, a print of our own, crf 14, bt709.

## Reproduce

Open this repository with an agent (Qoder, Claude Code, Codex) and say "follow AGENTS.md". The agent quotes before every expense and stops wherever a person has to watch or listen. You need keys for Alibaba Cloud Model Studio and OpenRouter (`OPENROUTER_API_KEY`), Python 3.11, ffmpeg and Blender 5.1.2. The generated material (plates, clips, instrument takes) is not in the repo, so a rebuild will look and sound different, and every asset-tuned parameter has to be measured again.

## Repository layout

| Path | What it is |
|---|---|
| `AGENTS.md` | Instructions for an agent to rebuild the film |
| `docs/workflow-log.md` | Decisions, environment, one line per version, costs |
| `engine/` | The film's engine: the renderer (`engine/render.py`), the arc lock that measures the arc in each plate and locks its apex at 50.5% (`engine/lock.py`, writes `lock.json` at the root), the title and tagline lettering (`engine/titles.py`, `engine/lettering.py`), the code animation (`engine/render_fx.py`) and the colour grade (`engine/grade.py`) |
| `cuts/` | Cut tables, one per version: `cuts/cut.py`, the locked pilot, and its copies `cuts/cut_r*.py`, `cuts/cut_full*.py`, `cuts/cut_short.py`, `cuts/cut_dyn*.py`; a render names one by module (`--cut cut_dyn12`) |
| `tools/` | Generation and re-timing behind the quote gate: `tools/dashscope.py` (Model Studio), `tools/orvideo.py` and `tools/orimage.py` (OpenRouter), `tools/retime.py`, `tools/fillgaps.py`, `tools/evenspeed.py`, `tools/clipcheck.py`, `tools/wash.py`; the prompts in `tools/prompts/` and the ledger of paid calls, `tools/ledger.jsonl` |
| `gen/` | Generated data only, not committed: first frames (`gen/first/`), clips (`gen/video/`) and re-timed frames (`gen/retimed/`) |
| `analysis/` | Measuring arcs, cadence and judder |
| `blender/rakija.py` | A rakija glass built by script (Blender, Cycles); replaced in v3.7 by a photoreal plate and a Veo clip, kept as the record |
| `audio/` | Lyria prompts, onset measuring, the arrangement |
| `docs/` | The tutorial, the per-shot lists, the music notes, the workflow log, the contact sheet |
| `study/` | The sheets behind the decisions (in git): candidates, the lock, text and tagline comparisons, the readability gate of the latest cuts; routine check sheets are regenerated and stay local |
| `out/`, `release/` | Renders and release files (not in git) |

## Credits and licences

Inspired by the wider community of AI films made with coding agents. Third-party code and prompt notices are in [LICENSE](LICENSE) and [LICENSE-DOCS.md](LICENSE-DOCS.md).

*Srbija* © 2026 Aleksandar Ilic. To cite this work, use [CITATION.cff](CITATION.cff).

- Code (`.py`, `.sh`, `.toml`): [MIT](LICENSE).
- The film and the contact sheets taken from it: [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) — share and adapt with credit, not for commercial use.
- Everything else, including prompts and docs: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
