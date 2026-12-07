import * as kit from '/upstream/kit/body.js';

const stage = document.getElementById('stage');
const status = document.getElementById('status');
const base = new URL('/pack/kai/', location.href);
const query = new URLSearchParams(location.search);
const controls = {
  portrait: query.get('frame') ?? (query.get('blink') === '1' ? 'closed' : undefined),
  stride: query.get('stride') === 'forward' ? 8 : query.get('stride') === 'back' ? -8 : undefined,
};
const yaw = document.getElementById('yaw'), pitch = document.getElementById('pitch');
for (const input of [yaw, pitch]) {
  input.addEventListener('input', () => { controls.view = [Number(yaw.value), Number(pitch.value)]; });
}
document.getElementById('reset-view').addEventListener('click', () => {
  yaw.value = pitch.value = 0;
  controls.view = undefined;
});
let blinkStart = null;
let speechStart = null;
let speechBeat = -1;
let listening = false;
let roam = 'off';
const roamButton = document.getElementById('roam');
roamButton.addEventListener('click', () => {
  roam = roam === 'off' ? 'calm' : 'off';
  roamButton.setAttribute('aria-pressed', String(roam !== 'off'));
  body?.set({ roam });
});
const listenButton = document.querySelector('[data-action="listen"]');
const modeLabels = {
  idle: '待机', sit: '坐下', sleep: '睡着', wake: '起身', walk: '走路', look: '巡视', dance: '两步舞',
  run: '跑步', crouch: '准备起跳', air: '腾空', land: '落地', drag: '被提起', dizzy: '眩晕',
};
const bounds = () => ({
  W: stage.clientWidth,
  H: stage.clientHeight,
  floorY: stage.clientHeight - 30,
  // The host reserves 104 logo units at each side and 245 under the held anchor.
  S: Math.min(2.6, (stage.clientHeight - 44) / 245, stage.clientWidth / 260),
});
let body, revision;
const readRevision = async () => (await fetch('/revision', { cache: 'no-store' })).text();

async function newBody() {
  const current = await readRevision();
  const model = await (await fetch(new URL('model.json', base), { cache: 'no-store' })).json();
  const x = body?.layout().x ?? stage.clientWidth / 2;
  const facing = body?.layout().facing ?? 1;
  const content = document.createElement('div');
  content.style.cssText = 'position:absolute;inset:0';
  stage.append(content);
  try {
    const factory = await import('/pack/kai/figure.js?v=' + encodeURIComponent(current));
    const next = await factory.createKaiBody(base, {
      kit, model, controls,
      host: {
        root: content, bounds, start: { x, facing },
        emit(event, detail) {
          if (event === 'mode') {
            stage.dataset.mode = detail.mode;
            status.textContent = modeLabels[detail.mode] ?? detail.mode;
          }
        },
        sound() {},
      },
      asset: path => new URL(path + '?v=' + encodeURIComponent(current), base),
    });
    body?.dispose?.();
    for (const old of stage.querySelectorAll(':scope > div:not(#floor)')) if (old !== content) old.remove();
    body = next;
    revision = current;
    body.set?.({ roam });
    body.step(0);
    stage.dataset.mode = 'idle';
    status.textContent = modeLabels.idle;
    const qa = query.get('mode');
    if (qa && body.words.includes(qa)) body.do(qa);
    const qaFace = query.get('face');
    if (qaFace) body.do(qaFace);
    document.documentElement.dataset.ready = 'true';
  } catch (error) {
    content.remove();
    throw error;
  }
}

for (const button of document.querySelectorAll('[data-action]')) {
  button.addEventListener('click', () => {
    const name = button.dataset.action;
    if (name === 'theme') {
      const dark = document.documentElement.dataset.theme !== 'dark';
      document.documentElement.dataset.theme = dark ? 'dark' : 'light';
      button.setAttribute('aria-pressed', String(dark));
      return;
    }
    if (name === 'reload') {
      body?.dispose?.();
      body = undefined;
      newBody().catch(error => { status.textContent = '加载失败：' + error.message; });
      return;
    }
    controls.portrait = undefined;
    controls.stride = undefined;
    if (name === 'listen') {
      listening = !listening;
      listenButton.setAttribute('aria-pressed', String(listening));
      body?.set({ listening });
      return;
    }
    listening = false;
    listenButton.setAttribute('aria-pressed', 'false');
    body?.set({ listening });
    speechStart = null;
    if (name === 'blink') blinkStart = performance.now();
    else if (name === 'talk') {
      speechStart = performance.now();
      speechBeat = -1;
    }
    else body?.do?.(name);
  });
}

for (const event of ['down', 'move', 'up', 'cancel', 'leave']) {
  stage.addEventListener('pointer' + event, e => {
    const r = stage.getBoundingClientRect();
    if (event === 'down') {
      stage.setPointerCapture(e.pointerId);
      if (controls.portrait === 'throw_angry' || controls.portrait === 'angry') {
        controls.portrait = undefined;
      }
    }
    body?.pointer?.(event, { x: e.clientX - r.left, y: e.clientY - r.top, t: e.timeStamp });
  });
}

new ResizeObserver(() => body?.resize()).observe(stage);
newBody().catch(error => { status.textContent = '加载失败：' + error.message; });

// 主循环：kit 的 body.step(dt) 每帧推进模拟并重绘
let lastFrame = performance.now();
function frame(now) {
  const dt = Math.min(0.1, Math.max(0, (now - lastFrame) / 1000));
  lastFrame = now;
  if (blinkStart !== null) {
    const phase = Math.max(0, (now - blinkStart) / 210);
    if (phase >= 1) {
      blinkStart = null;
      controls.blink = undefined;
    } else {
      controls.blink = Math.sin(phase * Math.PI);
    }
  }
  if (speechStart !== null) {
    const beat = Math.floor((now - speechStart) / 195);
    if (beat >= 9) speechStart = null;
    else if (beat !== speechBeat && beat >= 0) {
      speechBeat = beat;
      if (beat !== 3 && beat !== 6) body?.talk();
    }
  }
  try { body?.step(dt); } catch (error) { status.textContent = '运行错误：' + error.message; }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);

// 3 秒轮询一次资源指纹，有变化就整体重建（与范本一致）
setInterval(async () => {
  if (!body) return;
  try {
    const next = await readRevision();
    if (next !== revision) newBody();
  } catch { /* 服务重启中，忽略 */ }
}, 3000);
