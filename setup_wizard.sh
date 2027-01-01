#!/usr/bin/env bash
# setup_wizard.sh: one-time setup checklist for the Srbija film project (macOS arm64, Homebrew).
# Nothing here costs money or prints a key. --smoke adds a FREE price quote at the end.
set -euo pipefail
cd "$(dirname "$0")"

echo "== 1. Command line tools =="
missing=()
need() {  # need <command> <brew formula>
  if command -v "$1" >/dev/null 2>&1; then echo "ok       $1 -> $(command -v "$1")"
  else echo "MISSING  $1"; missing+=("$2"); fi
}
need uv uv
need ffmpeg ffmpeg
need git git
need gh gh
if ((${#missing[@]})); then
  echo "Install what is missing with Homebrew (https://brew.sh), then run this script again:"
  echo "  brew install ${missing[*]}"
  exit 1
fi

echo "== 2. Blender 5.1.2 (external; only the blender/*.py shots need it) =="
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
if [[ -x "$BLENDER" ]]; then
  "$BLENDER" --version 2>/dev/null | sed -n '1p'
else
  echo "WARNING: $BLENDER not found."
  echo "         Install the Blender 5.1.2 dmg from https://www.blender.org/download/lts/"
  echo "         (Homebrew's Blender is not used, for parity with the reference film.)"
fi

echo "== 3. Font =="
if [[ -f /System/Library/Fonts/Times.ttc ]]; then echo "ok       /System/Library/Fonts/Times.ttc"
else echo "WARNING: /System/Library/Fonts/Times.ttc not found. The credit line needs a Times font; ask which one to use."; fi

echo "== 4. Python 3.11 environment (.venv) =="
if [[ ! -x .venv/bin/python ]]; then
  uv venv --python 3.11 .venv
elif ! .venv/bin/python -c 'import sys; sys.exit(0 if sys.version_info[:2] == (3, 11) else 1)' 2>/dev/null; then
  echo "ERROR: .venv exists but is not Python 3.11. Remove it (rm -rf .venv) and run this script again." >&2
  exit 1
fi
uv pip install --python .venv/bin/python -r pyproject.toml
echo "ok       .venv -> $(.venv/bin/python --version)"

echo "== 5. Keys (.env) =="
if [[ -f .env ]]; then
  chmod 600 .env
  echo "ok       .env exists; left untouched"
elif [[ ! -t 0 ]]; then
  echo "No .env and no terminal to type into. Create it yourself from .env.example, then chmod 600 .env."
else
  echo "Paste each value. Input is hidden; press Enter to leave it empty for now."
  read -rsp "DASHSCOPE_API_KEY (Alibaba Cloud Model Studio, for tools/dashscope.py): " DASHSCOPE_API_KEY; echo
  read -rsp "DASHSCOPE_WORKSPACE_ID (optional, Enter to skip): " DASHSCOPE_WORKSPACE_ID; echo
  read -rsp "DASHSCOPE_REGION (optional, default ap-southeast-1): " DASHSCOPE_REGION; echo
  read -rsp "OPENROUTER_API_KEY (music step): " OPENROUTER_API_KEY; echo
  (umask 077; printf "DASHSCOPE_API_KEY='%s'\nDASHSCOPE_WORKSPACE_ID='%s'\nDASHSCOPE_REGION='%s'\nOPENROUTER_API_KEY='%s'\n" \
     "$DASHSCOPE_API_KEY" "$DASHSCOPE_WORKSPACE_ID" "$DASHSCOPE_REGION" "$OPENROUTER_API_KEY" > .env)
  unset DASHSCOPE_API_KEY DASHSCOPE_WORKSPACE_ID DASHSCOPE_REGION OPENROUTER_API_KEY
  echo "ok       wrote .env (permissions 600). Values are not shown."
fi

echo "== 6. Key status (values are never shown) =="
if [[ -f .env ]]; then
  set -a; source .env; set +a
fi
for k in DASHSCOPE_API_KEY OPENROUTER_API_KEY; do
  if [[ -n "${!k:-}" ]]; then echo "$k: set"; else echo "$k: MISSING"; fi
done
echo "DASHSCOPE_WORKSPACE_ID: ${DASHSCOPE_WORKSPACE_ID:+set}${DASHSCOPE_WORKSPACE_ID:-not set (legacy dashscope-intl endpoint)}   DASHSCOPE_REGION: ${DASHSCOPE_REGION:-ap-southeast-1 (default)}"

if [[ "${1:-}" == "--smoke" ]]; then
  echo "== 7. Smoke test: FREE quote (no network call, nothing spent) =="
  if [[ -f tools/prompts/stills_candidates.json ]]; then
    .venv/bin/python tools/dashscope.py quote tools/prompts/stills_candidates.json plates
  else
    echo "tools/prompts/stills_candidates.json does not exist yet; nothing to quote."
  fi
  echo "Nothing was spent. Real generation needs: python3 tools/dashscope.py image ... --yes after you approve the quote."
fi
