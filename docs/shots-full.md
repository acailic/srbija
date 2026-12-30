# The full film — per-shot provenance (r1 of the 36-shot cut)

Generated from `cuts/cut_full.py` and `lock.json`. "apex" is the plate's measured arc vertex (x, y as fractions of the plate); `dc` / `xv` / `sag` / `dof` / `fx` are the renderer's framing keys (see `engine/render.py`). Clips are Wan 3.0 720P retimed 30→24 fps by `tools/retime.py` and shifted by `dy`; `study/wash` comes from `tools/wash.py` (Nadežda Petrović, public domain); the rakija frames from `blender/rakija.py`.

| # | start+frames | picture | source | how it was made | apex (plate) | framing |
|---|---|---|---|---|---|---|
| 1 | 0+10 | uvac_wide | `plates/uvac_wide.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (0.10, 0.295) | zoom 1.05 |
| 2 | 10+18 | uvac | `plates/uvac.png` | Qwen-Image 3.0 Pro plate + code `water` at 35 % | (0.00, 0.306) | dof 2.5 zoom 1.07 |
| 3 | 28+18 | derdap | `gen/retimed/derdap/` | Wan 3.0 clip from `gen/first/derdap.png`, retime -1, dy +0→+3 | (0.00, 0.188) | dc -0.024 |
| 4 | 46+16 | drina | `gen/retimed/drina/` | Wan 3.0 clip from `gen/first/drina.png`, retime -1, dy +2→+5 | — | defaults |
| 5 | 62+16 | sargan | `plates/sargan.png` | Qwen-Image 3.0 Pro plate + code `steam` at 45 % | (0.08, 0.307) | dc +0.003 dof 2.5 zoom 1.07 |
| 6 | 78+10 | rafting | `plates/rafting.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (-0.00, 0.386) | zoom 1.05 |
| 7 | 88+10 | orao | `plates/orao.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (0.03, 0.512) | dof 1.5 zoom 1.05 |
| 8 | 98+16 | sava_dome | `plates/sava_dome.png` | Qwen-Image 3.0 Pro plate + code `gold` | (0.01, 0.306) | zoom 1.07 |
| 9 | 114+10 | kalemegdan | `plates/kalemegdan.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (0.01, 0.384) | dof 2.0 zoom 1.05 |
| 10 | 124+10 | avala | `plates/avala.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (-0.04, 0.390) | dof 2.0 zoom 1.05 |
| 11 | 134+18 | confluence | `gen/retimed/confluence/` | Wan 3.0 clip from `gen/first/confluence.png`, retime -1, dy -1→-4 | (0.10, 0.262) | dof 3.5 |
| 12 | 152+8 | psenica | `plates/psenica.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (-0.01, 0.371) | zoom 1.05 |
| 13 | 160+20 | loncar | `gen/retimed/loncar/` | Wan 3.0 clip from `gen/first/loncar.png`, retime -1, dy -1→+80 | — | defaults |
| 14 | 180+8 | cilim | `plates/cilim.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (-0.00, 0.456) | zoom 1.05 |
| 15 | 188+8 | kolac | `plates/kolac.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (-0.06, 0.179) | dc -0.011 zoom 1.05 |
| 16 | 196+8 | ajvar | `plates/ajvar.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (-0.04, 0.425) | zoom 1.05 |
| 17 | 204+22 | rakija_frames | `blender/rakija_frames/` | Blender 5.1.2 Cycles, 256 samples, 8° orbit | — | defaults |
| 18 | 226+18 | fruska | `plates/fruska.png` | Qwen-Image 3.0 Pro plate + code `mist` | (0.03, 0.238) | dof 2.5 zoom 1.07 |
| 19 | 244+16 | golubac | `plates/golubac.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (0.02, 0.310) | dc -0.009 zoom 1.07 |
| 20 | 260+10 | gracanica | `plates/gracanica.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (0.01, 0.589) | dof 2.0 zoom 1.05 |
| 21 | 270+18 | studenica | `plates/studenica.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (-0.02, 0.256) | zoom 1.07 |
| 22 | 288+10 | kolo | `plates/kolo.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (-0.05, 0.529) | dof 1.5 zoom 1.05 |
| 23 | 298+10 | guca | `plates/guca.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (0.02, 0.454) | dof 1.5 zoom 1.05 |
| 24 | 308+10 | tenis | `plates/tenis.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (0.05, 0.337) | dof 1.5 zoom 1.05 |
| 25 | 318+18 | zezelj | `gen/retimed/zezelj/` | Wan 3.0 clip from `gen/first/zezelj.png`, retime -1, dy -1→+40 | (-0.00, 0.214) | defaults |
| 26 | 336+14 | kovac | `plates/kovac.png` | Qwen-Image 3.0 Pro plate + code `forge` | (0.17, 0.331) | zoom 1.03 |
| 27 | 350+10 | motor | `plates/motor.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (0.01, 0.297) | dc -0.008 dof 2.0 zoom 1.05 |
| 28 | 360+16 | tesla | `gen/retimed/tesla/` | Wan 3.0 clip from `gen/first/tesla.png`, retime -1, dy +151→+288 | (-0.03, 0.226) | dc -0.014 |
| 29 | 376+16 | exit | `plates/exit.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (-0.00, 0.295) | dc -0.014 zoom 1.06 |
| 30 | 392+10 | kosarka | `plates/kosarka.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (-0.03, 0.252) | dof 1.5 zoom 1.05 |
| 31 | 402+10 | sunflower | `plates/sunflower.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (-0.04, 0.330) | dof 1.5 zoom 1.05 |
| 32 | 412+24 | wash | `gen/wash/` | tools/wash.py: the painting gets wet from the arc down | — | defaults |
| 33 | 436+40 | plain | `gen/retimed/plain/` | Wan 3.0 clip from `gen/first/plain.png`, retime -1, dy +4→+4 | (0.16, 0.433) | zoom 1.05 shade 0.8 |
| 34 | 476+33 | tara | `plates/tara.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (0.05, 0.277) | dof 3.0 zoom 1.07 shade 0.65 |
| 35 | 509+33 | kopaonik | `plates/kopaonik.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (0.03, 0.196) | dc -0.012 xv 0.63 zoom 1.07 shade 0.65 |
| 36 | 542+34 | petrovaradin | `plates/petrovaradin.png` | Qwen-Image 3.0 Pro plate (2000×1125 or 2560×1440) | (0.02, 0.286) | zoom 1.07 shade 0.6 |

Titles: (('Srbija', 436, 476), ('Više', 476, 509), ('od', 509, 542), ('viđenog', 542, 576)); credit @acailic fades in from frame 560.

Measured on the final render: `study/arccheck-full.jpg` (apex per shot), `study/cuts-full.md` (every cut: apex jump, light flip, colour, motion), `study/music-cuts-full.md` (cut ↔ onset).
