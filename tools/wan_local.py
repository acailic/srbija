"""Wan 2.2 TI2V-5B (Apache 2.0) through a local ComfyUI on Apple Silicon (MPS): an arc-locked first frame -> a clip, $0.
    python3 tools/wan_local.py <first_frame.png> <prompt.txt> <out.mp4> [--frames 49] [--steps 30] [--width 1280] [--height 704] [--seed 1]
The server must be running (a sibling of the repository):  ../local-video/venv/bin/python ../local-video/ComfyUI/main.py --listen 127.0.0.1 --port 8188
Models in ComfyUI/models: diffusion_models/wan2.2_ti2v_5B_fp16 (9.3 GB), text_encoders/umt5_xxl_fp16 (10.6 GB), vae/wan2.2_vae (1.3 GB),
all from huggingface.co/Comfy-Org/Wan-2.2. Measured on an M5 with 32 GB: 1280x704, 49 frames, 20 steps = 29 min; the first frame is kept
(START 1.6); less motion and detail than a Veo clip (study/wan-local-vs-veo.jpg). The 5B has a 48-channel latent, so the image is
conditioned inside the latent through Wan22ImageToVideoLatent, not concatenated (the FirstLast node is ignored by it).
The first frame is resized to the model's size; the clip comes back at 24 fps (the 5B's native rate, no retime)."""
import argparse, json, sys, time, uuid, urllib.request, mimetypes, os
from pathlib import Path
import cv2 as cv, numpy as np

HERE = Path(__file__).resolve().parent
SERVER = 'http://127.0.0.1:8188'
NEGATIVE = ('色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，'
            '低质量，jpeg压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，'
            '毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走')

def get(path):
    with urllib.request.urlopen(SERVER + path, timeout=600) as r: return json.loads(r.read() or b'{}')

def post(path, data, headers=None):
    req = urllib.request.Request(SERVER + path, data=data, headers=headers or {'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=600) as r: return json.loads(r.read() or b'{}')

def upload(img_path):
    boundary = uuid.uuid4().hex; name = Path(img_path).name
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: image/png\r\n\r\n').encode() + Path(img_path).read_bytes() + f'\r\n--{boundary}--\r\n'.encode()
    return post('/upload/image', body, {'Content-Type': f'multipart/form-data; boundary={boundary}'})['name']

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('first'); ap.add_argument('prompt'); ap.add_argument('out')
    ap.add_argument('--frames', type=int, default=49); ap.add_argument('--steps', type=int, default=20)
    ap.add_argument('--width', type=int, default=1280); ap.add_argument('--height', type=int, default=704)
    ap.add_argument('--cfg', type=float, default=5.0); ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--sampler', default='uni_pc'); ap.add_argument('--scheduler', default='simple')
    a = ap.parse_args()
    info = get('/object_info')
    def needs(*names):
        missing = [n for n in names if n not in info]
        if missing: sys.exit(f'the server lacks nodes {missing}')
    needs('UNETLoader', 'CLIPLoader', 'VAELoader', 'LoadImage', 'CLIPTextEncode', 'Wan22ImageToVideoLatent', 'KSampler', 'VAEDecode', 'ModelSamplingSD3')
    video_nodes = ('CreateVideo', 'SaveVideo') if 'CreateVideo' in info and 'SaveVideo' in info else None
    if not video_nodes: needs('SaveWEBM')
    img = cv.imread(a.first); img = cv.resize(img, (a.width, a.height), interpolation=cv.INTER_AREA)
    tmp = HERE / f'_input_{a.width}x{a.height}.png'; cv.imwrite(str(tmp), img); name = upload(tmp); tmp.unlink()
    prompt = Path(a.prompt).read_text().strip()
    N = {
      '1': {'class_type': 'UNETLoader', 'inputs': {'unet_name': 'wan2.2_ti2v_5B_fp16.safetensors', 'weight_dtype': 'default'}},
      '2': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': 'umt5_xxl_fp16.safetensors', 'type': 'wan', 'device': 'default'}},
      '3': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'wan2.2_vae.safetensors'}},
      '4': {'class_type': 'LoadImage', 'inputs': {'image': name}},
      '5': {'class_type': 'CLIPTextEncode', 'inputs': {'text': prompt, 'clip': ['2', 0]}},
      '6': {'class_type': 'CLIPTextEncode', 'inputs': {'text': NEGATIVE, 'clip': ['2', 0]}},
      '14': {'class_type': 'ModelSamplingSD3', 'inputs': {'model': ['1', 0], 'shift': 8.0}},   # ComfyUI's template for the 5B
      '7': {'class_type': 'Wan22ImageToVideoLatent', 'inputs': {'vae': ['3', 0], 'width': a.width, 'height': a.height, 'length': a.frames, 'batch_size': 1, 'start_image': ['4', 0]}},
      '8': {'class_type': 'KSampler', 'inputs': {'model': ['14', 0], 'positive': ['5', 0], 'negative': ['6', 0], 'latent_image': ['7', 0], 'seed': a.seed, 'steps': a.steps, 'cfg': a.cfg, 'sampler_name': a.sampler, 'scheduler': a.scheduler, 'denoise': 1.0}},
      '9': {'class_type': 'VAEDecode', 'inputs': {'samples': ['8', 0], 'vae': ['3', 0]}},
    }
    prefix = f'wan/{Path(a.out).stem}'
    if video_nodes:
        N['10'] = {'class_type': 'CreateVideo', 'inputs': {'images': ['9', 0], 'fps': 24, 'filename_prefix': prefix}}
        N['11'] = {'class_type': 'SaveVideo', 'inputs': {'video': ['10', 0], 'filename_prefix': prefix, 'format': 'mp4', 'codec': 'h264'}}
        last = '11'
    else:
        N['10'] = {'class_type': 'SaveWEBM', 'inputs': {'images': ['9', 0], 'fps': 24, 'lossless': False, 'quality': 90, 'method': 'default', 'filename_prefix': prefix}}
        last = '10'
    r = post('/prompt', json.dumps({'prompt': N, 'client_id': 'wan-i2v'}).encode())
    if 'prompt_id' not in r: sys.exit(f'rejected: {r}')
    pid = r['prompt_id']; t0 = time.time(); print(f'queued {pid}: {a.width}x{a.height}, {a.frames} frames, {a.steps} steps', flush=True)
    while True:
        time.sleep(5); h = get(f'/history/{pid}')
        if pid in h:
            st = h[pid]['status']; print('status:', st.get('status_str'), f'{time.time()-t0:.0f} s', flush=True)
            if st.get('status_str') == 'error': sys.exit(json.dumps(st.get('messages', [])[-3:])[:1500])
            outs = h[pid]['outputs'][last]; f = outs.get('images') or outs.get('gifs') or outs.get('videos')
            if not f: sys.exit(f'no output file in {outs}')
            src = Path('ComfyUI/output') / f[0].get('filename') ; sub = f[0].get('subfolder', ''); src = Path('ComfyUI/output') / sub / f[0]['filename'] if sub else src
            os.replace(src, a.out); print('wrote', a.out, f'in {time.time()-t0:.0f} s'); return

if __name__ == '__main__':
    main()
