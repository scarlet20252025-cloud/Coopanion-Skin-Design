"""Rebuild an adopted example in a new scratch folder; never write into its source."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops
from unpack import unpack

ROOT = Path(__file__).resolve().parents[1]


def same(a, b):
    if not b.is_file():
        return False
    if a.suffix == '.png':
        with Image.open(a) as left, Image.open(b) as right:
            return left.size == right.size and ImageChops.difference(
                left.convert('RGBA'), right.convert('RGBA')).getbbox(alpha_only=False) is None
    if a.suffix == '.json':
        return json.loads(a.read_text('utf-8-sig')) == json.loads(b.read_text('utf-8-sig'))
    return a.read_bytes() == b.read_bytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('example', choices=['star-witch', 'kai'])
    args = parser.parse_args()
    source = ROOT / 'examples' / args.example
    plan = json.loads((source / 'reproduce.json').read_text('utf-8'))
    scratch = Path(tempfile.mkdtemp(prefix='coopanion-cold-'))
    project = scratch / args.example
    shutil.copytree(source, project, ignore=shutil.ignore_patterns('__pycache__', '.venv', 'dist'))
    pack = project / plan['pack']
    # These paths are fixed, tracked build outputs inside a newly created scratch copy.
    for name in plan['remove_outputs']:
        target = (project / name).resolve()
        if not target.is_relative_to(project) or target == project:
            raise ValueError(f'Output outside scratch: {name}')
        if target.is_dir() or name.endswith('/'):
            if target.exists():
                shutil.rmtree(target)
            target.mkdir(parents=True)
        else:
            target.unlink(missing_ok=True)
    for command in plan['commands']:
        print('RUN', ' '.join(command), flush=True)
        subprocess.run([sys.executable, '-X', 'utf8', *command], cwd=project, check=True)
    reference = source / plan['pack']
    expected = {p.relative_to(reference).as_posix() for p in reference.rglob('*') if p.is_file()}
    actual = {p.relative_to(pack).as_posix() for p in pack.rglob('*') if p.is_file()}
    mismatches = sorted(expected ^ actual)
    mismatches += sorted(n for n in expected & actual if not same(reference / n, pack / n))
    if mismatches:
        raise ValueError(f'Adopted runtime differs: {mismatches}. Scratch retained: {project}')
    # Packaging runs only after the deterministic reconstruction matches adopted artwork.
    subprocess.run([sys.executable, '-X', 'utf8', *plan['package'], '--out', str(scratch / 'dist')],
                   cwd=project, check=True)
    archives = [p for p in (scratch / 'dist').glob('*.zip') if not p.stem.endswith('-engineering')]
    if len(archives) != 1:
        raise ValueError('Expected exactly one install ZIP')
    import os
    env = {**os.environ, 'PYTHON': sys.executable}
    subprocess.run(['node', str(ROOT / 'tools/check-manifest.mjs'), str(archives[0])], check=True, env=env)
    installed = scratch / 'installed'
    installed.mkdir()
    unpack(archives[0], installed)
    subprocess.run(['node', str(ROOT / 'tools/check-frame.mjs'), str(installed),
                    str(scratch / 'frame.png')], check=True)
    if args.example == 'kai':
        subprocess.run(['node', str(ROOT / 'examples/kai/work/check-host.mjs'), '', str(installed)], check=True)
    fingerprints = {n: hashlib.sha256((pack / n).read_bytes()).hexdigest() for n in sorted(expected)}
    report = {'example': args.example, 'project': str(project), 'runtimeFiles': len(expected),
              'runtimeMatchesAdopted': True, 'sha256': fingerprints,
              'python': sys.version, 'installDirectory': str(scratch / 'dist'),
              'officialScan': True, 'frameSmoke': True,
              'hostRegression': args.example == 'kai', 'reportPath': str(scratch / 'report.json')}
    (scratch / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', 'utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'sha256'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
