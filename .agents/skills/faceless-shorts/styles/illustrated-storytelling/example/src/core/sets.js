// Context-Aware Editorial 2D Background Sets for Illustrated Storytelling
import { ctx, W, H, C, rr, circle, line, D, shadowCard, TAU } from './lib.js';

// ═════════════════════════ 1. MODERN OFFICE SET ═════════════════════════
export function drawOfficeBackground(t = 0, opts = {}) {
  // Back Wall: Soft warm beige
  ctx.fillStyle = '#F5EFE6';
  ctx.fillRect(0, 0, W, H);

  // Large Office Window at Center-Top (y: 180 to 780, x: 180 to 900)
  const winX = 180, winY = 190, winW = 720, winH = 590;
  ctx.save();
  rr(winX, winY, winW, winH, 16);
  ctx.clip();

  // Soft daylight gradient
  const skyGr = ctx.createLinearGradient(0, winY, 0, winY + winH);
  skyGr.addColorStop(0, '#E0EFF8');
  skyGr.addColorStop(1, '#F2EFEB');
  ctx.fillStyle = skyGr;
  ctx.fillRect(winX, winY, winW, winH);

  // Distant city buildings in muted sage/blue
  ctx.fillStyle = '#C8D9E3';
  ctx.fillRect(winX + 40, winY + 280, 110, 340);
  ctx.fillRect(winX + 180, winY + 220, 140, 400);
  ctx.fillRect(winX + 350, winY + 310, 95, 310);
  ctx.fillRect(winX + 475, winY + 190, 130, 430);
  ctx.fillRect(winX + 630, winY + 260, 80, 360);

  // Window Panes & White Trim
  ctx.strokeStyle = C.white;
  ctx.lineWidth = 12;
  rr(winX, winY, winW, winH, 16);
  ctx.stroke();
  line([[winX + winW / 2, winY], [winX + winW / 2, winY + winH]], C.white, 8);
  line([[winX, winY + winH * 0.45], [winX + winW, winY + winH * 0.45]], C.white, 8);
  ctx.restore();

  // Office Flooring: Warm natural oak wood tone (y = 1100 to H)
  const floorY = 1100;
  ctx.fillStyle = '#E3D7C5';
  ctx.fillRect(0, floorY, W, H - floorY);
  ctx.strokeStyle = C.ink;
  ctx.lineWidth = 4;
  line([[0, floorY], [W, floorY]], C.ink, 4);

  // Floorboard perspective lines
  for (let x = -200; x <= W + 400; x += 220) {
    line([[x, floorY], [x + 80, H]], '#D1C2AC', 2.5);
  }

  // Large Potted Monstera Plant on Left (x: 130, y: 1120)
  const plantX = 130, plantY = 1120;
  ctx.fillStyle = C.brown;
  ctx.strokeStyle = C.ink;
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.moveTo(plantX - 50, plantY);
  ctx.lineTo(plantX + 50, plantY);
  ctx.lineTo(plantX + 38, plantY + 120);
  ctx.lineTo(plantX - 38, plantY + 120);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();

  const leafAngles = [-0.65, -0.3, 0.05, 0.4, 0.75];
  leafAngles.forEach((ang, idx) => {
    ctx.save();
    ctx.translate(plantX, plantY - 20);
    ctx.rotate(ang + Math.sin(t * 1.5 + idx) * 0.03);
    ctx.fillStyle = idx % 2 === 0 ? C.sage : C.sageLight;
    ctx.strokeStyle = C.ink;
    ctx.lineWidth = 3.5;
    ctx.beginPath();
    ctx.ellipse(0, -85, 42, 90, 0, 0, TAU);
    ctx.fill();
    ctx.stroke();
    line([[0, 0], [0, -160]], C.ink, 3);
    ctx.restore();
  });

  // Ergonomic Mesh Desk Chair behind the desk (x: 640, y: 880)
  const chairX = 640, chairY = 920;
  ctx.fillStyle = '#2B2E3D';
  ctx.strokeStyle = C.ink;
  ctx.lineWidth = 4;
  rr(chairX - 65, chairY - 140, 130, 150, 24);
  ctx.fill();
  ctx.stroke();
  rr(chairX - 55, chairY + 10, 110, 25, 8);
  ctx.fill();
  ctx.stroke();
}

export function drawOfficeForeground(t = 0, opts = {}) {
  // Modern Office Workstation Desk (x: 320 to 1020, y: 1040)
  const deskX = 320, deskY = 1040, deskW = 700, deskH = 26;
  ctx.fillStyle = C.paperWarm;
  ctx.strokeStyle = C.ink;
  ctx.lineWidth = 4;
  rr(deskX, deskY, deskW, deskH, 10);
  ctx.fill();
  ctx.stroke();

  // Desk Steel Legs
  ctx.fillStyle = '#474554';
  rr(deskX + 30, deskY + deskH, 16, 260, 6);
  ctx.fill();
  ctx.stroke();
  rr(deskX + deskW - 46, deskY + deskH, 16, 260, 6);
  ctx.fill();
  ctx.stroke();

  // Sleek Laptop / Monitor on Desk (x: 580, y: 900)
  const lapX = 580, lapY = 905, lapW = 210, lapH = 135;
  ctx.fillStyle = '#2B2E3D';
  ctx.strokeStyle = C.ink;
  ctx.lineWidth = 4;
  rr(lapX, lapY, lapW, lapH, 12);
  ctx.fill();
  ctx.stroke();

  // Screen Display with UI cards
  ctx.fillStyle = C.tealLight;
  rr(lapX + 10, lapY + 10, lapW - 20, lapH - 24, 6);
  ctx.fill();

  ctx.fillStyle = C.white;
  rr(lapX + 22, lapY + 22, 75, 14, 4);
  ctx.fill();
  rr(lapX + 22, lapY + 44, 120, 8, 3);
  ctx.fill();
  rr(lapX + 22, lapY + 58, 95, 8, 3);
  ctx.fill();
  ctx.fillStyle = C.gold;
  rr(lapX + 115, lapY + 22, 50, 48, 4);
  ctx.fill();

  // Laptop Stand
  ctx.fillStyle = '#64748B';
  rr(lapX + lapW / 2 - 18, lapY + lapH, 36, 16, 4);
  ctx.fill();
  ctx.stroke();

  // Steaming Ceramic Coffee Mug on Desk (x: 890, y: 995)
  const mugX = 890, mugY = 1000;
  ctx.fillStyle = C.burgundy;
  ctx.strokeStyle = C.ink;
  ctx.lineWidth = 3.5;
  rr(mugX, mugY, 40, 48, 8);
  ctx.fill();
  ctx.stroke();
  ctx.beginPath();
  ctx.arc(mugX + 42, mugY + 24, 12, -Math.PI / 2, Math.PI / 2);
  ctx.stroke();

  // Steam wisp
  ctx.strokeStyle = 'rgba(100, 116, 139, 0.4)';
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.moveTo(mugX + 18, mugY - 6);
  ctx.quadraticCurveTo(mugX + 12, mugY - 22, mugX + 22, mugY - 38);
  ctx.stroke();
}

// Full office drawer for simple scenes
export function drawOfficeSet(t = 0, opts = {}) {
  drawOfficeBackground(t, opts);
  drawOfficeForeground(t, opts);
}
