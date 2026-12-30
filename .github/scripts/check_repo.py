"""Repository checks: free, offline, standard library only.

Python files compile, JSON files parse, every cut table is contiguous, local Markdown links resolve.
"""
import importlib
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
errors = []
files = subprocess.check_output(
    ['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'], cwd=ROOT, text=True).split('\0')
files = [ROOT / f for f in files if f and (ROOT / f).is_file()]


def rel(p):
    return p.relative_to(ROOT)


for p in files:
    try:
        if p.suffix == '.py':
            compile(p.read_text(encoding='utf-8'), str(p), 'exec')
        elif p.suffix == '.json':
            json.loads(p.read_text(encoding='utf-8'))
        elif p.suffix == '.jsonl':
            for line in p.read_text(encoding='utf-8').splitlines():
                if line.strip():
                    json.loads(line)
        elif p.suffix == '.md':
            text = re.sub(r'```.*?```', '', p.read_text(encoding='utf-8'), flags=re.S)
            for target in re.findall(r'\]\(([^)\s]+)\)', text):
                if re.match(r'[a-z]+:|#', target):
                    continue
                if not (p.parent / unquote(target.split('#')[0])).exists():
                    errors.append(f'{rel(p)}: broken link {target}')
    except (SyntaxError, ValueError) as e:
        errors.append(f'{rel(p)}: {e}')

sys.path.insert(0, str(ROOT / 'cuts'))
cuts = sorted((ROOT / 'cuts').glob('*.py'))
for p in cuts:
    try:
        cut = importlib.import_module(p.stem)
        at = 0
        for row in cut.schedule():
            if row['start'] != at or row['frames'] < 1:
                errors.append(f"{rel(p)}: shot {row['shot']} starts at {row['start']}, expected {at}")
            at = row['start'] + row['frames']
        if at != cut.END:
            errors.append(f'{rel(p)}: shots end at {at}, END is {cut.END}')
    except Exception as e:
        errors.append(f'{rel(p)}: {type(e).__name__}: {e}')

print('\n'.join(errors) or f'ok: {len(files)} files, {len(cuts)} cut tables')
sys.exit(bool(errors))
