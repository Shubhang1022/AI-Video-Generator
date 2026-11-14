// Editorial Typography & Subtitle System for Illustrated Storytelling
import { ctx, W, H, C, rr, lerp, seg, eob, clamp } from './lib.js';

export const SUB_CONFIG = {
  y: 1580,
  maxW: 960,
  fontSize: 54,
  fontFamily: 'Inter, system-ui, sans-serif',
  lineHeight: 68,
  pillBg: 'rgba(18, 20, 28, 0.90)',
  pillBorder: 'rgba(232, 169, 56, 0.35)',
  textWhite: '#FFFFFF',
  textHighlight: '#FBBF24' // Warm golden yellow
};

// Draw editorial word-highlighted subtitles
export function drawSubtitles(t, caps = []) {
  const c = caps.find((item) => t >= item.s && t < item.e);
  if (!c) return;

  const lt = t - c.s;
  const size = SUB_CONFIG.fontSize;
  ctx.save();
  ctx.font = `800 ${size}px ${SUB_CONFIG.fontFamily}`;
  ctx.letterSpacing = '-0.5px';

  const sp = size * 0.28;
  c.words.forEach((w) => {
    w.w = ctx.measureText(w.txt).width;
  });

  const totalTextW = (ws) => ws.reduce((acc, w) => acc + w.w, 0) + sp * (ws.length - 1);

  // Line wrapping if text exceeds maxW
  let lines = [c.words];
  if (totalTextW(c.words) > SUB_CONFIG.maxW && c.words.length > 2) {
    let best = null;
    for (let i = 1; i < c.words.length; i++) {
      const a = c.words.slice(0, i), b = c.words.slice(i);
      const m = Math.max(totalTextW(a), totalTextW(b));
      if (!best || m < best.m) best = { m, l: [a, b] };
    }
    lines = best.l;
  }

  // Smooth subtle pop-in
  const enterScale = lt < 0.18 ? lerp(0.85, 1.0, eob(seg(lt, 0, 0.18))) : 1.0;
  const maxLineW = Math.max(...lines.map(totalTextW));
  const padX = 42, padY = 22;
  const boxW = maxLineW + padX * 2;
  const boxH = lines.length * SUB_CONFIG.lineHeight + padY * 2 - 12;

  ctx.translate(W / 2, SUB_CONFIG.y);
  ctx.scale(enterScale, enterScale);

  // Dark rounded rectangle pill background
  ctx.fillStyle = SUB_CONFIG.pillBg;
  rr(-boxW / 2, -boxH / 2, boxW, boxH, 24);
  ctx.fill();

  // Subtle warm gold border
  ctx.strokeStyle = SUB_CONFIG.pillBorder;
  ctx.lineWidth = 2.5;
  rr(-boxW / 2, -boxH / 2, boxW, boxH, 24);
  ctx.stroke();

  // Draw words
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';
  const startY = -((lines.length - 1) * SUB_CONFIG.lineHeight) / 2;

  lines.forEach((ln, lineIdx) => {
    let curX = -totalTextW(ln) / 2;
    const curY = startY + lineIdx * SUB_CONFIG.lineHeight;

    for (const w of ln) {
      ctx.fillStyle = w.hi ? SUB_CONFIG.textHighlight : SUB_CONFIG.textWhite;
      if (w.hi) {
        ctx.shadowColor = 'rgba(251, 191, 36, 0.5)';
        ctx.shadowBlur = 12;
      } else {
        ctx.shadowBlur = 0;
      }
      ctx.fillText(w.txt, curX, curY);
      curX += w.w + sp;
    }
  });

  ctx.restore();
}

// Editorial Info Pill (Top Zone: y = 140 - 200)
export function drawTopPill(text, x = W / 2, y = 180, sc = 1, accentCol = C.gold, bgCol = 'rgba(18, 20, 28, 0.88)') {
  if (sc <= 0) return;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(sc, sc);

  const size = 46;
  ctx.font = `800 ${size}px Inter, sans-serif`;
  const tw = ctx.measureText(text).width;
  const pillW = tw + 56;
  const pillH = size + 28;

  // Background
  ctx.fillStyle = bgCol;
  rr(-pillW / 2, -pillH / 2, pillW, pillH, pillH / 2);
  ctx.fill();

  ctx.strokeStyle = 'rgba(255, 255, 255, 0.12)';
  ctx.lineWidth = 2;
  rr(-pillW / 2, -pillH / 2, pillW, pillH, pillH / 2);
  ctx.stroke();

  // Text
  ctx.fillStyle = accentCol;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 0, 2);

  ctx.restore();
}

// Climax Title / Takeaway Card
export function drawClimaxCard(line1, line2, x = W / 2, y = 520, sc = 1, bg = C.burgundy, borderCol = C.gold) {
  if (sc <= 0) return;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(sc, sc);

  const cardW = 840, cardH = 210;

  // Background
  ctx.fillStyle = bg;
  rr(-cardW / 2, -cardH / 2, cardW, cardH, 32);
  ctx.fill();

  ctx.strokeStyle = borderCol;
  ctx.lineWidth = 4;
  rr(-cardW / 2, -cardH / 2, cardW, cardH, 32);
  ctx.stroke();

  // Line 1
  ctx.font = '800 48px Inter, sans-serif';
  ctx.fillStyle = '#FFFFFF';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(line1, 0, -36);

  // Line 2
  ctx.font = '900 62px Inter, sans-serif';
  ctx.fillStyle = borderCol;
  ctx.shadowColor = 'rgba(251, 191, 36, 0.6)';
  ctx.shadowBlur = 18;
  ctx.fillText(line2, 0, 36);

  ctx.restore();
}

