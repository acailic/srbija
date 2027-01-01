# Srbija

**Kratak film o Srbiji koji pravi coding agent. Autor samo sudi; agent meri, piše, promptuje, generiše, renderuje i aranžira muziku.**

[English](README.md) | Srpski

<img src="docs/preview.gif" alt="Srbija, čestitka za Novu 2027. od 18 sekundi, pregled bez zvuka" width="480">

*U pregledu je čestitka za Novu 2027. godinu (18 s, `cuts/cut_dyn16_ng27v.py`): duži rez s nazivima mesta i vatrometom nacrtanim kodom iznad Petrovaradina. Sa zvukom: [release v3.18](https://github.com/acailic/srbija/releases/tag/v3.18).*

**Gledaj.** Film se objavljuje, ne komituje: *Srbija*, rez od 12 sekundi s muzikom, je [release v3.17](https://github.com/acailic/srbija/releases/tag/v3.17) — fajl u 1080p i u 720p, CC BY-NC 4.0, s napomenama šta je promenjeno. Raniji rezovi stoje pored njega na [Releases](https://github.com/acailic/srbija/releases): jedna sekunda po kadru (v3.7), pun film od 24 sekunde (v1.1) i rez od 8 sekundi (v3.0), svaki s svojim napomenama.

Pravilo filma: u svakom kadru postoji konveksan luk čiji vrh pada na istu liniju, na 50.5% visine kadra — luk je horizont. Svi cut-ovi su hard cut-ovi, pa luk jednog kadra prepušta mesto luku sledećeg, a tagline *Tek / se / otkriva* sedi na luku svog kadra. Četrnaest kadrova, svaki u pravom pokretu, i na kraju *Srbija* sa zastavom pored reči, preko poslednje slike: Uvac meandri, Šarganska osmica, Studeničina kupola, Golubac, čaša rakije, kolo, Žeželjev most, košarkaška lopta ko crta luk svetlom, Teslin luk, pranje slike, ravnica pod naslovom, Tara, Kopaonik, Petrovaradin.

## Rezovi

Rez od 12 sekundi je film (autor: kraće i dinamičnije, svaki kadar čitljiv na prvi pogled). Rez od jedne sekunde drži svaki kadar po sekund; pun film je bio prva kompletna verzija, statični kadrovi s atmosferom među pokretnim; rez od 8 sekundi bio je prvi rez sa pravim pokretom, i autoru je bio prebrz. Svaka verzija je na [GitHub Releases](https://github.com/acailic/srbija/releases) s napomenama; film i contact sheet-ovi su CC BY-NC 4.0.

## O projektu

*Srbija* je 1920×1080 pri 24 fps, a pravi je coding agent. Autor samo sudi: kaže šta želi, bira kandidate, gleda, odobrava svaki trošak, sluša i potpisuje. Agent radi sve ostalo: meri reference, piše promptove i kod, zove generativne modele, renderuje i aranžira muziku. Prvo je išao pilot od 14 kadrova, 11 sekundi; zatim pun film od 36 kadrova, 24 sekunde, i rez od 12 sekundi sa pravim pokretom u svakom kadru, 14 kadrova — to je film (autor: kraće i dinamičnije, svaki kadar čitljiv na prvi pogled).

## Odakle početi

- [AGENTS.md](AGENTS.md): uputstvo za agenta — trinaest pravila, pipeline sa STOP tačkama, komande za proveru i troškovi.
- [LESSONS.md](LESSONS.md): šta je projekat naučio — 22 numerisana pravila, s fajlom u kome svako živi.
- [docs/workflow-log.md](docs/workflow-log.md): odluke, okruženje, jedna linija po verziji i koliko je sve koštalo.
- [EXCLUDED.md](EXCLUDED.md): šta namerno nije u repou i kako se vraća.
- Licence: [LICENSE](LICENSE) (kod, MIT), [LICENSE-DOCS.md](LICENSE-DOCS.md) (promptovi i dokumentacija, CC BY 4.0), [LICENSE-FILM.md](LICENSE-FILM.md) (film, CC BY-NC 4.0).

## Kako se pravi

- Ploče: Qwen-Image na Alibaba Cloud Model Studio i Gemini image modeli na OpenRouter-u, dva kandidata po motivu, autor bira; pločes visokim vrhom kod produžuje nebom, da nijedan kadar ne zumira preko 1.3×.
- Video: Veo 3.1 lite kroz OpenRouter (720p, nativno 24 fps) i Wan 3.0 na Model Studio (kod ih prevesti u 24 fps), svaki klip napravljen iz prvog kadra sa zaključanim lukom koji je renderovao renderer; readability gate poredi prvi frejm svakog klipa s njim.
- Tekst i animacija u kodu: naslov i reči tagline-a složeni u Baskerville (`engine/lettering.py`), savijeni na luku, osvetljeni od vrha naniže, mastilo obojeno pločom; pranje slike crta Python.
- Muzika: Lyria (kroz OpenRouter) generiše solo snimke; muzika je jedan snimak šumadijske melodije na solo fruli, odsviran kroz ceo film bez pauze (`audio/score.py`, `build_solo`); aranžirana verzija sa zvonom, guslama i bubnjem ostaje u kodu kao opcija.
- Montaža: `engine/render.py` i ffmpeg, hard cut-ovi, sopstveni print boja, crf 14, bt709.

## Reprodukcija

Otvorite repo u agentu (Qoder, Claude Code, Codex) i recite "follow AGENTS.md". Agent pre svakog troška daje predračun (quote) i staje na svakom mestu gde čovek mora da gleda ili sluša. Trebaju vam ključevi za Alibaba Cloud Model Studio (`DASHSCOPE_API_KEY`) i OpenRouter (`OPENROUTER_API_KEY`), Python 3.11, ffmpeg i Blender 5.1.2. Generisani materijal (ploče, klipovi, snimci instrumenata) nije u repou, pa će novi snimak izgledati i zvučati drugačije, a svaki parametar vezan za materijal mora da se izmeri ponovo.

## Raspored repoa

| Putanja | Šta je |
|---|---|
| `AGENTS.md` | Uputstvo za agenta kako da napravi film ispočetka |
| `docs/workflow-log.md` | Odluke, okruženje, jedna linija po verziji, troškovi |
| `engine/` | Engine filma: renderer (`engine/render.py`), zaključavanje luka koje meri luk u svakoj ploči i zaključava vrh na 50.5% (`engine/lock.py`, upisuje `lock.json` u korenu repoa), slova naslova i tagline-a (`engine/titles.py`, `engine/lettering.py`), animacija u kodu (`engine/render_fx.py`) i grade (`engine/grade.py`) |
| `cuts/` | Cut tabele, po jedna za svaku verziju: `cuts/cut.py`, zaključani pilot, i njegove kopije `cuts/cut_r*.py`, `cuts/cut_full*.py`, `cuts/cut_short.py`, `cuts/cut_dyn*.py`; renderer je imenuje po modulu (`--cut cut_dyn12`) |
| `tools/` | Generisanje i retime iza quote gate-a: `tools/dashscope.py` (Model Studio), `tools/orvideo.py` i `tools/orimage.py` (OpenRouter), `tools/retime.py`, `tools/fillgaps.py`, `tools/evenspeed.py`, `tools/clipcheck.py`, `tools/wash.py`; promptovi u `tools/prompts/` i evidencija potrošnje `tools/ledger.jsonl` |
| `gen/` | Samo generisani podaci, nisu u gitu: prvi kadrovi (`gen/first/`), klipovi (`gen/video/`) i retimed frejmovi (`gen/retimed/`) |
| `analysis/` | Merenje lukova, kadence i trzanja slike |
| `blender/rakija.py` | Čaša rakije izgrađena skriptom (Blender, Cycles); u v3.7 zamenjena fotorealističnom pločom i Veo klipom, čuva se kao zapis |
| `audio/` | Lyria promptovi, merenje onset-a, aranžman |
| `docs/` | Tutorijal, liste kadrova, napomene o muzici, workflow log, contact sheet |
| `study/` | Listovi iza odluka (u gitu): kandidati, lock, poređenja teksta i tagline-a, readability gate poslednjih rezova; rutinske provere se prave ponovo i ostaju lokalno |
| `out/`, `release/` | Renderi i fajlovi za release (nisu u gitu) |

## Potpis i licence

Inspiracija su drugi AI filmovi napravljeni uz coding agente. Napomene o tuđem kodu i promptovima su u fajlovima [LICENSE](LICENSE) i [LICENSE-DOCS.md](LICENSE-DOCS.md).

*Srbija* © 2026 Aleksandar Ilic. Za citiranje koristite [CITATION.cff](CITATION.cff).

- Kod (`.py`, `.sh`, `.toml`): [MIT](LICENSE).
- Film i contact sheet-ovi napravljeni iz njega: [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) — delite i prerađujte uz potpis, ne u komercijalne svrhe.
- Sve ostalo, uključujući promptove i dokumentaciju: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
