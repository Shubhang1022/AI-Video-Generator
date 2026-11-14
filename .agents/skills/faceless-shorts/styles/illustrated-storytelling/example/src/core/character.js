// Reusable 2D Vector Editorial Character System for Illustrated Storytelling
import { ctx, C, rr, circle, line, D, clamp, lerp, TAU } from './lib.js';

export class VectorCharacter {
  constructor(cfg = {}) {
    this.cfg = {
      name: cfg.name || 'Hero',
      gender: cfg.gender || 'male',
      skin: cfg.skin || C.skinWarm1,
      hair: {
        style: cfg.hair?.style || 'short_part', // 'short_part' | 'messy' | 'bob' | 'curly'
        color: cfg.hair?.color || C.ink,
      },
      outfit: {
        shirt: cfg.outfit?.shirt || C.teal,
        collar: cfg.outfit?.collar || C.white,
        jacket: cfg.outfit?.jacket || null,
        pants: cfg.outfit?.pants || C.blue,
        shoes: cfg.outfit?.shoes || C.brownDark,
        accessories: cfg.outfit?.accessories || [] // 'glasses', 'watch', 'tie'
      },
      scale: cfg.scale || 1.0,
      ...cfg
    };

    // Current state pose
    this.q = {
      head: [0, 0],    // [tiltDeg, turnDeg]
      spine: [0, 0],   // [leanDeg, twistDeg]
      armL: [15, 20],  // [shoulderDeg, elbowDeg]
      armR: [15, 20],
      legL: [0, 0],    // [hipDeg, kneeDeg]
      legR: [0, 0],
      blink: 0,        // 0 (open) to 1 (closed)
      gaze: [0, 0],    // [-1..1, -1..1]
      mood: 'neutral', // 'neutral', 'smile', 'thoughtful', 'shock', 'worried'
      talking: 0       // 0..1 mouth opening
    };
  }

  pose(q = {}) {
    this.q = { ...this.q, ...q };
  }

  // Draw character rooted at x, y (feet at y = 0, head extends upwards to ~ -550px)
  draw(x, y, sc = 1, t = 0) {
    const c = this.cfg;
    const q = this.q;
    const S = sc * c.scale;

    // Automatic natural blinking if not explicitly overridden
    let blink = q.blink;
    if (q.blink === 0 && t > 0) {
      const bCycle = t % 3.6;
      if (bCycle < 0.16) {
        blink = Math.sin((bCycle / 0.16) * Math.PI);
      }
    }

    // Subtle natural breathing (1.5% chest rise)
    const breath = Math.sin(t * 2.2) * 3;

    ctx.save();
    ctx.translate(x, y);
    ctx.scale(S, S);

    // 1. LEGS & SHOES (from hips y = -260 down to ground y = 0)
    const hipY = -260;
    const legW = 28;
    const legL_hip = D(q.legL[0] || 0);
    const legR_hip = D(q.legR[0] || 0);

    // Left Leg
    ctx.save();
    ctx.translate(-30, hipY);
    ctx.rotate(legL_hip);
    ctx.fillStyle = c.outfit.pants;
    ctx.strokeStyle = C.ink;
    ctx.lineWidth = 4;
    rr(-legW / 2, 0, legW, 250, 12);
    ctx.fill();
    ctx.stroke();
    // Left Shoe
    ctx.fillStyle = c.outfit.shoes;
    rr(-legW / 2 - 12, 235, legW + 24, 25, 8);
    ctx.fill();
    ctx.stroke();
    ctx.restore();

    // Right Leg
    ctx.save();
    ctx.translate(30, hipY);
    ctx.rotate(legR_hip);
    ctx.fillStyle = c.outfit.pants;
    ctx.strokeStyle = C.ink;
    ctx.lineWidth = 4;
    rr(-legW / 2, 0, legW, 250, 12);
    ctx.fill();
    ctx.stroke();
    // Right Shoe
    ctx.fillStyle = c.outfit.shoes;
    rr(-legW / 2 - 8, 235, legW + 24, 25, 8);
    ctx.fill();
    ctx.stroke();
    ctx.restore();

    // 2. TORSO & SPINE (from hips y = -260 up to shoulders y = -450)
    ctx.save();
    ctx.translate(0, hipY);
    ctx.rotate(D(q.spine[0] || 0));

    const torsoW = 100;
    const torsoH = 190 + breath;
    const torsoY = -torsoH;

    // Shirt / Jacket
    ctx.fillStyle = c.outfit.shirt;
    ctx.strokeStyle = C.ink;
    ctx.lineWidth = 4;
    rr(-torsoW / 2, torsoY, torsoW, torsoH, 20);
    ctx.fill();
    ctx.stroke();

    // Jacket Overlay if equipped
    if (c.outfit.jacket) {
      ctx.fillStyle = c.outfit.jacket;
      // Left lapel
      ctx.beginPath();
      ctx.moveTo(-torsoW / 2, torsoY);
      ctx.lineTo(-torsoW / 2 + 35, torsoY + torsoH * 0.7);
      ctx.lineTo(-torsoW / 2, torsoY + torsoH);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      // Right lapel
      ctx.beginPath();
      ctx.moveTo(torsoW / 2, torsoY);
      ctx.lineTo(torsoW / 2 - 35, torsoY + torsoH * 0.7);
      ctx.lineTo(torsoW / 2, torsoY + torsoH);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    }

    // Collar / Tie
    if (c.outfit.collar) {
      ctx.fillStyle = c.outfit.collar;
      ctx.beginPath();
      ctx.moveTo(-24, torsoY);
      ctx.lineTo(0, torsoY + 28);
      ctx.lineTo(24, torsoY);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      if (c.outfit.accessories.includes('tie')) {
        ctx.fillStyle = C.burgundy;
        ctx.beginPath();
        ctx.moveTo(-7, torsoY + 18);
        ctx.lineTo(7, torsoY + 18);
        ctx.lineTo(11, torsoY + 110);
        ctx.lineTo(0, torsoY + 125);
        ctx.lineTo(-11, torsoY + 110);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
      }
    }

    // 3. ARMS
    const armW = 24;
    const shY = torsoY + 22;

    // Left Arm
    ctx.save();
    ctx.translate(-torsoW / 2 + 8, shY);
    ctx.rotate(D(q.armL[0] || 0));
    ctx.fillStyle = c.outfit.shirt;
    ctx.strokeStyle = C.ink;
    ctx.lineWidth = 4;
    rr(-armW / 2, 0, armW, 110, 10);
    ctx.fill();
    ctx.stroke();

    // Left Forearm
    ctx.translate(0, 100);
    ctx.rotate(D(q.armL[1] || 0));
    rr(-armW / 2, 0, armW, 95, 10);
    ctx.fill();
    ctx.stroke();
    // Hand
    ctx.fillStyle = c.skin;
    circle(0, 105, 16, c.skin, C.ink, 3);
    ctx.restore();

    // Right Arm
    ctx.save();
    ctx.translate(torsoW / 2 - 8, shY);
    ctx.rotate(-D(q.armR[0] || 0));
    ctx.fillStyle = c.outfit.shirt;
    ctx.strokeStyle = C.ink;
    ctx.lineWidth = 4;
    rr(-armW / 2, 0, armW, 110, 10);
    ctx.fill();
    ctx.stroke();

    // Right Forearm
    ctx.translate(0, 100);
    ctx.rotate(-D(q.armR[1] || 0));
    rr(-armW / 2, 0, armW, 95, 10);
    ctx.fill();
    ctx.stroke();
    // Hand
    ctx.fillStyle = c.skin;
    circle(0, 105, 16, c.skin, C.ink, 3);
    ctx.restore();

    // 4. NECK & HEAD
    const neckY = torsoY;
    ctx.save();
    ctx.translate(0, neckY);
    ctx.rotate(D(q.head[0] || 0));

    // Neck
    ctx.fillStyle = c.skin;
    ctx.strokeStyle = C.ink;
    ctx.lineWidth = 3;
    rr(-14, -30, 28, 35, 6);
    ctx.fill();
    ctx.stroke();

    // Head Oval (center at y = -75)
    const headCy = -75;
    const headRx = 44;
    const headRy = 52;

    ctx.fillStyle = c.skin;
    ctx.strokeStyle = C.ink;
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.ellipse(0, headCy, headRx, headRy, 0, 0, TAU);
    ctx.fill();
    ctx.stroke();

    // Ears
    circle(-headRx - 4, headCy + 4, 11, c.skin, C.ink, 3);
    circle(headRx + 4, headCy + 4, 11, c.skin, C.ink, 3);

    // EYES & GAZE
    const eyeY = headCy - 2;
    const eyeSpacing = 22;
    const gazeX = (q.gaze[0] || 0) * 4;
    const gazeY = (q.gaze[1] || 0) * 3;

    for (const side of [-1, 1]) {
      const ex = side * eyeSpacing;
      if (blink >= 0.85) {
        // Closed eye / joyful arc
        ctx.strokeStyle = C.ink;
        ctx.lineWidth = 4;
        ctx.beginPath();
        if (q.mood === 'smile') {
          ctx.arc(ex, eyeY, 8, Math.PI + 0.2, -0.2);
        } else {
          ctx.moveTo(ex - 8, eyeY);
          ctx.lineTo(ex + 8, eyeY);
        }
        ctx.stroke();
      } else {
        // Open Eye
        circle(ex, eyeY, 8, C.white, C.ink, 2.5);
        // Pupil
        circle(ex + gazeX, eyeY + gazeY, 4.5, C.ink);
        // Catchlight
        circle(ex + gazeX + 1.5, eyeY + gazeY - 1.5, 1.5, C.white);

        // Eyebrows
        const browLift = q.mood === 'shock' ? -7 : (q.mood === 'smile' ? -3 : 0);
        ctx.strokeStyle = C.ink;
        ctx.lineWidth = 3.5;
        ctx.beginPath();
        ctx.moveTo(ex - 9, eyeY - 14 + browLift);
        ctx.lineTo(ex + 9, eyeY - 14 + browLift - side * 1.5);
        ctx.stroke();
      }
    }

    // Glasses if equipped
    if (c.outfit.accessories.includes('glasses')) {
      ctx.strokeStyle = C.ink;
      ctx.lineWidth = 3.5;
      circle(-eyeSpacing, eyeY, 14, null, C.ink, 3.5);
      circle(eyeSpacing, eyeY, 14, null, C.ink, 3.5);
      line([[-eyeSpacing + 14, eyeY], [eyeSpacing - 14, eyeY]], C.ink, 3.5);
    }

    // NOSE
    ctx.strokeStyle = C.ink;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(0, headCy - 2);
    ctx.lineTo(4, headCy + 14);
    ctx.lineTo(-2, headCy + 16);
    ctx.stroke();

    // MOUTH
    const mouthY = headCy + 30;
    ctx.strokeStyle = C.ink;
    ctx.lineWidth = 3.5;
    ctx.beginPath();
    if (q.mood === 'smile') {
      ctx.arc(0, mouthY - 4, 14, 0.2, Math.PI - 0.2);
    } else if (q.mood === 'shock') {
      ctx.ellipse(0, mouthY, 6, 10, 0, 0, TAU);
      ctx.fillStyle = '#6B2A2A';
      ctx.fill();
    } else if (q.mood === 'worried') {
      ctx.arc(0, mouthY + 10, 12, Math.PI + 0.3, -0.3);
    } else {
      ctx.moveTo(-10, mouthY);
      ctx.lineTo(10, mouthY);
    }
    ctx.stroke();

    // HAIR
    ctx.fillStyle = c.hair.color;
    ctx.strokeStyle = C.ink;
    ctx.lineWidth = 4;
    ctx.beginPath();
    // Clean modern vector hairline
    ctx.arc(0, headCy - 12, headRx + 4, Math.PI * 0.85, Math.PI * 2.15);
    ctx.lineTo(headRx + 4, headCy - 6);
    ctx.lineTo(14, headCy - headRy + 2);
    ctx.lineTo(-headRx - 4, headCy - 6);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    ctx.restore(); // neck & head
    ctx.restore(); // torso
    ctx.restore(); // character root
  }
}

