import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { withReader, checkManifest } from './check-manifest.mjs';

const input = new URL('../examples/kai/pack/kai/figure.json', import.meta.url);
test('official reader rejects the actual released-pack failure modes', async () => {
  await withReader(async (reader, text, temp) => {
    const manifest = JSON.parse(await readFile(input, 'utf8'));
    const folder = join(temp, 'candidate');
    await mkdir(folder);
    async function read(mutator) {
      const candidate = structuredClone(manifest);
      mutator(candidate);
      await writeFile(join(folder, 'figure.json'), JSON.stringify(candidate));
      return reader.readManifest(folder, false, [], text);
    }
    assert.equal(typeof await read(() => {}), 'object');
    for (const id of ['sit', 'sleep', 'neutral'])
      assert.match(await read(m => { delete m.vocab.find(w => w.id === id).seconds; }), /badSeconds/);
    assert.match(await read(m => { m.vocab[0].names.en = ['Look around']; }), /badWordName/);
    assert.match(await read(m => { m.vocab[1].names.en = [m.vocab[0].names.zh[0]]; }), /nameTaken/);
    assert.match(await read(m => { m.vocab[0].names.zh = ['😀'.repeat(17)]; }), /badWordName/);
    assert.equal(typeof await read(m => { m.vocab[0].names.en = ['Stand']; }), 'object');
  });
});
test('both adopted runtime directories pass official scanPacks', async () => {
  for (const name of ['kai/pack/kai', 'star-witch/pack/star-witch']) {
    const result = await checkManifest(fileURLToPath(new URL(`../examples/${name}`, import.meta.url)));
    assert.equal(result.scanPacks, true);
  }
});
