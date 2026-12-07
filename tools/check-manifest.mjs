// Execute the pinned official reader. Adapters change filesystem/text imports only.
import { readFile, writeFile, mkdtemp, mkdir, cp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createHash } from 'node:crypto';
import { stripTypeScriptTypes } from 'node:module';
import { execFileSync } from 'node:child_process';

const here = dirname(fileURLToPath(import.meta.url));
export async function withReader(run) {
  const temp = await mkdtemp(join(tmpdir(), 'coopanion-reader-'));
  try {
    const provenance = JSON.parse(await readFile(join(here, 'upstream/SOURCE.json'), 'utf8'));
    const sources = {};
    for (const name of ['packs.ts', 'script.ts']) {
      const bytes = await readFile(join(here, 'upstream', name));
      if (createHash('sha256').update(bytes).digest('hex') !== provenance[name].sha256)
        throw Error(`Official source checksum differs: ${name}`);
      sources[name] = bytes.toString('utf8');
    }
    const methods = new Set([...sources['packs.ts'].matchAll(/\bt\.(\w+)\(/g)].map(m => m[1]));
    const text = new Proxy({}, { get: (_, key) => methods.has(key)
      ? (...args) => `${String(key)}(${args.map(a => JSON.stringify(a)).join(', ')})`
      : String(key) });
    let packs = sources['packs.ts']
      .replace("import { readTextFile } from 'cortico/core/util.ts';",
        "import { readFileSync } from 'node:fs'; const readTextFile = p => readFileSync(p, 'utf8').replace(/^\\uFEFF/, '');")
      .replace("import { INLINE_TAG_MAX, type VocabWord } from './script.ts';",
        "import { INLINE_TAG_MAX, type VocabWord } from './script.mjs';")
      .replace("import { petText, type PetText } from './i18n/index.ts';",
        "const petText = () => { throw Error('Pass the diagnostic text adapter explicitly'); };");
    for (const [name, code] of [['packs', packs], ['script', sources['script.ts']]])
      await writeFile(join(temp, `${name}.mjs`), stripTypeScriptTypes(code));
    const reader = await import(pathToFileURL(join(temp, 'packs.mjs')).href);
    return await run(reader, text, temp);
  } finally {
    await rm(temp, { recursive: true, force: true });
  }
}

export async function checkManifest(input) {
  return withReader(async (reader, text, temp) => {
    const root = join(temp, 'figures');
    const pack = join(root, 'candidate');
    await mkdir(pack, { recursive: true });
    if (input.toLowerCase().endsWith('.zip')) {
      execFileSync(process.env.PYTHON || 'python', [join(here, 'unpack.py'), input, pack], { stdio: 'inherit' });
    } else await cp(input, pack, { recursive: true });
    const direct = reader.readManifest(pack, false, [], text);
    if (typeof direct === 'string') throw Error(`readManifest: ${direct}`);
    const scan = reader.scanPacks([], [root], text);
    if (scan.problems.length || scan.packs.length !== 1 || scan.packs[0].id !== direct.id)
      throw Error(`scanPacks: ${JSON.stringify(scan.problems)}`);
    // The official scanner validates the manifest; also check its local file references.
    for (const field of ['entry', 'model', 'thumb']) if (direct[field])
      await readFile(join(pack, direct[field]));
    return { id: direct.id, version: direct.version, words: direct.vocab.length,
      readManifest: true, scanPacks: true, problems: scan.problems,
      upstream: '8d3b478fcd37d735608e2a9b12a36ce1762636e2' };
  });
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  if (!process.argv[2]) throw Error('Usage: node tools/check-manifest.mjs <pack-directory-or-install.zip>');
  console.log(JSON.stringify(await checkManifest(resolve(process.argv[2])), null, 2));
}
