#!/usr/bin/env bash
# export.sh <version>    e.g. ./export.sh r1
# Needs out/Srbija-<version>.mp4 (the muxed film: render.py silent render + audio/score.wav, see AGENTS.md step 12).
# Writes: release/Srbija-<v>-1080p.mp4 (streamable copy), release/Srbija-<v>-720p.mp4 (web, crf 23),
#         docs/contact-sheet.jpg (36 frames, 6x6). Upload the release/ files to a GitHub Release; they are not committed.
set -euo pipefail
cd "$(dirname "$0")"
v=${1:?version, e.g. r1}; src="out/Srbija-$v.mp4"
[[ -f "$src" ]] || { echo "missing $src" >&2; exit 1; }
mkdir -p release
ffmpeg -v error -y -i "$src" -c copy -movflags +faststart "release/Srbija-$v-1080p.mp4"
ffmpeg -v error -y -i "$src" -vf scale=1280:720:flags=lanczos -c:v libx264 -crf 23 -preset slow -pix_fmt yuv420p \
       -c:a aac -b:a 160k -movflags +faststart "release/Srbija-$v-720p.mp4"
.venv/bin/python - "$src" <<'EOF'
import sys, cv2 as cv, numpy as np
cap = cv.VideoCapture(sys.argv[1]); n = int(cap.get(cv.CAP_PROP_FRAME_COUNT)); tiles = []
for k in np.linspace(0, n - 1, 36).astype(int):
    cap.set(cv.CAP_PROP_POS_FRAMES, int(k)); ok, f = cap.read()
    if ok: tiles.append(cv.resize(f, (320, 180), interpolation=cv.INTER_AREA))
while len(tiles) % 6: tiles.append(np.zeros((180, 320, 3), np.uint8))
cv.imwrite('docs/contact-sheet.jpg', np.vstack([np.hstack(tiles[i:i + 6]) for i in range(0, len(tiles), 6)]), [cv.IMWRITE_JPEG_QUALITY, 88])
print('docs/contact-sheet.jpg')
EOF
ls -la release/
