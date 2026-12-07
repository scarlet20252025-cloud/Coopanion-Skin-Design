const TAU = Math.PI * 2;

function star(ctx, x, y, radius, phase) {
  ctx.beginPath();
  for (let i = 0; i < 10; i += 1) {
    const angle = phase + i * Math.PI / 5;
    const size = i % 2 === 0 ? radius : radius * 0.47;
    const px = x + Math.cos(angle) * size;
    const py = y + Math.sin(angle) * size;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  ctx.closePath();
  ctx.stroke();
  ctx.fill();
}

export function drawReaction(ctx, face, t, shift, age = 0, facing = 1, listeningOffset = [0, 0]) {
  if (!['dizzy', 'listening', 'throw_angry', 'dragged', 'confused', 'petted'].includes(face)) return;
  ctx.save();
  ctx.translate(0, shift);
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  if (face === 'dizzy') {
    ctx.fillStyle = '#ffdc82';
    ctx.strokeStyle = '#7c5e9f';
    ctx.lineWidth = 6;
    for (let i = 0; i < 3; i += 1) {
      const orbit = t * 2.8 + (i * TAU) / 3;
      ctx.globalAlpha = 0.66 + 0.33 * (Math.sin(orbit) + 1) / 2;
      star(ctx, 644 + Math.cos(orbit) * 291, 138 + Math.sin(orbit) * 37, 23, orbit * 0.4);
    }
  } else if (face === 'listening') {
    ctx.translate(...listeningOffset);
    ctx.strokeStyle = '#9d79ce';
    ctx.lineWidth = 9;
    for (const r of [47, 74]) {
      ctx.beginPath();
      ctx.arc(945, 380, r, -0.62, 0.62);
      ctx.stroke();
    }
  } else if (face === 'throw_angry') {
    ctx.strokeStyle = '#e04b61';
    ctx.lineWidth = 10;
    ctx.translate(929, 120);
    const pop = 1 + 0.18 * Math.exp(-age * 7) * Math.sin(age * 25);
    ctx.scale(pop, pop);
    for (let i = 0; i < 4; i += 1) {
      ctx.rotate(Math.PI / 2);
      ctx.beginPath();
      ctx.moveTo(8, 30);
      ctx.quadraticCurveTo(9, 9, 29, 9);
      ctx.stroke();
    }
  } else if (face === 'confused') {
    ctx.translate(935, 160 + Math.sin(t * 3.4) * 6);
    ctx.scale(Math.sign(facing) || 1, 1);
    ctx.fillStyle = '#8662b2';
    ctx.font = 'bold 61px sans-serif';
    ctx.textAlign = 'center';
    ctx.fillText('?', 0, 0);
  } else if (face === 'petted') {
    ctx.fillStyle = '#ed7ba9';
    ctx.globalAlpha = 0.9 * Math.min(1, age * 15, (0.95 - age) * 5);
    ctx.translate(949, 215 - age * 44);
    ctx.beginPath();
    ctx.moveTo(0, 22);
    ctx.bezierCurveTo(-36, -2, -22, -26, 0, -9);
    ctx.bezierCurveTo(22, -26, 36, -2, 0, 22);
    ctx.fill();
  } else {
    ctx.fillStyle = '#90dbea';
    ctx.strokeStyle = '#4082a4';
    ctx.lineWidth = 6;
    ctx.beginPath();
    ctx.moveTo(967, 226);
    ctx.bezierCurveTo(933, 271, 933, 296, 960, 298);
    ctx.bezierCurveTo(985, 296, 989, 268, 967, 226);
    ctx.fill();
    ctx.stroke();
  }
  ctx.restore();
}
