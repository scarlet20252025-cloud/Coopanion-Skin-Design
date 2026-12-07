"""Initialize a new AI art project or check/package its explicitly adopted runtime."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path, PurePosixPath
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

from PIL import Image
from unpack import unpack

ROOT = Path(__file__).resolve().parents[1]
CAPABILITIES = (
    'idle blink wink gaze talk emotions nod shake listen wave bow touch '
    'walk run jump hop look turn spin shiver flap dance sit stand sleep wake dizzy '
    'drag struggle drag-stop release throw land cancel shift '
    'breathing costume-parts environment host-words native-import'
).split()


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def local(root, name):
    p = PurePosixPath(name)
    if not name or '\\' in name or ':' in name or p.is_absolute() or '..' in p.parts:
        raise ValueError(f'Expected a project-relative path: {name!r}')
    file = (root / name).resolve()
    if not file.is_relative_to(root) or not file.is_file():
        raise ValueError(f'Missing project file: {name}')
    return file


def initialize(folder, master, character_id):
    if folder.exists() and any(folder.iterdir()):
        raise ValueError('New project requires an empty directory')
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,31}', character_id):
        raise ValueError('Use an ASCII pack id, e.g. egypt-cat')
    for name in ['source', 'art', 'prompts', 'parts', 'runtime', 'review']:
        (folder / name).mkdir(parents=True, exist_ok=True)
    locked = None
    if master:
        source = folder / 'source' / ('master' + master.suffix.lower())
        shutil.copy2(master, source)
        with Image.open(source) as image:
            size = list(image.size)
        locked = {'path': source.relative_to(folder).as_posix(), 'sha256': digest(source),
                  'canvas': size, 'confirmed': False, 'confirmation': '',
                  'facing': None, 'coordinate_convention': 'viewer', 'transforms': []}
    state = {'schema': 1, 'id': character_id, 'master': locked, 'layers': [], 'art_jobs': [],
             'features': [{'id': n, 'status': 'todo', 'trigger': '', 'handler': '',
                           'exit': '', 'evidence': [], 'reason': ''} for n in CAPABILITIES],
             'build_commands': [], 'preview_command': [], 'sandbox_command': [],
             'runtime': 'runtime', 'install_files': [],
             'validation': {'visual': [], 'sandbox': [], 'native': [], 'reviewed_sha256': {}}}
    (folder / 'project.json').write_text(json.dumps(state, ensure_ascii=False, indent=2) + '\n', 'utf-8')
    (folder / 'PROJECT.md').write_text(
        '# ' + character_id + '\n\n开工按仓库 START_HERE.md → drawing/END_TO_END.md。\n'
        'project.json 记录当前采用稿、层序、功能入口及可复现命令。母版尚待用户确认。\n'
        '完整实际提示词存 prompts/；生成原图存 art/；手修纳入 source/ 并进入构建输入。\n', 'utf-8')
    print(folder / 'project.json')


def validate(folder, ready=False):
    state = json.loads((folder / 'project.json').read_text('utf-8-sig'))
    if state.get('schema') != 1:
        raise ValueError('Unsupported project schema')
    master = state.get('master')
    if not master:
        raise ValueError('Master has not been selected')
    path = local(folder, master['path'])
    if digest(path) != master['sha256']:
        raise ValueError('Master changed: establish the new adopted master and update its lock')
    with Image.open(path) as image:
        if list(image.size) != master['canvas']:
            raise ValueError('Master canvas differs')
    if ready and (not master.get('confirmed') or not master.get('confirmation') or not master.get('facing')):
        raise ValueError('Record the user-confirmed master, orientation and confirmation')
    for job in state['art_jobs']:
        local(folder, job['prompt'])
        for ref in job['references']:
            local(folder, ref)
        for image in job['adopted']:
            local(folder, image)
        if ready and not job['adopted']:
            raise ValueError(f"Art job has no adopted output: {job['id']}")
    for layer in state['layers']:
        local(folder, layer['source'])
        for field in ['owner', 'box', 'pivot', 'parent', 'depth', 'occluded_by', 'reveals']:
            if field not in layer:
                raise ValueError(f"Missing layer field: {layer['id']}.{field}")
    features = state['features']
    ids = [f['id'] for f in features]
    if len(set(ids)) != len(ids) or set(CAPABILITIES) - set(ids):
        raise ValueError('Feature inventory incomplete or duplicated')
    for feature in features:
        if feature['status'] not in ['todo', 'implemented', 'verified', 'na', 'pending-native']:
            raise ValueError(f"Unknown feature status: {feature['id']}")
        for evidence in feature['evidence']:
            local(folder, evidence)
        if ready:
            if feature['status'] == 'na':
                if not feature['reason']:
                    raise ValueError(f"Explain scope exclusion: {feature['id']}")
            elif feature['status'] == 'pending-native' and feature['id'] == 'native-import':
                if not feature['reason'] or not feature['evidence']:
                    raise ValueError('Record the pending native-import limitation and evidence')
            elif feature['status'] != 'verified' or not all(feature.get(k) for k in ['trigger', 'handler', 'exit', 'evidence']):
                raise ValueError(f"Feature still incomplete: {feature['id']}")
    names = state['install_files']
    if ready:
        if not state['layers'] or not state['art_jobs'] or not state['build_commands'] or not state['preview_command'] or not state['sandbox_command']:
            raise ValueError('Missing adopted art/layers or reproducible build/preview/sandbox commands')
        if 'figure.json' not in names or len(set(n.casefold() for n in names)) != len(names):
            raise ValueError('Install list must be unique and include root figure.json')
        validation = state['validation']
        for kind in ['visual', 'sandbox']:
            if not validation[kind]:
                raise ValueError(f'Missing {kind} review evidence')
            for name in validation[kind]:
                local(folder, name)
        if not validation['native']:
            raise ValueError('Record native result, or explicitly state pending native validation in review/ and reference it')
        for name in validation['native']:
            local(folder, name)
        actual = {n: digest(local(folder / state['runtime'], n)) for n in names}
        if validation['reviewed_sha256'] != actual:
            raise ValueError('Runtime differs from reviewed fingerprints; review affected changes and record current hashes')
    print(json.dumps({'id': state['id'], 'features': len(features), 'releaseReady': ready,
                      'nativePending': any(f['status'] == 'pending-native' for f in features)}, ensure_ascii=False))
    return state


def package(folder):
    state = validate(folder, True)
    runtime = (folder / state['runtime']).resolve()
    if not runtime.is_relative_to(folder):
        raise ValueError('Runtime outside project')
    manifest = json.loads(local(runtime, 'figure.json').read_text('utf-8-sig'))
    if manifest['id'] != state['id'] or not re.fullmatch(r'\d+\.\d+\.\d+', manifest['version']):
        raise ValueError('Pack id/version differs from project')
    # Actual official reader checks names, durations and all remaining manifest fields.
    subprocess.run(['node', str(ROOT / 'tools/check-manifest.mjs'), str(runtime)], check=True)
    out = folder / 'dist'
    out.mkdir(exist_ok=True)
    final = out / f"{state['id']}-{manifest['version']}.zip"
    temporary = final.with_name(final.stem + '.pending.zip')
    try:
        with ZipFile(temporary, 'w', ZIP_DEFLATED) as archive:
            for name in sorted(state['install_files']):
                info = ZipInfo(name)
                info.external_attr = 0o100644 << 16
                archive.writestr(info, local(runtime, name).read_bytes(), compress_type=ZIP_DEFLATED)
        with ZipFile(temporary) as archive:
            if archive.testzip():
                raise ValueError('ZIP CRC error')
            for name in state['install_files']:
                if archive.read(name) != local(runtime, name).read_bytes():
                    raise ValueError(f'ZIP differs from preview: {name}')
        subprocess.run(['node', str(ROOT / 'tools/check-manifest.mjs'), str(temporary)], check=True)
        if not any('{pack}' in arg for arg in state['sandbox_command']):
            raise ValueError('sandbox_command must accept {pack}, the extracted install directory')
        with TemporaryDirectory(prefix='coopanion-install-') as scratch:
            unpack(temporary, scratch)
            command = [arg.replace('{pack}', scratch) for arg in state['sandbox_command']]
            subprocess.run(command, cwd=folder, check=True)
        temporary.replace(final)
    finally:
        temporary.unlink(missing_ok=True)
    final.with_suffix('.zip.sha256').write_text(digest(final) + '  ' + final.name + '\n', 'utf-8')
    print(final)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['init', 'check', 'fingerprints', 'pack'])
    parser.add_argument('project', type=Path)
    parser.add_argument('--id', default='new-pet')
    parser.add_argument('--master', type=Path)
    parser.add_argument('--ready', action='store_true')
    args = parser.parse_args()
    folder = args.project.resolve()
    if args.action == 'init':
        initialize(folder, args.master, args.id)
    elif args.action == 'check':
        validate(folder, args.ready)
    elif args.action == 'fingerprints':
        state = json.loads((folder / 'project.json').read_text('utf-8-sig'))
        runtime = (folder / state['runtime']).resolve()
        if not runtime.is_relative_to(folder):
            raise ValueError('Runtime outside project')
        print(json.dumps({'reviewed_sha256': {n: digest(local(runtime, n))
                         for n in state['install_files']}}, indent=2))
    else:
        package(folder)


if __name__ == '__main__':
    main()
