"""Validate the current Kai runtime directory and build one Coopanion install ZIP."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
from sys import float_info
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image


PROJECT = Path(__file__).resolve().parents[1]
PACK = PROJECT / "pack" / "kai"
MODULES = ("effects.js", "face-motion.js", "head-gestures.js")
# Coopanion's packs.ts and script.ts use this syntax for inline action names.
WORD_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,31}")
NAME_BREAK = re.compile(r"[,，、\s\ufeff【】<>＜＞]")
INLINE_TAG_MAX = 32


def asset(name):
    relative = PurePosixPath(name)
    path = PACK.joinpath(*relative.parts).resolve()
    if relative.is_absolute() or not path.is_relative_to(PACK) or not path.is_file():
        raise ValueError(f"Missing or invalid install asset: {name}")
    return path


def validate_vocabulary(words):
    if not isinstance(words, list):
        raise ValueError("vocab must be an array")
    taken = set()
    for word in words:
        word_id = word.get("id") if isinstance(word, dict) else None
        if not isinstance(word_id, str) or not WORD_ID.fullmatch(word_id):
            raise ValueError(f"Invalid vocab id: {word_id!r}")
        if word.get("kind") not in ("motion", "expression"):
            raise ValueError(f"vocab.{word_id}.kind must be motion or expression")
        seconds = word.get("seconds")
        if type(seconds) not in (int, float) or not 0 < seconds <= float_info.max:
            raise ValueError(f"vocab.{word_id}.seconds must be a finite positive number")
        names = word.get("names")
        if not isinstance(names, dict) or not names.get("zh"):
            raise ValueError(f"vocab.{word_id}.names must include Chinese aliases")
        aliases = [word_id]
        for language, localized in names.items():
            if not isinstance(localized, list):
                raise ValueError(f"vocab.{word_id}.names.{language} must be an array")
            for name in localized:
                if (not isinstance(name, str) or not name or NAME_BREAK.search(name)
                        or len(name.encode("utf-16-le", errors="surrogatepass")) // 2 > INLINE_TAG_MAX):
                    raise ValueError(f"vocab.{word_id}.names.{language} has an invalid alias: {name!r}")
                aliases.append(name)
        for name in aliases:
            if name in taken:
                raise ValueError(f"vocab.{word_id} duplicates an id or alias: {name!r}")
            taken.add(name)


def load_manifest():
    manifest = json.loads(asset("figure.json").read_text(encoding="utf-8"))
    if (manifest["manifest"], manifest["api"], manifest["id"]) != (2, 2, "kai-01"):
        raise ValueError("Unexpected Coopanion manifest identifier or API")
    if not re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"]):
        raise ValueError("Expected a three-part release version")
    entry = asset(manifest["entry"]).read_text(encoding="utf-8")
    if f'export async function {manifest["export"]}(' not in entry:
        raise ValueError("The manifest export does not match the runtime entry")
    if set(re.findall(r"from '\./([^']+)'", entry)) != set(MODULES):
        raise ValueError("Install module list needs to be updated")
    validate_vocabulary(manifest["vocab"])
    return manifest


def runtime_files(manifest):
    model = json.loads(asset(manifest["model"]).read_text(encoding="utf-8"))
    width, height = model["canvas"]
    names = ["figure.json", manifest["model"], manifest["entry"], *MODULES, manifest["thumb"]]
    with Image.open(asset(manifest["thumb"])) as thumb:
        thumb.verify()
    for name in model["layers"]:
        part = model["parts"][name]
        x, y, w, h = part["box"]
        columns = part.get("columns", 1)
        if min(x, y) < 0 or min(w, h, columns) < 1 or x + w > width or y + h > height:
            raise ValueError(f"Invalid sprite placement for {name}")
        with Image.open(asset(part["file"])) as image:
            expected_rows = 6 if columns > 1 else 1
            if image.mode != "RGBA" or image.size != (w * columns, h * expected_rows) or not image.getbbox():
                raise ValueError(f"Incorrect texture for {name}: {image.mode} {image.size}")
        names.append(part["file"])
    return {name: asset(name).read_bytes() for name in names}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=PROJECT.parent / "delivery")
    options = parser.parse_args()
    manifest = load_manifest()
    files = runtime_files(manifest)
    options.out.mkdir(parents=True, exist_ok=True)
    path = options.out / f'{manifest["name"]["zh"]}-{manifest["version"]}.zip'
    pending = path.with_suffix(".zip.tmp")
    try:
        with ZipFile(pending, "w", compression=ZIP_DEFLATED, compresslevel=6) as archive:
            for name, data in files.items():
                archive.writestr(name, data)
        with ZipFile(pending) as archive:
            if archive.testzip() or set(archive.namelist()) != set(files):
                raise ValueError("Install archive verification failed")
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)
    checksum = hashlib.sha256(path.read_bytes()).hexdigest()
    path.with_suffix(".zip.sha256").write_text(f"{checksum}  {path.name}\n", encoding="utf-8")
    print(f"{path.resolve()} ({len(files)} files, SHA-256 {checksum})")


if __name__ == "__main__":
    main()
