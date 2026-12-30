# Srbija

**A 12-second film about Serbia, made by a coding agent and judged by one person.**

English | [Srpski](README.sr.md)

[![Srbija, the 12-second cut (silent preview; click for the film with sound)](docs/preview.gif)](https://github.com/acailic/srbija/releases/latest)

**[Watch the film with sound](https://github.com/acailic/srbija/releases/latest)** (1080p and 720p MP4) · [How it was made](docs/general-workflow.md) · [What we learned](LESSONS.md)

## The idea

Every shot carries a convex arc, and the top of that arc is placed on the same line, at 50.5% of the frame height. Every cut is a hard cut, so the arc of one shot hands over to the arc of the next: the arc is the horizon. The tagline, *Tek se otkriva* ("only now being discovered"), rides on the arcs of the last three shots.

Fourteen shots, in order: the Uvac meanders, the Šargan railway loop, the dome of Studenica, Golubac fortress, a glass of rakija, the kolo, the Žeželj bridge, a basketball shot, Tesla's arc, a Nadežda Petrović landscape, the Vojvodina plain, Tara, Kopaonik and Petrovaradin.

![Contact sheet of the 12-second cut: 36 frames in order](docs/contact-sheet.jpg)

## At a glance

| | |
|---|---|
| Format | 1920×1080, 24 fps, 292 frames (12.2 s), 14 shots |
| Pictures | Qwen-Image 3.0 Pro and Gemini 3 Pro Image stills; Veo 3.1 Lite and Wan 3.0 clips |
| Score | Solo takes by Lyria 3 (frula, gusle, one bell), arranged in Python |
| Everything else | Python, OpenCV and ffmpeg: arc detection, framing, lettering, colour, edit |
| Paid generation | $12.78 for every version, unused takes included ([costs](docs/workflow-log.md#costs)) |
| Made in | Two days, 29 and 30 December 2026 |

## How it works

1. **Pick.** The agent generates two candidate stills per subject and measures the arc in each one. The author picks.
2. **Lock.** `engine/lock.py` finds the arc; `engine/render.py` frames the shot so that its top sits on the line.
3. **Animate.** The framed still becomes the first frame of a generated clip, so the arc survives into the motion.
4. **Letter.** The title and the tagline are bent along the arc of their shot and follow the camera.
5. **Score.** Solo instrument takes are cut at measured onsets and arranged by `audio/score.py`.
6. **Check.** Scripts in `analysis/` measure arc position, readability, cadence and cuts on every render. For the current picture, 10 of 14 shots pass the ±1% arc check automatically; the other four were judged by eye.

The author has six jobs: say what he wants, pick, watch, listen, approve each expense and sign off. The agent does the rest.

![The pipeline, from keys to release, with the points where the author decides](docs/workflow.svg)

## Make your own

You need Python 3.11, [uv](https://docs.astral.sh/uv/), ffmpeg 9 and API keys for Alibaba Cloud Model Studio and OpenRouter. The project was built on macOS: the lettering uses system fonts from there, and on another system you choose a replacement.

```bash
git clone https://github.com/acailic/srbija.git
cd srbija
./setup_wizard.sh          # checks the tools, creates .venv, asks for the keys; costs nothing
```

Then open the folder in a coding agent (Claude Code, Codex, Qoder) and say `follow AGENTS.md`. The generation tools print a quote and spend nothing until they are run with `--yes`.

The generated stills, clips and takes are not in git, and the models have no seed. A rebuild gives you a different film, and the values tuned to our pictures have to be measured again. [EXCLUDED.md](EXCLUDED.md) lists what is missing and how each part comes back.

## Repository

| Path | Contents |
|---|---|
| [`engine/`](engine) | Renderer, arc lock, lettering, titles, effects, colour |
| [`cuts/`](cuts) | One cut table per version; `cut_dyn12.py` is the current film |
| [`tools/`](tools) | Generation behind a quote gate, retiming, prompts, ledger of paid calls |
| [`analysis/`](analysis) | Measurements and acceptance checks |
| [`audio/`](audio) | Prompts, onset measurement, arrangement |
| [`blender/`](blender) | A scripted rakija glass from an earlier version |
| [`study/`](study) | Sheets behind the decisions: candidates, text, colour, readability |
| [`docs/`](docs) | Guides, shot lists and the workflow log ([index](docs/README.md)) |
| `gen/`, `out/` | Generated material and renders; empty in git |

## Versions

| Version | Cut |
|---|---|
| [Latest](https://github.com/acailic/srbija/releases/latest) | 12 seconds, 14 shots: the film |
| [v3.7](https://github.com/acailic/srbija/releases/tag/v3.7) | One second per shot |
| [v3.0](https://github.com/acailic/srbija/releases/tag/v3.0) | 8 seconds, 16 shots; the first cut with motion in every shot |
| [v1.1](https://github.com/acailic/srbija/releases/tag/v1.1) | 24 seconds, 36 shots |
| [v0.3-pilot](https://github.com/acailic/srbija/releases/tag/v0.3-pilot) | The pilot, 11.8 seconds, 14 shots |

What changed in each one, and why, is in the [workflow log](docs/workflow-log.md).

## Credits

The workflow and much of the code are adapted from [*China*](https://github.com/zahT3/china) by zahT3. The cutting approach and the arc-as-horizon idea come from Anthropic's launch film for Claude Opus 5.5, as *China* credits it. No footage or sound from either film is used, and this project is not affiliated with Anthropic.

The landscapes, buildings and people are generated images, not photographs of the real places. The painting is based on a public-domain work by Nadežda Petrović.

## Licence

© 2026 Aleksandar Ilic. To cite the project, use [CITATION.cff](CITATION.cff). To contribute, see [CONTRIBUTING.md](CONTRIBUTING.md).

| What | Licence |
|---|---|
| Code | [MIT](LICENSE) |
| Prompts and documentation | [CC BY 4.0](LICENSES/DOCS.md) |
| Film, stills and contact sheets | [CC BY-NC 4.0](LICENSES/FILM.md) |
