# Kako napraviti kratak film sa coding agentom: workflow filma *Srbija*

Ovo je desetokoračni workflow autora zahT3 iz njegovog filma *China* (njegov `docs/general-workflow.md`), prepisan na osnovu onoga što se stvarno dešavalo dok je pravljen pilot filma *Srbija* 2026-12-29: 14 kadrova, 284 frejma, 11,83 s, 1920×1080 pri 24 fps (`cuts/cut_r3.py`, `out/r3-silent.mp4`). Koraci su poredani onim redom koji bi, gledano unazad, najmanje koštao, a ne uvek onim kojim smo ih zaista išli. Svaki korak se završava time šta je *Srbija* na tom mestu uradila, gde je zalutala i koliko ju je to koštalo; svaki broj je iz nekog fajla u ovom repou, a making-of sa svim izvorima je [docs/tutorial.md](docs/tutorial.md) (engleski). Engleska verzija: [docs/general-workflow.md](docs/general-workflow.md).

Sve ovo dolazi iz jednog dana i pilota od 11,8 sekundi: jedan autor, jedan agent (Qoder), a ploče, klipove i snimke instrumenata prave generativni modeli. Za drugi film, dodajte ili izbacite korake po potrebi.

![Pipeline filma Srbija: četrnaest faza u tri reda, Priprema, Izrada i Završetak, sa STOP tačkama gde autor sudi i alatima ispod svake faze](docs/workflow.svg)

## Ko šta radi

- **Autor** samo sudi, ukupno šest odluka: kaže (šta mu se sviđa u referentnom filmu), bira (ocenjuje kandidate), gleda (montažu i prenosi primedbe), odobrava (svaki trošak), sluša (muziku) i potpisuje (završnu verziju).
- **Agent** (Qoder, Claude Code, Codex) radi sve ostalo: meri referencu i svoj film, piše promptove i kod, zove modele, renderuje, ocenjuje primedbe sa dokazima, daje predračune, vodi evidenciju. Ne može da gleda film normalnom brzinom sa zvukom i ne čuje, pa gledanje i slušanje ostaju čoveku.
- **Generativni modeli** prave ploče, klipove i snimke: Qwen-Image 3.0 Pro i Wan 3.0 na Alibaba Cloud Model Studiju, Lyria 3 kroz OpenRouter (`tools/dashscope.py`, `audio/lyria_request.py`). Blender gradi ono što zahteva pravu geometriju (`blender/hero.py`).

## Deset koraka

### Standard se postavlja (jednom, na početku)

**1. Kažite šta vam se sviđa u referentnom filmu, izmerite to u pravila i napravite alat za proveru.** Odlučuje autor: kaže.

Autor imenuje osećaj. Agent u referentnom filmu pronalazi mehanizam, izražava ga brojevima, zapisuje kao pravila i pravi alat koji meri svaku kasniju verziju po tim pravilima. Tolerancije pripadaju alatu, zapisane za svaki kadar.

*Srbija*: nismo ponovo merili referentne filmove; njihovi brojevi su uzeti iz tutorijala filma *China* (`教程.md`, §2 u referentnom repou: interkvartilni raspon vrhova 1,7 %, oblikovani predmeti u gornjoj polovini u 3–10 % kadrova, ΔL* 35–37 na rezovima). Od toga su nastali jedna linija, `engine/lock.py` `LINE = .505`, jedan izrez (`engine/render.py`, `framing`) i jedna provera, `analysis/arccheck.py`: tri frejma po kadru, prolaz unutar ±0,01. Gde je zalutala: jedna tolerancija nije odgovarala svakom motivu. Teslinoj plazmi koja igra dato je 3 %, Šarganu sa dve ivice 1,5 %, a kasnije i Kopaoniku, na kome se detektor prebacuje sa vrha na rame, takođe 1,5 %; svaka je zapisana u `TOLERANCE` sa svojim razlogom. Cena: mala, a isplatila se: čak i sa svojih 1,5 %, provera odbija kopaonički kadar u r3 (0,448 na srednjem frejmu), pa niko nije proglasio verziju završenom.

**2. Prvo napravite jeftine kandidate i pustite autora da ih oceni.** Odlučuje autor: bira.

Dva ili više kandidata po motivu, svaki izmeren i stavljen na contact sheet sa detektovanim lukom; autor bira; tek se onda ceo skup zaključava.

*Srbija*: 26 kandidata za 13 motiva, $1,32 (`tools/ledger.jsonl`), na jednom contact sheetu, `study/candidates.jpg`, sa tabelom temena, spuštenja (sag), ocene i razmere pokrivanja koju bi svaki tražio (`analysis/candidates.py`). Brojevi su već bili razdvojili šta se da uokviriti od onoga što se ne da: za `zezelj_a` detektovani luk je izašao ravan, sa temenom na ivici kadra (razmera pokrivanja 963). Oko je biralo među ostalima. Gde je zalutala: oba kandidata jednog motiva su imala isti prompt, a svaki prompt je i dalje nosio rečenicu o kompoziciji protiv koje upozorava korak 3. Ovde nije štetilo, jer su motivi već bili lukovi (luk mosta, kupola, rečni zavoj). Cena: ništa u ovom koraku; dva para ploča kasnije ($0,16) kad jedan motiv nije uspeo i kad se otvorilo jedno mesto.

**3. Pišite prompt za sam motiv.**

Ako vam treba neki oblik ili kompozicija, izaberite motiv koji već tako izgleda. Ne terajte model da ga iznudi promptom. Svaki put proverite oba kraja: da li izgleda stvarno i da li ispunjava pravilo.

*Srbija*: trinaest od četrnaest motiva već su bili luk. Jedini koji nije, unutrašnjost sinagoge u Subotici, pao je upravo onako kako reference upozoravaju. Sa strane, obod njene kupole je slovo U (ocena detektora 0,36, `analysis/candidates.py`), a potez mastilom koji kod crta ispod reči sukobio se sa njenim ornamentom (`cuts/cut_r1.py`). Autor je umesto nje izabrao petrovaradinske bedeme, čiji su brežuljak i sat-kula luk; vrh se nalazi desno od sredine (`xv=.63`) da reč ne bi zahvatila kulu. Cena: dve ploče generisane i odložene ($0,08), jedno ponovno zaključavanje.

### Jedan krug po verziji

**4. Napravite verziju i izmerite je pre nego što je autor pogleda.** Odlučuje autor: gleda.

Prvo renderujte sam izrez (bez efekata, senke ispod reči i naslova), pustite proveru na njega, ispravite, pa tek onda renderujte gotov film i zamolite autora da ga pogleda normalnom brzinom sa zvukom.

*Srbija*: `engine/render.py --cut cut_rN --nofx --name measureN`, pa `analysis/arccheck.py out/measureN-silent.mp4 --cut cut_rN`. r1 i r2 su prošli 14/14 unutar ±0,01; r3 je prošao 13/14. Između ta dva čista rendera jedina promena na poslednjem kadru je sporo približavanje od 5 % (`cuts/cut_r3.py`), a provera sada čita kopaonički vrh umesto njegovog ramena: 0,448 na srednjem frejmu, 5,7 % iznad linije. Zašto čist render: efekti i slova menjaju ivice koje detektor čita; gotov r3 se čita drugačije na devet od četrnaest kadrova. Cena: dva rendera po verziji i jedna ispravka koja još stoji otvorena.

**5. Svaku primedbu ocenite sa dokazima i tražite zajednički uzrok.**

Odlučite da li primedba stoji, priložite dokaz (contact sheetove, brojeve), pa izlistajte ispravke. Više simptoma, jedan uzrok, jedno rešenje.

*Srbija*, tri kruga. (a) Jedno merenje: prvi kadrovi Tesle i Đerdapa nisu bili na liniji. Jedan uzrok: luk izmeren na ploči sedeo je ispod vidljivog vrha, ispod sjaja plazme i krošnji drveća. Ponovno merenje vrha na samim prvim kadrovima dalo je 0,505 i 0,503 (`lock.json`, unosi `gen/first/tesla` i `gen/first/derdap`), a iz razlike po jedan `dc`, −0,0137 i −0,0239 (`cuts/cut_r1.py`); `analysis/tune_dc.py` sada predlaže `dc` za svaku ploču iz čistog rendera. (b) Autorove primedbe na r1 (`cuts/cut_r2.py`): reči su se teško čitale, svetlo je skakalo između rezova, kadrovi su stajali. Tri uzroka, tri rešenja: veličina i debljina slova (`engine/titles.py`), redosled svetla jednog dana (`ORDER`), približavanje u svakom kadru (`zoom`, `vpush`, `punch`). (c) r3: ono što je izgledalo "lažno" vodilo je do jednog pravila, kreće se samo ono što se prirodno kreće, pa su žar i varnice otišli s dve tvrđave na kojima nema vatre (`cuts/cut_r3.py`). Cena: po jedna verzija za svaki krug.

**6. Pre troška dajte predračun i generišite tek kad autor odobri.** Odlučuje autor: odobrava.

Predračun navodi model, rezoluciju, broj slika ili sekundi, jediničnu cenu, ukupno i gornju granicu ponavljanja, i podrazumevano uzima najjeftiniji stepen koji će poslužiti. Napravite kapiju osobinom alata, a ne agentovog sećanja: besplatna komanda za predračun, plaćena komanda koja bez izričite zastavice i imena posla odbija da radi, evidencija potrošnje i preskakanje postojećih rezultata.

*Srbija*: u `tools/dashscope.py` `quote` ne zove mrežu i ne traži ključ; `image` i `video` bez `--yes` ponašaju se kao `quote` i odbijaju da rade bez imena poslova; `MAX_RETRIES = 2`; svaki plaćeni poziv je jedna linija u `tools/ledger.jsonl`; `audio/lyria_request.py` staje na tvrdoj granici od $3. Svih 35 plaćenih poziva Model Studiju i Lyria snimci prošli su kroz nju; pilot do r3 koštao je $4,86 (evidencije su od tada narasle: drugi krug muzike i ploče za ceo film). Gde je zalutala: prvi poziv je tražio id modela koji na autorovom radnom prostoru ne postoji (`qwen-image-3.0`, "Model not exist", nije naplaćen); alias sada šalje `qwen-image-3.0-pro`. Procena u `AGENTS.md` bila je $3,32 (ploče $1,32 i četiri klipa $2,00, muzika odložena); stvarnih $4,86 je to plus muzika $0,88, peti klip za naslov $0,50 i dva kasnija para ploča $0,16. Cena: $1,54 preko procene, sve prethodno odobreno.

**7. Posle generisanja proverite strukturu i trzanje slike frejm po frejm.**

Za svaki klip izmerite korak između susednih frejmova, pogledajte frejmove kroz klip sa ucrtanom linijom i pratite luk. Gde odluta, pomerite sliku ili napravite ponovo prvi kadar; ploče su jeftine, klipovi nisu.

*Srbija*: Wan 3.0 vraća nativnih 30 fps, 150 frejmova za 5 s (`gen/video/*.mp4`), pa `analysis/cadence.py` svaki klip prijavljuje kao ravan i popravka izbačenih frejmova iz reference nije bila potrebna. Svaki klip je ponovo uzorkovan na 24 fps sa `tools/retime.py <clip> <first> <count> -1`, običnim uzorkovanjem 30 → 24 dvosmernim optičkim tokom, sa grade-om i uvećan na 1920×1080: 26, 26, 26, 24 i 36 frejmova (`gen/retimed/`). Struktura je proveravana na `study/clip-<clip>.jpg` i sa `analysis/framefit.py`: vrh lutka kroz svaki klip, pa svaki kadar iz klipa ima rampu `dy → dy_end` (`cuts/cut_r1.py`: Žeželj −1 → 40 px, Tesla 151 → 288 px, Đerdap 0 → 3, ušće −1 → −4; `cuts/cut_r3.py`: pšenica 4 → 4). Cena: nijedan klip nije regenerisan; Teslin luk luta najviše i drži se pomerajem, a ne novim klipom.

Zatim nazad na korak 4 za sledeću verziju.

### Muzika (uporedo sa slikom)

**8. Solo snimci instrumenata koje slaže kod, prvo sa malo slojeva.** Odlučuje autor: sluša.

Generišite jedan instrument odjednom. Svaki snimak procenite brojevima (tonalitet, tempo, onset-i u sekundi, svetlina), izmerite onset-e izabranih snimaka u tabelu i pustite kod da ih seče i slaže po rezovima slike i mreži taktova. Agent ne čuje; autor sluša i odlučuje.

*Srbija*: četiri solo prompta (`audio/prompts/frula.txt`, `bell.txt`, `tapan.txt`, `gusle.txt`), po šest pokušaja za svaki, 22 sa zvukom po $0,04, ukupno $0,88 (`audio/ledger.jsonl`). `audio/screen.py` je napisao list za slušanje `study/lyria-takes.md` (tabela prvog kruga čuva se u komitu `029ebd6`; drugi krug, sa trumpetom i violinom, opisan je u `docs/music-notes.md`); četiri snimka su izabrana po tim brojevima (frula5, bell5, tapan3, gusle3), kopirana pod imena koja `audio/score.py` učitava, i izmerena u `audio/onsets.json`: 36 nota frule, 21 udarac zvona, 21 udarac bubnja, 23 note gusala. Gde je zalutala: aranžman je dva puta prepisala slika, a ne uvo: kad je zdela otišla iz r2 (`audio/score.py --cut`) i za ubrzanje tempa u r3, 96 → 112 BPM, s udarcem na naslovu. Cena: autorovo slušanje r3 još nije zapisano.

### Završetak

**9. Posle spoja izmerite ceo film ponovo; autor potpisuje.** Odlučuje autor: potpisuje.

Lukovi, broj frejmova, glasnoća i pravi pik na finalnom fajlu, pa potpis autora. Posle svake ispravke merite ponovo.

*Srbija*: `out/Srbija-r3.mp4` ima 284 frejma, 1920×1080, 24 fps, −14,80 LUFS i −2,29 dBTP (ffprobe i `ffmpeg -af loudnorm` na fajlu). Nije potpisano: arccheck na gotovom r3 i dalje čita 13/14 (Kopaonik 0,447 na srednjem frejmu). Cena: jedna ispravka na čekanju.

**10. Sačuvajte zapis svake verzije, a ručne korake kao skripte.**

Snimite tabelu rezova kao novi fajl za svaku verziju i zapišite po jednu liniju po verziji: šta se promenilo i koliko je koštalo. Koraci urađeni ručno idu u skriptu, ili njihovi parametri u fajl koji skripte čitaju.

*Srbija*: `cuts/cut.py` je zamrznut; `cuts/cut_r1.py`, `cuts/cut_r2.py` i `cuts/cut_r3.py` su duboke kopije, svaka sa docstringom koji nosi primedbe na koje odgovara. Svaka ručna vrednost živi u fajlu: HINT prozori u `engine/lock.py`, `dc`, `xv`, `dy` i `zoom` u tabelama rezova, onset-i u `audio/onsets.json`. Nije urađeno: tabele *Versions* i *Costs* u `docs/workflow-log.md` su još prazne; linije verzija su u dnevniku komita. Cena: nova sesija mora da čita `git log` da bi ih našla.

## Pravila koja treba prepisati u svoj AGENTS.md

Ova su naša, prilagođena iz filma *China*; mogu direktno u uputstvo za agenta u drugom projektu:

- Pre troška dajte predračun: model, rezolucija, broj slika ili sekundi, jedinična cena, ukupno, gornja granica ponavljanja. Čekajte izričito "da". Komanda za predračun je besplatna i ne traži ključ; plaćena komanda odbija bez zastavice i imena posla. Podrazumevano uzimajte najjeftiniji stepen koji će poslužiti, a skuplje navodite kao opcije.
- Ključevi samo iz okruženja. Nikad ih ne štampajte i ne upisujte u fajl, dnevnik ili komit. Ako neki nedostaje, stanite i imenujte promenljivu.
- Trećoj strani šaljite samo ono što korak traži: promptove i, za video model, prve kadrove. Pre preuzimanja nečega s interneta prvo pitajte.
- Kad autor opiše osećaj, izmerite kako ga referenca postiže i objasnite mehanizam brojevima pre nego što išta menjate. Ne dodajite efekt doslovno.
- Ako vam treba oblik ili kompozicija, izaberite motiv koji već tako izgleda. Ne terajte model da ga iznudi promptom.
- Svaku verziju izmerite po pravilima pre nego što je autor pogleda, i to prvo na čistom renderu. Tolerancije se zapisuju za svaki kadar u alatu za proveru i nikad se ne šire neprimetno.
- Svaku primedbu ocenite da li stoji, sa dokazom, i tražite zajednički uzrok.
- Svaki generisani klip proverite frejm po frejm zbog strukture i trzanja slike; posle svake ispravke merite ponovo.
- Blender scene samo iz skripti; nikad ne uređujte `.blend` ručno.
- Nikad ne uređujte zaključanu tabelu rezova. Verzionirajte je kao duboku kopiju, menjajte samo kadrove koje treba i zadržite naslov, opseg i potpis iz modula iznad.
- Gledanje i slušanje ostavite autoru. Ne možete da gledate normalnom brzinom sa zvukom i ne čujete. Na svakom STOP-u predajte sliku ili brojeve i čekajte.
- Zapišite po jednu liniju po verziji i svaki trošak čim se desi; ručne korake sačuvajte kao skripte ili njihove parametre upišite u fajlove koje skripte čitaju.

## Izvori

Primeri i brojevi dolaze iz `cuts/cut.py`, `cuts/cut_r1.py`–`cuts/cut_r3.py`, `engine/lock.py` i `lock.json`, `engine/render.py`, `engine/titles.py`, `analysis/arccheck.py`, `audio/score.py` i `audio/onsets.json`, iz dve evidencije potrošnje na autorovom disku (`tools/ledger.jsonl`, `audio/ledger.jsonl`) i iz dnevnika komita od 2026-12-29; [docs/tutorial.md](docs/tutorial.md) imenuje fajl za svaki od njih. Brojevi iz reference su iz `教程.md` i `docs/general-workflow.md` u repou zahT3 za film *China*. Dijagram je [docs/workflow.svg](docs/workflow.svg).
