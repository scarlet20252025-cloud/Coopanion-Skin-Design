"""Restore the adopted manual corrections after the historical donor builders."""
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
plan = json.loads((ROOT / 'art-source/adopted-overrides.json').read_text('utf-8'))
for item in plan['files']:
    source, target = [(ROOT / item[k]).resolve() for k in ('source', 'target')]
    if not source.is_relative_to(ROOT / 'art-source') or not target.is_relative_to(ROOT / 'pack/kai/tex'):
        raise ValueError('Adopted source escapes the project')
    if hashlib.sha256(source.read_bytes()).hexdigest() != item['sha256']:
        raise ValueError(f'Adopted art changed; review and update provenance: {source.name}')
    shutil.copyfile(source, target)
# Historical builders emit unused intermediate textures. Keep the adopted runtime list exact.
model = json.loads((ROOT / 'pack/kai/model.json').read_text('utf-8'))
used = {part['file'] for part in model['parts'].values()}
for name in ['costume-base', 'costume-coat', 'costume-hands', 'costume-underlap', 'gait-base', 'gait-hem']:
    relative = 'tex/' + name + '.png'
    if relative in used:
        raise ValueError(f'Intermediate became a runtime dependency: {relative}')
    (ROOT / 'pack/kai' / relative).unlink(missing_ok=True)
print(f"Applied {len(plan['files'])} complete adopted RGBA sources")
