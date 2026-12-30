# Srbija

**Film o Srbiji od 12 sekundi. Napravio ga je AI agent za programiranje, a o svemu je odlučivao jedan čovek.**

[English](README.md) | Srpski

[![Srbija, verzija od 12 sekundi (pregled bez zvuka; klik vodi na film sa zvukom)](docs/preview.gif)](https://github.com/acailic/srbija/releases/latest)

**[Pogledaj film sa zvukom](https://github.com/acailic/srbija/releases/latest)** (MP4, 1080p i 720p) · [Kako je napravljen](docs/general-workflow.sr.md) · [Šta smo naučili](LESSONS.md) (na engleskom)

## Ideja

U svakom kadru postoji luk, a njegov vrh uvek stoji na istoj liniji, na 50,5% visine slike. Svi rezovi su oštri, pa luk jednog kadra prelazi u luk sledećeg: luk je horizont. Slogan *Tek se otkriva* ispisan je na lukovima poslednja tri kadra.

Četrnaest kadrova, redom: meandri Uvca, Šarganska osmica, kupola Studenice, Golubačka tvrđava, čaša rakije, kolo, Žeželjev most, šut na koš, Teslin luk, pejzaž Nadežde Petrović, vojvođanska ravnica, Tara, Kopaonik i Petrovaradin.

![Pregled verzije od 12 sekundi: 36 sličica po redu](docs/contact-sheet.jpg)

## Ukratko

| | |
|---|---|
| Format | 1920×1080, 24 fps, 292 frejma (12,2 s), 14 kadrova |
| Slika | Slike: Qwen-Image 3.0 Pro i Gemini 3 Pro Image; klipovi: Veo 3.1 Lite i Wan 3.0 |
| Muzika | Solo snimci iz modela Lyria 3 (frula, gusle, jedno zvono), aranžirani u Pythonu |
| Sve ostalo | Python, OpenCV i ffmpeg: merenje luka, kadriranje, slova, boja, montaža |
| Plaćeno generisanje | 12,78 USD za sve verzije, zajedno s neiskorišćenim snimcima ([troškovi](docs/workflow-log.md#costs)) |
| Trajanje rada | Dva dana, 29. i 30. decembar 2026. |

## Kako radi

1. **Izbor.** Agent za svaki motiv pravi dve slike i na obe meri luk. Autor bira.
2. **Poravnanje.** `engine/lock.py` nalazi luk, a `engine/render.py` kadrira sliku tako da vrh legne na liniju.
3. **Pokret.** Kadrirana slika je prvi frejm generisanog klipa, pa luk ostaje na mestu i u pokretu.
4. **Slova.** Naslov i slogan savijeni su po luku svog kadra i prate kameru.
5. **Muzika.** `audio/score.py` seče solo snimke na izmerenim počecima tonova i od njih pravi aranžman.
6. **Provera.** Skripte u `analysis/` na svakom renderu mere položaj luka, čitljivost, ritam frejmova i rezove. U sadašnjoj slici 10 od 14 kadrova automatski prolazi proveru luka od ±1%, a preostala četiri su ocenjena okom.

Autor ima šest zadataka: kaže šta želi, bira, gleda, sluša, odobrava svaki trošak i potvrđuje konačnu verziju. Sve ostalo radi agent.

![Tok rada od ključeva do objave, sa mestima na kojima odlučuje autor](docs/workflow.svg)

## Napravi svoj film

Potrebni su Python 3.11, [uv](https://docs.astral.sh/uv/), ffmpeg 9 i API ključevi za Alibaba Cloud Model Studio i OpenRouter. Projekat je nastao na macOS-u i za slova koristi njegove sistemske fontove, pa na drugom sistemu treba izabrati zamenu.

```bash
git clone https://github.com/acailic/srbija.git
cd srbija
./setup_wizard.sh          # proverava alate, pravi .venv i traži ključeve; ništa ne naplaćuje
```

Zatim otvori folder u agentu za programiranje (Claude Code, Codex, Qoder) i napiši `follow AGENTS.md`. Alati za generisanje prvo ispisuju cenu i ne troše ništa dok ih ne pokreneš sa `--yes`.

Generisane slike, klipovi i snimci nisu u gitu, a modeli nemaju seed. Zato će tvoj film biti drugačiji, a vrednosti podešene prema našim slikama moraju ponovo da se izmere. [EXCLUDED.md](EXCLUDED.md) navodi šta nedostaje i kako se svaki deo ponovo pravi.

## Sadržaj repozitorijuma

| Putanja | Šta je unutra |
|---|---|
| [`engine/`](engine) | Render, poravnanje luka, slova, naslovi, efekti, boja |
| [`cuts/`](cuts) | Po jedna tabela rezova za svaku verziju; `cut_dyn12.py` je sadašnji film |
| [`tools/`](tools) | Generisanje uz prethodnu cenu, promena brzine klipova, promptovi, evidencija plaćenih poziva |
| [`analysis/`](analysis) | Merenja i provere |
| [`audio/`](audio) | Promptovi, merenje početaka tonova, aranžman |
| [`blender/`](blender) | Čaša rakije iz ranije verzije, napravljena skriptom |
| [`study/`](study) | Tabele iza odluka: kandidati, slova, boja, čitljivost |
| [`docs/`](docs) | Vodiči, spiskovi kadrova i dnevnik rada ([pregled](docs/README.md)) |
| `gen/`, `out/` | Generisani materijal i renderi; u gitu su prazni |

## Verzije

| Verzija | Opis |
|---|---|
| [Najnovija](https://github.com/acailic/srbija/releases/latest) | 12 sekundi, 14 kadrova: konačni film |
| [v3.7](https://github.com/acailic/srbija/releases/tag/v3.7) | Jedna sekunda po kadru |
| [v3.0](https://github.com/acailic/srbija/releases/tag/v3.0) | 8 sekundi, 16 kadrova; prva verzija s pokretom u svakom kadru |
| [v1.1](https://github.com/acailic/srbija/releases/tag/v1.1) | 24 sekunde, 36 kadrova |
| [v0.3-pilot](https://github.com/acailic/srbija/releases/tag/v0.3-pilot) | Pilot, 11,8 sekundi, 14 kadrova |

Šta je menjano u svakoj verziji i zašto, piše u [dnevniku rada](docs/workflow-log.md) (na engleskom).

## Zasluge

Tok rada i veliki deo koda prilagođeni su iz filma [*China*](https://github.com/zahT3/china) autora zahT3. Način montaže i ideja da je luk horizont potiču iz Anthropicovog filma za predstavljanje modela Claude Opus 5.5, kako navodi i *China*. Nijedan kadar ni zvuk iz ta dva filma nije korišćen, a projekat nije povezan s Anthropicom.

Predeli, građevine i ljudi su generisane slike, a ne fotografije stvarnih mesta. Kadar sa slikom zasnovan je na delu Nadežde Petrović koje je u javnom domenu.

## Licenca

© 2026 Aleksandar Ilic. Za citiranje koristi [CITATION.cff](CITATION.cff). Ako želiš da doprineseš, pročitaj [CONTRIBUTING.md](CONTRIBUTING.md).

| Šta | Licenca |
|---|---|
| Kod | [MIT](LICENSE) |
| Promptovi i dokumentacija | [CC BY 4.0](LICENSES/DOCS.md) |
| Film, slike iz filma i pregledi kadrova | [CC BY-NC 4.0](LICENSES/FILM.md) |
