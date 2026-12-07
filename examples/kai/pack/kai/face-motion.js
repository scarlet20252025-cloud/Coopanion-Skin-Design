const smooth = value => {
  const amount = Math.max(0, Math.min(1, value));
  return amount * amount * (3 - 2 * amount);
};

function createCanvas(doc, width, height) {
  return Object.assign(doc.createElement('canvas'), { width, height });
}

function tile(part, frame) {
  return [(frame % part.columns) * part.box[2], Math.floor(frame / part.columns) * part.box[3]];
}

// Run the same local mesh on both portraits, with separate artwork landmarks.
export function createFaceMotion(doc, kit, landmarks) {
  if (!landmarks) return null;
  const [, , width, height] = landmarks.standing.box;
  const patch = createCanvas(doc, width, height);
  const brush = patch.getContext('2d');
  const head = createCanvas(doc, 1, 1);
  const headContext = head.getContext('2d');
  const lips = createCanvas(doc, 1, 1);
  const lipContext = lips.getContext('2d', { willReadFrequently: true });
  let mesh, meshCanvas, triedMesh = false, headKey, outputKey;

  function ensureMesh() {
    if (triedMesh) return;
    triedMesh = true;
    if (!kit.createRig) return;
    meshCanvas = createCanvas(doc, width, height);
    try {
      mesh = kit.createRig(meshCanvas, {
        view: [0, 0, width, height],
        deformers: { gaze: { kind: 'warp', rect: [0, 0, width, height] } },
        parts: [{ id: 'face', tex: 'face', box: [0, 0, width, height], parent: 'gaze', grid: [44, 28] }],
      });
      headKey = undefined;
    } catch {
      meshCanvas = null;
    }
  }

  function paint(part, pose, frame, speechSlot, yaw, pitch) {
    const aimX = Math.round(yaw * 64) / 64;
    const aimY = Math.round(pitch * 64) / 64;
    const moves = Math.hypot(aimX, aimY) > 0.024;
    if (moves) ensureMesh();
    if ((!moves || !mesh) && speechSlot === undefined) return null;
    const warped = Boolean(moves && mesh);
    const data = landmarks[pose];
    const [left, top, headW, headH] = part.box;
    const [x, y] = data.box;
    const dx = x - left, dy = y - top;
    const key = `${pose}/${frame}/${speechSlot ?? ''}`;
    const output = `${key}/${warped ? `${aimX}/${aimY}` : ''}`;
    if (key === headKey && output === outputKey) return { image: head, warped };
    if (key !== headKey) {
      headKey = key;
      head.width = headW;
      head.height = headH;
      const [sx, sy] = tile(part, frame);
      headContext.drawImage(part.image, sx, sy, headW, headH, 0, 0, headW, headH);
      brush.clearRect(0, 0, width, height);
      brush.drawImage(part.image, sx + dx, sy + dy, width, height, 0, 0, width, height);
      if (speechSlot !== undefined) {
        const [mx, my, mw, mh] = data.mouthBox;
        const [tx, ty] = tile(part, speechSlot);
        lips.width = mw;
        lips.height = mh;
        lipContext.drawImage(part.image, tx + mx - left, ty + my - top, mw, mh, 0, 0, mw, mh);
        const rgba = lipContext.getImageData(0, 0, mw, mh);
        for (let col = 0; col < mw; col++) for (let row = 0; row < mh; row++) {
          const edge = Math.min(col, row, mw - 1 - col, mh - 1 - row);
          rgba.data[4 * (row * mw + col) + 3] *= smooth(edge / 9);
        }
        lipContext.putImageData(rgba, 0, 0);
        brush.drawImage(lips, mx - x, my - y);
      }
      mesh?.upload('face', patch);
    }
    let replacement = patch;
    if (warped) {
      mesh.render({ gaze: { fn: (_u, _v, px, py) => {
        let outX = 0, outY = 0;
        for (const [fx, fy, rx, ry, xAmount, yAmount] of data.features) {
          const weight = smooth(1 - ((px + x - fx) / rx) ** 2 - ((py + y - fy) / ry) ** 2);
          outX += weight * xAmount;
          outY += weight * yAmount;
        }
        return [aimX * outX, aimY * outY];
      } } });
      replacement = meshCanvas;
    }
    headContext.clearRect(dx, dy, width, height);
    headContext.drawImage(replacement, dx, dy);
    outputKey = output;
    return { image: head, warped };
  }

  return { paint, dispose() { mesh?.dispose(); } };
}
