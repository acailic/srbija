# Making a short film with a coding agent: the *Srbija* workflow

This is the ten-step workflow of zahT3's *China* (its `docs/general-workflow.md`), rewritten from what happened while making the pilot of *Srbija* on 2026-12-29: 14 shots, 284 frames, 11.83 s, 1920×1080 at 24 fps (`cuts/cut_r3.py`, `out/r3-silent.mp4`). The steps are in the order that would have cost least in hindsight, not always the order we took. Each step ends with what *Srbija* did there, the detour and what it cost; every number comes from a file in this repository, and the making-of with all its sources is [docs/tutorial.md](docs/tutorial.md). Serbian: [docs/general-workflow.sr.md](docs/general-workflow.sr.md).

It comes from one day and an 11.8-second pilot: one author, one agent (Qoder), with the stills, clips and instrument takes made by generation models. For another film, add or drop steps as needed.

![The Srbija pipeline: fourteen stages in three rows, Prepare, Make and Finish, with the STOP gates where the author judges and the tools under each stage](docs/workflow.svg)

## Who does what

- **The author** only judges, six calls in all: say (what they like in the reference film), pick (rate the candidates), watch (the cut, and pass on comments), approve (every expense), listen (to the score) and sign off (on the final cut).
- **The agent** (Qoder, Claude Code, Codex) does everything else: measures the reference and its own film, writes prompts and code, calls the models, renders, judges comments with evidence, quotes, keeps records. It can't watch a film at normal speed with sound, and it can't hear, so watching and listening stay with a person.
- **Generation models** make the stills, the clips and the takes: Qwen-Image 3.0 Pro and Wan 3.0 on Alibaba Cloud Model Studio, Lyria 3 through OpenRouter (`tools/dashscope.py`, `audio/lyria_request.py`). Blender builds whatever needs real geometry (`blender/hero.py`).

## Ten steps

### Set the standard (once, at the start)

**1. Say what you like in the reference film, measure it into rules, and build the checker.** The author's call: say.

The author names a feeling. The agent finds the mechanism in the reference film as numbers, writes it down as rules, and builds a tool that measures every later version against them. Tolerances belong in the tool, written down per shot.

*Srbija*: we did not re-measure the reference films; their numbers were taken from *China*'s tutorial (`教程.md` §2 in the reference repository: apex interquartile range 1.7 %, formed objects in 3–10 % of the upper halves, ΔL* 35–37 at the cuts). They became one line, `engine/lock.py` `LINE = .505`, one framer (`engine/render.py`, `framing`) and one checker, `analysis/arccheck.py`: three frames a shot, pass inside ±0.01. Detour: one tolerance did not fit every subject. Tesla's dancing plasma got 3 %, Šargan's two edges 1.5 %, and later Kopaonik's summit and shoulder 1.5 %, each written into `TOLERANCE` with its reason. Cost: small, and it paid: even with its 1.5 %, the checker rejects r3's Kopaonik shot (0.448 at mid-shot), so nobody has called the version finished.

**2. Make cheap candidates first, and let the author rate them.** The author's call: pick.

Two or more candidates a subject, each measured and sheeted with the detected arc on it; the author picks; only then is the full set locked.

*Srbija*: 26 candidates for 13 subjects, $1.32 (`tools/ledger.jsonl`), on one sheet, `study/candidates.jpg`, with a table of vertex, sag, score and the cover scale each would need (`analysis/candidates.py`). The numbers had already sorted the frameable from the unframeable: for `zezelj_a` the detector's arc came out flat, with its vertex on the frame's edge (cover scale 963). The eye chose among the rest. Detour: both candidates of a subject shared one prompt, and every prompt still carried the composition sentence that step 3 warns about. It did no harm here because the subjects already were arcs (a bridge arch, a dome, a river bend). Cost: nothing in this step; two more pairs of plates later ($0.16) when a motif failed and a slot opened.

**3. Prompt for the subject itself.**

If you need a shape or a composition, pick a subject that already looks like that. Don't make the model force it through the prompt. Check both ends every time: does it look real, and does it fit the rule.

*Srbija*: thirteen of fourteen motifs already were the arc. The one that was not, the Subotica synagogue interior, failed exactly as the reference warns. Seen from the side its dome rim is a U (detector score 0.36, `analysis/candidates.py`), and the ink stroke drawn in code under the word fought its ornament (`cuts/cut_r1.py`). The author chose the Petrovaradin ramparts instead, whose hill and clock tower are the arc; the apex sits right of centre (`xv=.63`) so the word clears the tower. Cost: two plates generated and set aside ($0.08), one re-lock.

### One loop per version

**4. Make a version, and measure it before the author watches.** The author's call: watch.

Render the bare framing first (no effects, shade or titles), run the checker on it, fix, then render the finished film and ask the author to watch it at normal speed with sound.

*Srbija*: `engine/render.py --cut cut_rN --nofx --name measureN`, then `analysis/arccheck.py out/measureN-silent.mp4 --cut cut_rN`. r1 and r2 passed 14/14 inside ±0.01; r3 passed 13/14. Between the two bare renders the last shot's only change is a 5 % push (`cuts/cut_r3.py`), and the checker now reads Kopaonik's summit instead of its shoulder: 0.448 at mid-shot, 5.7 % above the line. Why a bare render: effects and letters change the edges the detector reads; the finished r3 reads differently on nine of the fourteen shots. Cost: two renders per version, and one fix still open.

**5. Judge each comment with evidence, and look for the common cause.**

Decide whether each comment holds, attach the evidence (sheets, numbers), then list the fixes. Several symptoms, one cause, one fix.

*Srbija*, three rounds. (a) A measurement: the Tesla and Đerdap first frames sat off the line. One cause: the plate fit sat below the visible apex, under the plasma glow and the treetops. Re-detecting the apex on the first frames themselves gave 0.505 and 0.503 (`lock.json`, entries `gen/first/tesla` and `gen/first/derdap`), and from the difference a `dc` for each, −0.0137 and −0.0239 (`cuts/cut_r1.py`); `analysis/tune_dc.py` now proposes `dc` for every still from a bare render. (b) The author's notes on r1 (`cuts/cut_r2.py`): the words were hard to read, the light jumped between cuts, the shots stood still. Three causes, three fixes: size and weight (`engine/titles.py`), the order of one day's light (`ORDER`), a push on every shot (`zoom`, `vpush`, `punch`). (c) r3: what looked "fake" traced back to one rule, only what naturally moves moves, so the embers left two fortresses that have no fire (`cuts/cut_r3.py`). Cost: one version for each round.

**6. Quote before spending, and generate after the author approves.** The author's call: approve.

A quote states the model, the resolution, the number of images or seconds, the unit price, the total and the retry cap, and defaults to the cheapest tier that will do. Make the gate a property of the tool, not of the agent's memory: a free quote command, a paid command that refuses without an explicit flag and a job name, a ledger, and existing outputs skipped.

*Srbija*: in `tools/dashscope.py`, `quote` makes no network call and needs no key; `image` and `video` without `--yes` behave like `quote` and refuse to run without job names; `MAX_RETRIES = 2`; every paid call is a line in `tools/ledger.jsonl`; `audio/lyria_request.py` stops at a hard cap of $3. All 35 paid Model Studio calls and the Lyria takes went through it; the pilot through r3 cost $4.86 (the ledgers have grown since: a second round of the score and plates for the full film). Detour: the first call asked for a model id that does not exist on the author's workspace (`qwen-image-3.0`, "Model not exist", not billed); the alias now sends `qwen-image-3.0-pro`. The estimate in `AGENTS.md` was $3.32 (plates $1.32 and four clips $2.00, music deferred); the actual $4.86 is that plus music $0.88, the fifth clip for the title $0.50 and two late pairs of plates $0.16. Cost: $1.54 over the estimate, all of it approved first.

**7. Check structure and judder frame by frame after generating.**

For every clip, measure the step between neighbouring frames, look at frames across the clip with the line drawn on them, and follow the arc. Where it drifts, shift the picture, or make the first frame again; stills are cheap, clips are not.

*Srbija*: Wan 3.0 returns native 30 fps, 150 frames for 5 s (`gen/video/*.mp4`), so `analysis/cadence.py` reports every clip even and the reference's drop-frame repair was not needed. Each clip was resampled to 24 fps by `tools/retime.py <clip> <first> <count> -1`, a plain 30 → 24 resample by bidirectional optical flow, graded and enlarged to 1920×1080: 26, 26, 26, 24 and 36 frames (`gen/retimed/`). Structure was checked on `study/clip-<clip>.jpg` and with `analysis/framefit.py`: the crest drifts through every clip, so every clip shot carries a `dy → dy_end` ramp (`cuts/cut_r1.py`: Žeželj −1 → 40 px, Tesla 151 → 288 px, Đerdap 0 → 3, confluence −1 → −4; `cuts/cut_r3.py`: the wheat 4 → 4). Cost: no clip regenerated; the Tesla arc drifts the most and is held by a shift, not by a new clip.

Then back to step 4 for the next version.

### Music (alongside the picture)

**8. Solo-instrument takes, arranged by code, starting with few layers.** The author's call: listen.

Generate one instrument at a time. Screen every take with numbers (key, tempo, onsets a second, brightness), measure the onsets of the chosen takes into a table, and let code cut them and place them on the picture's cuts and a beat grid. The agent cannot hear; the author listens and decides.

*Srbija*: four solo prompts (`audio/prompts/frula.txt`, `bell.txt`, `tapan.txt`, `gusle.txt`), six takes each attempted, 22 with audio at $0.04, $0.88 (`audio/ledger.jsonl`). `audio/screen.py` wrote the listening sheet `study/lyria-takes.md` (its round-1 table is kept in commit `029ebd6`; the second round, with a trumpet and a violin, is in `docs/music-notes.md`); four takes were chosen by those numbers (frula5, bell5, tapan3, gusle3), copied to the names `audio/score.py` loads, and measured into `audio/onsets.json`: 36 flute notes, 21 bell strikes, 21 drum strokes, 23 gusle notes. Detour: the arrangement was rebuilt twice by the picture, not by the ear: when the bowl left r2 (`audio/score.py --cut`), and for r3's tempo ramp, 96 → 112 BPM, and its title strike. Cost: the author's listening of r3 is not on record yet.

### Finishing

**9. Measure the whole film again after the mix; the author signs off.** The author's call: sign off.

Arcs, frame count, loudness and true peak on the muxed film, then the author's signature. Measure again after any fix.

*Srbija*: `out/Srbija-r3.mp4` is 284 frames, 1920×1080, 24 fps, −14.80 LUFS and −2.29 dBTP (ffprobe and `ffmpeg -af loudnorm` on the file). Not signed off: arccheck on the finished r3 still reads 13/14 (Kopaonik 0.447 at mid-shot). Cost: one fix pending.

**10. Keep a record of every version, and save hand steps as scripts.**

Save the cut list as a new file for every version and log one line per version: what changed and what it cost. Steps done by hand go into a script, or their parameters into a file that the scripts read.

*Srbija*: `cuts/cut.py` is frozen; `cuts/cut_r1.py`, `cuts/cut_r2.py` and `cuts/cut_r3.py` are deep copies, each docstring carrying the notes it answers. Every hand value lives in a file: the HINT windows in `engine/lock.py`, `dc`, `xv`, `dy` and `zoom` in the cut tables, the onsets in `audio/onsets.json`. Not done: the *Versions* and *Costs* tables of `docs/workflow-log.md` are still empty; the version lines are in the commit log. Cost: a new session has to read `git log` to find them.

## Rules to copy into your AGENTS.md

These are ours, adapted from *China*'s; they can go straight into the instructions for an agent in another project:

- Quote before spending: model, resolution, number of images or seconds, unit price, total, retry cap. Wait for an explicit yes. The quote command is free and needs no key; the paid command refuses without a flag and a job name. Default to the cheapest tier that will do, and list dearer ones as options.
- Keys only from the environment. Never print them or write them into a file, a log or a commit. If one is missing, stop and name the variable.
- Send a third party only what the step needs: prompts, and the first frames for a video model. Downloads ask first.
- When the author describes a feeling, measure how the reference achieves it and explain the mechanism in numbers before changing anything. Don't add the effect literally.
- If you need a shape or a composition, pick a subject that already looks like that. Don't make the model force it through the prompt.
- Measure every version against the rules before the author watches it, on a bare render first. Tolerances are written down per shot in the checker, never widened silently.
- Judge each comment on whether it holds, with evidence, and look for the common cause.
- Check every generated clip frame by frame for structure and judder; measure again after each fix.
- Blender scenes only from scripts; never edit a `.blend` by hand.
- Never edit a locked cut table. Version it as a deep copy, change only the shots that need it, and keep the title, the range and the credit from the module above.
- Leave watching and listening to the author. You can't watch at normal speed with sound, and you can't hear. At every STOP, hand over the image or the numbers and wait.
- Save one line per version and every expense as they happen; save hand steps as scripts, or write their parameters into the files the scripts read.

## Sources

The examples and numbers come from `cuts/cut.py`, `cuts/cut_r1.py`–`cuts/cut_r3.py`, `engine/lock.py` and `lock.json`, `engine/render.py`, `engine/titles.py`, `analysis/arccheck.py`, `audio/score.py` and `audio/onsets.json`, the two ledgers on the author's disk (`tools/ledger.jsonl`, `audio/ledger.jsonl`), and the commit log of 2026-12-29; [docs/tutorial.md](docs/tutorial.md) names the file for each. The reference's numbers are from `教程.md` and `docs/general-workflow.md` in zahT3's *China* repository. The diagram is [docs/workflow.svg](docs/workflow.svg).
