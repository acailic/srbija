# Per-shot list (r3)

Every shot of `cuts/cut_r3.py` as it is rendered: what is on screen, which files `engine/render.py` opens for it, how the material was made, and where its apex measured. Frame numbers are at 24 fps, start inclusive; lengths come from `cut_r3.schedule()` (14 rows, `END` 284). The making-of behind each column is [tutorial.md](tutorial.md); the general workflow is [../general-workflow.md](../general-workflow.md).

- **Plate** is `plates/<name>.png` without the extension; its arc comes from `lock.json`. "Pick" names the candidate the plate is (`<name>_a` or `<name>_b` in `tools/prompts/stills_candidates.json`; both candidates of a subject share one prompt).
- **Model**: plates are Qwen-Image 3.0 Pro on Alibaba Cloud Model Studio through `tools/dashscope.py` (the id `qwen-image` is sent as `qwen-image-3.0-pro`); clips are Wan 3.0 image-to-video, 720P, 5 s, from `tools/prompts/videos.json`.
- **Apex** is `analysis/arccheck.py out/measure3-silent.mp4 --cut cut_r3` on the bare render (`engine/render.py --nofx`), apex height as a fraction of the frame height at the first, middle and last frame of the shot; the line is 0.505, the band ±0.01 unless a tolerance is named (*re-run* for this list, 2026-12-29).
- Parameters are the shot's keys in `cuts/cut_r3.py` and the modules it copies, `cuts/cut_r2.py` and `cuts/cut_r1.py`. On a `frames` shot only `src`, `first`, `dy`, `dy_end`, `vpush`, `sharpen`, `graded` and `shade` act (`engine/render.py`, `frames_picture`); `zoom`, `punch`, `drift`, `dof` and `dc` are listed where they are set but do nothing there. Every still and code shot has `zoom` 1.00 → 1.05 (r3), `xv` .5, `sag` .15, `smax` 1.4 unless said.

| # | Start + frames (s) | Picture | Files read at render time | How it was made | Apex, bare r3 |
|---|---|---|---|---|---|
| 1 | 0 + 18 (0.000) | Uvac meanders at dawn, mist in the bends | `plates/uvac.png` (2560×1440); `lock.json` `uvac` | Plate `uvac_a`; lock default window (vertex 0.500, 0.306). `code`: `fx` water at `fx_amount` .35 (r3; 1.0 in r1), `dof` 2.5, `zoom` 1.00 → 1.05, `dc` 0. `analysis/arccheck.py` has its own window for it (`WINDOWS`) | 0.504 / 0.504 / 0.499, pass |
| 2 | 18 + 18 (0.750) | Đerdap gorge, morning haze over the Danube | `gen/retimed/derdap/000.png`–`017.png` (26 PNGs in the directory, 1920×1080, graded) | Plate `derdap_a` (2000×1125) → first frame `gen/first/derdap.png` with `dc` −0.0239 (re-detected apex 0.503) → Wan 3.0, prompt `derdap` → `tools/retime.py derdap 0 26 -1`. `frames`: `first` 0, `dy` 0 → 3 px, `vpush` .03, `sharpen` .35 | 0.503 / 0.512 / 0.498, pass |
| 3 | 36 + 16 (1.500) | Šargan Eight, the locomotive on the loop, steam | `plates/sargan.png` (2000×1125) | Plate `sargan_b`; lock HINT `((.15, .42), (-.02, .4))`, the loop's top (vertex 0.538, 0.307). `code`: `fx` steam at .45 (r1: full strength buried the loop), `dof` 2.5, `zoom` 1.00 → 1.05, `punch` .025, `dc` 0.0 | 0.498 / 0.497 / 0.498, pass (tolerance .015) |
| 4 | 52 + 16 (2.167) | Temple of Saint Sava, the copper dome and cross | `plates/sava_dome.png` (2000×1125) | Plate `sava_dome_b`; default window. `code`: `fx` gold (a warm sweep, dust motes), `zoom` 1.00 → 1.05 | 0.505 / 0.505 / 0.505, pass |
| 5 | 68 + 18 (2.833) | Sava–Danube confluence from the air | `gen/retimed/confluence/000.png`–`017.png` (26 PNGs) | Plate `confluence_b` → `gen/first/confluence.png` (apex 0.507) → Wan 3.0, prompt `confluence` → `tools/retime.py confluence 0 26 -1`. `frames`: `dy` −1 → −4 px, `vpush` .03. `dof` 2.5 is set but does nothing on a frame shot | 0.506 / 0.505 / 0.504, pass |
| 6 | 86 + 18 (3.583) | Fruška Gora vineyard hill, a figure on the ridge | `plates/fruska.png` (2000×1125) | Plate `fruska_b`; default window. `code`: `fx` mist, `dof` 2.5, `zoom` 1.00 → 1.05 | 0.501 / 0.501 / 0.501, pass |
| 7 | 104 + 16 (4.333) | Golubac fortress, towers along the ridge | `plates/golubac.png` (2000×1125) | Plate `golubac_b`; default window. `code` with `fx` None (the embers went out in r3), `dc` −0.0086 (`analysis/tune_dc.py`), `zoom` 1.00 → 1.05, `punch` .025 | 0.504 / 0.506 / 0.506, pass |
| 8 | 120 + 18 (5.000) | Studenica monastery, the marble dome | `plates/studenica.png` (2000×1125) | Plate `studenica_b`, generated for this slot; lock HINT `((.0, .42), (.02, .6))`, the dome and not the roofline (vertex 0.488, 0.256). `still`: `zoom` 1.00 → 1.05. The row `STUDENICA` was added in `cuts/cut_r2.py` | 0.514 / 0.514 / 0.514, pass |
| 9 | 138 + 18 (5.750) | Žeželj bridge at blue hour | `gen/retimed/zezelj/000.png`–`017.png` (26 PNGs) | Plate `zezelj_b` (2560×1440) → `gen/first/zezelj.png` (apex 0.506) → Wan 3.0, prompt `zezelj` → `tools/retime.py zezelj 0 26 -1`. `frames`: `dy` −1 → 40 px, `vpush` .04 | 0.505 / 0.505 / 0.504, pass |
| 10 | 156 + 16 (6.500) | Tesla coil, one electric arc in the dark | `gen/retimed/tesla/000.png`–`015.png` (24 PNGs) | Plate `tesla_a` (2560×1440) → `gen/first/tesla.png` with `dc` −0.0137 (re-detected apex 0.505) → Wan 3.0, prompt `tesla` → `tools/retime.py tesla 0 24 -1`. `frames`: `dy` 151 → 288 px, the arc drifts up through the clip; `vpush` .03. `punch` .025 is set but does nothing on a frame shot | 0.505 / 0.498 / 0.496, pass (tolerance .03) |
| 11 | 172 + 26 (7.167) | Title *Srbija* over the Vojvodina wheat and sunflowers | `gen/retimed/plain/000.png`–`025.png` (36 PNGs); `TITLES[0]` | Plate `plain_a` (2560×1440) → `gen/first/plain.png` (apex 0.501) → Wan 3.0, prompt `plain` (added for r3) → `tools/retime.py plain 0 36 -1`. `frames` since r3 (a still before): `dy` 4 → 4 px, `vpush` .02, `shade` .65. Word: 200 px | 0.505 / 0.505 / 0.504, pass |
| 12 | 198 + 28 (8.250) | Tara ridge with pines, word *Više* | `plates/tara.png` (2000×1125); `TITLES[1]` | Plate `tara_b`; default window. `still`: `zoom` 1.00 → 1.05, `shade` .65. Word: 128 px | 0.498 / 0.499 / 0.497, pass |
| 13 | 226 + 28 (9.417) | Petrovaradin fortress and the clock tower, word *od* | `plates/petrovaradin.png` (2000×1125); `TITLES[2]` | Plate `petrovaradin_b`, generated when the Subotica interior was dropped (`cuts/cut_r1.py`). `code` with `fx` None (the ink stroke off), `xv` .63 so the apex sits right of centre and the word clears the tower, `shade` .65, `zoom` 1.00 → 1.05. Word: 128 px | 0.505 / 0.506 / 0.506, pass |
| 14 | 254 + 30 (10.583) | Kopaonik ridge at dusk, word *viđenog*, credit from 268 | `plates/kopaonik.png` (2000×1125); `TITLES[3]`; `CREDIT` | Plate `kopaonik_b`; default window (vertex 0.515, 0.196). `code` with `fx` None (the embers went out in r3), `shade` .65, `zoom` 1.00 → 1.05. Word: 128 px | **0.475 / 0.448 / 0.499, fail** (tolerance .015) |

Result of the run: 13 of 14 shots inside their band. On the finished film (`out/r3-silent.mp4`, with effects and words) the same shot reads 0.501 / 0.447 / 0.448: the checker takes the summit for the arc, 5.7 % of the height above the line at mid-shot, while the fitted arc, the shoulder, sits on it. In r2 the shot read 0.501 / 0.501 / 0.502 (`out/measure2-silent.mp4`); its only change in r3 is the 5 % push. Open.

## Titles and credit (`cuts/cut_r2.py`, kept by `cuts/cut_r3.py`)

```python
TAGLINE = ['Više', 'od', 'viđenog']
TITLES  = (('Srbija', 172, 198), ('Više', 198, 226), ('od', 226, 254), ('viđenog', 254, 284))
CREDIT  = dict(text='@acailic', start=268, fade=12, size=40, x=.5, y=.895, opacity=.72, ink=(.92, .89, .82), track=.07)
```

Each word changes on a cut and bends along its shot's arc (`engine/titles.py`: capital height 200 px for the title, 128 px for the words, weight 1.3, a 2 px contour, 8 frames of fade-in, tilt capped at 11°). The credit fades in over the last word from frame 268 and is full at 280. `shade` .65 darkens the plate under all four words.

## Match cuts

- **9 → 10, Žeželj → Tesla**: the bridge's steel arch hands over to the electric arc, the same shape in another material. This is the pilot plan's one match cut that survived the reordering; the `link` string on shot 10 still says "2->3", its number in r1.
- **7 → 8, Golubac → Studenica**: a dark towered ridge to a white marble dome, both at golden hour; the dome answers Saint Sava's at shot 4 (`link`: "dome -> dome: Sava earlier, now marble at golden hour").
- **4 → 5, Saint Sava → confluence**: a copper dome to the broad bend of the Danube seen from above.
- **10 → 11, Tesla → plain**: night to dusk; the electric arc lets down into the horizon that carries the title.
- The `link` strings on shots 2, 6, 13 and 14 were written for r1's order and still mention the bowl, Subotica and "END = 264"; they were not rewritten.

Measured across the 13 cuts of the finished r3 (`study/r3-review.md`, `analysis/cuts.py`): the apex moves by 0.6 % of the height at the median cut, and no cut breaks the line rule.

## No Blender shot

No r3 shot reads `blender/hero_frames`. The twenty frames of the Zlakusa bowl (128 samples, rim apex 0.504–0.505) were shot 8 in r1 and shot 10 in r2, and left out at the author's wish (`cuts/cut_r2.py`; commits `b8a0a4c`, `3a583fb`).
