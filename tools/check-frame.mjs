// Generic API-2 load/word/frame smoke check. Visual quality needs actual review.
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { once } from 'node:events';
import { readFile, mkdir } from 'node:fs/promises';
import { resolve, sep, extname, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';

const pack = resolve(process.argv[2] || '');
if (!process.argv[2]) throw Error('Usage: node tools/check-frame.mjs <unpacked-pack> [screenshot.png]');
const kit = fileURLToPath(new URL('../vendor/Coopanion-0.2.28/', import.meta.url));
const manifest = JSON.parse(await readFile(resolve(pack, 'figure.json'), 'utf8'));
const mime = { '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml' };
const errors = [];
const server = createServer(async (request, response) => {
  const path = decodeURIComponent(new URL(request.url, 'http://localhost').pathname);
  const headers = { 'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store' };
  if (path === '/' || path === '/frame') {
    if (path === '/frame') headers['Content-Security-Policy'] =
      `default-src 'none'; script-src http://127.0.0.1:${server.address().port}; img-src http://127.0.0.1:${server.address().port}; style-src 'unsafe-inline'`;
    response.writeHead(200, { ...headers, 'Content-Type': 'text/html' }).end(
      path === '/' ? '<!doctype html><title>Coopanion frame check</title>' :
        '<!doctype html><div id="root"></div><script type="module" src="/upstream/figure-frame.js"></script>');
    return;
  }
  const root = path.startsWith('/pack/') ? pack : path.startsWith('/upstream/') ? resolve(kit) : null;
  const file = root && resolve(root, path.split('/').slice(2).join('/'));
  try {
    if (!file || !file.startsWith(root + sep) || !mime[extname(file)]) throw Error('Unknown asset');
    const bytes = await readFile(file);
    response.writeHead(200, { ...headers, 'Content-Type': mime[extname(file)] }).end(bytes);
  } catch {
    response.writeHead(404, headers).end();
  }
});
server.listen(0, '127.0.0.1');
await once(server, 'listening');
let browser;
try {
  browser = await chromium.launch({ args: ['--enable-webgl', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 940, height: 680 } });
  page.on('pageerror', error => errors.push(error.message));
  page.on('response', response => { if (response.status() >= 400 && !response.url().endsWith('/favicon.ico')) errors.push(`${response.status()} ${response.url()}`); });
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
  const result = await page.evaluate(async manifest => {
    const base = new URL('/pack/', location.href);
    const model = manifest.model ? await (await fetch(new URL(manifest.model, base))).json() : undefined;
    const iframe = document.createElement('iframe');
    iframe.sandbox = 'allow-scripts';
    iframe.style = 'width:920px;height:640px;border:0';
    iframe.src = '/frame';
    const receive = type => new Promise((resolve, reject) => {
      const timer = setTimeout(() => finish(new Error(`Timeout waiting for ${type}`)), 12000);
      function finish(error, data) {
        clearTimeout(timer); removeEventListener('message', listener);
        error ? reject(error) : resolve(data);
      }
      function listener({ source, origin, data }) {
        if (source !== iframe.contentWindow || origin !== 'null') return;
        if (data.t === 'error') finish(new Error(data.message));
        else if (data.t === type) finish(null, data);
      }
      addEventListener('message', listener);
    });
    const loaded = receive('loaded');
    document.body.append(iframe);
    await loaded;
    const send = value => iframe.contentWindow.postMessage(value, '*');
    const readyPromise = receive('ready');
    send({ t: 'init', base: base.href, entry: new URL(manifest.entry, base).href,
      export: manifest.export, model, start: { x: 440, facing: 1 },
      bounds: { W: 920, H: 640, floorY: 600, S: 1.8 }, language: 'zh', theme: 'light' });
    const ready = await readyPromise;
    const frames = [];
    for (const word of [null, ...manifest.vocab.map(v => v.id)]) {
      if (word) send({ t: 'do', word });
      for (let i = 0; i < 3; i++) {
        const pending = receive('frame'); send({ t: 'tick', dt: 1 / 60 });
        frames.push(await pending);
      }
    }
    return { words: ready.words, frames: frames.length,
      finitePositions: frames.every(f => Number.isFinite(f.layout.x)
        && (f.layout.y === undefined || Number.isFinite(f.layout.y))
        && Object.values(f.layout.box).every(Number.isFinite)) };
  }, manifest);
  assert(manifest.vocab.every(w => result.words.includes(w.id)), 'ready.words omits declared words');
  assert(result.finitePositions, 'Non-finite layout position');
  assert(await page.frameLocator('iframe').locator('canvas').count() > 0, 'No rendered canvas');
  assert.deepEqual(errors, [], 'Runtime or asset errors');
  if (process.argv[3]) {
    const output = resolve(process.argv[3]);
    await mkdir(dirname(output), { recursive: true });
    await page.screenshot({ path: output });
  }
  console.log(JSON.stringify({ id: manifest.id, ...result, visualAcceptance: 'requires review' }, null, 2));
} finally {
  await browser?.close();
  server.closeAllConnections();
  await new Promise(resolve => server.close(resolve));
}
