# Workflow log — "Srbija"

One line per version, plus the decisions and the costs. A version is any render the author is asked to watch or listen to. Record what changed and what it cost, so that a new session, a new agent or a making-of note can pick up from here. Expenses go in the *Costs* table as soon as they are approved; asset-tuned parameters (lock `HINT` windows, `dc`/`xv`/`sag`, onset tables) go in the version line, because every regeneration changes them.

## Decisions

2026-12-29:

- Pilot first: 14 shots, 264 frames, 11 s; then expand to 36 shots, 576 frames, 24 s.
- Providers: fal.ai for Seedream stills and Seedance image-to-video; OpenRouter for Lyria music. Seedance 2.0 is the fallback if 2.5 is unavailable or too dear.
- Title "Srbija" and a three-word tagline in Serbian Latin, one word per shot 12–14.
- Motifs: nature, landmarks and science — Uvac meanders, Žeželj bridge, Tesla coil arc, Saint Sava dome, Đerdap, Šargan Eight, Golubac, Zlakusa pottery bowl as the Blender hero, Fruška Gora, Sava–Danube confluence, Vojvodina plain, Tara, Subotica synagogue, Kopaonik. Silhouettes only, no recognisable faces.
- Tagline: **confirmed by the author — "Više / od / viđenog"** (candidates were *Više od viđenog*, *Svaka kriva priča*, *Otkrij još lepote*, *Gde horizont poziva*, *Otkrij dušu predela*).
- Credit handle: **confirmed — `@acailic`**.
- Pilot shot list (14 shots): **confirmed by the author** as written in `cut.py`.
- Providers under review after setup: the author asked whether existing subscriptions (Claude, ChatGPT, Alibaba) can replace fal.ai/OpenRouter. Claude generates no image, video or music (it is the agent role); ChatGPT gives GPT Image stills and Sora video through its UI; Alibaba Cloud (DashScope/ModelStudio) gives Qwen-Image stills and Wan image-to-video through an API; none of the three makes music, so Lyria via OpenRouter (under $3) stays unless the pilot is scored later.
- **Video model: Wan 3.0** (Alibaba) through fal, `alibaba/wan-3.0/image-to-video`, $0.05 / $0.10 / $0.20 per second at 480p / 720p / 1080p (fal, 2026-12-29). The pilot's four 5 s clips at 720p cost $2.00; Seedance 2.5 stays as the fallback. The author pointed at Wan 3.0; it is also on fal, so one `FAL_KEY` covers stills and video.
- **Plates: Seedream on fal, two candidates per subject** ($1.80 for the pilot's 13 subjects). The agent's ImageGen tool was tried first and refused with HTTP 403 / code 112 (no image credits on the author's Qoder plan), so that path is closed for now; `gen/imagegen.md` stays for a plan that has it.
- **Provider changed by the author to Alibaba Cloud Model Studio (DashScope, international)**: plates with Qwen-Image, video with `wan3.0-video` (async task + poll, first frame inline as a base64 data URI, `audio: false`; native 30 fps output, resampled to 24 fps by `gen/retime.py … -1`), music still Lyria via OpenRouter. `gen/dashscope.py` follows the `gen/fal.py` contract (quote gate, named jobs, ledger); the fal tool stays as the alternative. Keys: `DASHSCOPE_API_KEY` (+ optional `DASHSCOPE_WORKSPACE_ID`, `DASHSCOPE_REGION`), `OPENROUTER_API_KEY`. The plate budget the author approved stays about $1.80; prices are quoted from the tool's table and checked against the Model Studio pricing page before every batch.
- Licences: code MIT, prompts and docs CC BY 4.0, film and contact sheets CC BY-NC 4.0. The repository stays private until release.

## Environment

- Python 3.11 in a uv venv (`.venv`, Python 3.11.15 at setup); the system Python is not used.
- ffmpeg 9.1.
- Blender 5.1.2 from blender.org, pinned. Homebrew offers 5.3.1; it is not used, for parity with the reference project.
- Font `/System/Library/Fonts/Times.ttc` present (credit line; fallback for diacritics).
- Keys `FAL_KEY` and `OPENROUTER_API_KEY` in `.env` (gitignored), written by `setup_wizard.sh`.

## Setup

2026-12-29 — Phase 0, nothing spent.

- The reference clone of zahT3/china stays outside the repo. Copied or adapted with attribution headers: `lock.py`, `analysis/measure.py` (generic part only), `analysis/cadence.py`, `gen/retime.py`, `gen/fillgaps.py`, `gen/evenspeed.py`, `gen/clipcheck.py`, `audio/strokes.py`, `audio/notes.py`, `audio/pick.py`, `audio/lyria_request.py` (ledger `audio/ledger.jsonl`, cap $3), `grade.py` (v5b's colour print), `render.py` (the v5b/v7/v9/v98 chain in one engine), `titles.py` (v98's title warp), `render_fx.py` (six code effects).
- New for this film: `cut.py` (pilot table), `gen/fal.py` (fal.ai behind the quote gate; endpoints and prices checked on fal.ai today: Seedream 4.5 $0.04, Seedream 5 Pro $0.135 at 2560×1440, Seedance 2.5 $0.0214 per 1k tokens ≈ $1.85 for a 4 s 720p clip, Seedance 2.0 at `bytedance/seedance-2.0/us/image-to-video` $0.0154 per 1k), `gen/prompts/*.json`, `audio/prompts/*.txt`, `lettering.py` (Times rasterizer; hand-coded masters are a later upgrade), `blender/hero.py` (Zlakusa bowl, rim apex 0.505 by construction), `analysis/arccheck.py`, `setup_wizard.sh`.
- Verified without spending: `lock.detect` on a synthetic parabola; titles bent along an arc with đ and š intact; the six effects deterministic at 30–100 ms per frame; the engine on a synthetic cut — 264 frames, 1920×1080, 24 fps, every still/code/frames apex 0.500–0.507 by `analysis/arccheck.py`; the Blender bowl's rim apex at 0.505.
- Lessons: ffmpeg 9.1 drops `-color_primaries/-color_trc` as output options, so the engine tags colour with `setparams` in the filter chain; `cv2.remap` with a float64 map returns garbage without an error, so `titles._bend` forces float32.
- 2026-12-29, step 2 and step 9 done early (free): Blender bowl reference `study/hero_ref/0000.png` (64 samples) and the 20 final frames `blender/hero_frames/0000–0019.png` (128 samples, ~20 s a frame); `lock.detect` on frames 0000/0010/0019 gives the rim apex at y 0.505 / 0.505 / 0.504. `cut_r1.py` created as an untouched deep copy of `cut.SHOTS` (step 6, first half).

## Versions

| Version | Date | Frames | What changed | Cost |
|---|---|---|---|---|
| r1 (silent) | 2026-12-29 | 264 | First assembled pilot: 13 plates picked (2 candidates each), Wan 3.0 clips for shots 2/3/5/10 retimed 30→24 fps with dy ramps, Blender bowl for shot 8, titles bent on the arcs; arccheck 14/14 on the bare framing (Tesla ±3 %). | plates 1.40 + clips 2.00 |
| r2 (silent) | 2026-12-29 | 286 | The author's notes on r1: text bigger/bolder with a contour, tagline words 28/28/30 frames, body reordered by the light of the day, one push direction. | — |
| r2 (with score) | 2026-12-29 | 284 | The bowl out at the author's wish; its slot → the Studenica dome; first score (frula5, bell5, tapan3, gusle3; bell on the bowl shot, stop on the title, low D4 back, −14.8 LUFS). | +0.88 Lyria, +0.08 Studenica |
| r3 | 2026-12-29 | 284 | The reference's rules: dof above the arc, no fake embers, push 1.05, the title over a Wan wheat clip; score with a tempo ramp and a title stroke. | +0.50 clip |
| r3b | 2026-12-29 | 284 | Score round 2: trumpet into the title, violin under "od"; 12 of 13 cuts within a frame of an onset. | +0.40 Lyria |
| r4 | 2026-12-29 | 284 | The measured review applied (cuts/complexity/motion): the tail flips light (Više on Tara, od on dark Kopaonik, viđenog on golden Petrovaradin), dof on Tara and the confluence. | — |
| full r1 (24 s, 36 shots) | 2026-12-29 | 576 | The full film: 18 new plates picked and locked, rakija (Blender), forge sparks and the Petrović wash in code, Drina and lončar clips; Subotica dropped (no true arc); three stills wait for the video quota. | +1.96 plates, +1.00 clips |
| full r2 (24 s, dynamic) | 2026-12-30 | 576 | Fast section before the wash, push 1.10, steam 70 % / water 60 %, eighth-note drum run; 21 of 36 shots move on their own. | — |
| short r1 (12 s) | 2026-12-30 | 288 | Half the length, twice the motion (49 %): 24 shots, stills 6–10 frames, effects at full strength. | — |
| short r2.1 | 2026-12-30 | 288 | Atmosphere on every still (interim; the strict motion test still counts them stills). | — |
| dyn r1 (8 s) | 2026-12-30 | 192 | After one Veo 3.1 lite test clip (Šargan, $0.20): every shot in real motion, 16 shots. | +1.20 clips |
| dyn12 r1 (12 s) | 2026-12-30 | 288 | The 8 s cut was too fast: the same shots held longer. | — |
| dyn16 r1 (1 s a shot) | 2026-12-30 | 416 | "One second a shot"; the potter's clip (abstract close-up) replaced by Golubac; the rakija re-rendered with the whole glass; text by the reference's rule; the readability gate added. | +0.20 Golubac |
| dyn12 r3 / dyn16 r2 | 2026-12-30 | 288 / 416 | "The text is uninteresting and just appears; some parts are too short": the word grows through its shot (96→150 px), the ink tinted by the plate, the word lit from the crest outward along the arc over 10 frames; the 12-s cut has 11 body shots of 16–20 frames (EXIT only in the 1-s cut); readability gate 0 flagged; repo cleaned. | — |
| dyn12 r4 | 2026-12-30 | 308 | "Some images too zoomed": plates whose cover scale was 1.6–2.7× extended with sky (`analysis/extend_plates.py`), cover ≤ 1.25. "The text not integrated": the sticker look (hard edge, opaque ink, strong halo) → flat ink (`INK_BLUR` .6, `INK_OPACITY` .80, `SHADE_GAIN` 1.1), the word scales with the camera push, Baskerville; the last shot 44 frames; the sheet `study/text-ink.jpg` is the before/after at 1:1. | — |
| dyn12 r5 | 2026-12-30 | 308 | "It still doesn't follow": two bugs — the word's arc had no frame (it sat on the first frame's arc while the picture zoomed and drifted) and four first frames had no lock entry (the word fell to the middle of the frame, unbent). `screen_arc(sh, k)` and `screen_gain` now go through the shot's affine at every frame; `--first` writes the first frame's arc exactly. Kopaonik's clip still shows its summit at 0.30 (made from the old 2.6× first frame): regeneration pending. | — |
| dyn12 r6 | 2026-12-30 | 308 | The tagline chosen: *Tek / se / otkriva* (the reference's "there's more to discover" said as a claim; *Više / od / viđenog* was its literal translation). "Make the colours better": a print of our own (`grade.print_` in `finish`: vibrance .30, mid-tone S .55, split tone .35), compared at three strengths on `study/print.jpg`; the tagline candidates on `study/tagline*.jpg`. | — |
| dyn12 r7 | 2026-12-30 | 292 | "Make the zooms better; delete what isn't interesting": the clips made from the over-zoomed first frames regenerated from the extended plates as Veo 3.1 lite clips (Žeželj, Tesla, Tara, Kopaonik, Petrovaradin, Šargan; Žeželj and Tesla were Wan clips and retimed frames, now native 24 fps); Drina (a dark mound with a hut, nothing to read) out; the forge (luma 22, a code effect) replaced by the basketball's real arc; Đerdap's plate turned out to be a hill with a hut under a white sky (its new clip was generated before anyone looked at the plate) and its slot went to Studenica's dome. Žeželj's plate had been locked on the arch's *lower* edge (its first frame put that edge on the line, the crest 0.1 H above it): HINT for the top edge, re-extended, new first frame, new clip. Kopaonik: a column measurement put the summit higher than the detected arc, the arc was lifted and a clip generated from that frame — the render showed the summit *below* the line; the detector had been right, the arc went back and the earlier clip was restored. The camera push eases in and out. 14 shots, 12.2 s. | +2.20 clips (11 × $0.20; two wasted: Đerdap's plate, Kopaonik's lifted arc) |

| dyn12 r8 | 2026-12-30 | 292 | "I don't like the music, fix the tune": the flute had one note a cut (degrees 0,3,4,2…) — hits, not a line. The melody is now the take's own longest phrase (frula1: 32 notes, 30 of 35 steps stepwise, two arcs, a 3.5 s tonic), played continuously from the first frame to the last note before the title; its last two notes (E→D) return under the tagline, stretched 1.53×, the tonic as the film ends; the violin phrase dropped (one melody at a time); drums, sub and trumpet lowered and the trumpet shortened to two beats so the flute leads — verified by measuring the pitch the mix carries (pyIN), since the agent cannot listen. `audio/notes.py`, `pick.py`, `strokes.py` still looked for takes in `audio/gen/` after the refactor: fixed. | — |

| dyn12 r9 | 2026-12-30 | 292 | "These bells are too much — only at 5 or 6 s": one bell at 5.5 s (on the basketball shot, ringing to the title gate); the strike on the title frame and the closing bell are gone. | — |

| dyn12 r10 | 2026-12-30 | 292 | "Still aggressive — only the flute and something quiet, no drumming": the drums, the trumpet and the violin are out of the default score (`--voices` makes them opt-in); the gusle bed runs from the third cut under the whole flute line at −31 → −27 dB, the sub drone at −37 → −35, the one bell at −16. Low band of the body 22.7 → 11.9 dB. | — |

| dyn12 r11 | 2026-12-30 | 292 | "The plum shot needs to be zoomed out": the rakija plate (rakija2) was a close-up by design (the rim spanning the width), so the framing sat at 1.36× and the Veo clip closer still. Two new plates (rakija3: a big glass, still cut at the base — $0.28 wasted; rakija4: a small glass, the rim at 35 % of the plate, 14 % of the width — $0.28), its rim locked by hand (the detector takes the liquid line and the table edge), extended by 101 px of wall (+`smax` per shot: 1.08 instead of 1.25), a Veo clip that holds the camera ($0.20). The whole glass at 16 % of the width, the rim on the line. | +0.76 |

| dyn12 r12 | 2026-12-30 | 316 | "There's a weird pause in the sound — only the flute, a Šumadija tune, and only it through the whole video; and why not put in Srbija or the flag": four Lyria takes of a Šumadija kolo tune on solo frula ($0.16), frulasum2 chosen (G major, 70 % stepwise, a repeated phrase, ends on the tonic); the score is now that take straight through, no gate on the title, no silence (`build_solo`; the arrangement and its voices stay opt-in). The end: a 24-frame card of the tricolour made by code (`tools/flag.py`), "Srbija" whole in the blue band (120 px, constant), the credit under it. 13.2 s. | +0.16 |


| dyn12 r13 | 2026-12-30 | 316 | "No interruption, and the flag only as an emoji beside the word, not the whole card": the card is gone; the last picture runs 68 frames and carries the sign-off *Srbija* (120 px) with the flag beside it on the arc, lit with the word. The emoji font cannot be rasterised here (🇷🇸 is a ligature of two regional indicators; Pillow has no shaping engine), so `titles.flag_icon` draws the icon in the emoji's manner — a rounded tricolour with a soft shadow — by code; no Apple artwork in the repo. | — |

| dyn12 r14 | 2026-12-30 | 316 | "Take out the first Srbija; review the dynamics; what would make it more professional": the title word is gone (the sign-off stays). The review's numbers: the cuts' light flips are good at the body's ends (ΔL* +55 / −32 / −36) but flat through the dark middle (rakija→kolo +6, kolo→Žeželj +2, košarka→Tesla +1) — kolo, a sunset, moved before the rakija, an interior; `analysis/motion.py` reads 12 of 14 shots as stills (the Veo clips with "the camera does not move" barely move), so the camera push went from 3 % to 5 % a shot, one direction; the flute's level was flat to the last frame — now −1.5 dB at the start, +1.5 dB under the words, a 3 dB settle over the last 0.7 s, and a room at −22 dB (the take was dry). | — |

| dyn12 r15 / dyn16 r3 | 2026-12-30 | 316 / 404 | "Do everything and push": five clips regenerated with subject motion (Studenica's clouds and birds, Žeželj's river and a barge, Tara's mist and pines, Golubac's river and birds, Šargan's locomotive) — the local motion rose (Žeželj .003 → .044, Golubac .028 → .038) but the strict test still reads most shots as stills over 0.7 s; the camera push carries them. Kalemegdan was to go between Žeželj and the košarka as the bright shot of the dark middle — the OpenRouter key hit its limit ("Key limit exceeded") on that and on Petrovaradin's new clip, so the old Petrovaradin clip was restored and Kalemegdan waits for the key. EXIT is out of both cuts. The one-second cut re-rendered with everything (14 shots, 16.8 s). | +1.00 clips; today $6.03 + $0.16 Lyria |

| dyn12 r16 (test) | 2026-12-31 | — | The OpenRouter key spent its limit, so a local path was tried: Wan 2.2 TI2V-5B (Apache 2.0, open) through ComfyUI on the M5 (32 GB). It runs: 1280×704, 49 frames, 20 steps in 29 min, the first frame kept (START 1.6 vs 1.7 for Veo). It is a tier below Veo 3.1 lite: less motion (local median .007 vs .017), softer detail (16× VAE). The open models *at* Veo's level (MiniMax-H3 33B, LTX-2.5 22B) need 64 GB+. `tools/wan_local.py`, the setup outside the repo. | — |

The public history is one commit of 2026-12-30; the release tags v0.3–v3.7 mark that same tree (their sources are described here, not in git). v3.8 and later tags mark the tree of their release.

## Costs

| Date | Item | USD |
|---|---|---|
| 2026-12-29 | Qwen-Image 3.0 Pro (Model Studio): 26 plate candidates (pilot) | 1.32 |
| 2026-12-29 | Wan 3.0 `wan3.0-video` (Model Studio): 4 pilot clips, 720P, 5 s | 2.00 |
| 2026-12-29 | Petrovaradin candidates ×2 (shot 13 replaced) | 0.08 |
| 2026-12-29 | Lyria 3 clip via OpenRouter: 22 solo takes (pilot) | 0.88 |
| 2026-12-29 | Wan 3.0: the title clip (wheat in the wind) | 0.50 |
| 2026-12-29 | Studenica candidates ×2 (the bowl's slot) | 0.08 |
| 2026-12-29 | Lyria round 2: 10 takes (trumpet, violin) | 0.40 |
| 2026-12-29 | Qwen-Image 3.0 Pro: 30 Phase 2 candidate plates | 1.20 |
| 2026-12-29 | Wan 3.0: Phase 2 clips — drina and loncar (orao, kolo, exit refused: token-plan monthly video quota exhausted) | 1.00 |
| 2026-12-30 | Qwen-Image 3.0 Pro: 24 regeneration and extra Phase 2 plates | 0.96 |
| 2026-12-30 | OpenRouter Video API, Veo 3.1 lite: 7 clips (sargan test; uvac, kolo, exit, tara, kopaonik, petrovaradin) | 1.40 |
| 2026-12-30 | OpenRouter Video API, Veo 3.1 lite: golubac | 0.20 |
| | **Total** (86 plates, 8 Wan clips, 8 Veo clips, 32 Lyria takes) | **10.02** |
