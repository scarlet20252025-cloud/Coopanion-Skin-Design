import assert from 'node:assert/strict';
import { once } from 'node:events';
import { readFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { extname, resolve, sep } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const [playwrightEntry, packDir, upstreamDir] = process.argv.slice(2);
const { chromium } = await import(playwrightEntry ? pathToFileURL(resolve(playwrightEntry)).href : 'playwright');
const pack = packDir ? resolve(packDir) : fileURLToPath(new URL('../pack/kai', import.meta.url));
const upstream = upstreamDir ? resolve(upstreamDir) : fileURLToPath(new URL('../../../vendor/Coopanion-0.2.28', import.meta.url));
const manifest = JSON.parse(await readFile(resolve(pack, 'figure.json'), 'utf8'));
const mime = { '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png' };
const enclosingPage = '<!doctype html><meta charset="utf-8"><title>Kai host smoke test</title>';
const childPage = '<!doctype html><meta charset="utf-8"><div id="root"></div><script src="/upstream/figure-frame.js" type="module"></script>';

const server = createServer(async (request, response) => {
  const origin = `http://127.0.0.1:${server.address().port}`;
  const path = new URL(request.url, origin).pathname;
  const headers = { 'Access-Control-Allow-Origin': '*', 'Cache-Control': 'no-store' };
  if (path === '/' || path === '/figure-frame') {
    if (path === '/figure-frame') {
      headers['Content-Security-Policy'] = `default-src 'none'; script-src ${origin}; img-src ${origin}; style-src 'unsafe-inline'`;
    }
    response.writeHead(200, { ...headers, 'Content-Type': 'text/html' })
      .end(path === '/' ? enclosingPage : childPage);
    return;
  }
  const root = path.startsWith('/pack/') ? pack : path.startsWith('/upstream/') ? upstream : null;
  const file = root && resolve(root, path.split('/').slice(2).join('/'));
  try {
    if (!file || !file.startsWith(root + sep) || !mime[extname(file)]) throw new Error('Unknown asset');
    const content = await readFile(file);
    response.writeHead(200, { ...headers, 'Content-Type': mime[extname(file)] }).end(content);
  } catch {
    response.writeHead(404, headers).end();
  }
});
server.listen(0, '127.0.0.1');
await once(server, 'listening');
let browser;
try {
  const origin = `http://127.0.0.1:${server.address().port}`;
  browser = await chromium.launch({ args: ['--enable-webgl', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 980, height: 690 } });
  await page.goto(origin);
  const bounds = { W: 920, H: 630, floorY: 592, S: 1.8 };
  const ready = await page.evaluate(async ({ manifest, bounds }) => {
    const base = new URL('/pack/', location.href);
    const model = await (await fetch(new URL(manifest.model, base))).json();
    const iframe = document.createElement('iframe');
    iframe.setAttribute('sandbox', 'allow-scripts');
    iframe.setAttribute('style', 'border:0;width:940px;height:640px');
    iframe.src = '/figure-frame';
    const read = type => new Promise((resolve, reject) => {
      const timer = setTimeout(() => finish(new Error(`No ${type} response from figure-frame`)), 8000);
      function finish(error, data) {
        removeEventListener('message', onMessage);
        clearTimeout(timer);
        if (error) reject(error);
        else resolve(data);
      }
      function onMessage({ source, origin, data }) {
        if (source !== iframe.contentWindow || origin !== 'null') return;
        if (data.t === 'error') finish(new Error(data.message));
        else if (data.t === type) finish(null, data);
      }
      addEventListener('message', onMessage);
    });
    const loaded = read('loaded');
    document.body.append(iframe);
    await loaded;
    const send = message => iframe.contentWindow.postMessage(message, '*');
    window.kaiHost = { send, async steps(count) {
      const frames = [];
      for (let i = 0; i < count; i++) {
        const pending = read('frame');
        send({ t: 'tick', dt: 1 / 60 });
        frames.push(await pending);
      }
      return frames;
    } };
    const pending = read('ready');
    send({ t: 'init', base: base.href, entry: new URL(manifest.entry, base).href,
      export: manifest.export, model, start: { x: 430, facing: 1 }, bounds, language: 'zh', theme: 'light' });
    return await pending;
  }, { manifest, bounds });

  const words = new Set(ready.words);
  assert(manifest.vocab.every(({ id }) => words.has(id)), 'The sandbox cannot call every public word');
  const send = message => page.evaluate(m => window.kaiHost.send(m), message);
  const step = count => page.evaluate(n => window.kaiHost.steps(n), count);
  const draw = async () => (await step(1))[0];
  const canvas = page.frameLocator('iframe').locator('canvas');
  const paint = () => canvas.evaluate(element => ({ ...element.dataset }));
  const touch = (frames, kind) => frames.some(frame => frame.events.some(event =>
    event.kind === 'touch' && event.detail.kind === kind));
  const mode = (frames, name) => frames.some(frame => frame.layout.mode === name);
  const command = word => send({ t: 'do', word });
  const pointer = (type, x, y, t) => send({ t: 'pointer', type, p: { x, y, t } });
  async function speakHappy(kind) {
    await command('happy');
    await step(14);
    let keptHappy = false;
    // An autonomous blink can land on the exact sample where speech starts.
    // The lips should still move and the previous expression should reappear.
    for (let attempt = 0; attempt < 2 && !keptHappy; attempt++) {
      await send({ t: 'talk' });
      await draw();
      const wide = await paint();
      await step(6);
      const mild = await paint();
      await step(13);
      const rest = await paint();
      assert.deepEqual([wide.speech, mild.speech, rest.speech], ['2', '1', '0']);
      assert([wide, mild, rest].every(frame => frame.pose === kind));
      keptHappy = [wide, mild].some(frame => frame.portrait === 'happy');
    }
    assert(keptHappy, `${kind} speech replaced the current expression`);
  }
  const head = async () => {
    const { headPose, headRig } = await paint();
    const [yaw, pitch, roll] = headPose.split(',').map(Number);
    return { yaw, pitch, roll, warped: headRig === 'true' };
  };
  async function checkHeadGestures(seated) {
    const pose = seated ? 'seated' : 'standing';
    await command('nod');
    await step(13);
    const nod = await head();
    assert(nod.warped && nod.pitch > 0.85 && Math.abs(nod.yaw) < 0.05, `${pose} nod did not pitch around the neck`);
    await step(35);
    assert(Math.abs((await head()).pitch) < 0.02, `${pose} nod did not return to neutral`);

    await command('shake');
    await step(11);
    const positive = await head();
    await step(15);
    const negative = await head();
    assert(positive.warped && negative.warped && positive.yaw > 0.4 && negative.yaw < -0.55,
      `${pose} shake did not turn both ways: ${JSON.stringify([positive, negative])}`);
    assert(Math.abs(negative.pitch) < 0.05, `${pose} shake pitched instead of turning`);
    await step(35);
    assert(Math.abs((await head()).yaw) < 0.02, `${pose} shake did not return to neutral`);

    await send({ t: 'set', state: { listening: true } });
    await step(30);
    const tilt = await head();
    assert(tilt.warped && tilt.roll < -6.5, `${pose} listening did not tilt the head`);
    assert.equal((await paint()).pose, pose);
    assert.equal(await canvas.evaluate(element => element.closest('foreignObject').parentElement
      .transform.baseVal.getItem(1).angle), 0, 'Listening rotated the whole body');
    await send({ t: 'set', state: { listening: false } });
    await step(45);
    assert(Math.abs((await head()).roll) < 0.1, `${pose} listening did not ease back upright`);
  }

  await send({ t: 'set', state: { roam: 'off' } });
  await draw();
  assert.deepEqual(await canvas.evaluate(element => {
    const pixels = element.getContext('2d').getImageData(342, 350, 1, 1).data;
    return { w: element.width, h: element.height, opaque: pixels[3] > 230 };
  }), { w: 788, h: 816, opaque: true });

  await send({ t: 'walk', x: 670, run: false, id: 'host-walk' });
  const walk = await step(260);
  assert(mode(walk, 'walk') && walk.some(frame => frame.events.some(event =>
    event.kind === 'arrived' && event.detail.walkId === 'host-walk')));
  assert(walk.some(frame => frame.sounds.some(sound => sound.name === 'step')), 'Footsteps did not reach the host');
  await send({ t: 'walk', x: 280, run: true, id: 'host-stop' });
  assert(mode(await step(20), 'run'));
  await send({ t: 'stop-walk', id: 'host-stop' });
  assert((await draw()).events.some(event => event.kind === 'interrupted' && event.detail.walkId === 'host-stop'));

  await command('angry');
  await draw();
  assert.equal((await paint()).portrait, 'throw_angry', 'Standing anger must use the white-eye portrait');
  await speakHappy('standing');
  const gazePoint = (await draw()).layout.hit[1];
  await pointer('move', gazePoint.x - 135, gazePoint.y - 100, 100);
  await step(18);
  assert.match((await paint()).gaze, /^-?\d+\.\d+,-\d+\.\d+$/);
  await checkHeadGestures(false);

  await command('sit');
  await step(45);
  await command('angry');
  await draw();
  assert.equal((await paint()).portrait, 'throw_angry', 'Seated anger must use the white-eye portrait');
  await speakHappy('seated');
  await command('turn');
  await step(30);
  assert.equal((await paint()).pose, 'seated');
  await checkHeadGestures(true);
  await command('sleep');
  await step(60);
  assert.equal((await paint()).pose, 'seated');
  assert.equal((await paint()).portrait, 'closed');
  const poke = (await draw()).layout.hit[0];
  await pointer('down', poke.x, poke.y, 1100);
  await pointer('up', poke.x, poke.y, 1190);
  const wake = await step(130);
  assert(wake.some(frame => frame.events.some(event => event.kind === 'touch' && event.detail.woke)));
  assert(mode(wake, 'wake') && wake.at(-1).layout.mode === 'idle');

  const airbornePlacement = () => canvas.evaluate(element => {
    const group = element.closest('foreignObject').parentElement;
    const foot = new DOMPoint(128, 256).matrixTransform(group.getCTM());
    return { x: foot.x, y: foot.y, tilt: group.transform.baseVal.getItem(1).angle, ...element.dataset };
  });
  let stamp = 12000;
  async function liftForThrow(facing, stageX = 460) {
    await send({ t: 'place', x: stageX, facing });
    const { x, y } = (await draw()).layout.hit[1];
    await pointer('down', x, y, stamp);
    for (let i = 1; i <= 8; i += 1) {
      stamp += 17;
      await pointer('move', x, y - i * 31, stamp);
      await draw();
    }
    await step(15);
    const holding = await airbornePlacement();
    assert.equal(holding.arms, 'struggle');
    assert.equal(holding.portrait, 'shy');
    return { x, y: y - 248 };
  }
  async function swingHeld(from, to, y, count) {
    let largest = 0;
    const direction = Math.sign(to - from);
    for (let i = 1; i <= count; i += 1) {
      stamp += 17;
      await pointer('move', from + (to - from) * i / count, y, stamp);
      await draw();
      largest = Math.max(largest, direction * (await airbornePlacement()).tilt);
    }
    return largest;
  }

  const grip = await liftForThrow(1);
  assert(await swingHeld(grip.x, grip.x + 110, grip.y, 8) > 5, 'Right drag had no visible roll');
  const leftRoll = await swingHeld(grip.x + 110, grip.x - 108, grip.y, 13);
  await step(6);
  const rebound = (await airbornePlacement()).tilt;
  assert(Math.max(leftRoll, -rebound) > 4, `Drag did not reverse: ${leftRoll}, ${rebound}`);
  const extremes = [];
  for (let i = 0; i < 120; i += 1) {
    stamp += 1000 / 60;
    await pointer('move', 460 + 190 * Math.sin(i / 60 * Math.PI * 2 * 1.55), grip.y, stamp);
    await draw();
    extremes.push((await airbornePlacement()).tilt);
  }
  let flatRun = 0;
  for (let i = 1; i < extremes.length; i += 1) {
    flatRun = Math.abs(extremes[i]) > 34 && Math.abs(extremes[i] - extremes[i - 1]) < 0.02 ? flatRun + 1 : 0;
    assert(flatRun < 4, 'The pendulum stopped at a hard angle limit before reversing');
  }
  assert(Math.max(...extremes.map(Math.abs)) > 45, 'Fast swing never passed the former angle limit');
  await pointer('move', grip.x - 108, grip.y, stamp += 17);
  await step(80);
  assert(Math.abs((await airbornePlacement()).tilt) < 1.5, 'Roll did not settle while still held');
  stamp += 1450;
  await pointer('up', grip.x - 108, grip.y, stamp);
  const soft = await step(130);
  assert(touch(soft, 'drop') && !touch(soft, 'throw') && mode(soft, 'land'), 'Paused release reused stale throw speed');
  assert.equal(soft.at(-1).layout.mode, 'idle');
  stamp += 2300;

  for (const direction of [1, -1]) {
    const point = await liftForThrow(direction, 460 - 125 * direction);
    const aimed = point.x + 135 * direction;
    assert(await swingHeld(point.x, aimed, point.y, 6) > 4, 'The active throw did not load up');
    const before = await airbornePlacement();
    await pointer('up', aimed, point.y, stamp + 1);
    const takeoff = await step(2);
    assert(touch(takeoff, 'throw') && mode(takeoff, 'air'));
    const released = await airbornePlacement();
    assert.equal(released.arms, 'airborne', 'The arms went straight to rest on release');
    assert(Math.hypot(released.x - before.x, released.y - before.y) < 68, 'The scruff-to-feet transition jumped');
    await step(9);
    const flying = await airbornePlacement();
    assert.equal(flying.arms, 'airborne', `The flight brace was lost before midair: ${JSON.stringify(flying)}`);
    assert((flying.x - released.x) * direction > 65, `Throw lost its direction: ${released.x} → ${flying.x}`);
    assert(flying.tilt * direction > 12, `Flight discarded the host tilt: ${flying.tilt}`);
    const landed = await step(95);
    assert(mode(landed, 'land') || mode(landed, 'dizzy'), 'Thrown body did not land');
    await step(145);
    assert.equal((await draw()).layout.mode, 'idle');
    stamp += 4200;
  }

  const cancelled = await liftForThrow(1);
  await swingHeld(cancelled.x, cancelled.x - 90, cancelled.y, 4);
  await pointer('cancel', cancelled.x - 90, cancelled.y, stamp + 1);
  const cancelledFrames = await step(130);
  assert(touch(cancelledFrames, 'drop') && !touch(cancelledFrames, 'throw'), 'Pointer cancellation treated as a throw');
  assert.equal(cancelledFrames.at(-1).layout.mode, 'idle');

  const hand = (await draw()).layout.hit[1];
  await pointer('down', hand.x, hand.y, 2000);
  await pointer('move', hand.x + 25, hand.y - 20, 2060);
  assert(touch(await step(18), 'grab'));
  await send({ t: 'set', state: { bounds: { ...bounds, W: 850, floorY: 610, S: 1.65 } } });
  await send({ t: 'shift', dx: -140, dy: 22 });
  await pointer('move', hand.x + 25 - 140, hand.y - 20 + 22, 2400);
  const shifted = await step(35);
  assert(shifted.every(frame => frame.layout.mode === 'drag' && Number.isFinite(frame.layout.box.x)));
  await send({ t: 'drop', p: { x: 565, y: 135 } });
  const drop = await step(105);
  assert(touch(drop, 'drop') && !touch(drop, 'throw') && mode(drop, 'air') && mode(drop, 'land'));
  assert.equal(drop.at(-1).layout.mode, 'idle');
  assert.equal(Math.round(drop.at(-1).layout.x), 565);

  const target = (await draw()).layout.hit[1];
  await pointer('down', target.x, target.y, 3000);
  await pointer('move', target.x + 16, target.y - 30, 3025);
  await step(10);
  await pointer('move', target.x + 18, target.y + 150, 3075);
  await pointer('up', target.x + 18, target.y + 150, 3085);
  const crash = await step(70);
  assert(touch(crash, 'throw') && touch(crash, 'crash') && mode(crash, 'dizzy'));
  assert.equal((await paint()).portrait, 'dizzy');
  const recovery = await step(180);
  assert.equal(recovery.at(-1).layout.mode, 'idle');

  await page.frameLocator('iframe').locator('html').evaluate(() => { Math.random = () => 0.04; });
  await send({ t: 'set', state: { roam: 'calm', dialogOpen: true } });
  assert(!mode(await step(250), 'walk'), 'The companion should pause its own actions while the dialog is open');
  await send({ t: 'set', state: { dialogOpen: false } });
  assert(mode(await step(125), 'walk'), 'The companion should resume roaming after the dialog closes');
  console.log(`Coopanion API ${manifest.api}: ${manifest.vocab.length} public words, artwork, speech, gaze, head gestures, arrivals, wake, drag reversal, stopped release, throws in both directions, cancellation, display handoff, crash and roaming passed.`);
} finally {
  await browser?.close();
  server.closeAllConnections();
  await new Promise(resolve => server.close(resolve));
}
