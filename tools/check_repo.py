"""Check tracked/new repository entry links and pinned upstream snapshots."""
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


def main():
    result = subprocess.run(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'],
                            cwd=ROOT, check=True, capture_output=True)
    names = set(result.stdout.decode('utf-8').strip('\0').split('\0'))
    failures = []
    checked = 0
    documents = ['START_HERE.md', 'AGENTS.md', 'README.md',
                 *[p.relative_to(ROOT).as_posix() for p in (ROOT / 'drawing').glob('*.md')],
                 'examples/kai/README.md', 'examples/kai/PROJECT.md', 'examples/kai/SOURCE.md',
                 'examples/star-witch/README.md', 'review/cold-start.md']
    for name in documents:
        file = ROOT / name
        if name not in names or not file.is_file():
            failures.append(f'Entry missing from Git: {name}')
            continue
        for link in re.findall(r'\]\(([^)]+)\)', file.read_text('utf-8-sig')):
            link = unquote(link.strip('<>').split('#', 1)[0])
            if not link or '://' in link or link.startswith('mailto:'):
                continue
            target = (file.parent / link).resolve()
            if not target.is_relative_to(ROOT):
                failures.append(f'Link leaves repo: {name}: {link}')
                continue
            relative = target.relative_to(ROOT).as_posix()
            if relative not in names and not any(n.startswith(relative + '/') for n in names):
                failures.append(f'Link target not in Git: {name}: {link}')
            checked += 1
    for location in ['tools/upstream/SOURCE.json', 'vendor/Coopanion-0.2.28/SOURCE.json']:
        source = ROOT / location
        data = json.loads(source.read_text('utf-8'))
        records = data.get('files', data)
        for name, expected in records.items():
            expected = expected['sha256'] if isinstance(expected, dict) else expected
            actual = hashlib.sha256((source.parent / name).read_bytes()).hexdigest()
            if actual != expected:
                failures.append(f'Upstream snapshot changed: {location}: {name}')
    if failures:
        raise ValueError('\n'.join(failures))
    print(f'{len(documents)} entry documents, {checked} local links and pinned upstream hashes passed')


if __name__ == '__main__':
    main()
