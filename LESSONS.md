# Lessons — what this project learned (2026-12-29 → 30)

Short, numbered, with the file where each rule now lives. The story of each version is in `docs/workflow-log.md`;
the measured rules of the reference are in `docs/tutorial.md`.

## Craft (the film)

1. **The arc is the subject's own shape** — a motif without a true convex arc (Subotica's dome rim is a U) is replaced,
   not forced. `engine/lock.py` HINT windows name the real edge when the detector grabs another. *(docs/general-workflow.md step 3)*
2. **Every shot must be read at a glance.** A clip must start on the composition of its arc-locked first frame (the
   potter's clip opened on an abstract clay close-up); a Blender object must be whole in frame (the rakija glass was cut);
   `analysis/readability.py` + AGENTS.md rule 13 gate every render before the author sees it.
3a. **A clip that was told not to move, does not move.** Protecting the arc with "the camera does not move, everything
    stays still" gave a film `analysis/motion.py` reads as 12 stills in 14 (local median < .05). The arc is protected by
    the first frame and the dy fits, not by freezing the subject: ask for the subject's motion (the river, the birds, the
    dancers, the light) and fit the crest afterwards. Until then the camera carries the shot: one push, 5 % a shot.
    And the light of one day orders the body even inside the dark stretch: a sunset (kolo) before an interior (rakija).
3. **Real motion, not atmosphere.** Code effects (mist, clouds, glitter) read as shimmer, not motion; the author's eye
   and the strict test agree. Shots that must move get a clip. Veo 3.1 lite through OpenRouter: $0.20 a clip, 720p,
   native 24 fps (no retime), done in a minute — the best price/quality we found; Wan 3.0 on Model Studio next ($0.10/s,
   monthly quota).
4. **Length is the author's call and costs nothing to change** — 24 s, 12 s, 8 s, "one second a shot" were all made from
   the same clips by changing the cut table. For a timing complaint, re-cut, never regenerate. No shot under 16 frames
   (0.67 s): the author reads shorter ones as cut off.
5. **Text by the reference's rule** (`engine/titles.py`): a small title (72 px cap height), tagline words larger and growing
   through their whole shot (96 → 150 px, as "discover" grows 565 → 826 px in the reference), the foot of the word on the
   arc, the ink tinted by the plate under the strokes (`ink_from_plate`, the reference's pigment rule), the shade under it
   for readability. Our addition: the word is lit from the crest outward along the arc over 10 frames (`REVEAL`) — the
   motif of the film writes the word. Bigger + bolder + contour was the wrong answer to "the text isn't clear"; a plain
   fade-in was the wrong answer to "it just appears". "Not integrated" (the author, v3.9) was a sticker look: a hard
   edge, an opaque ink and a strong halo — fixed by `INK_BLUR` .6, `INK_OPACITY` .80 (the picture shows through the
   letters), `SHADE_GAIN` 1.1 (was 1.6) and the word scaling with the shot's camera push, as the reference's word does.
   Face: Baskerville (Didot's hairlines vanish after compression; Times is the reference's) — five faces on the film's own
   frames in `study/text-fonts.jpg`, the ink before/after at 1:1 in `study/text-ink.jpg`.
6. **Only what naturally moves, moves** — embers on a fortress with no fire were removed; steam, mist, water and light stay.
7. **The light of one day** orders the body (dawn → noon → golden → blue → night → interior); cuts flip brightness on
   purpose (`analysis/cuts.py`: ΔL* at a cut, the reference ≈ 35).
8. **Detail budget**: the upper half is one field of colour — `dof` above the arc on busy shots; stills 6–12 frames,
   moving shots longer (`analysis/complexity.py`, `analysis/motion.py`).
8b. **The print is ours, not the reference's** (`engine/grade.print_`, called in `render.finish`): the reference's
   shoulder + chroma soft-clip alone left the film hazy and even ("somehow make the colours better"). Vibrance .30 on
   every shot, a mid-tone S .55, a split tone .35 (warm highlights, cool shadows). .55 warmth turned the skies orange —
   the author's eye decides on `study/print.jpg`, not on the numbers.

## Production (the pipeline)

9. **Quote gate on every provider tool** (`tools/dashscope.py`, `tools/orvideo.py`): named jobs
   only, no `--yes` = no spend, a ledger per call, keys only from `.env`. Nothing was ever spent by accident.
10. **Pick plates by measurement and eye** (`analysis/candidates.py`: vertex, sag, score, cover scale + a sheet);
    apexes should sit at 0.35–0.60 of the plate height (a high apex forces a 2–3× upscale); two candidates a subject.
11. **First frame, then clip**: render the shot's framing as a 1920×1080 first frame (`engine/render.py --first`), lock it,
    generate from it; Wan's 30 fps is retimed (`tools/retime.py -1`), Veo's 24 fps is used as is.
12. **Fits are numeric and signed**: `analysis/tune_dc.py` (stills), `analysis/framefit.py` + `analysis/tune_dy.py`
    (clips). A negative `dc` moves the picture DOWN (the apex goes down); a positive `dy` moves the picture down.
13. **Verify on the bare render** (`engine/render.py --nofx`), then the full one: `analysis/arccheck.py` (apex ±1 %, with
    documented windows and tolerances where the detector flips), `analysis/readability.py`, `analysis/cuts.py`.
14. **Score from onsets, never from memory**: `audio/fill_onsets.py` → `audio/onsets.json` → `audio/score.py --cut`;
    solo-instrument takes only; the drop on the title frame, a stroke on the title, a low note back; `audio/cuts.py`
    for cut ↔ onset. A melody is a line the take *played*, not notes placed at cuts: the note-a-cut score read as hits
    ("I don't like the music"); the take's own phrase, cut at note boundaries, read as a tune. The agent is deaf — it
    measures what the mix carries (pyIN on the master: which notes survive the drums) instead of trusting the event list.
    One bell, where the author hears it (5.5 s): a bell at every structural point is a bell at none. His ear wants
    no drumming at all under this film, and no designed silence: the 1.3 s hole after the title gate was "a weird
    pause". The score is one solo frula take (a Šumadija tune, `build_solo`) straight through to the last frame;
    the arrangement and its voices are opt-in. The ending: a cut to a flag card was "an interruption"; the flag is an
    icon *beside* the word *Srbija* on the last picture (`titles.flag_icon`, drawn by code — the system emoji font
    needs a shaping engine Pillow does not have, and Apple's glyph art is not ours to commit).

## Tooling pitfalls (so they are not met twice)

15. `cv2.remap` with a float64 map returns garbage without an error — force float32 (`titles._bend`).
16. ffmpeg 9 drops `-color_primaries/-color_trc` output flags; tag colour with `setparams` in the filter chain.
17. `lock.detect` is a parabola fit on edge energy: it flips between the summit and a shoulder (Kopaonik, Šargan),
    reads the inner lip of a glass, the horizon above a river bank, or the *lower* edge of an arch (Žeželj: its first
    frame put the lower edge on the line, the crest 0.1 H above it). Windows and tolerances are documented in
    `analysis/arccheck.py`; the eye is the last judge. Look at every new first frame against the motif *before* the
    clip is generated: a clip from a wrong first frame is the money spent twice (Đerdap's plate, Kopaonik's lifted arc
    — a column measurement hit a cloud and the arc was lifted for nothing).
18. A Blender camera's distance sets whether an object fits: rim at 0.505 with a 4 cm glass needs ≥ 0.40 m at 100 mm.
    For a generated plate the same arithmetic is done before generating: the crest on the line leaves 0.495 of the frame
    below it, so an object of height h (plate fractions) with its crest at y needs h/y ≤ 0.98 at scale 1 — a glass 0.55 tall
    with its rim at 0.33 (rakija2) forces 1.36× and cuts the base; ask for the whole object *small*, its crest near 0.45
    (rakija4: rim 0.35, glass 0.43 → 1.08×, the base in frame). Thin bright rims against dark walls are locked by hand
    (`lock.json` note), the detector takes the liquid line. `smax` can be set per shot; `_ext()` no longer overwrites it.
19. Provider facts: Model Studio's token plan has a monthly video quota (reset on the 1st); `qwen-image` is not a model
    id on our workspace (`qwen-image-3.0-pro` is); the OpenRouter catalog price is an estimate — `usage.cost` is the truth.
20. Ten concurrent subagents hit the provider's rate limit; four to five at a time was reliable. The OpenRouter key has a
    total limit of its own: on 2026-12-30 it stopped at $6.03 with "Key limit exceeded" mid-batch — the quote gate shows
    the catalog price, not the key's remaining credit; keep the last $0.50 for the clip a cut already depends on.
22. Not every shot earns its 16 frames. Asked to delete what is not interesting, the two that went were the two the gate
    had been reporting all along: Drina (a dark mound with a hut — no event, no river) and the forge (luma 22, a code
    effect). Rule of thumb: a shot the gate calls *dark* and that has no readable event goes; its slot goes to a real arc
    (the forge's to the basketball's trail).
21. "Somehow it doesn't follow" (the author, on the text) was two bugs, not taste: `screen_arc(shot)` had no frame, so
    the word sat on the shot's *first-frame* arc while the picture got its `dy→dy_end`, `vpush`, `zoom`, `drift` and
    `punch`; and the first frames of Tara, Kopaonik, Petrovaradin (and the title's plain) had no `lock.json` entry, so
    `draw_titles` fell back to the middle of the frame, flat and unbent. Now the arc and the word's scale go through
    the shot's own affine at every frame (`screen_arc(sh, k)`, `screen_gain`), and `--first` writes each first frame's
    arc exactly instead of leaving it to the detector (`study/text-follow.jpg`: the four word shots at start, middle, end). A clip generated from an old, over-zoomed first frame still shows
    its crest where the old framing put it (Kopaonik: summit at 0.30 instead of 0.505) — only regeneration fixes that.

## The author's taste, as learned

Real motion over shimmer; shorter and dynamic over long and calm; every shot readable at once; no fake effects; the
pottery bowl out, a glass of rakija in; a small, elegant title; spend little, ask before every batch.
