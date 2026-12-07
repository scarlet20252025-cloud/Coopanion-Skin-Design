const RAD = Math.PI / 180;
const TAU = Math.PI * 2;
const smooth = value => {
  const k = Math.max(0, Math.min(1, value));
  return k * k * (3 - 2 * k);
};

export function headGesture(gesture, listening) {
  const k = gesture?.k ?? 0;
  const nod = gesture?.kind === 'nod' ? smooth(k / 0.28) * (1 - smooth((k - 0.34) / 0.56)) : 0;
  const shake = gesture?.kind === 'shake'
    ? Math.sin(TAU * (k - 0.1) * 1.45) * Math.sin(Math.PI * k) : 0;
  return { yaw: shake, pitch: nod + listening * 0.12, roll: listening * -7.5 + shake * 1.5 };
}

export function headProjection(neck, pose, baseAngle, lift) {
  const [nx, ny] = neck;
  const cosine = Math.cos(pose.roll * RAD), sine = Math.sin(pose.roll * RAD);
  const skew = Math.tan(baseAngle * RAD);
  const width = 1 - Math.abs(pose.yaw) * 0.042;
  const height = 1 - pose.pitch * 0.085;
  return (x, y) => {
    const weight = smooth((ny - y) / 137);
    const dx = x - nx, dy = y - ny;
    const turnX = dx * width + pose.yaw * (21 + Math.max(0, -dy) * 0.028);
    const turnY = dy * height + pose.pitch * 3;
    return [
      (turnX * cosine - turnY * sine - dx - dy * skew) * weight,
      (turnX * sine + turnY * cosine - dy + lift) * weight,
    ];
  };
}

export function createHeadGestureRig(doc, kit) {
  const rigs = new Map();
  const padding = 96;

  function getRig(pose, [x, y, width, height]) {
    if (rigs.has(pose)) return rigs.get(pose);
    if (!kit.createRig) return null;
    const view = [x - padding, y - padding, width + padding * 2, height + padding * 2];
    const canvas = Object.assign(doc.createElement('canvas'), {
      width: Math.ceil(view[2] * 0.72), height: Math.ceil(view[3] * 0.72),
    });
    const source = Object.assign(doc.createElement('canvas'), { width, height });
    const brush = source.getContext('2d');
    let state = null;
    try {
      const rig = kit.createRig(canvas, {
        view: [view[0], view[1], view[0] + view[2], view[1] + view[3]],
        deformers: { head: { kind: 'warp', rect: [x, y, x + width, y + height] } },
        parts: [{ id: 'head', tex: 'head', box: [x, y, width, height], parent: 'head', grid: [33, 45] }],
      });
      state = { rig, source, brush, canvas, view, textureKey: '', shapeKey: '' };
    } catch {
      // The plain Canvas renderer remains available on machines without WebGL.
    }
    rigs.set(pose, state);
    return state;
  }

  function draw(ctx, pose, box, image, sx, sy, projection, textureKey, shapeKey, bodyShift) {
    const state = getRig(pose, box);
    if (!state) return false;
    const [, , width, height] = box;
    if (state.textureKey !== textureKey) {
      state.brush.clearRect(0, 0, width, height);
      state.brush.drawImage(image, sx, sy, width, height, 0, 0, width, height);
      state.rig.upload('head', state.source);
      state.textureKey = textureKey;
      state.shapeKey = '';
    }
    if (state.shapeKey !== shapeKey) {
      state.rig.render({ head: { fn: (_u, _v, px, py) => projection(px, py) } });
      state.shapeKey = shapeKey;
    }
    const [x, y, w, h] = state.view;
    ctx.drawImage(state.canvas, x, y + bodyShift, w, h);
    return true;
  }

  return { draw, dispose() { for (const state of rigs.values()) state?.rig.dispose(); } };
}
