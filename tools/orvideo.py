# Video through OpenRouter's Video API (37 models: Veo, Seedance, Wan, Gemini Omni…), behind the same quote gate.
"""python3 tools/orvideo.py <quote|video> <jobs.json> <outdir> <name> [name ...] [--yes] [--model SLUG] [--resolution 720p]
  quote   free: a cost table from the live /videos/models pricing (no job is created); no names = quote every job
  video   without --yes: the quote only. With --yes: spends it. Names are required.
Jobs: {"<name>": {"prompt": "...", "first": "gen/first/<name>.png", "model": "google/veo-3.1-lite", "duration": 4, "resolution": "720p"}}
Image-to-video: the first frame goes as a base64 data URL in frame_images (frame_type first_frame); async: POST -> id and
polling_url, poll every 15 s until completed, download unsigned_urls[0] with the key. Key from the environment only:
OPENROUTER_API_KEY. Prices are read live from GET /api/v1/videos/models (pricing_skus) for the quote."""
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
MAX_RETRIES = 1
USAGE = __doc__

def die(msg, code=2): print(msg, file=sys.stderr); sys.exit(code)

def catalog(key):
    r = requests.get(f"{ORIGIN}/api/v1/videos/models", headers={"Authorization": f"Bearer {key}"}, timeout=60); r.raise_for_status()
    return {m["id"]: m for m in r.json()["data"]}

def estimate(m, res, dur, audio=False):
    """Cost from pricing_skus: duration_seconds_<with|without>_audio_<res>, else duration_seconds_<res>, else video tokens."""
    s = m.get("pricing_skus") or {}
    def g(*names):
        for n in names:
            if n in s: return float(s[n])
        return None
    if "video_tokens" in s:
        w, h = {"480p": (864, 480), "720p": (1280, 720), "1080p": (1920, 1080)}.get(res, (1280, 720))
        return round(w * h * dur * 24 / 1024 * float(s.get(f"video_tokens_{res}", s["video_tokens"])) / 1000, 3)
    p = g(f"duration_seconds_{'with' if audio else 'without'}_audio_{res}", f"duration_seconds_{res}", "duration_seconds_without_audio", "duration_seconds") or 0
    return round(p * dur, 3)

def items_for(kind, jobs, names, outdir, model_override, res_override):
    if not names: die("no job names given; video never runs every job in the JSON\n" + USAGE)
    key = os.environ.get("OPENROUTER_API_KEY") or die("missing environment variable OPENROUTER_API_KEY")
    cat = catalog(key); out = []
    for n in names:
        if n not in jobs: die(f"not in the jobs file: {n}")
        j = jobs[n]; m = model_override or j.get("model", "google/veo-3.1-lite"); res = res_override or j.get("resolution", "720p"); dur = int(j.get("duration", 4))
        if m not in cat: die(f"{n}: unknown model {m}")
        if res not in (cat[m].get("supported_resolutions") or [res]): die(f"{n}: {m} has no {res}")
        if dur not in (cat[m].get("supported_durations") or [dur]): die(f"{n}: {m} has no {dur}s (has {cat[m].get('supported_durations')})")
        audio = bool(j.get("audio", False)) and cat[m].get("generate_audio") is not False
        out.append(dict(name=n, job=j, model=m, res=res, dur=dur, audio=audio, price=estimate(cat[m], res, dur, audio), dst=outdir / f"{n}.mp4"))
    return out

def quote(it):
    print(f"{'name':<14}{'model':<26}{'res':<7}{'sec':>4}  {'est. USD':>9}")
    total = 0
    for x in it:
        if x['dst'].exists(): print(f"{x['name']:<14}{x['model']:<26}{x['res']:<7}{x['dur']:>4}  {'skipped, exists':>9}"); continue
        total += x['price']; print(f"{x['name']:<14}{x['model']:<26}{x['res']:<7}{x['dur']:>4}  {x['price']:9.2f}")
    print(f"TOTAL: about ${total:.2f} (live catalog prices; the final charge is usage.cost on the job)   Retry cap {MAX_RETRIES}")

def run(x, key):
    from PIL import Image
    im = Image.open(ROOT / x['job']['first']).convert("RGB"); buf = io.BytesIO(); im.save(buf, "JPEG", quality=92)
    data_url = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    body = dict(model=x['model'], prompt=x['job']['prompt'], duration=x['dur'], resolution=x['res'], aspect_ratio="16:9",
                frame_images=[{"type": "image_url", "image_url": {"url": data_url}, "frame_type": "first_frame"}])
    if x['model'] == 'google/veo-3.1-lite': body['generate_audio'] = x['audio']
    if x['model'].startswith("google/gemini-omni"): body.pop("resolution"); body["seconds"] = x['dur']   # Omni prices per second, default 720p
    h = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    r = requests.post(f"{ORIGIN}/api/v1/videos", headers=h, json=body, timeout=120, allow_redirects=False)
    if not r.ok: raise RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
    job = r.json(); print(f"  {x['name']}: job {job.get('id')}", flush=True)
    deadline = time.time() + 900; last = ""
    while time.time() < deadline:
        time.sleep(15)
        p = requests.get(job["polling_url"], headers={"Authorization": f"Bearer {key}"}, timeout=60, allow_redirects=False); p.raise_for_status(); d = p.json()
        st = d.get("status")
        if st != last: print(f"  {x['name']}: {st} {d.get('status_detail') or ''}", flush=True); last = st
        if st == "completed":
            urls = d.get("unsigned_urls") or []; cost = (d.get("usage") or {}).get("cost")
            return (urls[0] if urls else f"{ORIGIN}/api/v1/videos/{d['id']}/content?index=0"), cost
        if st in ("failed", "cancelled", "expired"): raise RuntimeError(f"{st}: {str(d.get('error'))[:200]}")
    raise TimeoutError("job did not finish in 15 min")

def log(x, status, cost=None, err=None, job_id=None):
    with LEDGER.open("a") as f:
        f.write(json.dumps(dict(ts=datetime.now().astimezone().isoformat(timespec="seconds"), provider="openrouter", kind="video", name=x['name'], model=x['model'],
                                resolution=x['res'], est_cost_usd=x['price'], cost_usd=cost, job=job_id, status=status, error=err)) + "\n")

def main():
    ap = argparse.ArgumentParser(description=USAGE, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["quote", "video"]); ap.add_argument("jobs"); ap.add_argument("outdir"); ap.add_argument("names", nargs="*")
    ap.add_argument("--yes", action="store_true"); ap.add_argument("--model"); ap.add_argument("--resolution")
    a = ap.parse_args(); outdir = Path(a.outdir); outdir.mkdir(parents=True, exist_ok=True)
    it = items_for(a.kind, json.loads(Path(a.jobs).read_text()), a.names, outdir, a.model, a.resolution); quote(it)
    if a.kind == "quote" or not a.yes:
        print(f"Nothing spent. Rerun with: python3 tools/orvideo.py video {a.jobs} {a.outdir} {' '.join(x['name'] for x in it)} --yes"); return
    key = os.environ["OPENROUTER_API_KEY"]; fails = 0
    for x in it:
        if x['dst'].exists(): continue
        for attempt in range(MAX_RETRIES + 1):
            try:
                url, cost = run(x, key); data = requests.get(url, headers={"Authorization": f"Bearer {key}"}, timeout=600, allow_redirects=False).content
                part = x['dst'].with_name(x['dst'].name + ".part"); part.write_bytes(data); part.replace(x['dst'])
                log(x, "ok", cost); print(f"OK   {x['name']} -> {x['dst']} (usage ${cost})"); break
            except Exception as e:
                log(x, "error", None, str(e)[:200]); print(f"  {x['name']}: attempt {attempt + 1} failed: {str(e)[:160]}")
                if "401" in str(e) or "402" in str(e): die(f"stopping: {str(e)[:160]}")
                if attempt == MAX_RETRIES: fails += 1; print(f"FAIL {x['name']}")
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
