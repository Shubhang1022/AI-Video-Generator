// Illustrated Storytelling Engine: Canvas primitives, paper canvas, palette, and math helpers
export const W = 1080, H = 1920, FPS = 30;
export let ctx = null;
export function setCtx(c) { ctx = c; }

// Editorial Warm Paper & Earth Tones Palette
export const C = {
  // Paper Backgrounds
  paper: '#F8F5EE',
  paperWarm: '#FDFBF7',
  paperDark: '#EFE8DC',
  beige: '#E8DFD0',
  sand: '#D4C7B0',

  // Character & Accent Tones
  ink: '#1E1B2E',
  inkSub: '#474554',
  teal: '#2A7B88',
  tealLight: '#38939B',
  tealDark: '#1B545D',
  sage: '#6B8E7D',
  sageLight: '#8AA89B',
  blue: '#3B5B82',
  blueLight: '#547AA8',
  brown: '#6E4A35',
  brownDark: '#4A3222',
  burgundy: '#802B38',
  burgundyLight: '#A33B4B',
  gold: '#E8A938',
  goldLight: '#F5BF4F',
  white: '#FFFFFF',
  sub: '#64748B',

  // Natural Skin Tones
  skinWarm1: '#E2A782',
  skinWarm2: '#C98B68',
  skinFair: '#F2C4A7',
  skinDeep: '#8D583B'
};

// Math helpers
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const seg = (t, a, b) => clamp((t - a) / ((b - a) || 1e-6));
export const eo = (t) => 1 - Math.pow(1 - t, 3);
export const eio = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
export const eob = (t) => {
  const c1 = 1.70158, c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
};
export const rnd = (i) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
export const TAU = Math.PI * 2;
export const D = (deg) => (deg * Math.PI) / 180;

// Canvas Drawing Primitives
export function rr(x, y, w, h, r) {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
}

export function circle(x, y, r, fill, stroke, strokeW = 0) {
  ctx.beginPath();
  ctx.arc(x, y, r, 0, TAU);
  if (fill) {
    ctx.fillStyle = fill;
    ctx.fill();
  }
  if (stroke && strokeW > 0) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = strokeW;
    ctx.stroke();
  }
}

export function line(pts, color, w, cap = 'round') {
  if (pts.length < 2) return;
  ctx.beginPath();
  ctx.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
  ctx.strokeStyle = color;
  ctx.lineWidth = w;
  ctx.lineCap = cap;
  ctx.lineJoin = 'round';
  ctx.stroke();
}

// Warm Editorial Paper Textured Background
let paperCanvas = null;
function createPaperTexture() {
  const pc = document.createElement('canvas');
  pc.width = W; pc.height = H;
  const pctx = pc.getContext('2d');

  // Warm cream gradient
  const gr = pctx.createLinearGradient(0, 0, W, H);
  gr.addColorStop(0, '#FAF7F0');
  gr.addColorStop(0.5, '#F5F0E6');
  gr.addColorStop(1, '#EDE6D8');
  pctx.fillStyle = gr;
  pctx.fillRect(0, 0, W, H);

  // Subtle organic paper fibers & noise
  const imgData = pctx.getImageData(0, 0, W, H);
  const data = imgData.data;
  for (let i = 0; i < data.length; i += 4) {
    const n = (Math.random() - 0.5) * 12;
    data[i] = clamp(data[i] + n, 0, 255);     // R
    data[i + 1] = clamp(data[i + 1] + n, 0, 255); // G
    data[i + 2] = clamp(data[i + 2] + n, 0, 255); // B
  }
  pctx.putImageData(imgData, 0, 0);

  // Soft warm watercolor swooshes in corners
  pctx.fillStyle = 'rgba(232, 223, 208, 0.4)';
  pctx.beginPath();
  pctx.ellipse(W * 0.85, H * 0.15, 450, 320, D(25), 0, TAU);
  pctx.fill();

  pctx.fillStyle = 'rgba(224, 212, 194, 0.35)';
  pctx.beginPath();
  pctx.ellipse(W * 0.15, H * 0.85, 520, 380, D(-15), 0, TAU);
  pctx.fill();

  return pc;
}

export function drawPaperBackground() {
  if (!paperCanvas) paperCanvas = createPaperTexture();
  ctx.drawImage(paperCanvas, 0, 0);
}

// Drop-shadowed card
export function shadowCard(x, y, w, h, r = 24, bg = C.white, shadowAlpha = 0.08) {
  ctx.save();
  ctx.shadowColor = `rgba(30, 27, 46, ${shadowAlpha})`;
  ctx.shadowBlur = 28;
  ctx.shadowOffsetY = 12;
  ctx.fillStyle = bg;
  rr(x, y, w, h, r);
  ctx.fill();
  ctx.restore();

  // Subtle paper border
  ctx.strokeStyle = 'rgba(30, 27, 46, 0.08)';
  ctx.lineWidth = 2;
  rr(x, y, w, h, r);
  ctx.stroke();
}

