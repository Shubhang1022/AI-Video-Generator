// Shot definitions for Illustrated Storytelling (2D Editorial Animation)
import { ctx, W, H, C, lerp, seg, eo, eio, eob, clamp, shadowCard, rr } from './core/lib.js';
import { L, T } from './core/timing.js';
import { VectorCharacter } from './core/character.js';
import { drawOfficeBackground, drawOfficeForeground, drawOfficeSet } from './core/sets.js';
import { drawTopPill, drawClimaxCard } from './core/typography.js';

export function buildShots() {
  const S = [], CUES = [];
  const add = (o) => (S.push(o), o);
  const cue = (t, type, o = {}) => CUES.push({ t: +t.toFixed(3), type, ...o });

  const cut = (i) => (i === 0 ? 0 : L(i) - 0.05);

  // Character Configuration: Arjun (Natural editorial proportions)
  const arjun = new VectorCharacter({
    name: 'Arjun',
    gender: 'male',
    skin: C.skinWarm1,
    hair: { style: 'short_part', color: C.ink },
    outfit: {
      shirt: C.teal,
      collar: C.white,
      jacket: null,
      pants: C.blue,
      shoes: C.brownDark,
      accessories: ['glasses', 'watch']
    },
    scale: 1.05
  });

  // ═══════════════════════════════════════════════════════════════════
  // SHOT 1: THE BUSY TRAP (0.00s – Line 1)
  // "Most people spend eight hours busy, but accomplish very little."
  // ═══════════════════════════════════════════════════════════════════
  {
    const st = cut(0);
    add({
      id: 'S01',
      at: st,
      note: 'Wide office: Arjun at his desk, head in hands, tired under endless tasks.',
      draw(lt, d, t) {
        // Slow subtle camera zoom
        const sc = lerp(1.0, 1.04, eio(lt / d));
        ctx.save();
        ctx.translate(W / 2, H / 2);
        ctx.scale(sc, sc);
        ctx.translate(-W / 2, -H / 2);

        // 1. Office Background (wall, window, chair, plant)
        drawOfficeBackground(t);

        // 2. Arjun seated in chair behind desk
        arjun.pose({
          spine: [12, 0],
          head: [14, 0],
          armL: [40, 55],
          armR: [40, 55],
          blink: 0,
          mood: 'worried'
        });
        arjun.draw(640, 1420, 1.0, t);

        // 3. Office Foreground (desk surface, laptop, coffee mug)
        drawOfficeForeground(t);

        ctx.restore();

        // Editorial Top Badge
        drawTopPill('THE BUSY TRAP', W / 2, 160, eob(seg(lt, 0.3, 0.7)), C.gold);
      }
    });
    cue(st + 0.1, 'slide');
    cue(st + 1.2, 'tap');
  }

  // ═══════════════════════════════════════════════════════════════════
  // SHOT 2: ENDLESS EMAILS (Line 1 – Line 2)
  // "Arjun sat at his desk answering endless emails, feeling completely drained."
  // ═══════════════════════════════════════════════════════════════════
  {
    const st = cut(1);
    add({
      id: 'S02',
      at: st,
      note: 'Medium close-up: Floating notification cards pop up, Arjun overwhelmed.',
      draw(lt, d, t) {
        drawOfficeBackground(t);

        const typePhase = Math.sin(lt * 12);
        const typing = lt < 2.5;

        arjun.pose({
          spine: [8, 0],
          head: [typing ? 10 : -4, 0],
          armL: typing ? [32 + typePhase * 8, 50] : [18, 30],
          armR: typing ? [32 - typePhase * 8, 50] : [18, 30],
          mood: typing ? 'neutral' : 'worried',
          gaze: [0, typing ? 0.3 : -0.2]
        });
        arjun.draw(640, 1420, 1.05, t);

        drawOfficeForeground(t);

        // Floating Editorial Email Cards (Placed in upper open area y: 380 to 580)
        const c1K = eob(seg(lt, 0.5, 1.0));
        if (c1K > 0) {
          ctx.save();
          ctx.translate(280, 420);
          ctx.scale(c1K, c1K);
          shadowCard(-160, -50, 320, 100, 16, C.paperWarm);
          ctx.fillStyle = C.burgundy;
          rr(-140, -32, 28, 28, 8);
          ctx.fill();
          ctx.font = '800 24px Inter, sans-serif';
          ctx.fillStyle = C.ink;
          ctx.fillText('URGENT: Review Q3', -95, -12);
          ctx.font = '500 18px Inter, sans-serif';
          ctx.fillStyle = C.sub;
          ctx.fillText('14 unread messages', -95, 18);
          ctx.restore();
        }

        const c2K = eob(seg(lt, 1.8, 2.3));
        if (c2K > 0) {
          ctx.save();
          ctx.translate(800, 380);
          ctx.scale(c2K, c2K);
          shadowCard(-160, -50, 320, 100, 16, C.paperWarm);
          ctx.fillStyle = C.teal;
          rr(-140, -32, 28, 28, 8);
          ctx.fill();
          ctx.font = '800 24px Inter, sans-serif';
          ctx.fillStyle = C.ink;
          ctx.fillText('New Meeting Added', -95, -12);
          ctx.font = '500 18px Inter, sans-serif';
          ctx.fillStyle = C.sub;
          ctx.fillText('Calendar full all day', -95, 18);
          ctx.restore();
        }

        drawTopPill('ENDLESS DISTRACTIONS', W / 2, 160, eob(seg(lt, 0.2, 0.6)), '#F87171');
      }
    });
    cue(st + 0.5, 'slide');
    cue(st + 1.8, 'slide');
  }

  // ═══════════════════════════════════════════════════════════════════
  // SHOT 3: THE NOON RULE (Line 2 – Line 3)
  // "Then he tried one simple rule: finish the single hardest task before noon."
  // ═══════════════════════════════════════════════════════════════════
  {
    const st = cut(2);
    add({
      id: 'S03',
      at: st,
      note: 'Hero Rule Card lands cleanly, Arjun looks up with bright realization.',
      draw(lt, d, t) {
        drawOfficeBackground(t);

        // Arjun looking up, motivated & smiling
        arjun.pose({
          spine: [2, 0],
          head: [-4, 0],
          armL: [20, 30],
          armR: [20, 30],
          mood: 'smile',
          gaze: [0, -0.4]
        });
        arjun.draw(640, 1420, 1.05, t);

        drawOfficeForeground(t);

        // Large Editorial Rule Card (Placed in open upper space y: 440)
        const cardK = eob(seg(lt, 0.4, 0.9));
        if (cardK > 0) {
          ctx.save();
          ctx.translate(W / 2, 440);
          ctx.scale(cardK, cardK);
          shadowCard(-380, -120, 760, 240, 28, C.white);

          // Card Header Pill
          ctx.fillStyle = C.teal;
          rr(-340, -92, 170, 34, 17);
          ctx.fill();
          ctx.font = '800 18px Inter, sans-serif';
          ctx.fillStyle = C.white;
          ctx.textAlign = 'center';
          ctx.fillText('THE GOLDEN RULE', -255, -70);

          // Big Rule Text
          ctx.font = '900 44px Inter, sans-serif';
          ctx.fillStyle = C.ink;
          ctx.textAlign = 'left';
          ctx.fillText('HARDEST TASK', -340, -18);

          ctx.fillStyle = C.gold;
          ctx.fillText('BEFORE 12:00 PM', -340, 38);

          ctx.font = '600 22px Inter, sans-serif';
          ctx.fillStyle = C.sub;
          ctx.fillText('One single priority. Zero distractions.', -340, 84);

          ctx.restore();
        }

        drawTopPill('THE CLARITY SHIFT', W / 2, 160, eob(seg(lt, 0.2, 0.6)), C.gold);
      }
    });
    cue(st + 0.4, 'chime');
  }

  // ═══════════════════════════════════════════════════════════════════
  // SHOT 4: RESULTS DOUBLED (Line 3 – Line 4)
  // "Within two weeks, his stress vanished... and his productivity doubled."
  // ═══════════════════════════════════════════════════════════════════
  {
    const st = cut(3);
    add({
      id: 'S04',
      at: st,
      note: 'Arjun standing confidently holding coffee mug, peaceful office sunlight.',
      draw(lt, d, t) {
        const panX = lerp(-20, 20, eio(lt / d));
        ctx.save();
        ctx.translate(panX, 0);

        // Office background
        drawOfficeBackground(t);

        // Arjun standing on the floor beside the plant (feet at y = 1480)
        arjun.pose({
          spine: [0, 0],
          head: [-2, 0],
          armL: [14, 22],
          armR: [32, 70],
          mood: 'smile',
          gaze: [0.3, 0]
        });
        arjun.draw(420, 1480, 1.05, t);

        // Mug in Arjun's hand
        ctx.fillStyle = C.burgundy;
        ctx.strokeStyle = C.ink;
        ctx.lineWidth = 3;
        rr(465, 1150, 32, 38, 6);
        ctx.fill();
        ctx.stroke();

        // Desk on right
        drawOfficeForeground(t);

        ctx.restore();

        // 2x Result Badge (y: 420)
        const badgeK = eob(seg(lt, 0.6, 1.1));
        if (badgeK > 0) {
          ctx.save();
          ctx.translate(760, 420);
          ctx.scale(badgeK, badgeK);
          shadowCard(-140, -85, 280, 170, 24, C.paperWarm);
          ctx.font = '900 64px Inter, sans-serif';
          ctx.fillStyle = C.teal;
          ctx.textAlign = 'center';
          ctx.fillText('2X', 0, -10);
          ctx.font = '800 20px Inter, sans-serif';
          ctx.fillStyle = C.ink;
          ctx.fillText('PRODUCTIVITY', 0, 36);
          ctx.font = '600 17px Inter, sans-serif';
          ctx.fillStyle = C.sage;
          ctx.fillText('STRESS: ZERO', 0, 64);
          ctx.restore();
        }

        drawTopPill('CALM & CONFIDENT', W / 2, 160, eob(seg(lt, 0.2, 0.6)), C.sage);
      }
    });
    cue(st + 0.3, 'mug');
    cue(st + 0.6, 'slide');
  }

  // ═══════════════════════════════════════════════════════════════════
  // SHOT 5: EDITORIAL CLIMAX (Line 4 – End)
  // "Stop managing your time. Start protecting your focus."
  // ═══════════════════════════════════════════════════════════════════
  {
    const st = cut(4);
    add({
      id: 'S05',
      at: st,
      note: 'Grand editorial climax card with warm burgundy and gold palette.',
      draw(lt, d, t) {
        drawOfficeBackground(t);

        // Arjun standing proudly in center (feet at y = 1520)
        arjun.pose({
          spine: [0, 0],
          head: [-2, 0],
          armL: [16, 26],
          armR: [16, 26],
          mood: 'smile'
        });
        arjun.draw(W / 2, 1520, 1.05, t);

        drawOfficeForeground(t);

        // Climax Brand Card placed cleanly above head (y = 440)
        const ctaK = eob(seg(lt, 0.5, 1.1));
        drawClimaxCard(
          'STOP MANAGING TIME',
          'PROTECT YOUR FOCUS',
          W / 2,
          440,
          ctaK,
          C.burgundy,
          C.gold
        );
      }
    });
    cue(st + 0.5, 'chime');
  }

  return { shots: S, cues: CUES };
}
