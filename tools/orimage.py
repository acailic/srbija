# Stills through OpenRouter's image models (Gemini image, GPT image), behind the same quote gate as tools/dashscope.py.
"""python3 tools/orimage.py <quote|image> <jobs.json> <outdir> <name> [name ...] [--yes] [--model SLUG]
  quote   free: names are required; nothing is created
  image   without --yes: the quote only. With --yes: spends it. Jobs as in tools/prompts/stills.json (prompt, model, size).
The request is a chat completion with modalities ["image", "text"]; the image comes back as a data URL in
choices[0].message.images[0].image_url.url and is saved as <outdir>/<name>.png at the job size (LANCZOS).
Key from the environment only: OPENROUTER_API_KEY. Price per image is an estimate (output tokens); usage.cost is logged."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import argparse, base64, io, json, os, sys, time
from datetime import datetime
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
ORIGIN = os.environ.get("OPENROUTER_API_ORIGIN", "https://openrouter.ai")
LEDGER = Path(__file__).resolve().parent / "ledger.jsonl"
EST = {"google/gemini-3-pro-image": .06, "google/gemini-3.1-flash-image": .04, "openai/gpt-5.4-image-2": .08, "google/gemini-2.5-flash-image": .03}
MAX_RETRIES = 1
USAGE = __doc__

def die(msg, code=2): print(msg, file=sys.stderr); sys.exit(code)

def items_for(jobs, names, outdir, model_override):
    if not names: die("no job names given; image never runs every job in the JSON\n" + USAGE)
    out = []
    for n in names:
        if n not in jobs: die(f"not in the jobs file: {n}")
        j = jobs[n]; m = model_override or j.get("model", "google/gemini-3-pro-image")
        out.append(dict(name=n, job=j, model=m, size=j.get("size", "2048x1152"), price=EST.get(m, .06), dst=outdir / f"{n}.png"))
    return out

def quote(it):
    for x in it:
        status = 'skipped, exists' if x['dst'].exists() else 'about $%.2f' % x['price']
        print(f"{x['name']:<16}{x['model']:<32}{x['size']:<12}{status}")
    print(f"TOTAL: about ${sum(x['price'] for x in it if not x['dst'].exists()):.2f}   Retry cap {MAX_RETRIES}")

def run(x, key):
    body = dict(model=x['model'], modalities=["image", "text"], messages=[dict(role="user", content=x['job']['prompt'])])
    r = requests.post(f"{ORIGIN}/api/v1/chat/completions", headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, json=body, timeout=300)
    if not r.ok: raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
    d = r.json(); msg = d["choices"][0]["message"]
    imgs = msg.get("images") or []
    url = None
    for im in imgs:
        u = (im.get("image_url") or {}).get("url")
        if u: url = u; break
    if not url:
        for part in (msg.get("content") or []):
            if isinstance(part, dict) and part.get("type") == "image_url": url = part["image_url"]["url"]
    if not url: raise RuntimeError(f"no image in the response: {str(d)[:200]}")
    cost = ((d.get("usage") or {}).get("cost"))
    return url, cost

def save(url, x):
    from PIL import Image
    data = base64.b64decode(url.split(",", 1)[1]) if url.startswith("data:") else requests.get(url, timeout=300).content
    im = Image.open(io.BytesIO(data)).convert("RGB"); w, h = map(int, x['size'].split("x"))
    if im.size != (w, h): im = im.resize((w, h), Image.Resampling.LANCZOS)
    part = x['dst'].with_name(x['dst'].name + ".part"); im.save(part, "PNG"); part.replace(x['dst'])

def log(x, status, cost=None, err=None):
    with LEDGER.open("a") as f:
        f.write(json.dumps(dict(ts=datetime.now().astimezone().isoformat(timespec="seconds"), provider="openrouter", kind="image", name=x['name'], model=x['model'],
                                resolution=x['size'], est_cost_usd=x['price'], cost_usd=cost, status=status, error=err)) + "\n")

def main():
    ap = argparse.ArgumentParser(description=USAGE, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["quote", "image"]); ap.add_argument("jobs"); ap.add_argument("outdir"); ap.add_argument("names", nargs="*")
    ap.add_argument("--yes", action="store_true"); ap.add_argument("--model")
    a = ap.parse_args(); outdir = Path(a.outdir); outdir.mkdir(parents=True, exist_ok=True)
    it = items_for(json.loads(Path(a.jobs).read_text()), a.names, outdir, a.model); quote(it)
    if a.kind == "quote" or not a.yes: print("Nothing spent."); return
    key = os.environ.get("OPENROUTER_API_KEY") or die("missing environment variable OPENROUTER_API_KEY"); fails = 0
    for x in it:
        if x['dst'].exists(): continue
        for attempt in range(MAX_RETRIES + 1):
            try:
                url, cost = run(x, key); save(url, x); log(x, "ok", cost); print(f"OK   {x['name']} -> {x['dst']} (usage ${cost})"); break
            except Exception as e:
                log(x, "error", None, str(e)[:200]); print(f"  {x['name']}: attempt {attempt + 1} failed: {str(e)[:160]}")
                if "402" in str(e) or "401" in str(e): die(f"stopping: {str(e)[:160]}")
                if attempt == MAX_RETRIES: fails += 1; print(f"FAIL {x['name']}")
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
