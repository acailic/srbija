#!/usr/bin/env python3
"""Alibaba Cloud Model Studio (DashScope, international): Qwen-Image stills and Wan 3.0 image-to-video.
Free quote first; paid only with --yes.

Usage (run from the repo root; paths inside the jobs file are relative to it):
  python3 tools/dashscope.py quote <jobs.json> <outdir> [name ...] [--model M] [--resolution R]
  python3 tools/dashscope.py image <jobs.json> <outdir> <name> [name ...] [--yes] [--model M]
  python3 tools/dashscope.py video <jobs.json> <outdir> <name> [name ...] [--yes] [--model M] [--resolution R]

The quote rule: `quote` makes no network call and needs no key. `image` / `video` without
`--yes` behave exactly like `quote` (exit 0, nothing spent). Show the quote to the user,
wait for an explicit yes, then rerun the printed command with `--yes`.

Names: `image` / `video` must be given job names; without them this tool prints the usage
and exits 2. It never runs every job in the JSON. `quote` without names quotes every job,
which is free.

Key and host: DASHSCOPE_API_KEY is read from the environment only when --yes is given, and
is never printed, logged or stored. Model, endpoint and key must belong to the same region.
Host: with DASHSCOPE_WORKSPACE_ID set, https://{WorkspaceId}.{DASHSCOPE_REGION or
ap-southeast-1}.maas.aliyuncs.com, else the legacy international domain
https://dashscope-intl.aliyuncs.com. The quote header shows the host --yes would use.

Jobs JSON maps name -> job:
  images: {"prompt": "...", "model": "qwen-image", "size": "2048x1152" | "2560x1440"}
          "qwen-image" is the family name and is sent as qwen-image-3.0-pro (ALIASES below); the
          ids qwen-image-3.0-pro, qwen-image-2.1-pro and qwen-image-2.1-turbo go as they are.
  videos: {"prompt": "...", "first": "gen/first/<name>.png", "model": "wan3.0-video" |
           "wan3.0-video-prime", "duration": 2..30, "resolution": "720p"}
--model / --resolution override the job fields for every name on the command line.
Outputs: <outdir>/<name>.png or <outdir>/<name>.mp4. An existing output is skipped, never
re-paid. Every paid call is appended to tools/ledger.jsonl (never the key).

How it calls (checked against the Model Studio docs on 2026-12-29):
  image: POST /api/v1/services/aigc/image-generation/generation with X-DashScope-Async: enable
         (the asynchronous endpoint; the synchronous one is .../multimodal-generation/generation).
         Body: input.messages[0].content[0].text = prompt, parameters.size "W*H", n 1,
         prompt_extend true, watermark false. Then GET /api/v1/tasks/{task_id} until
         task_status is SUCCEEDED: the PNG is output.choices[0].message.content[0].image
         (valid 24 h). `size` is not a fixed list: the pixel area must lie between 512*512
         and 2048*2048. Both plate sizes are inside that range, so each is asked for as it
         is; a size outside it is scaled to the nearest one inside, and the download is
         rescaled to the job size (LANCZOS) in either case.
  video: POST /api/v1/services/aigc/video-generation/video-synthesis, same header, the first
         frame inline as a base64 data URI in input.media[0].url (nothing is uploaded), then
         the same poll every 15 s: output.video_url (valid 24 h).
No seed is ever sent, so the same prompt gives a different result every time.
"""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
# The structure, quote gate, Reporter-style progress, .part save helper and error handling were copied from this repo's
# earlier fal.ai provider tool (gen/fal.py, removed in the cleanup commit), not imported.

import argparse
import base64
import io
import json
import math
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import requests

PRICES = {  # USD. Verify on the Model Studio pricing page before every batch; edit here, nowhere else.
    # Checked 2026-12-29 on the page dated Dec 28, 2026: Singapore region, deployment scope
    # "International", list price before any free quota. The "Global" rows of the same tables and
    # the other regions are lower.
    # Images: per output image, by metering tier. The tier follows the output area: 2,250,000 px
    # or less is 1k, anything larger is 2k. The 2.1 series is billed flat per image.
    "qwen-image-3.0": {"1k": 0.03, "2k": 0.03},
    "qwen-image-3.0-pro": {"1k": 0.04, "2k": 0.075},
    "qwen-image-2.1-pro": {"1k": 0.04, "2k": 0.04},
    "qwen-image-2.1-turbo": {"1k": 0.016, "2k": 0.016},
    # Videos: per second of generated video, by resolution tier (a first frame is not billed).
    "wan3.0-video": {"480P": 0.05, "720P": 0.10, "1080P": 0.20},
    "wan3.0-video-prime": {"480P": 0.068, "720P": 0.14, "1080P": 0.28},
}
PRICES_URL = "https://www.alibabacloud.com/help/en/model-studio/model-pricing"
PRICES_CHECKED = "2026-12-29"
# The jobs files say "qwen-image". Model Studio's Qwen-Image reference (Dec 27, 2026) lists four ids
# (qwen-image-3.0-pro, qwen-image-3.0, qwen-image-2.1-pro, qwen-image-2.1-turbo); the first
# Qwen-Image with the bare id sits under "legacy image models" and has no row on the pricing page.
# So the family name is sent as the current standard model. Pick another with --model or in the job.
ALIASES = {"qwen-image": "qwen-image-3.0-pro"}   # 2026-12-29: qwen-image-3.0 (non-pro) does not exist on the author's workspace; -pro does
IMAGE_MODELS = ("qwen-image-3.0", "qwen-image-3.0-pro", "qwen-image-2.1-pro", "qwen-image-2.1-turbo")
VIDEO_MODELS = ("wan3.0-video", "wan3.0-video-prime")
TIER_2K = 2_250_000  # output area in pixels above which an image is metered (and billed) as 2k
QWEN_AREA = (512 * 512, 2048 * 2048)  # allowed output area of a Qwen-Image still, in pixels
RATIO = "16:9"
LEGACY_HOST = "https://dashscope-intl.aliyuncs.com"  # the international domain (Singapore)
DEFAULT_REGION = "ap-southeast-1"
ENDPOINTS = {
    "image": "/api/v1/services/aigc/image-generation/generation",  # async only, X-DashScope-Async: enable
    "video": "/api/v1/services/aigc/video-generation/video-synthesis",
    "task": "/api/v1/tasks/{}",  # GET: the same query for both kinds
}
POLL_SECONDS = 15  # the interval the Wan 3.0 reference prescribes
POLL_RETRIES = 20  # consecutive failed queries (network, 429, 5xx) before a task is left alone
POLL_TIMEOUT = 60 * 60  # seconds a task may take before it is left alone (its result lives 24 h)
FIRST_FRAME_MAX = 20 * 1024 * 1024  # bytes of a PNG first frame
FIRST_FRAME_SIDE = (240, 8000)  # pixels per side of a first frame
MAX_RETRIES = 2  # retries per job: a failing job is tried at most MAX_RETRIES + 1 times
KEY_CODES = ("InvalidApiKey",)  # the key itself is unusable: no further paid call is submitted
NON_RETRYABLE = ("InvalidParameter", "DataInspectionFailed")  # a FAILED task with this code is not tried again
LEDGER = Path(__file__).resolve().parent / "ledger.jsonl"
USAGE = """usage: python3 tools/dashscope.py <quote|image|video> <jobs.json> <outdir> <name> [name ...]
                                   [--yes] [--model MODEL] [--resolution 480p|720p|1080p]
  quote          free: table of costs, no network, no key needed (no names = quote every job)
  image, video   without --yes: same as quote (exit 0). With --yes: spends the quoted amount.
  image/video need job names: they never run every job in the JSON."""
ABORT = threading.Event()  # set when the key is unusable: no further paid call is submitted
LOCK = threading.Lock()  # serialises writes to the ledger


@dataclass
class Item:
    kind: str  # "image" or "video"
    name: str
    job: dict
    model: str  # the id sent to Model Studio
    spec: str  # image size, or "720P 16:9"
    seconds: str  # "-" for images
    unit: str
    cost: float
    dst: Path
    size: str = ""  # images: job size
    request_size: str = ""  # images: size asked from the model ("W*H")
    tier: str = ""  # images: metering tier of the requested size
    resolution: str = ""
    duration: int = 0


class Fatal(Exception):
    """An error that a retry cannot fix (bad path, bad request, unusable result)."""


def die(msg, code=2):
    print(msg, file=sys.stderr)
    sys.exit(code)


def load_jobs(path):
    try:
        jobs = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        die(f"Cannot read jobs file {path}: {e}")
    if not isinstance(jobs, dict):
        die(f"{path}: expected a JSON object mapping name -> job")
    return jobs


def parse_size(text):
    """'2048x1152', '2048X1152' or '2048*1152' -> (2048, 1152)."""
    parts = str(text).lower().replace("*", "x").split("x")
    if len(parts) != 2 or not all(p.isdigit() for p in parts):
        raise ValueError(text)
    return tuple(int(p) for p in parts)


def request_size(w, h):
    """Size asked from Qwen-Image: the job size when the API's area range covers it, else the nearest
    size of the same aspect ratio inside the range (the download is then rescaled to the job size)."""
    lo, hi = QWEN_AREA
    if lo <= w * h <= hi:
        return w, h
    s = math.sqrt((hi if w * h > hi else lo) / (w * h))
    rw, rh = max(1, int(w * s)), max(1, int(h * s))  # rounding down keeps a big image inside the maximum
    while rw * rh < lo:  # and a small one is grown until it reaches the minimum
        rw += 1
    return rw, rh


def tier(w, h):
    return "1k" if w * h <= TIER_2K else "2k"


def host_base():
    """(host, description) of the endpoint --yes would call. Model, endpoint and key must share the region."""
    ws = os.environ.get("DASHSCOPE_WORKSPACE_ID", "").strip()
    if not ws:
        return LEGACY_HOST, f"the legacy international domain (Singapore, {DEFAULT_REGION})"
    region = os.environ.get("DASHSCOPE_REGION", "").strip() or DEFAULT_REGION
    for label, value in (("DASHSCOPE_WORKSPACE_ID", ws), ("DASHSCOPE_REGION", region)):
        if not all(c.isalnum() or c == "-" for c in value):
            die(f"{label} must be letters, digits and hyphens only (the value is not shown)")
    return f"https://{ws}.{region}.maas.aliyuncs.com", f"the workspace domain, region {region}"


def select(kind, jobs, names, outdir, model, resolution):
    """Turn names into Items with the final model, size/resolution and cost. No network."""
    unknown = [n for n in names if n not in jobs]
    if unknown:
        die(f"Not in the jobs file: {', '.join(unknown)} (names must match exactly)")
    items = []
    for name in names:
        job = jobs[name]
        if not isinstance(job, dict) or not job.get("prompt"):
            die(f"{name}: the job must be an object with a 'prompt'")
        k = kind
        if k == "quote":  # --model decides, else the job itself
            if model:
                k = "video" if model in VIDEO_MODELS else "image"
            else:
                k = "video" if job.get("first") or job.get("model") in VIDEO_MODELS else "image"
        if k == "image" and job.get("first"):
            die(f"{name}: the job is a video job (it has 'first'), so it needs a video model; got "
                f"'{model or job.get('model')}'")
        if k == "image":
            asked = model or job.get("model", "qwen-image")
            m = ALIASES.get(asked, asked)
            if m not in IMAGE_MODELS:
                die(f"{name}: image model must be one of {', '.join(IMAGE_MODELS)}, or the family name "
                    f"{', '.join(ALIASES)}; got '{asked}'")
            try:
                w, h = parse_size(job.get("size", "2048x1152"))
            except ValueError:
                die(f"{name}: size must be WxH, for example 2048x1152; got '{job.get('size')}'")
            if not 1 / 8 <= w / h <= 8:
                die(f"{name}: Qwen-Image takes aspect ratios from 1:8 to 8:1; {w}x{h} is not one")
            rw, rh = request_size(w, h)
            t = tier(rw, rh)
            price = PRICES[m][t]
            spec = f"{w}x{h}" + (f" (requested {rw}*{rh})" if (rw, rh) != (w, h) else "")
            items.append(Item("image", name, job, m, spec, "-", f"${price:.4f} / image ({t} tier)", price,
                              outdir / f"{name}.png", size=f"{w}x{h}", request_size=f"{rw}*{rh}", tier=t))
        else:
            asked = model or job.get("model", "wan3.0-video")
            m = ALIASES.get(asked, asked)
            res = str(resolution or job.get("resolution", "720P")).upper()
            try:
                sec = int(job.get("duration", 5))
            except (TypeError, ValueError):
                sec = 0
            if m not in VIDEO_MODELS or res not in PRICES[m]:
                die(f"{name}: video model must be one of {', '.join(VIDEO_MODELS)} and its resolution one of "
                    f"480P, 720P, 1080P; got '{asked}' / '{res}'. Models priced for {res}: "
                    + (", ".join(v for v in VIDEO_MODELS if res in PRICES[v]) or "none"))
            if not 2 <= sec <= 30:
                die(f"{name}: {m} takes 2 to 30 seconds; got {job.get('duration')}")
            if not job.get("first"):
                die(f"{name}: a video job needs 'first' (first-frame png, relative to the repo root)")
            items.append(Item("video", name, job, m, f"{res} {RATIO}", str(sec), f"${PRICES[m][res]:.2f} / second",
                              sec * PRICES[m][res], outdir / f"{name}.mp4", resolution=res, duration=sec))
    return items


def print_options(items):
    """AGENTS.md rule 1: the other models of each quoted kind, as options with their unit price."""
    done = set()
    for it in items:
        t = it.tier or it.resolution
        if (it.kind, t) in done or it.dst.exists():
            continue
        done.add((it.kind, t))
        models = IMAGE_MODELS if it.kind == "image" else VIDEO_MODELS
        others = [f"{m} ${PRICES[m][t]:.4f}" for m in models if m != it.model]
        if not others:
            continue
        unit = "per image" if it.kind == "image" else "per second"
        line = (f"Options for the {it.kind}s ({t} tier): {', '.join(others)} {unit}; quoted {it.model} "
                f"${PRICES[it.model][t]:.4f}. Choose with --model.")
        if it.kind == "video":
            line += " Resolutions: " + ", ".join(f"{r} ${PRICES[it.model][r]:.2f}" for r in PRICES[it.model]
                                                 if r != it.resolution) + " per second (--resolution)."
        print(line)


def print_quote(kind, jobs_path, outdir, items, overrides):
    host, where = host_base()
    print(f"Alibaba Cloud Model Studio (DashScope): {host}, {where}. With DASHSCOPE_WORKSPACE_ID set the "
          f"calls go to https://<id>.<DASHSCOPE_REGION or {DEFAULT_REGION}>.maas.aliyuncs.com instead.")
    print(f"Prices: Singapore list prices checked on {PRICES_CHECKED} on {PRICES_URL}, before any free "
          f"quota; the other regions bill less.")
    if any(it.job.get("model") in ALIASES for it in items):
        print("Note: " + "; ".join(f"'{a}' in the jobs file is sent as {b}" for a, b in ALIASES.items())
              + ".")
    print(f"{'name':<24}{'model':<20}{'size / res':<34}{'sec':>4}  {'unit price':<28}cost")
    total, n = 0.0, 0
    for it in items:
        if it.dst.exists():
            print(f"{it.name:<24}{it.model:<20}{it.spec:<34}{it.seconds:>4}  {'':<28}skipped, {it.dst} exists")
            continue
        total, n = total + it.cost, n + 1
        print(f"{it.name:<24}{it.model:<20}{it.spec:<34}{it.seconds:>4}  {it.unit:<28}${it.cost:.4f}")
    print(f"TOTAL: {n} paid job(s), about ${total:.4f}")
    print(f"Retry cap: {MAX_RETRIES} per job, so at most {MAX_RETRIES + 1} tries; worst case if every try "
          f"is billed: ${total * (MAX_RETRIES + 1):.4f}")
    print_options(items)
    rerun = "image|video" if kind == "quote" else kind
    print(f"Nothing spent. Rerun with `{rerun}` and --yes to spend this amount:")
    print(f"  python3 tools/dashscope.py {rerun} {jobs_path} {outdir} {' '.join(it.name for it in items)}"
          f"{overrides} --yes")


class ApiError(Exception):
    """An HTTP error or an error object from Model Studio. status is the HTTP status (None when the
    server answered with an error object or a task ended FAILED); code and message come from the body."""

    def __init__(self, status, code, message, request_id=None):
        label = code or f"HTTP {status}"
        super().__init__(f"{label}: {message}" + (f" (request id {request_id})" if request_id else ""))
        self.status, self.code, self.message, self.request_id = status, code, message, request_id


class ModelStudio:
    """The two DashScope calls this tool needs: create an asynchronous task, then query it. The key
    lives only in this object's headers; nothing here prints it or sends it to another host."""

    def __init__(self, host, key):
        self.host, self.key = host.rstrip("/"), key
        self.session = requests.Session()

    def create_task(self, path, body):
        """POST with X-DashScope-Async: enable. Returns the JSON answer: {"output": {...}, "request_id"}."""
        return self._json("POST", path, 300, json=body, headers={
            "Content-Type": "application/json", "Authorization": f"Bearer {self.key}",
            "X-DashScope-Async": "enable"})

    def query_task(self, task_id):
        """GET /api/v1/tasks/{task_id}."""
        return self._json("GET", ENDPOINTS["task"].format(task_id), 60,
                          headers={"Authorization": f"Bearer {self.key}"})

    def _json(self, method, path, timeout, **request):
        r = self.session.request(method, self.host + path, timeout=timeout, **request)
        try:
            body = r.json()
        except ValueError:
            body = None
        if isinstance(body, dict):
            if body.get("code"):  # DashScope error object: {"code", "message", "request_id"}
                raise ApiError(r.status_code, str(body["code"]), str(body.get("message")), body.get("request_id"))
            if r.ok and isinstance(body.get("output"), dict):
                return body
        raise ApiError(r.status_code, None, f"HTTP {r.status_code}, no output object in the answer: "
                                             f"{r.text[:160]}", None)


class Reporter:
    """Progress of one job: prints the task id and each new task status with the elapsed time."""

    def __init__(self, name):
        self.name, self.task_id, self.request_id, self.status, self.t0 = name, None, None, None, time.time()

    def submitted(self, task_id, status, request_id=None):
        self.task_id, self.request_id, self.status, self.t0 = task_id, request_id, status, time.time()
        print(f"  {self.name}: task {task_id} submitted, {status}", flush=True)

    def update(self, status, usage=None):
        if status != self.status:
            self.status = status
            note = f", {', '.join(f'{k} {v}' for k, v in usage.items())[:160]}" if isinstance(usage, dict) else ""
            print(f"  {self.name}: {status} ({time.time() - self.t0:.0f}s){note}", flush=True)


def usage_note(usage):
    """What a finished task was metered as, or None."""
    return usage if isinstance(usage, dict) and usage else None


def transient(e):
    """A failure a later request may not have: network trouble, 408, 429, 5xx."""
    if isinstance(e, ApiError):
        return e.status is not None and (e.status in (408, 429) or e.status >= 500)
    return isinstance(e, requests.RequestException)


def retryable(e):
    """Whether another try of the paid call can succeed. A task that ended FAILED cost nothing
    (failed requests are not billed), so it is tried again unless its code says otherwise."""
    if isinstance(e, Fatal):
        return False
    if isinstance(e, ApiError):
        if e.status is None:
            return e.code not in NON_RETRYABLE
        return e.status in (408, 429) or e.status >= 500
    return isinstance(e, requests.RequestException)


def download(url):
    r = requests.get(url, timeout=600)  # a signed result URL: no key goes with it
    r.raise_for_status()
    return r.content


def save(data, dst, size=None):
    """Write via a .part file so a broken file is never mistaken for a finished one.
    Images become plain RGB PNGs at the job size (Qwen-Image may return another size)."""
    if size:
        from PIL import Image
        img = Image.open(io.BytesIO(data))
        if img.mode != "RGB":
            img = img.convert("RGB")
        if img.size != size:
            img = img.resize(size, Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, "PNG", icc_profile=img.info.get("icc_profile"))
        data = buf.getvalue()
    part = dst.with_name(dst.name + ".part")
    part.write_bytes(data)
    part.replace(dst)


def image_url(output):
    """The PNG URL in a Qwen-Image task output: output.choices[].message.content[].image."""
    for choice in output.get("choices") or []:
        for part in (choice.get("message") or {}).get("content") or []:
            if isinstance(part, dict) and part.get("image"):
                return part["image"]
    return None


def poll_result(body):
    """Read one task answer (the creation's or a query's) without touching the network.
    Returns (status, url, code, message): status is output.task_status; url is output.video_url or
    the image URL of a succeeded task, else None; code and message are set when it did not succeed."""
    out = body.get("output") if isinstance(body, dict) else None
    if not isinstance(out, dict):
        return "UNKNOWN", None, "UnexpectedResponse", f"no output object in the answer: {str(body)[:200]}"
    status = str(out.get("task_status") or "UNKNOWN")
    if status == "SUCCEEDED":
        url = out.get("video_url") or image_url(out)
        return status, url, None, None if url else "unexpected result: neither video_url nor an image"
    return status, None, out.get("code"), out.get("message")


def data_uri(path):
    """A first-frame file as the base64 data URI Wan 3.0 takes in input.media[0].url, so nothing is
    uploaded: PNG up to 20 MB, 240 to 8000 pixels a side."""
    from PIL import Image
    if not path.is_file():
        raise Fatal(f"first frame not found: {path}")
    data = path.read_bytes()
    if len(data) > FIRST_FRAME_MAX:
        raise Fatal(f"{path} is {len(data) / 1e6:.1f} MB; a first frame may be at most 20 MB")
    try:
        img = Image.open(io.BytesIO(data))
        fmt, (w, h) = img.format, img.size
    except OSError as e:
        raise Fatal(f"{path} is not a readable image: {e}") from None
    lo, hi = FIRST_FRAME_SIDE
    if not (lo <= w <= hi and lo <= h <= hi):
        raise Fatal(f"{path} is {w}x{h}; each side must be {lo} to {hi} pixels")
    return f"data:{Image.MIME.get(fmt, 'image/png')};base64,{base64.b64encode(data).decode('ascii')}"


def image_body(it):
    """The Qwen-Image text-to-image task: the prompt as one text message, one PNG, no watermark."""
    return {"model": it.model,
            "input": {"messages": [{"role": "user", "content": [{"text": it.job["prompt"]}]}]},
            "parameters": {"size": it.request_size, "n": 1, "prompt_extend": True, "watermark": False}}


def video_body(it, first_uri):
    """The Wan 3.0 image-to-video task: the first frame inline, no generated audio, no watermark."""
    return {"model": it.model,
            "input": {"prompt": it.job["prompt"], "media": [{"type": "first_frame", "url": first_uri}]},
            "parameters": {"resolution": it.resolution, "ratio": RATIO, "duration": it.duration,
                           "audio": False, "prompt_extend": True, "watermark": False}}


def run_task(api, it, rep, body):
    """Create one paid task and poll it every POLL_SECONDS until it ends. Returns (output, usage).
    A submitted task is never submitted again: if polling breaks, the error names the task id."""
    ans = api.create_task(ENDPOINTS[it.kind], body)
    out = ans.get("output")
    if not isinstance(out, dict) or not out.get("task_id"):
        status, _, code, message = poll_result(ans)
        raise ApiError(None, code or status, message or f"no task_id in the answer: {str(ans)[:200]}",
                       ans.get("request_id") if isinstance(ans, dict) else None)
    task_id = out["task_id"]
    rep.submitted(task_id, out.get("task_status"), ans.get("request_id"))
    misses = 0
    while True:
        status, _, code, message = poll_result(ans)
        if status == "SUCCEEDED":
            return ans["output"], ans.get("usage")
        if status not in ("PENDING", "RUNNING"):
            raise ApiError(None, code or status, message or f"task {task_id} ended as {status}",
                           ans.get("request_id"))
        if time.time() - rep.t0 > POLL_TIMEOUT:
            raise Fatal(f"task {task_id} is still {status} after {POLL_TIMEOUT} s and was left alone; "
                        f"if it finishes it is billed (results are kept 24 h)")
        time.sleep(POLL_SECONDS)
        try:
            ans = api.query_task(task_id)
            misses = 0
        except (requests.RequestException, ApiError) as e:  # the task itself is not affected: ask again
            misses += 1
            if not transient(e) or misses >= POLL_RETRIES:
                raise Fatal(f"task {task_id} ({status}): {misses} failed {type(e).__name__}: {str(e)[:120]}; "
                            f"it was left alone and may still finish and be billed") from None
            print(f"     {it.name}: query {misses} failed ({type(e).__name__}); asking again in "
                  f"{POLL_SECONDS}s", flush=True)
            continue
        rep.update(poll_result(ans)[0], usage_note(ans.get("usage")))


def run_image(api, it, rep):
    """One paid Qwen-Image call. Returns (URL of the generated PNG, usage)."""
    out, usage = run_task(api, it, rep, image_body(it))
    url = image_url(out)
    if not url:
        raise Fatal(f"unexpected result: {str(out)[:200]}")
    return url, usage


def run_video(api, it, rep):
    """One paid Wan 3.0 call, the first frame sent inline. Returns (video URL, usage)."""
    out, usage = run_task(api, it, rep, video_body(it, data_uri(Path(it.job["first"]))))
    if not out.get("video_url"):
        raise Fatal(f"unexpected result: {str(out)[:200]}")
    return out["video_url"], usage


def log(it, status, rep=None, error=None, usage=None):
    """One JSON line per paid call in tools/ledger.jsonl. Never the key."""
    entry = {"ts": datetime.now().astimezone().isoformat(timespec="seconds"), "provider": "dashscope",
             "kind": it.kind, "name": it.name, "model": it.model, "resolution": it.resolution or it.size,
             "est_cost_usd": round(it.cost, 4), "status": status}
    for key, value in (("task_id", rep.task_id if rep else None), ("request_id", rep.request_id if rep else None),
                       ("usage", usage_note(usage)), ("error", error)):
        if value:
            entry[key] = value
    with LOCK, LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def attempt(api, fn, it):
    """Run one job with up to MAX_RETRIES retries. Returns one report line."""
    if ABORT.is_set():
        return f"SKIP {it.name}: not started, an earlier job found no usable DASHSCOPE_API_KEY"
    rep, err, url = Reporter(it.name), "", None
    target = tuple(map(int, it.size.split("x"))) if it.size else None
    for n in range(1, MAX_RETRIES + 2):
        t0 = time.time()
        try:
            if url is None:  # the paid call; once it has succeeded only the free download is repeated
                if ABORT.is_set():
                    return f"SKIP {it.name}: not started, an earlier job found no usable DASHSCOPE_API_KEY"
                url, usage = fn(api, it, rep)
                log(it, "ok", rep, usage=usage)
            save(download(url), it.dst, size=target)
            return f"OK   {it.name} -> {it.dst} ({time.time() - t0:.0f}s, about ${it.cost:.4f})"
        except Exception as e:  # network, API, download: retry a few times, then give up
            err = f"{type(e).__name__}: {str(e)[:200]}"
            if url is None:
                log(it, "error", rep, err)
                if isinstance(e, ApiError) and (e.status == 401 or e.code in KEY_CODES):
                    ABORT.set()
                    return (f"FAIL {it.name}: DASHSCOPE_API_KEY is missing or not valid. Export it "
                            f"(see .env.example) and rerun.")
                if not retryable(e):
                    break  # a retry cannot fix a bad request
        if n <= MAX_RETRIES:
            print(f"     {it.name}: try {n} failed ({err}); retrying in {10 * n}s", flush=True)
            time.sleep(10 * n)
    tail = f" Generated and paid, but not saved. Download it by hand: {url}" if url else ""
    if not url and rep.task_id and rep.status in ("PENDING", "RUNNING", "SUCCEEDED"):
        tail = (f" Task {rep.task_id} was left before it ended: if it finishes it is billed. Get the result "
                f"by hand within 24 h: GET {api.host}{ENDPOINTS['task'].format(rep.task_id)}")
    return f"FAIL {it.name}: {err}{tail}"


def api_key():
    """DASHSCOPE_API_KEY from the environment. Its value is never printed, not even when it is rejected."""
    key = os.environ.get("DASHSCOPE_API_KEY", "").strip()
    if not key:
        die("DASHSCOPE_API_KEY is not set. Export it (see .env.example) and rerun; nothing was spent.", 1)
    if " " in key or not key.isascii() or not key.isprintable():
        die("DASHSCOPE_API_KEY holds a space or a character outside printable ASCII; enter it again "
            "(the value is not shown); nothing was spent.", 1)
    return key


def run_paid(kind, outdir, items):
    host, _ = host_base()
    api = ModelStudio(host, api_key())
    todo = [it for it in items if not it.dst.exists()]
    total = sum(it.cost for it in todo)
    print(f"--yes received: {len(todo)} paid job(s), about ${total:.4f} (at most "
          f"${total * (MAX_RETRIES + 1):.4f} if every retry is billed). Each call goes to {LEDGER}.")
    outdir.mkdir(parents=True, exist_ok=True)
    fn = run_image if kind == "image" else run_video
    failed = 0
    with ThreadPoolExecutor(max_workers=6 if kind == "image" else 2) as ex:
        for line in ex.map(lambda it: attempt(api, fn, it), todo):
            print(line, flush=True)
            failed += not line.startswith("OK")
    print(f"Done: {len(todo) - failed} ok, {failed} failed or skipped.")
    return 1 if failed else 0


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="tools/dashscope.py",
        description="Alibaba Cloud Model Studio (Qwen-Image stills, Wan 3.0 clips) behind a free quote: "
                    f"nothing is spent without --yes. Retry cap {MAX_RETRIES} per job.")
    p.add_argument("kind", choices=["quote", "image", "video"])
    p.add_argument("jobs", help="jobs JSON file")
    p.add_argument("outdir", help="output directory, e.g. plates or gen/video")
    p.add_argument("names", nargs="*", help="job names (required for image/video; quote uses every job when omitted)")
    p.add_argument("--yes", action="store_true", help="spend the quoted amount (image/video only)")
    p.add_argument("--model", help="override the model of every named job")
    p.add_argument("--resolution", choices=[r + c for r in ("480", "720", "1080") for c in ("p", "P")],
                   help="override the resolution of every named video job (480p, 720p or 1080p)")
    a = p.parse_args(argv)
    if a.kind != "quote" and not a.names:
        print(USAGE, file=sys.stderr)
        die("Error: no job names given. image/video never run every job in the JSON; name the jobs to pay for.")
    if a.kind == "image" and a.resolution:
        die("--resolution applies to video jobs only")
    jobs = load_jobs(a.jobs)
    names = list(dict.fromkeys(a.names)) or list(jobs)
    if not names:
        die(f"{a.jobs} has no jobs")
    items = select(a.kind, jobs, names, Path(a.outdir), a.model, a.resolution and a.resolution.upper())
    if a.kind == "quote" and not a.names:
        print(f"No names given: quoting all {len(items)} job(s) in {a.jobs}. This is free.")
    overrides = (f" --model {a.model}" if a.model else "") + (f" --resolution {a.resolution}" if a.resolution else "")
    print_quote(a.kind, a.jobs, a.outdir, items, overrides)
    if a.kind == "quote" or not a.yes:
        return 0
    return run_paid(a.kind, Path(a.outdir), items)


if __name__ == "__main__":
    sys.exit(main())
