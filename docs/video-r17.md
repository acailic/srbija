# Srbija · r17

Za pregled otvori [slike i promptove](../out/Srbija-r17.html) ili raspakuj
`out/Srbija-r17.zip` i otvori `index.html`. Paket sadrži početne slike bez teksta,
po jedan engleski prompt u fascikli `prompts` i dve alternativne liste za 14 klipova.
Obe montaže koriste iste klipove. Jedanaesti kadar je lokalna animacija slike.
Pregled završne obrade i teksta je u `study/cut_dyn12_r17-sheet.jpg` i
`study/cut_dyn16_r17-sheet.jpg`. Brojevi i žute crtice služe samo za proveru.

## Obnova iz postojećih izvora

Iz korena projekta, pre generisanja klipova, pokreni sledeće komande.
Sve tri rade lokalno.

```sh
.venv/bin/python tools/prepare_video.py
.venv/bin/python analysis/first_r17.py
.venv/bin/python tools/video_pack.py
```

Postojeći fajlovi u `plates/` i njihove mere u `lock.json` su ulaz.
Ako se slike promene, ponovo izmeri lukove i proveri granice proširenja,
ručno izmerene vrhove i prozore za merenje. Za obnovu koristi skriptu iznad
jer ona priprema i `plates_r17/`. Kad se prvi klip pojavi u `gen/video/`,
skripta čuva tu seriju i prekida obnovu. Provera i pakovanje ostaju dostupni.

## Pre uplate i prve probe

Posle pregleda početnih slika izaberi jedan model za probu. Za oba modela
zadržana je rezolucija iz projekta od 720p, uz ulazne slike 1920 × 1080.
Proceni cenu izabranih kadrova pre plaćanja. Ove komande daju samo procenu.
Prva traži OPENROUTER_API_KEY iz okruženja za čitanje cenovnika.
Za Wan proveri i aktuelne cene u Model Studio pre slanja.

```sh
.venv/bin/python tools/orvideo.py quote out/jobs-r17-veo.json gen/video r17_sargan r17_kosarka r17_petrovaradin
.venv/bin/python tools/dashscope.py quote out/jobs-r17-wan.json gen/video r17_sargan r17_kosarka r17_petrovaradin
```

Proveri da lokomotiva ostaje na šinama, da postoji samo jedna lopta i da
sat i nebo levo od njega ostaju mirni tokom prvih 68 frejmova na 24 fps.
Generisani fajlovi imaju prefiks `r17_`. Dva modela koriste ista odredišta
i preskaču postojeće klipove. Za poređenje modela koristi zasebne fascikle.

## Posle generisanja

Obe montaže očekuju 24 fps. Proveri broj frejmova, kretanje i položaj luka
svakog klipa. Wan snimke od 30 fps prvo prebaci na 24 fps po postupku u
AGENTS.md i poveži dobijene sekvence sa montažama. Ponovo izmeri pomeranje,
početni frejm i zum na stvarnim snimcima. Ako klip nedostaje, renderer
prikazuje početnu sliku. Pre završnog izvoza proveri svih 14 izvora.

## Izvoz od 31. decembra 2026.

Svih 14 klipova je generisano jednom u Veo 3.1 Lite, bez zvuka, za ukupno 1,68 USD.
Za ponovni izvoz sa postojećim snimcima i sačuvanim zvukom iz lokalnih montaža koristi sledeće komande.

```sh
for n in 12 16; do
  name="Srbija-r17-${n}-720p"
  cut="cut_dyn${n}_r17"
  .venv/bin/python engine/render.py --cut "$cut" --name "$name"
  ffmpeg -v error -i "out/$name-silent.mp4" -i "out/Srbija-dyn$n-local.mp4" -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart "out/$name.mp4"
  .venv/bin/python analysis/readability.py "out/$name-silent.mp4" --cut "$cut" --sheet "study/readability-$cut.jpg"
done
.venv/bin/python analysis/edges_r17.py
```

Obe verzije su prošle proveru čitljivosti. Opšti detektor luka prihvatio je 10 od 15 kadrova
u svakoj verziji. Merenje izabranih ivica u `analysis/edges_r17.py` pokazalo je da je svih
15 kadrova u obe verzije u granicama od 363,6 ± 7,2 px na početku, sredini i kraju kadra.
Izmerena glasnoća je −14,81 i −14,80 LUFS. Za Kalemegdan je odabran početak na frejmu 8
posle provere ritma pokreta u montaži.
