# Adapted from github.com/zahT3/china (china-v5-claude/v5b.py, v7.py, v9.py, v98.py, render.py), MIT License, Copyright (c) 2026 zahT3.
# Changes for "Srbija": the reference's V5b..V9.15 renderers (framing, stills, code shots, clips, frame sequences, the title
# shade, finish, contact sheets, first frames, the ffmpeg pipe, the timeline) in one engine that dispatches on the cut
# table's `kind`; grade from grade.py, title and credit from titles.py, code animation from render_fx.py.
"""Srbija renderer: every shot of a cut table through one chain. 1920x1080, 24 fps, hard cuts.
    .venv/bin/python engine/render.py --cut cut_r1 --name r1           # out/r1-silent.mp4 + out/timeline-r1.json
    .venv/bin/python engine/render.py --cut cut_r1 --sheet 9 27 44 ... # study/cut_r1-sheet.jpg: 480 px tiles, 4 per row, 50.5 % tick
    .venv/bin/python engine/render.py --cut cut_r1 --frames 328 341    # out/cut_r1-silent-328-341.mp4 (frames A..B inclusive)
    .venv/bin/python engine/render.py --cut cut_r1 --first zezelj tesla   # gen/first/<clip>.png, the arc-locked first frame for Seedance
    --name defaults to the cut module; --first with no names does every video shot. On macOS, prefix
    DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib if a library fails to load.
Frame order: framed plate -> grade -> fx -> title (with its shade) -> place label -> credit -> finish.
kind 'still'   plate, framed by its arc (dc, xv, sag, smax; flip, dof), then the camera: zoom (start -> end over the shot)
               about `at`, where `pivot` sits, the drift, the punch.   'code'  the same, then render_fx.apply_fx(fx, t = local / frames).
     'video'   gen/video/<clip>.mp4 from frame `inp`, stepped `rate` (a whole number >= 1, default 1: the take played faster), last frame held: vz, vpush, drift, punch.
     'frames'  PNGs in `src` from `first`, moved `dy`; graded unless the shot says graded=True (tools/retime.py writes them graded).
As a module: load('cut_r1') first. frame(k) -> RGB uint8. screen_arc(shot) -> (c, t, s) in screen px, y = c + t*u + s*u^2 with u in
[-1, 1] across the 1920 width (titles.py bends the words along it), or None."""
import sys as _sys
from pathlib import Path as _Path
_ROOT = _Path(__file__).resolve().parents[1]
for _p in (str(_ROOT), str(_ROOT / 'engine'), str(_ROOT / 'cuts')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import sys
sys.dont_write_bytecode = True
import argparse, importlib, json, subprocess
from functools import lru_cache
from pathlib import Path
import numpy as np, cv2 as cv
cv.setNumThreads(6)
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import lock, grade, titles, fireworks

W, H, FPS = 1920, 1080, 24
CY = lock.LINE*H                                   # every shot's crest sits on this line
XS = np.arange(W, dtype=np.float32); YS = np.arange(H, dtype=np.float32)
LUMA = np.array([.2126, .7152, .0722], np.float32)
XR = ((XS-W/2)/(W/2))**2*.55; YR = ((YS-H/2)/(H/2))**2*.45
VIG = (1-.15*(XR[None, :]+YR[:, None])**1.15).astype(np.float32)[..., None]   # the vignette, v5b.finish
VIB, DEEP = .55, 5.0                               # v9's defaults for a shot's `vib` / `deep`
CUT, ROWS, LOCK = None, [], {}
_fx = None


def load(cut_name):
    """Import the cut table and lock.json, and drop every cache: the rows have changed."""
    global CUT, ROWS, LOCK
    try: CUT = importlib.import_module(cut_name)
    except ImportError as e: raise SystemExit(f'cannot import the cut module {cut_name!r}: {e}')
    ROWS = CUT.schedule()
    titles.GAIN_OF_SHOT = screen_gain
    LOCK = json.loads((ROOT/'lock.json').read_text()) if (ROOT/'lock.json').exists() else {}
    drop_caches()


# ---------- plates and their arcs
def path(name):
    """lock.py's rule: a name with a '/' is a path from the repo root without extension, a bare one lives in plates/."""
    return ROOT/(name+'.png') if '/' in name else ROOT/'plates'/f'{name}.png'

@lru_cache(maxsize=6)
def plate(name):
    im = cv.imread(str(path(name)), cv.IMREAD_COLOR)
    if im is None: raise SystemExit(f'cannot read {path(name)}')
    return cv.cvtColor(im, cv.COLOR_BGR2RGB).astype(np.float32)/255

def locked(name):
    if name not in LOCK: raise SystemExit(f'lock.json has no entry for {name!r}: run  python3 engine/lock.py {name}')
    return LOCK[name]

def arc_of(sh):
    """The shot's plate arc with the crest offset `dc` applied, and the plate's size."""
    e = locked(sh['plate']); a = dict(e['arc']); a['c'] += sh.get('dc', 0.)
    return a, e['size']

def plate_arc(M, a, pw, ph):
    """y(x) on screen of the plate's arc y = c + t*u + s*u^2 (fractions of the plate height) under the affine M."""
    s = M[0, 0]; ox, oy = M[:, 2]
    def arc(X):
        u = ((np.asarray(X, np.float32)-ox)/s/pw)*2-1
        return s*ph*(a['c']+a['t']*u+a['s']*u*u)+oy
    return arc

def framing(sh):
    """Affine plate->screen that puts the plate's crest on the shared line, and the screen arc y(x) (v5b.framing)."""
    a, (pw, ph) = arc_of(sh); xv, yv = lock.vertex(a)
    k = a['s']*ph/(pw/2)**2                                           # the arc's curvature, plate px^-1
    X0, Y0 = sh.get('xv', .5)*W, CY; px, py = xv*pw, yv*ph             # the crest on screen, the crest on the plate
    cover = max(X0/max(px,1), (W-X0)/max(pw-px,1), Y0/max(py,1), (H-Y0)/max(ph-py,1))*1.004    # smallest scale that still covers the frame, a hair of margin (vertex on an edge: no division by zero)
    s_sag = k*W*W/(4*sh.get('sag', .15)*H) if k > 1e-9 else cover      # the scale at which the arc sags `sag` of H at the frame edges
    s = max(cover, min(s_sag, sh.get('smax', 1.4)))
    off = (X0-s*px, Y0-s*py)
    M = np.float32([[s, 0, off[0]], [0, s, off[1]]])
    return M, plate_arc(M, a, pw, ph), dict(scale=float(s), cover=float(cover), sag=float(k*W*W/(4*s*H)))


# ---------- the camera on a picture that already covers the frame (render.py's picture path)
def camera(sh, t, j, rect, anchor, zoom):
    """Extra zoom and shift at shot progress t. rect = (x0, y0, x1, y1) of the picture on screen before the camera; anchor = the
    point that stays put. The drift is centred on the shot so the pivot passes through `at` mid-shot, and the base zoom is the
    smallest that keeps the frame covered at both ends of it; punch = extra scale on the first frames."""
    x0, y0, x1, y1 = rect; ax, ay = anchor
    dx, dy = sh.get('drift', (0, 0))
    need = 0
    for ex, ey in ((-dx/2, -dy/2), (dx/2, dy/2)):
        need = max(need, (ax+ex)/(ax-x0), (W-ax-ex)/(x1-ax), (ay+ey)/(ay-y0), (H-ay-ey)/(y1-ay))
    return max(1., need)*zoom*(1+sh.get('punch', 0)*np.exp(-j/1.2)), (dx*(t-.5), dy*(t-.5))

def compose(M, z, d, anchor):
    """The picture of the affine M, scaled by z about the screen point `anchor`, then shifted by d px."""
    ax, ay = anchor; out = M.copy()
    out[:, :2] *= z; out[:, 2] = out[:, 2]*z+np.float32([ax*(1-z)+d[0], ay*(1-z)+d[1]])
    return out

def anchor(sh): return (sh.get('at', (.5, lock.LINE))[0]*W, sh.get('at', (.5, lock.LINE))[1]*H)

def still_matrix(sh, t, j, first=False):
    """v5b.framing, then the camera about `at`. first=True is the shot's first frame for --first: zoom start, no drift, no punch."""
    M, arc, info = framing(sh); z0, z1 = sh.get('zoom', (1, 1))
    A = anchor(sh)
    if first: return compose(M, z0, (0, 0), A), arc, info
    s = info['scale']; pw, ph = locked(sh['plate'])['size']
    rect = (M[0, 2], M[1, 2], M[0, 2]+s*pw, M[1, 2]+s*ph)              # the framed plate on screen
    z, d = camera(sh, t, j, rect, A, z0+(z1-z0)*t*t*(3-2*t))          # the push eases in and out: no jump at the cut
    return compose(M, z, d, A), arc, info

@lru_cache(maxsize=2)
def still_base(i, Mb):
    """The shot's plate through the affine M (bytes): warped, flipped, graded, dof blurring what lies above the arc (v5b.base)."""
    sh = ROWS[i]; M = np.frombuffer(Mb, np.float32).reshape(2, 3)
    # v6.base: a plate that shrinks gets INTER_AREA -- which warpAffine reads as INTER_LINEAR
    img = cv.warpAffine(plate(sh['plate']), M, (W, H), flags=cv.INTER_AREA if M[0, 0] < 1 else cv.INTER_CUBIC, borderMode=cv.BORDER_REFLECT)
    if sh.get('flip'): img = img[:, ::-1].copy()
    img = grade.grade(img)
    if sh.get('dof'):
        a, (pw, ph) = arc_of(sh); yl = plate_arc(M, a, pw, ph)(XS)
        if sh.get('flip'): yl = yl[::-1]
        d = np.clip((yl[None, :]-YS[:, None]-14)/380, 0, 1)**.8         # sharp from the arc down, blurred up into the sky
        img = img+(cv.GaussianBlur(img, (0, 0), sh['dof'])-img)*d[..., None]
    return img


# ---------- generated clips and frame sequences
@lru_cache(maxsize=1)
def clip(name):
    """Every frame of gen/video/<name>.mp4 (BGR uint8), held for the shot and dropped at the cut."""
    cap = cv.VideoCapture(str(ROOT/'gen'/'video'/f'{name}.mp4')); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    cap.release()
    if not fr: raise SystemExit(f'cannot read gen/video/{name}.mp4')
    return fr

def video_matrix(sh, t, j):
    """First frame -> screen for a clip shot: `vz` about its anchor, then the camera about the crest (vpush, zoom, drift, punch)."""
    z = sh.get('vz') or {}; sv = z.get('s', 1.); vx, vy = z.get('ax', .5)*W, z.get('ay', .5)*H
    M0 = np.float32([[sv, 0, vx*(1-sv)], [0, sv, vy*(1-sv)]])           # v8.fx_video: s >= 1 keeps the frame covered
    zoom, d = camera(sh, t, j, (M0[0, 2], M0[1, 2], M0[0, 2]+sv*W, M0[1, 2]+sv*H), (W/2, CY), 1+sh.get('vpush', 0)*t*t)
    # Compensate measured vertical motion in the clip before the camera push.
    d = (d[0], d[1] + j * sh.get('follow_y', 0) * sv * zoom)
    return compose(M0, zoom * sh.get('margin_scale', 1.), d, (W/2, CY))

@lru_cache(maxsize=1)
def wide_background(name, matrix):
    """Full plate behind a tighter video. Stretch only the empty upper wall above the glass."""
    M = np.frombuffer(matrix, np.float32).reshape(2, 3)
    x = (XS - M[0, 2]) / M[0, 0]
    y = (YS - M[1, 2]) / M[1, 1]
    y -= y[0] * np.maximum(1 - YS / 430, 0)**2
    return grade.grade(cv.remap(plate(name), *np.meshgrid(x, y), cv.INTER_CUBIC,
                               borderMode=cv.BORDER_REFLECT), soften=False)

def wide_video(sh, img, M):
    """Use the original margins and foot of the glass. Feather out the clip before its crop."""
    name = sh['plate'].split('/')[-1]
    P = framing(sh)[0]
    P[1, 2] += (locked(sh['plate'])['size'][1] - locked(name)['size'][1]) * P[1, 1]
    B = compose(P, M[0, 0], M[:, 2], (0., 0.))
    bg = wide_background(name, B.tobytes())
    x = (XS - M[0, 2]) / M[0, 0]
    y = (YS - M[1, 2]) / M[1, 1]
    alpha = (np.clip(np.minimum(x, W - x) / 100, 0, 1)[None, :] *
             np.clip(np.minimum(y - 340, H - 90 - y) / 100, 0, 1)[:, None])
    return bg + (img - bg) * alpha[..., None]

def frames_matrix(sh, t):
    """Frame -> screen for a frames shot: vpush about the crest, dy -> dy_end over the shot (follows a crest that drifts)."""
    s = 1+sh.get('vpush', 0)*t*t; dy = sh.get('dy', 0)+(sh.get('dy_end', sh.get('dy', 0))-sh.get('dy', 0))*t
    return np.float32([[s, 0, W/2*(1-s)], [0, s, CY*(1-s)+dy]])

def video_picture(sh, j, t):
    """Clip frame inp+round(j*rate) (`rate`: a whole number >= 1, default 1 -- the take played faster; the last one held if the
    clip runs short), graded, scaled `vz` about its anchor, then the camera about the crest."""
    rate = sh.get('rate', 1)
    try: r = None if isinstance(rate, str) else float(rate)                # a string is not a whole number in the table's sense: '2' exits like every other bad value
    except (TypeError, ValueError): r = None
    if r is None or r % 1 or r < 1: raise SystemExit(f"shot {sh['shot']}: rate must be a whole number >= 1, got {rate!r}")
    fr = clip(sh['clip'])
    if r > 1 and (sh.get('inp') or 0)+round((sh['frames']-1)*r) > len(fr)-1:   # at rate 1 today's silent hold stays
        _warn(f"shot {sh['shot']}: rate {rate} runs past the clip's last frame; the last frame is held")
    img = cv.cvtColor(fr[min((sh.get('inp') or 0)+round(j*r), len(fr)-1)], cv.COLOR_BGR2RGB).astype(np.float32)/255
    if img.shape[:2] != (H, W): img = cv.resize(img, (W, H), interpolation=cv.INTER_LANCZOS4)
    if 'gamma' in sh:
        img = np.maximum(img, 0) ** sh['gamma']
    img = grade.grade(img, soften=False)
    M = video_matrix(sh, t, j)
    if not np.array_equal(M, np.float32([[1, 0, 0], [0, 1, 0]])):
        img = cv.warpAffine(img, M, (W, H), flags=cv.INTER_LANCZOS4, borderMode=cv.BORDER_REFLECT)
    if sh.get('margin_scale', 1.) < 1:
        img = wide_video(sh, img, M)
    return img

@lru_cache(maxsize=2)
def sequence(src):
    """The PNGs of a frame sequence, sorted."""
    fs = sorted(p for p in (ROOT/src).iterdir() if p.suffix.lower() == '.png')
    if not fs: raise SystemExit(f'no PNGs in {src}')
    return fs

def frames_picture(sh, j, t):
    """PNG `first + j` of the sequence (the last one held), moved `dy` px so its crest sits on the line (v8.fx_frames), with
    v98's vpush about the crest; graded unless the sequence already is (tools/retime.py)."""
    fs = sequence(sh['src'])
    im = cv.imread(str(fs[min((sh.get('first') or 0)+j, len(fs)-1)]), cv.IMREAD_UNCHANGED)
    img = cv.cvtColor(np.ascontiguousarray(im[..., :3]), cv.COLOR_BGR2RGB).astype(np.float32)/(65535 if im.dtype == np.uint16 else 255)
    if img.shape[:2] != (H, W): img = cv.resize(img, (W, H), interpolation=cv.INTER_LANCZOS4)
    if not sh.get('graded'): img = grade.grade(img, soften=False)
    if sh.get('sharpen'): img = unsharp(img, sh.get('sharpen', .35) if isinstance(sh.get('sharpen'), float) else .35)
    M = frames_matrix(sh, t)
    if not np.array_equal(M, np.float32([[1, 0, 0], [0, 1, 0]])):
        img = cv.warpAffine(img, M, (W, H), flags=cv.INTER_CUBIC, borderMode=cv.BORDER_REFLECT)
    return img


# ---------- between the grade and the title
def unsharp(img, amount=.35, sigma=1.1):
    """Mild high-frequency boost for pictures enlarged by the framing (RGB float32 0..1); the reference did the same above 1.25x."""
    return np.clip(img + amount*(img - cv.GaussianBlur(img, (0, 0), sigma)), 0, 1)

def code_fx(img, name, t, amount=1.0):
    """render_fx.apply_fx on the uint8 BGR frame, blended at `amount` (shot key fx_amount, default 1). Imported on first use;
    a missing module costs one warning and no effects."""
    global _fx
    if _fx is False: return img
    if _fx is None:
        try: _fx = importlib.import_module('render_fx')
        except ImportError:
            _fx = False; print('warning: render_fx.py is not importable; code shots render without their effects', flush=True); return img
    out = img
    for name_ in name.split(','):                      # several effects on one shot: 'mist,sky'
        name_ = name_.strip()
        if not name_: continue
        out = _fx.apply_fx(out, name_, t)
        out = out if amount >= 1 else cv.addWeighted(out, amount, img if len(name.split(',')) == 1 else out, 1-amount, 0)
    return out

def chroma(img, sh):
    """v9.with_chroma on the BGR picture, for the shots that set `chroma`, `vib` or `deep`: chroma scales Lab chroma; vib is
    vibrance, lifting muted colours more than saturated ones; deep darkens saturated areas a little so strong colours read deep
    rather than pastel."""
    c = sh.get('chroma', 1.); v = sh.get('vib', VIB); d = sh.get('deep', DEEP)
    if c == 1 and not v: return img
    lab = cv.cvtColor(np.ascontiguousarray(img, np.float32), cv.COLOR_BGR2Lab); C = np.hypot(lab[..., 1], lab[..., 2])
    gain = c*(1+v*np.clip(1-C/95, 0, 1)); lab[..., 1] *= gain; lab[..., 2] *= gain; C2 = C*gain
    if v and d: lab[..., 0] -= d*np.clip(C2/60, 0, 1)*np.clip((lab[..., 0]-15)/40, 0, 1)
    return np.clip(cv.cvtColor(lab, cv.COLOR_Lab2BGR), 0, 1)

SHADE_GAIN = 1.1   # was 1.6: a strong halo under the word reads as a sticker shadow

def shade(img, k, sh):
    """v5b.title's shade: the plate is darkened softly under the word before the ink goes on (`shade` = strength). The word's
    coverage here is titles.draw_titles on black, so the shade sits exactly under the bent word."""
    cov = titles.draw_titles(np.zeros((H, W, 3), np.uint8), k, CUT, screen_arc).max(axis=2)
    if not cov.any(): return img
    pad = 60; m = np.zeros((H+2*pad, W+2*pad), np.float32); m[pad:-pad, pad:-pad] = cov*(1/255.)
    m = np.clip(cv.GaussianBlur(cv.dilate(m, np.ones((15, 15), np.uint8)), (0, 0), 16)*SHADE_GAIN, 0, 1)*sh['shade']
    return img*(1-m[pad:-pad, pad:-pad, None])


# ---------- the film's last step (v5b.finish)
def finish(img, k):
    """The print (grade.print_), a warm bloom on the highlights, the vignette, fine grain seeded by the frame."""
    img = grade.print_(img)
    lum = img@LUMA; hi = np.clip((lum-.78)/.22, 0, 1)[..., None]*img
    img = img+cv.GaussianBlur(hi, (0, 0), 18)*np.float32([1, .6, .4])*.2
    img = img*VIG
    g = cv.GaussianBlur(np.random.default_rng(k).standard_normal((H, W), dtype=np.float32), (0, 0), .7)
    lum = img@LUMA
    return np.clip(img+(g*(.030*(.3+1.6*lum*(1-lum))))[..., None], 0, 1)

def _tj(sh, k):
    j = k - sh['start']; return j / max(1, sh['frames'] - 1), j

def shot_matrix(sh, k):
    """The affine the shot's picture gets at frame k (plate or first frame -> screen): the same one picture() warps by."""
    t, j = _tj(sh, k)
    if sh['kind'] in ('still', 'code'): return still_matrix(sh, t, j)[0]
    if sh['kind'] == 'video': return video_matrix(sh, t, j)
    if sh['kind'] == 'frames': return frames_matrix(sh, t)
    raise SystemExit(f"shot {sh['shot']}: unknown kind {sh['kind']!r}")

def arc_through(M, arc):
    """(c, t, s) in px through the affine M (a uniform scale and a shift): where the picture carries its arc on the screen."""
    a = float(M[0, 0]); tx, ty = float(M[0, 2]), float(M[1, 2]); c, t, s = arc
    if abs(M[0, 1]) > 1e-6 or abs(M[1, 0]) > 1e-6 or abs(M[1, 1]-a) > 1e-6: raise ValueError('arc_through: a uniform scale and a shift only')
    e = 2*tx/W + a - 1                                                   # u' = a*u + e: the screen's u of the picture's u
    return a*c - t*e + s*e*e/a + ty, t - 2*s*e/a, s/a

def screen_arc(sh, k=None):
    """(c, t, s) of the shot's arc in screen px at frame k, y = c + t*u + s*u^2 with u in [-1, 1] across the 1920 width, or None.
    Still / code shots: the plate's arc. Video / frames shots: the lock entry of the first frame they were generated from
    (`first` without extension). Both through the affine the picture gets at frame k (zoom, drift, punch, vpush, dy -> dy_end),
    so the word rides with the picture instead of staying on the shot's first frame; k=None is the first frame."""
    if k is None: k = sh['start']
    t, j = _tj(sh, k)
    if sh.get('plate') and (sh['kind'] in ('still', 'code') or (sh['kind'] == 'video' and not (ROOT/'gen'/'video'/f"{sh.get('clip')}.mp4").exists())):
        a, (pw, ph) = arc_of(sh)
        yl = plate_arc(still_matrix(sh, t, j)[0], a, pw, ph)(np.float32([0, W/2, W]))   # y at u = -1, 0, 1
        y0, y1, y2 = (float(yl[2]), float(yl[1]), float(yl[0])) if sh.get('flip') else (float(yl[0]), float(yl[1]), float(yl[2]))   # a mirrored picture mirrors its arc
        return y1, (y2-y0)/2, (y0+y2)/2-y1
    name = sh.get('clip') or (str(sh['src']).rsplit('/', 1)[-1] if sh.get('src') else None)   # a frames shot names its sequence in src
    f = sh.get('first') if sh['kind'] == 'video' else ('gen/first/'+name if name else None)   # a frames shot's `first` is its index in the sequence
    if isinstance(f, str) and (f.rsplit('.', 1)[0] in LOCK or (sh['kind'] == 'video' and not sh.get('plate'))):
        a = LOCK[f.rsplit('.', 1)[0]]['arc']
        # The source edge moves opposite the compensating camera translation.
        source_c = a['c'] * H - j * sh.get('follow_y', 0)
        return arc_through(shot_matrix(sh, k), (source_c, a['t']*H, a['s']*H))
    return None

def screen_gain(sh, k=None):
    """The picture's scale at frame k over its scale at the shot's first frame: the word grows with the camera, as the reference's."""
    if k is None: k = sh['start']
    return float(shot_matrix(sh, k)[0, 0] / shot_matrix(sh, sh['start'])[0, 0])


# ---------- frames
def shot_of(k):
    for i, r in enumerate(ROWS):
        if r['start'] <= k < r['end']: return i
    raise SystemExit(f'frame {k} is outside the cut ({ROWS[0]["start"]}..{ROWS[-1]["end"]-1})')

_WARNED = set()
NOFX = False   # --nofx: the bare framed picture (no effects, shade, titles or credit) for analysis/arccheck.py
def _warn(msg):
    if msg not in _WARNED: _WARNED.add(msg); print('note:', msg, flush=True)

def picture(i, j, t):
    """The shot's picture at local frame j: RGB float32 0..1, framed and graded, before any effect."""
    sh = ROWS[i]
    if sh['kind'] in ('still', 'code'):
        img = still_base(i, still_matrix(sh, t, j)[0].tobytes())
        return unsharp(img, .3) if framing(sh)[2]['scale'] > 1.25 and sh.get('sharpen', True) is not False else img
    if sh['kind'] == 'video':
        if not (ROOT/'gen'/'video'/f"{sh['clip']}.mp4").exists() and sh.get('plate'):   # preview before the clip exists
            _warn(f"shot {sh['shot']}: gen/video/{sh['clip']}.mp4 missing, its plate is shown framed as a still")
            return still_base(i, still_matrix(sh, t, j)[0].tobytes())
        return video_picture(sh, j, t)
    if sh['kind'] == 'frames': return frames_picture(sh, j, t)
    raise SystemExit(f"shot {sh['shot']}: unknown kind {sh['kind']!r}")

def frame(k, with_titles=True):
    """One finished frame of the film, RGB uint8: framed plate -> grade -> fx -> title (with its shade) -> place label -> credit -> finish."""
    i = shot_of(k); sh = ROWS[i]; j = k-sh['start']; t = j/max(1, sh['frames']-1)
    img = cv.cvtColor(grade.to8(picture(i, j, t)), cv.COLOR_RGB2BGR)     # uint8 BGR from here to the credit
    if sh['kind'] == 'code' and not NOFX: img = code_fx(img, sh['fx'], j/sh['frames'], sh.get('fx_amount', 1.0))
    if not NOFX and (sh.get('shade') or any(x in sh for x in ('chroma', 'vib', 'deep'))):
        f = chroma(img.astype(np.float32)*(1/255), sh)
        if sh.get('shade'): f = shade(f, k, sh)
        img = grade.to8(f)
    if sh.get('fireworks') and not NOFX: img = fireworks.apply(img, k, sh)   # dusk and fireworks, behind the words
    if with_titles and not NOFX:
        img = titles.draw_titles(img, k, CUT, screen_arc)
        img = titles.draw_side(img, k, CUT, screen_arc)                    # the cut's optional second word (the year)
        img = titles.draw_place(img, k, sh)                                # the place label, before the credit
        img = titles.draw_credit(img, k, CUT)
    return grade.to8(finish(cv.cvtColor(img, cv.COLOR_BGR2RGB).astype(np.float32)*(1/255), k))

def drop_caches():
    """Every plate, clip, sequence and framed base is cached for good; over a whole film that is GBs (v98 dropped them for the
    same reason). Called at every cut, so only one shot's material is held."""
    for f in (plate, clip, sequence, still_base, wide_background): f.cache_clear()


# ---------- outputs
def encode(out, ks):
    """Pipe the finished frames to ffmpeg (v98's command); one line per shot, caches dropped at every cut.
    ffmpeg 9 takes the colour tags from the frames, not from the -color_* options, so setparams repeats them: without it the
    file carries the bt709 matrix in its VUI but no colr atom."""
    (ROOT/'out').mkdir(exist_ok=True)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-nostdin', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-framerate', str(FPS), '-i', 'pipe:0', '-an',
           '-vf', 'scale=out_color_matrix=bt709:out_range=tv,setsar=1,setparams=color_primaries=bt709:color_trc=bt709', '-c:v', 'libx264', '-crf', '14',
           '-preset', 'slow', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
           '-movflags', '+faststart', str(out)]
    if getattr(CUT, 'OUTPUT_SIZE', None) == (1280, 720):
        vf = cmd.index('-vf') + 1
        cmd[vf] = cmd[vf].replace('scale=', 'scale=1280:720:flags=lanczos:')
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE); prev = None
    try:
        for k in ks:
            i = shot_of(k)
            if i != prev:
                drop_caches(); r = ROWS[i]; prev = i                   # one shot's material in memory at a time
                print(f"{k:4d}  shot {r['shot']:2d}  {r['kind']:6s} {r.get('plate') or r.get('clip') or r.get('src')}", flush=True)
            p.stdin.write(frame(k).tobytes())
        p.stdin.close()
        if p.wait(): raise RuntimeError(f'encoder failed on {out}')
    except BrokenPipeError:
        p.wait(); raise RuntimeError(f'ffmpeg closed the pipe on {out}')

def timeline(name):
    """out/timeline-<name>.json: one row per shot."""
    keys = ('shot', 'start', 'frames', 'kind', 'plate', 'clip', 'src')
    (ROOT/'out'/f'timeline-{name}.json').write_text(json.dumps([{k: r.get(k) for k in keys} for r in ROWS], ensure_ascii=False, indent=1)+'\n')

def sheet(ks, name):
    """study/<name>-sheet.jpg: the listed frames, tiles 480 px wide, four per row, a yellow tick on the left edge at 50.5 % height."""
    tiles = []; prev = None
    for k in ks:
        i = shot_of(k)
        if i != prev: drop_caches(); print(f'{k:4d}  shot {ROWS[i]["shot"]:2d}  {ROWS[i]["kind"]}', flush=True); prev = i
        t = cv.resize(cv.cvtColor(frame(k), cv.COLOR_RGB2BGR), (480, 270), interpolation=cv.INTER_AREA); y = round(lock.LINE*270)
        cv.line(t, (0, y), (16, y), (0, 255, 255), 2); cv.putText(t, str(k), (8, 22), cv.FONT_HERSHEY_SIMPLEX, .7, (0, 255, 255), 2)
        tiles.append(t)
    while len(tiles) % 4: tiles.append(np.zeros_like(tiles[0]))
    (ROOT/'study').mkdir(exist_ok=True); out = ROOT/'study'/f'{name}-sheet.jpg'
    cv.imwrite(str(out), np.vstack([np.hstack(tiles[n:n+4]) for n in range(0, len(tiles), 4)]), [cv.IMWRITE_JPEG_QUALITY, 88])
    print(out, flush=True)

def first_frames(clips):
    """gen/first/<clip>.png: the plate of each video shot at the shot's framing (dc, xv, sag, smax; zoom start; no drift, punch,
    grade, fx or titles), and where its apex lands. The generators start from these. Their arc is written to lock.json exactly
    (the plate's arc through the same affine), not detected: on a first frame the detector flips to a shoulder (Kopaonik)."""
    shots = [r for r in ROWS if r['kind'] == 'video' and (not clips or r.get('clip') in clips)]
    missing = sorted(set(clips)-{r.get('clip') for r in shots})
    if missing: raise SystemExit(f'no video shot for {missing}')
    if not shots: raise SystemExit('the cut has no video shot')
    (ROOT/'gen'/'first').mkdir(parents=True, exist_ok=True)
    for sh in shots:
        if not sh.get('plate'): raise SystemExit(f"{sh['clip']}: the video shot has no plate to frame")
        M, _, info = still_matrix(sh, 0, 0, first=True)
        img = cv.warpAffine(plate(sh['plate']), M, (W, H), flags=cv.INTER_AREA if M[0, 0] < 1 else cv.INTER_CUBIC, borderMode=cv.BORDER_REFLECT)
        if sh.get('flip'): img = img[:, ::-1]
        out = ROOT/'gen'/'first'/f"{sh['clip']}.png"
        cv.imwrite(str(out), cv.cvtColor(grade.to8(img), cv.COLOR_RGB2BGR))
        a, (pw, ph) = arc_of(sh); xv, yv = lock.vertex(a); ax, ay = M@np.float32([xv*pw, yv*ph, 1.])
        if sh.get('flip'): ax = W-1-ax
        yl = plate_arc(M, a, pw, ph)(np.float32([0, W/2, W])); y0, y1, y2 = (yl[2], yl[1], yl[0]) if sh.get('flip') else (yl[0], yl[1], yl[2])
        LOCK['gen/first/'+sh['clip']] = dict(arc=dict(c=float(y1/H), t=float((y2-y0)/2/H), s=float((y0+y2)/2-y1)/H, score=1.0, n=0), size=[W, H])
        print(f"{sh['clip']:12} {out.relative_to(ROOT)}  apex ({ax:.0f}, {ay:.1f}) = {ay/H:.4f} H (line {lock.LINE})  "
              f"scale {info['scale']:.3f}  cover {info['cover']:.3f}  sag {info['sag']:.3f}", flush=True)
    (ROOT/'lock.json').write_text(json.dumps(LOCK, indent=1))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--cut', default='cut', help='cut module in cuts/ (cut, cut_r1, cut_dyn12, ...)')
    ap.add_argument('--name', help='name for the outputs; defaults to the cut module')
    ap.add_argument('--sheet', nargs='*', type=int, metavar='F', help='contact sheet of these frames')
    ap.add_argument('--first', nargs='*', metavar='CLIP', help='first frames of these video shots; every video shot without names')
    ap.add_argument('--frames', nargs=2, type=int, metavar=('A', 'B'), help='render frames A..B only')
    ap.add_argument('--nofx', action='store_true', help='no effects, shade, titles or credit: the bare framing, for analysis/arccheck.py')
    a = ap.parse_args(); NOFX = a.nofx; load(a.cut); name = a.name or a.cut
    if a.sheet: sheet(a.sheet, name)
    elif a.first is not None: first_frames(a.first)
    elif a.frames: encode(ROOT/'out'/f'{name}-silent-{a.frames[0]}-{a.frames[1]}.mp4', range(a.frames[0], a.frames[1]+1))
    else: encode(ROOT/'out'/f'{name}-silent.mp4', range(CUT.START, CUT.END)); timeline(name)
