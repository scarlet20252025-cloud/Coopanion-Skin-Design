"""Extract an install ZIP into a new directory, refusing ambiguous/escaping paths."""
import sys
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


def unpack(source, target):
    target = Path(target).resolve()
    if not target.is_dir() or any(target.iterdir()):
        raise ValueError('Extraction requires an empty directory')
    with ZipFile(source) as archive:
        seen = set()
        for entry in archive.infolist():
            name = entry.filename
            path = PurePosixPath(name)
            if ('\\' in name or ':' in name or path.is_absolute() or '..' in path.parts
                    or name.casefold() in seen or (entry.external_attr >> 16) & 0o170000 == 0o120000):
                raise ValueError(f'Unsafe or duplicate ZIP member: {name}')
            seen.add(name.casefold())
            output = (target / name).resolve()
            if not output.is_relative_to(target):
                raise ValueError(f'ZIP member escapes target: {name}')
        if 'figure.json' not in archive.namelist():
            raise ValueError('Install ZIP must contain figure.json directly at its root')
        archive.extractall(target)


if __name__ == '__main__':
    unpack(*sys.argv[1:])
