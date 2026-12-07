// 凯伊 · Coopanion 分层运行时（canvas 渲染 + 基础动作）
//
// 头部表情、刘海、发根和头饰使用同一画稿与肩部连续变形。
// 腿使用独立髋轴，外套和裙子仍覆盖在腿层前方。

import { drawReaction } from './effects.js';
import { createFaceMotion } from './face-motion.js';
import { createHeadGestureRig, headGesture, headProjection } from './head-gestures.js';

const SVG = 'http://www.w3.org/2000/svg';
const TAU = Math.PI * 2;
const RAD = Math.PI / 180;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const smooth = (t) => { const k = clamp(t, 0, 1); return k * k * (3 - 2 * k); };
const WALK_STRIDE = 136, RUN_STRIDE = 205;
const WALK_CONTACT = 0.61, RUN_CONTACT = 0.38;
const GROUP_MOTION = { drag: 1, air: 1, land: 1, crouch: 1 };

const PORTRAITS = Object.freeze({
  neutral: 0, half: 1, closed: 2, happy: 3, surprised: 4,
  shy: 6, sad: 7, dizzy: 8, talk: 9, wink: 10, throw_angry: 11,
  thinking: 12, confused: 13, cry: 14,
  smug: 15, pout: 16, worried: 17, determined: 18, flustered: 19, scared: 20, excited: 21,
  talk_soft: 22,
});

function portraitName(face, closure) {
  if (face === 'dizzy') return 'dizzy';
  if (face === 'angry') return 'throw_angry';
  if (face === 'shy' || face === 'throw_angry') return face;
  if (closure >= 0.83 || face === 'sleep' || face === 'squeeze' || face === 'dragged') return 'closed';
  if (closure >= 0.34) return 'half';
  if (Object.hasOwn(PORTRAITS, face)) return face;
  if (['love', 'cheer'].includes(face)) return 'happy';
  if (face === 'shocked') return 'surprised';
  return 'neutral';
}

// Exact critical damping keeps the settling curve consistent across frame rates.
function spring(rate, limit) {
  let x = 0, v = 0;
  return (target, dt) => {
    const offset = x - target;
    const slope = v + rate * offset;
    const decay = Math.exp(-rate * dt);
    x = target + (offset + slope * dt) * decay;
    v = (v - rate * slope * dt) * decay;
    if (Math.abs(x) > limit) {
      x = clamp(x, -limit, limit);
      v = 0;
    }
    return x;
  };
}

// Let the lighter parts keep their momentum after the host changes mode.
function followThrough(stiffness, damping, limit) {
  let position = 0, velocity = 0;
  return (target, dt) => {
    const steps = Math.max(1, Math.ceil(dt * 120));
    const step = dt / steps;
    for (let i = 0; i < steps; i++) {
      velocity += ((target - position) * stiffness - velocity * damping) * step;
      position += velocity * step;
    }
    if (Math.abs(position) > limit) {
      position = clamp(position, -limit, limit);
      velocity = 0;
    }
    return position;
  };
}

function palmArc([sx, sy], [px, py], direction) {
  const bias = Math.atan2(px - sx, py - sy);
  const radius = Math.hypot(px - sx, py - sy);
  return height => (bias + direction * Math.acos(clamp((height - sy) / radius, -1, 1))) / RAD;
}

function turn(ctx, [x, y], angle, dy = 0) {
  ctx.translate(x, y + dy);
  ctx.rotate(angle * RAD);
  ctx.translate(-x, -y);
}

function solePosition([hipX, hipY], [soleX, soleY], angle) {
  const sin = Math.sin(angle * RAD), cos = Math.cos(angle * RAD);
  const dx = soleX - hipX, dy = soleY - hipY;
  return [hipX + cos * dx - sin * dy, hipY + sin * dx + cos * dy];
}

function gaitSoleOffset(hip, sole, angle, tilt, groundX, bodyY) {
  const [x, y] = solePosition(hip, sole, angle);
  return clamp(sole[1] - y - bodyY - (x - groundX) * Math.tan(tilt * RAD), -59, 27);
}

function stepPose(cycle, stride, contact, clearance) {
  const phase = cycle % 1;
  const recovery = clamp((phase - contact) / (1 - contact), 0, 1);
  // In stance, the sole travels backwards by exactly the distance covered by the body.
  return {
    displacement: stride * (contact / 2 - phase + smooth(recovery)),
    lift: clearance * Math.sin(Math.PI * recovery) ** 2,
  };
}

function angleForStep([hipX, hipY], [soleX, soleY], displacement) {
  const dx = soleX - hipX, dy = soleY - hipY;
  const aim = Math.asin(clamp((dx + displacement) / Math.hypot(dx, dy), -1, 1));
  return (Math.atan2(dx, dy) - aim) / RAD;
}

export async function createKaiBody(base, options) {
  const { model, kit, host, asset, controls = {} } = options;
  if (!model || model.canvas.join('x') !== '1312x1360') {
    throw new Error('子图与 1312×1360 母版不匹配。');
  }
  const load = options.loadImage ?? ((url) => new Promise((resolve, reject) => {
    const im = new Image();
    im.onload = () => resolve(im);
    im.onerror = () => reject(new Error('贴图加载失败 ' + url));
    im.src = url;
  }));

  const names = model.layers;
  const parts = {};
  for (const name of names) {
    const p = model.parts[name];
    const image = await load(asset ? asset(p.file) : new URL(p.file, base));
    parts[name] = {
      image,
      box: p.box ?? [0, 0, model.canvas[0], model.canvas[1]],
      columns: p.columns ?? 1,
    };
  }

  const [cw, ch] = model.canvas;
  const [gx, gy] = model.ground ?? model.pivot ?? [cw / 2, ch];
  const unit = model.unit ?? 256 / ch;
  const u = (x) => 128 + (x - gx) * unit;
  const v = (y) => 256 + (y - gy) * unit;
  const joints = model.joints ?? {};
  const J = (name, fallback) => joints[name] ?? fallback ?? [gx, gy];
  const tearOrigins = model.tearOrigins ?? {
    standing: [[642, 605], [856, 598]], seated: [[637, 663], [840, 655]],
  };
  const tears = tearOrigins.standing.map(([x, y]) => [u(x), v(y)]);
  const nearPalm = palmArc(J('leftShoulder'), J('leftPalm', [500, 959]), 1);
  const farPalm = palmArc(J('rightShoulder'), J('rightPalm', [876, 954]), -1);
  const leftSole = J('leftSole', [630, 1255]), rightSole = J('rightSole', [762, 1248]);
  const leftHip = J('leftLeg'), rightHip = J('rightLeg');

  let mount, canvas, ctx, faceMotion, headRig, behindVest;
  let lastT = 0;
  let phase = 0.055, walkK = 0, runK = 0, lastTravelX, travelFacing = 1;
  let headX = 0, headY = 0;
  let listeningHead = false, listeningAmount = 0;
  let drowsyTime = 0;
  let suspension = 0, groupMotion = 0, strugglePhase = 0, releasedFromGrab = false;
  let pointerSample;
  let grabbedAt = 0, lastThrowAt = -Infinity;
  let pendingShy = false, interactionFace = null, reactionStart = 0, reactionEnd = 0;
  let lastPetAt = -Infinity;

  function showInteraction(face, now, seconds) {
    interactionFace = face;
    reactionStart = now;
    reactionEnd = now + seconds;
  }

  function init(group) {
    const doc = group.ownerDocument;
    mount = doc.createElementNS(SVG, 'foreignObject');
    for (const [key, value] of Object.entries({
      x: u(0), y: v(0), width: cw * unit, height: ch * unit, 'pointer-events': 'none',
    })) mount.setAttribute(key, String(value));
    canvas = doc.createElement('canvas');
    const px = 0.6;
    canvas.width = Math.ceil(cw * px);
    canvas.height = Math.ceil(ch * px);
    canvas.style.cssText = 'display:block;width:100%;height:100%;';
    ctx = canvas.getContext('2d');
    faceMotion = createFaceMotion(doc, kit, model.faceMotion);
    headRig = createHeadGestureRig(doc, kit);
    if (model.farArmOcclusion?.length) {
      behindVest = new doc.defaultView.Path2D();
      behindVest.rect(0, 0, cw, ch);
      const [[x, y], ...edge] = model.farArmOcclusion;
      behindVest.moveTo(x, y);
      for (const [px, py] of edge) behindVest.lineTo(px, py);
      behindVest.closePath();
    }
    ctx.scale(px, px);
    ctx.imageSmoothingQuality = 'high';
    mount.append(canvas);
    group.prepend(mount);
  }

  function sprite(name) {
    const { image, box } = parts[name];
    ctx.drawImage(image, box[0], box[1]);
  }

  function posed(name, pivot, angle, dy = 0) {
    ctx.save();
    turn(ctx, J(pivot, [gx, gy]), angle, dy);
    sprite(name);
    ctx.restore();
  }

  function drawFarSleeve(angle, bodyY) {
    if (!behindVest) return posed('arm_far', 'rightShoulder', angle, bodyY);
    ctx.save();
    ctx.translate(0, bodyY);
    ctx.clip(behindVest, 'evenodd');
    posed('arm_far', 'rightShoulder', angle);
    ctx.restore();
  }

  const headSpring = spring(15, 6);
  const handSpring = followThrough(155, 17, 105);
  const legsSpring = followThrough(72, 9, 8);
  const carryHairSpring = followThrough(55, 8, 44);
  const hairSpring = spring(12, 17);

  function drawStandingBody(bodyY, sway) {
    const { image, box: [left, top, width, height] } = parts.standing_body;
    const rootsEnd = 950;
    const bottom = top + height;
    const shift = y => sway * smooth((y - rootsEnd) / (bottom - rootsEnd));
    ctx.save();
    ctx.translate(0, bodyY);
    // The lower rear locks are behind the clothes. Leave the vest and the
    // overlapping hair roots in place, then ease the original ends sideways.
    ctx.drawImage(image, 0, 0, width, rootsEnd - top, left, top, width, rootsEnd - top);
    for (let start = rootsEnd; start < bottom; start += 28) {
      const end = Math.min(start + 28, bottom);
      const dx = shift(start);
      const shear = (shift(end) - dx) / (end - start);
      ctx.save();
      ctx.transform(1, 0, shear, 1, dx - start * shear, 0);
      ctx.drawImage(image, 0, start - top - 1, width, end - start + 1,
        left, start - 1, width, end - start + 1);
      ctx.restore();
    }
    ctx.restore();
  }

  function drawPortrait(part, name, angle, lift, bodyShift, neck, speech, yaw, pitch, motion, projection) {
    const texture = parts[part];
    const { box: [headLeft, headTop, headWidth, headHeight], columns } = texture;
    const [, neckY] = neck;
    const headBottom = headTop + headHeight;
    const easeStart = neckY - 105;
    const index = PORTRAITS[name];
    const local = faceMotion?.paint(texture, part === 'seat_head' ? 'seated' : 'standing', index,
      speech === 2 ? PORTRAITS.talk : speech === 1 ? PORTRAITS.talk_soft : undefined, yaw, pitch);
    const image = local?.image ?? texture.image;
    const sourceX = local ? 0 : (index % columns) * headWidth;
    const sourceY = local ? 0 : Math.floor(index / columns) * headHeight;
    const gaze = local?.warped ? `${yaw.toFixed(2)},${pitch.toFixed(2)}` : '';
    if (canvas.dataset.gaze !== gaze) canvas.dataset.gaze = gaze;
    const textureKey = `${name}/${speech}/${gaze}`;
    const shapeKey = [motion.yaw, motion.pitch, motion.roll, angle, lift].map(value => value.toFixed(2)).join(',');
    const headWarped = Boolean(projection && headRig.draw(ctx, part, texture.box, image, sourceX, sourceY,
      projection, textureKey, shapeKey, bodyShift));
    if (canvas.dataset.headRig !== String(headWarped)) canvas.dataset.headRig = String(headWarped);
    if (headWarped) return;

    const lean = Math.tan((angle + motion.roll * 0.72 + motion.yaw * 2.3) * RAD);
    const weight = y => 1 - smooth((y - easeStart) / (headBottom - easeStart));
    const xAt = y => (neckY - y) * lean * weight(y);
    const yAt = y => bodyShift + y + (lift + (neckY - y) * motion.pitch * 0.065) * weight(y);
    // Subpixel positions keep the swing continuous. A one-pixel overlap closes
    // antialias gaps where the bands share an edge.
    // Start inside the transparent padding so the sampler cannot read the
    // bottom edge of the previous atlas tile.
    const rows = [headTop + 3, ...Array.from({ length: 5 }, (_, i) => Math.round(easeStart + i * (headBottom - easeStart) / 5)), headBottom];
    for (let i = 1; i < rows.length; i += 1) {
      const top = rows[i - 1], height = rows[i] - top;
      const dx = xAt(top), dy = yAt(top);
      const shear = (xAt(rows[i]) - dx) / height;
      const scale = (yAt(rows[i]) - dy) / height;
      const overlap = i > 1 ? 1 : 0;
      ctx.save();
      ctx.transform(1, 0, shear, scale, dx, dy);
      ctx.drawImage(image, sourceX, sourceY + top - headTop - overlap, headWidth, height + overlap,
        headLeft, -overlap, headWidth, height + overlap);
      ctx.restore();
    }
  }

  function draw(group, _appearance, frame) {
    if (!mount) init(group);
    const t = frame?.t ?? performance.now() / 1000;
    const dt = clamp(t - lastT, 0, 0.1) || 0.016;
    lastT = t;

    const mode = frame?.mode ?? 'idle';
    const modeT = frame?.modeT ?? 0;

    const walk = mode === 'walk', run = mode === 'run';
    const stride = run ? RUN_STRIDE : WALK_STRIDE;
    const stageX = walk || run ? body.layout().x : undefined;
    if (stageX !== undefined && lastTravelX !== undefined) {
      const distance = Math.min(Math.abs(stageX - lastTravelX), dt * (run ? 310 : 105));
      phase = (phase + distance / (Math.max(host.bounds().S, 0.01) * unit * stride)) % 1;
    } else if (walkK + runK < 0.03) phase = 0.055;
    lastTravelX = stageX;
    walkK += (Number(walk) - walkK) * (1 - Math.exp(-dt * (walk ? 8 : 15)));
    runK += (Number(run) - runK) * (1 - Math.exp(-dt * (run ? 8 : 12)));
    const travel = clamp(walkK + runK, 0, 1);
    const legs = [0, 0.5].map(offset => {
      const stridePhase = phase + offset;
      const step = stepPose(stridePhase, WALK_STRIDE, WALK_CONTACT, 15);
      const sprint = stepPose(stridePhase, RUN_STRIDE, RUN_CONTACT, 33);
      return {
        displacement: step.displacement * walkK + sprint.displacement * runK,
        lift: step.lift * walkK + sprint.lift * runK,
      };
    });
    const [nearStep, farStep] = legs;
    const nearAngle = angleForStep(leftHip, leftSole, nearStep.displacement);
    const farAngle = angleForStep(rightHip, rightSole, farStep.displacement);
    const flightPhase = clamp((phase % 0.5 - RUN_CONTACT) / (0.5 - RUN_CONTACT), 0, 1);
    const flightLift = Math.sin(Math.PI * flightPhase) ** 2 * 19 * runK;

    const look = frame?.look ?? [0, 0];
    const [viewX, viewY] = controls.view ?? look;
    const face = frame?.face ?? 'neutral';
    const drowsy = face === 'sleepy' || (face === 'content' && (frame?.drowse ?? 0) > 0.36);
    drowsyTime = drowsy ? drowsyTime + dt : 0;
    const listening = face === 'listening' ? 1 : 0;
    listeningAmount += (listening - listeningAmount) * (1 - Math.exp(-dt * (listening ? 11 : 8)));
    listeningHead = listening > 0 || listeningAmount > 0.05;
    const drag = mode === 'drag';
    const releasing = mode === 'air' && releasedFromGrab;
    if (mode !== 'air' && !drag) releasedFromGrab = false;
    const dance = mode === 'dance' ? smooth(modeT / 0.24) * smooth((3.2 - modeT) / 0.32) : 0;
    const dancePhase = Math.sin(TAU * 1.1 * modeT);
    const danceStep = dance * dancePhase;
    if (pendingShy && (mode === 'land' || mode === 'idle')) {
      pendingShy = false;
      showInteraction('shy', t, 1.5);
    }
    if (t >= reactionEnd) interactionFace = null;
    const seatedMode = ['sit', 'sleep', 'wake', 'dizzy'].includes(mode);
    const seated = seatedMode && (mode === 'dizzy' && modeT < 2.6 || (frame?.sit ?? 0) > 0.42);
    const lifted = drag || releasing;
    suspension += (Number(lifted) - suspension) * (1 - Math.exp(-dt * (lifted ? 16 : 15)));
    const wantTilt = GROUP_MOTION[mode] ?? 0;
    groupMotion += (wantTilt - groupMotion) * (1 - Math.exp(-dt * 12));
    const facing = Math.sign(frame?.facing ?? 1) || 1;
    travelFacing = frame?.facing ?? facing;
    const localRoll = (frame?.tilt ?? 0) * facing;
    const swayInput = frame?.swing ?? 0;
    const releaseBrace = releasing ? 1 - smooth(modeT / 0.25) : 0;
    const wriggle = (0.68 + 0.32 * Math.exp(-2 * Math.max(0, t - grabbedAt))) * (drag ? 1 : releaseBrace);
    strugglePhase = (strugglePhase + 12 * dt) % TAU;
    // At rest both palms flare out from the original shoulders to the same height.
    // On release they open into a separate midair brace before returning to rest.
    const armRise = handSpring(drag ? 86 : releasing ? 44 + releaseBrace * 27 : 0, dt);
    const handHeight = 949 - armRise - Math.sin(strugglePhase) * 11 * wriggle * suspension;
    const dragLeg = legsSpring(clamp(-localRoll * 0.23 + swayInput * 0.08, -8, 8) * suspension, dt);
    const kickPhase = Math.sin(strugglePhase + 1.4);
    const kick = kickPhase * 11 * wriggle * suspension;
    const airScissor = releasing ? clamp(4 + Math.abs(localRoll) * 0.18, 4, 10) * (1 - releaseBrace) : 0;

    const g = frame?.gesture ?? null;
    const headCanGesture = !['drag', 'sleep', 'wake', 'dizzy'].includes(mode);
    const motion = headGesture(headCanGesture ? g : null, headCanGesture ? listeningAmount : 0);
    motion.roll -= 12 * runK;
    const wavePhase = g?.kind === 'wave' && !drag ? g.k : 0;
    const waveLift = smooth(wavePhase / 0.23) * smooth((1 - wavePhase) / 0.28);
    const waveAngle = -waveLift * (52 + 6 * Math.sin(TAU * 2.2 * (wavePhase - 0.19)));
    const flapPhase = g?.kind === 'flap' ? g.k : 0;
    const flap = smooth(flapPhase / 0.17) * smooth((1 - flapPhase) / 0.28)
      * (0.55 + 0.45 * Math.sin(TAU * 2.4 * flapPhase));
    const shiverPhase = g?.kind === 'shiver' ? g.k : 0;
    const shiver = Math.sin(TAU * 6 * shiverPhase) * smooth(shiverPhase / 0.14)
      * smooth((1 - shiverPhase) / 0.24);
    const bowK = g?.kind === 'bow'
      ? smooth((g.k ?? 0) / 0.26) * smooth((1 - (g.k ?? 0)) / 0.34) : 0;
    const wanted = clamp(viewX * 0.22, -3.4, 3.4) + Math.sin(t * 1.1) * 0.55
      + danceStep * 1.8 + shiver * 1.6
      - localRoll * suspension * 0.16 + (mode === 'dizzy' ? (frame?.tilt ?? 0) * 0.55 : 0);
    headX = clamp(headSpring(wanted, dt)
      + Math.sin(strugglePhase + 0.7) * wriggle * suspension, -6, 6);
    headY = bowK * 5.2 + clamp(viewY * 0.72, -3, 3);

    const breath = Math.sin(t * 1.65) * 1.15;
    const loading = mode === 'crouch' || mode === 'land';
    const walkBob = (1 - Math.cos(phase * TAU * 2)) * 1.5 * walkK;
    let bodyY = breath + walkBob - flightLift * 0.55 + bowK * 6.5 - Math.abs(danceStep) * 3.2
      + (loading ? 8 * Math.sin(Math.PI * clamp(modeT / 0.23, 0, 1)) : 0);
    const carryHair = carryHairSpring(clamp(swayInput * 1.05 - localRoll * 0.43, -42, 42) * suspension, dt);
    const sway = hairSpring(clamp(swayInput * 0.62 * (1 - suspension) + danceStep * 11
      + 4 * Math.sin(TAU * phase) * travel - runK * 9 + flap * 6, -21, 16), dt) + carryHair;
    const fixedStride = controls.stride;
    const legNear = clamp((fixedStride ?? nearAngle) + dragLeg + kick + airScissor + danceStep * 5, -23, 23);
    const legFar = clamp((fixedStride === undefined ? farAngle : -fixedStride)
      + dragLeg - kick * 0.85 - airScissor * 0.8 - danceStep * 5, -23, 23);
    const suspendLift = suspension * (drag ? 7 : releasing ? 13 - releaseBrace * 6 : 0);
    const nearLift = fixedStride === undefined
      ? nearStep.lift + flightLift + Math.max(0, danceStep) * 8 + suspendLift + Math.max(0, kick) * 1.4 : 0;
    const farLift = fixedStride === undefined
      ? farStep.lift + flightLift + Math.max(0, -danceStep) * 8 + suspendLift + Math.max(0, -kick) * 1.4 : 0;
    if (releasing || mode === 'land') {
      // Physics anchors the centre between the feet, which is not the lowest sole when tilted.
      const transform = group.transform.baseVal;
      const feetY = transform.getItem(0).matrix.f;
      const scale = transform.getItem(2).matrix;
      const roll = (frame?.groupRot ?? 0) * RAD;
      const yScale = scale.d * Math.cos(roll) * unit;
      if (yScale > 0) {
        const cross = scale.a * Math.sin(roll) * unit / yScale;
        const [nx, ny] = solePosition(leftHip, leftSole, legNear);
        const [fx, fy] = solePosition(rightHip, rightSole, legFar);
        const lowest = Math.max(ny - nearLift + (nx - gx) * cross, fy - farLift + (fx - gx) * cross);
        const floorAtArt = gy + (host.bounds().floorY - feetY) / yScale;
        bodyY -= Math.max(0, lowest + bodyY - floorAtArt);
      }
    }
    const armPose = seated ? 'rest'
      : drag ? 'struggle' : releasing ? 'airborne' : waveLift > 0.02 ? 'wave' : travel > 0.06 ? 'stride' : 'rest';

    const faceOverride = controls.portrait === 'angry' ? 'throw_angry' : controls.portrait;
    const slowBlinkPhase = clamp((drowsyTime % 1.8 - 0.6) / 0.58, 0, 1);
    const slowBlink = drowsy ? Math.sin(Math.PI * slowBlinkPhase) : 0;
    const swapClosure = face === 'waking' ? 0 : frame?.eyeClose ?? 0;
    const closure = controls.blink ?? Math.max(frame?.blink ?? 0, swapClosure, slowBlink);
    const settledFace = ['content', 'waking', 'sleepy'].includes(face) ? 'neutral' : face;
    const keepGripFace = releasing && (modeT < 0.13 || face === 'dragged');
    const activeFace = drag ? 'shy' : face === 'dizzy' ? 'dizzy'
      : interactionFace ?? (keepGripFace ? 'shy' : settledFace);
    const portrait = Object.hasOwn(PORTRAITS, faceOverride)
      ? faceOverride : portraitName(activeFace, lifted ? 0 : closure);
    const gazeAllowed = !drag && !['dizzy', 'sleep', 'wake'].includes(mode) && !['shy', 'throw_angry'].includes(portrait);
    const yaw = gazeAllowed ? clamp(viewX / 5 + motion.yaw * 0.86, -1, 1) : 0;
    const pitch = gazeAllowed ? clamp(viewY / 4 + motion.pitch * 0.72, -1, 1) : 0;
    const talk = gazeAllowed && !faceOverride && face !== 'bowing' ? frame?.talk ?? 0 : 0;
    const speech = talk > 0.55 ? 2 : talk > 0.16 ? 1 : 0;
    if (canvas.dataset.speech !== String(speech)) canvas.dataset.speech = String(speech);
    if (canvas.dataset.portrait !== portrait) canvas.dataset.portrait = portrait;
    const pose = seated ? 'seated' : 'standing';
    if (canvas.dataset.pose !== pose) canvas.dataset.pose = pose;
    const neck = J(seated ? 'seatedNeck' : 'neck');
    const neckY = neck[1];
    const projection = Math.abs(motion.yaw) + Math.abs(motion.pitch) + Math.abs(motion.roll / 7.5) > 0.015
      ? headProjection(neck, motion, headX, headY) : null;
    const headPose = [motion.yaw, motion.pitch, motion.roll].map(value => value.toFixed(2)).join(',');
    if (canvas.dataset.headPose !== headPose) canvas.dataset.headPose = headPose;
    const headLean = Math.tan(headX * RAD);
    for (const [index, [x, y]] of tearOrigins[pose].entries()) {
      // The kit adds its gaze and crouch offsets to each point at emission.
      const [dx, dy] = projection?.(x, y) ?? [(neckY - y) * headLean, headY];
      tears[index][0] = u(x + dx) - look[0];
      tears[index][1] = v(y + dy + (seated ? 0 : bodyY)) - (frame?.low ?? 0);
    }
    if (canvas.dataset.arms !== armPose) canvas.dataset.arms = armPose;
    const hairSway = seated ? '0' : sway.toFixed(2);
    if (canvas.dataset.hairSway !== hairSway) canvas.dataset.hairSway = hairSway;
    const gesture = g?.kind ?? '';
    if (canvas.dataset.gesture !== gesture) canvas.dataset.gesture = gesture;
    const holdReaction = String(drag || suspension > 0.06 || interactionFace === 'shy' || interactionFace === 'throw_angry');
    if (canvas.dataset.holdReaction !== holdReaction) canvas.dataset.holdReaction = holdReaction;

    ctx.setTransform(canvas.width / cw, 0, 0, canvas.height / ch, 0, 0);
    ctx.clearRect(0, 0, cw, ch);
    const petting = !drag && t - lastPetAt < 0.95;
    const reaction = petting ? 'petted'
      : portrait === 'throw_angry' || portrait === 'confused' ? portrait : drag ? 'dragged' : face;
    const elapsed = petting ? t - lastPetAt : interactionFace ? t - reactionStart : 0;
    const seatOffset = seated ? neckY - J('neck')[1] : 0;
    const listeningOffset = reaction === 'listening' ? projection?.(945, 380 + seatOffset) : undefined;
    if (seated) {
      sprite('seat_body');
      drawPortrait('seat_head', portrait, headX, headY, 0, neck, speech, yaw, pitch, motion, projection);
      drawReaction(ctx, reaction, t, seatOffset, elapsed, frame?.facing, listeningOffset);
      return;
    }

    const nearRest = -nearAngle * 0.86 * (1 - runK) + (36 + Math.sin(phase * TAU) * 1.3) * runK
      + danceStep * 7 + flap * 17 + shiver * 2;
    const farRest = -farAngle * 0.75 * (1 - runK) + (32 - Math.sin(phase * TAU) * 1.1) * runK
      + waveAngle - danceStep * 7 - flap * 15 - shiver * 2;
    const armWeight = clamp(armRise / 30, 0, 1);
    const nearArm = nearRest + (nearPalm(handHeight) - nearRest) * armWeight;
    const farArm = farRest + (farPalm(handHeight) - farRest) * armWeight;
    const floorTilt = (frame?.groupRot ?? 0) * facing;
    const planted = travel * (1 - suspension);
    const nearFloor = gaitSoleOffset(leftHip, leftSole, legNear, floorTilt, gx, bodyY) * planted;
    const farFloor = gaitSoleOffset(rightHip, rightSole, legFar, floorTilt, gx, bodyY) * planted;
    drawStandingBody(bodyY, sway);
    posed('leg_far', 'rightLeg', legFar, bodyY - farLift + farFloor);
    posed('leg_near', 'leftLeg', legNear, bodyY - nearLift + nearFloor);
    drawFarSleeve(clamp(farArm, -61, 39), bodyY);
    posed('costume_skirt', 'neck', 0, bodyY);
    posed('standing_coat', 'neck', 0, bodyY);
    posed('arm_near', 'leftShoulder', clamp(nearArm, -13, 50), bodyY);
    posed('standing_lapel', 'neck', 0, bodyY);
    drawPortrait('portraits', portrait, headX, headY, bodyY, neck, speech, yaw, pitch, motion, projection);
    if (parts.vest_seams) posed('vest_seams', 'neck', 0, bodyY);
    drawReaction(ctx, reaction, t, bodyY, elapsed, frame?.facing, listeningOffset);
  }

  const figure = {
    draw,
    dispose() { headRig?.dispose(); faceMotion?.dispose(); mount?.remove(); },
    gestures: ['nod', 'shake', 'bow', 'wave'],
    groupTilt(mode, tilt, lean) {
      const hostTilt = tilt ?? 0;
      // The kit already integrates the pendulum. Clipping its overshoot freezes
      // the pose at each end until the raw angle comes back inside the limit.
      const swing = hostTilt * 0.88;
      if (['sit', 'sleep', 'wake'].includes(mode)) return 0;
      if (mode === 'dizzy') return swing * groupMotion;
      const calm = 4 * Math.tanh(hostTilt / 16);
      if (mode === 'idle' && listeningHead) return 0;
      // Share the kit's scruff tilt and airborne momentum across the anchor change.
      return calm + (swing - calm) * groupMotion
        + clamp((lean ?? 0) * 0.46, -6, 6) * Math.min(1, walkK + runK)
        + 14 * travelFacing * runK;
    },
    anchors: {
      gaze: [u(gx + 60), v(560)],
      bubble: [u(gx), v(60)],
      z: [u(gx + 180), v(120)],
      hearts: [u(gx - 80), u(gx + 80), v(220)],
      tear: tears[0],
      tears,
    },
    colors: { z: '#b9a6e2' },
    extent: [u(213), v(114), u(1014), v(1258)],
    hits: [[u(gx), v(760), 46], [u(gx), v(520), 58]],
  };

  const body = kit.createBody({
    ...host,
    emit(event, detail) {
      if (event === 'touch') {
        if (detail.kind === 'grab') {
          grabbedAt = lastT;
          releasedFromGrab = false;
          strugglePhase = 0;
          pendingShy = false;
          lastPetAt = -Infinity;
          if (interactionFace === 'shy') reactionEnd = lastT;
        } else if (detail.kind === 'pet' && !detail.asleep && lastT >= reactionEnd) {
          lastPetAt = lastT;
          showInteraction('happy', lastT, 1.3);
        } else if (detail.kind === 'throw') {
          releasedFromGrab = true;
          pendingShy = false;
          if (lastT - lastThrowAt < 6) showInteraction('throw_angry', lastT, 2.8);
          lastThrowAt = lastT;
        } else if (detail.kind === 'drop') {
          releasedFromGrab = true;
          pendingShy = lastT - grabbedAt >= 0.65 && interactionFace !== 'throw_angry';
        }
      }
      host.emit?.(event, detail);
    },
  }, {
    figure,
    css: 'svg.kit:has(canvas[data-hold-reaction="true"]) > g:last-child > :is(.p-heart,.tearf){visibility:hidden}',
  });
  const doWord = body.do.bind(body);
  body.do = word => {
    const accepted = doWord(word);
    if (accepted) {
      pendingShy = false;
      reactionEnd = lastT;
      lastPetAt = -Infinity;
    }
    return accepted;
  };
  const pointer = body.pointer.bind(body);
  const shift = body.shift?.bind(body);
  const drop = body.drop?.bind(body);
  if (shift) body.shift = (dx, dy) => {
    shift(dx, dy);
    if (pointerSample && body.layout().mode === 'drag') {
      pointerSample.x += dx;
      pointerSample.y += dy;
    }
  };
  if (drop) body.drop = point => {
    pointerSample = undefined;
    return drop(point);
  };
  body.pointer = (type, point) => {
    const now = point?.t ?? performance.now();
    if (type === 'down' || (type === 'move' && pointerSample)) pointerSample = { x: point.x, y: point.y, t: now };
    if (type === 'up' || type === 'cancel') {
      // The kit's release velocity normally uses the last movement samples.
      // A paused hand or a system cancellation must release without that stale impulse.
      if (pointerSample && body.layout().mode === 'drag') {
        if (type === 'cancel') pointer('move', { ...pointerSample, t: now + 111 });
        if (type === 'cancel' || now - pointerSample.t > 110) {
          pointer('move', { ...pointerSample, t: type === 'cancel' ? now + 128 : now });
        }
      }
      pointerSample = undefined;
    }
    return pointer(type, point);
  };
  return body;
}
