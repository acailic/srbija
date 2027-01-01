"""Package the r17 first frames and paired prompts for offline review."""
from html import escape
import json
from pathlib import Path
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'cuts'))
import cut_dyn12_r17 as short
import cut_dyn16_r17 as long

LABELS = {
    'uvac': 'Uvac', 'sargan': 'Šarganska osmica', 'studenica': 'Studenica',
    'golubac': 'Golubac', 'kolo': 'Kolo', 'rakija4': 'Šljivovica',
    'zezelj': 'Žeželjev most', 'kalemegdan': 'Kalemegdan', 'kosarka': 'Košarka',
    'tesla': 'Teslin kalem', 'plain': 'Vojvodina', 'tara': 'Tara',
    'kopaonik': 'Kopaonik', 'petrovaradin': 'Petrovaradin',
}
HEADER = """<!doctype html>
<html lang="sr-Latn"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Srbija · Početne slike i promptovi</title>
<style>
body{margin:0 auto;padding:4vw;width:min(1100px,92vw);background:#111a20;color:#faf1df;
font:16px/1.55 system-ui,sans-serif}h1,h2{font:normal 2rem/1.1 Georgia,serif;margin:.4em 0}
h1{font-size:clamp(3rem,9vw,7rem)}small,a{color:#ffbf79;font-size:.84rem}
p{max-width:72ch;color:#d7dddf}section{padding:2rem 0;border-top:1px solid #35434b;
display:grid;gap:3vw;grid-template-columns:1.2fr 1fr;align-items:center}
img{width:100%;display:block}p[lang]{user-select:all;-webkit-user-select:all}
@media(max-width:760px){section{display:block}img{margin-bottom:1.2rem}}
</style><body>
<small>R17 &nbsp; / &nbsp; 14 POČETNIH SLIKA &nbsp; / &nbsp; 1920 × 1080</small>
<h1>Srbija</h1>
<p>Klikni na sliku za punu veličinu. Označi i kopiraj engleski prompt uz nju.
Za probu prvo proveri paru na Šarganu, putanju lopte i miran kadar sata na Petrovaradinu.</p>
<p>Za obe montaže koristi iste klipove. Brojevi uz kadar pokazuju koliko frejmova ulazi u kraću
i dužu verziju pri 24 fps. Kadar 11 je lokalna animacija slike.
Tekst i zastavica dodaju se u montaži. Za svaki kadar odaberi samo jedan model.</p>
"""


def main():
    out = ROOT / 'out'
    paths = [out / f'jobs-r17-{p}.json' for p in ('veo', 'wan')]
    veo, wan = [json.loads(p.read_text()) for p in paths]
    rows = [s for s in short.schedule() if s['kind'] == 'video']
    if list(veo) != list(wan) or list(veo) != [s['clip'] for s in rows]:
        sys.exit('Job order differs from the cut')
    page = HEADER
    with ZipFile(out / 'Srbija-r17.zip', 'w') as archive:
        for path in paths:
            archive.write(path, path.name)
        for s in rows:
            i = s['shot']
            other = long.schedule()[i-1]
            key = s['clip']
            src = s['first']
            prompt = veo[key]['prompt']
            if (other['first'] != src or veo[key]['first'] != src or wan[key]['first'] != src
                    or not prompt.strip() or prompt != wan[key]['prompt']):
                sys.exit(f'Frame or prompt mismatch for {key}')
            label = LABELS[key.removeprefix('r17_')]
            archive.write(ROOT / src, src)
            archive.writestr(f"prompts/{key}.txt", prompt + "\n")
            page += f"""<section>
<a href="{src}"><img src="{src}" alt="{label}"></a>
<div><small>KADAR {i:02d} &nbsp; / &nbsp; {s['frames']} i {other['frames']} frejmova</small>
<h2>{label}</h2><p lang="en">{escape(prompt)}</p>
<a href="{src}" download>Preuzmi {key}.png</a></div></section>"""
        page += '</body></html>'
        archive.writestr('index.html', page)
    (out / 'Srbija-r17.html').write_text(page.replace('="gen/first/', '="../gen/first/'))


if __name__ == '__main__':
    main()
