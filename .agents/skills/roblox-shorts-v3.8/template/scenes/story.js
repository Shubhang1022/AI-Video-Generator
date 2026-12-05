import {
  setThree,
  T,
  D,
  cl,
  Classic,
  metro,
  grade,
  renderShot,
  loadFonts,
  loadMouth,
  direct,
  captions,
  box,
  tree,
  texturize,
  mouthAt,
} from '../lib/blocky/index.js';
import powerArenaMod from '../custom/power-arena.js';
import eliBedroomMod from '../custom/eli-bedroom.js';
import mansionVaultMod from '../custom/mansion-vault.js';
import victorFlameMod from '../custom/victor-flame.js';
import zeroMarkMod from '../custom/zero-mark.js';
import awakenedSealMod from '../custom/awakened-seal.js';
import arenaMonitorMod from '../custom/arena-monitor.js';
import eyesClimaxMod from '../custom/eyes-climax-fx.js';
import dynamicSkyMod from '../custom/dynamic-sky.js';

function smoothstep(a, b, x) {
  const t = cl((x - a) / Math.max(1e-5, b - a), 0, 1);
  return t * t * (3 - 2 * t);
}

function easeInOutCubic(t) {
  t = cl(t, 0, 1);
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}

function lerp(a, b, t) {
  return a + (b - a) * t;
}

function lerpVec(A, B, t) {
  return [lerp(A[0], B[0], t), lerp(A[1], B[1], t), lerp(A[2], B[2], t)];
}

function makeSkyTex(topHex, bottomHex) {
  const c = document.createElement('canvas');
  c.width = 4;
  c.height = 256;
  const g = c.getContext('2d');
  const gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, topHex);
  gr.addColorStop(1, bottomHex);
  g.fillStyle = gr;
  g.fillRect(0, 0, 4, 256);
  const tex = new T.CanvasTexture(c);
  tex.colorSpace = T.SRGBColorSpace;
  return tex;
}

// Builds a 3D glowing 0 -> Infinity (∞) continuous neon珠 ribbon that morphs smoothly as wrist tilts
function buildMorphGlyph() {
  const group = new T.Group();
  const N = 48;
  const nodes = [];
  const geo = new T.SphereGeometry(0.052, 8, 6);
  const mat = new T.MeshStandardMaterial({
    color: '#e0f2fe',
    emissive: '#38bdf8',
    emissiveIntensity: 2.2,
    roughness: 0.18,
    metalness: 0.25,
  });
  for (let i = 0; i < N; i++) {
    const m = new T.Mesh(geo, mat);
    group.add(m);
    nodes.push(m);
  }
  const coreLight = new T.PointLight('#fbbf24', 0, 7.5);
  coreLight.position.set(0, 0, 0.2);
  group.add(coreLight);
  group.userData = { nodes, mat, coreLight, N };
  return group;
}

function updateMorphGlyph(group, uRotate, uMorph, timeSec, pulseIntensity = 1.0) {
  const { nodes, mat, coreLight, N } = group.userData;
  const R = 0.28;
  const rotZ = lerp(0, Math.PI * 0.5, cl(uRotate, 0, 1));
  const morph = cl(uMorph, 0, 1);

  // Palette shifts cleanly from cold steel-cyan '0' to blazing gold '∞'
  const cCyan = new T.Color('#7dd3fc');
  const cGold = new T.Color('#fef08a');
  const eCyan = new T.Color('#38bdf8');
  const eGold = new T.Color('#ffaa00');
  mat.color.copy(cCyan).lerp(cGold, morph);
  mat.emissive.copy(eCyan).lerp(eGold, morph);
  mat.emissiveIntensity = lerp(1.9, 3.6 * pulseIntensity, morph);
  coreLight.intensity = morph * 3.8 * pulseIntensity;

  for (let i = 0; i < N; i++) {
    const th = (i / N) * Math.PI * 2;
    // Shape A (m = 0): crisp vertical oval '0'
    const zx = R * 0.62 * Math.cos(th);
    const zy = R * 1.12 * Math.sin(th);

    // Rotate oval 90° smoothly as Eli tilts his wrist
    const rzX = zx * Math.cos(rotZ) - zy * Math.sin(rotZ);
    const rzY = zx * Math.sin(rotZ) + zy * Math.cos(rotZ);

    // Shape B (m = 1): true horizontal Bernoulli lemniscate '∞'
    const denom = 1 + Math.sin(th) * Math.sin(th);
    const ix = (R * 1.38 * Math.cos(th)) / denom;
    const iy = (R * 1.18 * Math.sin(th) * Math.cos(th)) / denom;
    const iz = Math.sin(th * 2 + timeSec * 4) * 0.025 * morph;

    nodes[i].position.set(lerp(rzX, ix, morph), lerp(rzY, iy, morph), iz);
    const wave = 1.0 + 0.16 * Math.sin(th * 2 - timeSec * 7) * morph;
    nodes[i].scale.setScalar(wave);
  }
}

const AX = 600;
const BX = 1000;
const VX = 1400;

export default {
  async create({ THREE, scene }) {
    setThree(THREE);
    await loadFonts();

    globalThis.FK_WORLDCUT = false;
    globalThis.FK_NATURAL = false;
    globalThis.FK_PHOTO_BACKGROUND = false;
    globalThis.FK_LAYOUT = 'cross,square';

    // ── ACT 1 WORLD (00:00–00:13.50): Sunlit Metro Town (Preserved) ──
    const w = metro({
      seed: 7,
      need: ['cafe', 'store', 'school', 'library', 'town hall'],
      walkers: 32,
      cars: 14,
      theme: 'sunny',
    });
    scene.add(w.root);
    scene.fog = w.fog;

    // Remove static built-in skyDome/clouds inside metro root so dynamicSky owns the sky cleanly for 60s
    const removeSkyOld = [];
    w.root.traverse((o) => {
      if (o.isMesh && (o.userData?.skyDome || o.userData?.sky || (o.geometry?.type === 'SphereGeometry' && (o.geometry.parameters?.radius ?? 0) > 200))) {
        removeSkyOld.push(o);
      }
    });
    for (const o of removeSkyOld) {
      o.visible = false;
      o.userData.fx = true;
      o.removeFromParent();
    }

    const sky = dynamicSkyMod.buildDynamicSky({ T });
    scene.add(sky.root);

    w.root.updateMatrixWorld(true);
    for (const ch of [...w.root.children]) {
      const p = new T.Vector3();
      ch.getWorldPosition(p);
      if (ch.userData?.photoTree || ch.userData?.tree) {
        if (p.x > 10 && p.x < 56 && p.z > 16 && p.z < 30) ch.visible = false;
        continue;
      }
      if (!ch.userData?.building && !ch.userData?.vehicle && !ch.userData?.castRoot && !ch.userData?.townNet && !ch.userData?.backdrop) {
        const bb = new T.Box3().setFromObject(ch);
        if (!bb.isEmpty()) {
          const c = bb.getCenter(new T.Vector3());
          const sz = bb.getSize(new T.Vector3());
          if (c.x > 33 && c.x < 49 && c.z > 16.5 && c.z < 26.5 && sz.y > 0.6 && sz.y < 14 && sz.x < 8 && sz.z < 8) {
            ch.visible = false;
          }
        }
      }
    }

    const skylineGroup = new T.Group();
    const towerColors = ['#e8b25a', '#6f9fd8', '#8fc7a1', '#d9695f', '#c98bb9', '#f1e3b8', '#68b0ab', '#e39a5b'];
    const midBlocks = [
      [-85, -62, 18, 28, 16, 0], [-56, -68, 22, 36, 18, 1], [-22, -60, 16, 24, 16, 2],
      [14, -64, 20, 42, 18, 3], [52, -62, 18, 30, 16, 4], [88, -68, 22, 34, 18, 5],
      [-78, 66, 20, 26, 16, 6], [-42, 70, 18, 32, 16, 1], [68, 66, 20, 38, 18, 2],
      [104, 62, 18, 28, 16, 7], [-110, 44, 16, 22, 16, 3], [-108, -44, 18, 26, 16, 0],
    ];
    for (const [bx, bz, bw, bh, bd, ci] of midBlocks) {
      const col = towerColors[ci % towerColors.length];
      box(skylineGroup, bw, bh, bd, col, bx, bh / 2, bz, ci % 2 ? 'brick' : 'concrete');
      box(skylineGroup, bw + 1.2, 0.8, bd + 1.2, '#f1f5f9', bx, bh + 0.4, bz);
      for (let wy = 7; wy < bh - 3; wy += 5) {
        const wStrip = box(skylineGroup, bw - 3, 2.2, bd + 0.25, '#3b5b82', bx, wy, bz);
        wStrip.userData.tex = 'none';
      }
      skylineGroup.add(tree(bx + bw * 0.68, bz + (bz > 0 ? -bd * 0.65 : bd * 0.65), 1.35, '#439640'));
    }
    texturize(skylineGroup);
    scene.add(skylineGroup);

    // ── ACT 2 WORLD (AX = 600): Vibrant Sunlit Power Testing Arena ──
    const arenaRoot = powerArenaMod.build({ T });
    arenaRoot.position.set(AX, 0, 0);
    const arenaHemi = new T.HemisphereLight('#f0f9ff', '#3b82f6', 2.05);
    const arenaSun = new T.DirectionalLight('#fffaf0', 2.55);
    arenaSun.position.set(-18, 38, 26);
    arenaSun.castShadow = true;
    arenaSun.shadow.mapSize.set(2048, 2048);
    Object.assign(arenaSun.shadow.camera, { left: -32, right: 32, top: 32, bottom: -32, far: 140 });
    arenaSun.target.position.set(0, 0, -2);
    const arenaFill = new T.DirectionalLight('#dbeafe', 1.05);
    arenaFill.position.set(14, 16, 24);
    arenaFill.target.position.set(0, 4, 0);
    arenaRoot.add(arenaHemi, arenaSun, arenaSun.target, arenaFill, arenaFill.target);
    arenaRoot.visible = false;
    scene.add(arenaRoot);

    // ── ACT 4 & 6 WORLD (BX = 1000): Moonlit Indigo Bedroom ──
    const bedroomRoot = eliBedroomMod.build({ T });
    bedroomRoot.position.set(BX, 0, 0);
    const bedHemi = new T.HemisphereLight('#e0e7ff', '#312e81', 1.85);
    const bedKey = new T.DirectionalLight('#dbeafe', 1.55);
    bedKey.position.set(8, 16, 16);
    bedKey.target.position.set(0, 3, 1);
    const bedAura = new T.PointLight('#fbbf24', 0, 20);
    bedAura.position.set(0.4, 4.4, 2.6);
    bedroomRoot.add(bedHemi, bedKey, bedKey.target, bedAura);
    bedroomRoot.visible = false;
    scene.add(bedroomRoot);

    // ── ACT 5 WORLD (VX = 1400): Victor's Mansion Vault ──
    const vaultRoot = mansionVaultMod.build({ T });
    vaultRoot.position.set(VX, 0, 0);
    const vaultHemi = new T.HemisphereLight('#fef3c7', '#1e293b', 1.75);
    const vaultKey = new T.DirectionalLight('#fff7ed', 2.15);
    vaultKey.position.set(10, 18, 16);
    vaultKey.target.position.set(0, 3.5, -4);
    vaultRoot.add(vaultHemi, vaultKey, vaultKey.target);
    vaultRoot.visible = false;
    scene.add(vaultRoot);

    const S = {
      w,
      sky,
      skylineGroup,
      arenaRoot,
      bedroomRoot,
      vaultRoot,
      arenaHemi,
      arenaSun,
      arenaFill,
      bedHemi,
      bedKey,
      bedAura,
      vaultHemi,
      vaultKey,
      fogArena: new T.Fog('#80d0fd', 120, 460),
      fogBedroom: new T.Fog('#254d9c', 60, 260),
      fogVault: new T.Fog('#244792', 60, 260),
      cSunDay: new T.Color('#fffaf0'),
      cSunCool: new T.Color('#dbeafe'),
      cFogDay: new T.Color('#80d0fd'),
      cFogBreeze: new T.Color('#7caad9'),
      cFogDusk: new T.Color('#446cb8'),
      mouth: await loadMouth(),
      mood: w.mood,
      eliHeadProj: null,
      palmWorld: new T.Vector3(),
      hud: { mode: null, te: 0 },
      climaxActive: false,
      climaxTe: 0,
    };

    const addChar = (o) => {
      const c = Classic(o);
      c.planned = true;
      scene.add(c.root);
      return c;
    };

    // Hero Cast
    S.eli = addChar({
      name: 'eli',
      top: { kind: 'hoodie', color: '#dc2626' },
      pants: { kind: 'jeans' },
      hair: { style: 'messy', color: '#1e1a18' },
      seed: 101,
    });

    S.noah = addChar({
      name: 'noah',
      top: { kind: 'zip', color: '#f59e0b' },
      pants: { kind: 'jeans' },
      hair: { style: 'swept', color: '#4b3222' },
      seed: 102,
    });

    S.victor = addChar({
      name: 'victor',
      top: { kind: 'suit', color: '#1e1b4b', inner: '#f8fafc', tie: '#d97706' },
      pants: { kind: 'plain', color: '#111827' },
      hair: { style: 'swept', color: '#efd060' },
      wear: [['crown', '#f2c230'], ['cape', '#991b1b']],
      seed: 103,
    });

    S.professor = addChar({
      name: 'professor',
      top: { kind: 'labcoat', color: '#f4f6f9', inner: '#334155', tie: '#1d4ed8' },
      pants: { kind: 'plain', color: '#272a34' },
      hair: { style: 'swept', color: '#9ca3af' },
      wear: [['beard', '#9ca3af'], ['glasses', '#22242a', '#dbeafe']],
      seed: 104,
    });

    S.zara = addChar({
      name: 'zara',
      top: { kind: 'jacket', color: '#ec4899' },
      pants: { kind: 'jeans', color: '#334155' },
      hair: { style: 'ponytail', color: '#1e1b4b' },
      wear: [['headphones']],
      seed: 105,
    });

    S.max = addChar({
      name: 'max',
      top: { kind: 'tee', color: '#06b6d4' },
      pants: { kind: 'jeans', color: '#1e293b' },
      hair: { style: 'curly', color: '#18181b' },
      seed: 106,
    });

    S.father = addChar({
      name: 'father',
      top: { kind: 'suit', color: '#0f172a', inner: '#fef3c7', tie: '#b91c1c' },
      pants: { kind: 'plain', color: '#090d16' },
      hair: { style: 'slick', color: '#374151' },
      wear: [['beard', '#374151'], ['glasses', '#d97706', '#fde68a']],
      seed: 107,
    });

    // Arena Cheering Spectators (placed on outer stadium ring / bleachers)
    const specSpecs = [
      ['spec1', '#10b981', 'messy', '#3b2416', -9.2, -5.8, 32],
      ['spec2', '#8b5cf6', 'ponytail', '#1f1916', -6.8, -8.2, 18],
      ['spec3', '#3b82f6', 'swept', '#d97706', -3.8, -9.8, 10],
      ['spec4', '#f43f5e', 'long', '#111827', 4.2, -9.6, -12],
      ['spec5', '#14b8a6', 'curly', '#4b3222', 7.4, -7.8, -22],
      ['spec6', '#eab308', 'spiky', '#1f2937', 9.6, -5.0, -34],
    ];
    S.specs = specSpecs.map(([name, col, hStyle, hCol, lx, lz, yaw], idx) => {
      const c = addChar({
        name,
        top: { kind: idx % 2 === 0 ? 'hoodie' : 'tee', color: col },
        pants: { kind: 'jeans' },
        hair: { style: hStyle, color: hCol },
        seed: 210 + idx,
      });
      c.userData = { lx, lz, yaw };
      return c;
    });

    // Palm Anchors placed cleanly beyond fingertips ([0, -1.26, 0] in armR space per direct.js:369)
    S.eliPalmAnchor = new T.Object3D();
    S.eliPalmAnchor.position.set(0, -1.28, 0.04);
    S.eli.parts.armR.add(S.eliPalmAnchor);

    S.victorPalmAnchor = new T.Object3D();
    S.victorPalmAnchor.position.set(0, -1.30, 0.04);
    S.victor.parts.armR.add(S.victorPalmAnchor);

    S.victorFlame = victorFlameMod.build({ T });
    S.victorFlame.scale.setScalar(0.76);
    S.victorFlame.visible = false;
    scene.add(S.victorFlame);

    S.zaraOrb = new T.Mesh(
      new T.OctahedronGeometry(0.36, 1),
      new T.MeshStandardMaterial({ color: '#f472b6', emissive: '#ff2e93', emissiveIntensity: 2.8, roughness: 0.2 })
    );
    S.zaraOrb.position.set(0, -1.26, 0.04);
    S.zaraOrb.visible = false;
    S.zara.parts.armR.add(S.zaraOrb);

    S.maxOrb = new T.Mesh(
      new T.IcosahedronGeometry(0.36, 0),
      new T.MeshStandardMaterial({ color: '#bae6fd', emissive: '#00f2fe', emissiveIntensity: 2.8, roughness: 0.2 })
    );
    S.maxOrb.position.set(0, -1.26, 0.04);
    S.maxOrb.visible = false;
    S.max.parts.armR.add(S.maxOrb);

    S.zeroMark = zeroMarkMod.build({ T });
    S.zeroMark.scale.setScalar(0.72);
    S.zeroMark.visible = false;
    scene.add(S.zeroMark);

    S.morphGlyph = buildMorphGlyph();
    S.morphGlyph.visible = false;
    scene.add(S.morphGlyph);

    S.awakenedSeal = awakenedSealMod.build({ T });
    S.awakenedSeal.scale.setScalar(0.48);
    S.awakenedSeal.visible = false;
    scene.add(S.awakenedSeal);

    S.victorPalmWorld = new T.Vector3();

    S.cast = [
      S.eli, S.noah, S.victor, S.professor, S.zara, S.max, S.father,
      ...S.specs,
      ...(w.people ?? []),
    ];
    return S;
  },

  update(env) {
    const { state: S, scene, camera, globalT: t } = env;
    const d = direct(env, S.cast);
    const {
      eli, noah, victor, professor, zara, max, father,
      specs, w, skylineGroup, arenaRoot, bedroomRoot, vaultRoot,
    } = S;

    if (camera.far < 1600) {
      camera.far = 1600;
      camera.updateProjectionMatrix();
    }

    // Reset transient per-frame overlays & hand props
    globalThis.FK_AUTOFIX = true;
    S.hud.mode = null;
    S.hud.te = 0;
    S.climaxActive = false;
    S.climaxTe = 0;
    S.eliHeadProj = null;
    S.victorFlame.visible = false;
    S.zaraOrb.visible = false;
    S.maxOrb.visible = false;
    S.zeroMark.visible = false;
    S.morphGlyph.visible = false;
    S.awakenedSeal.visible = false;
    S.bedAura.intensity = 0;

    let camPos, camLook, camFov = 46;

    // ════════════════════════════════════════════════════════════════
    // ACT 1 (00:00 -> 13.50s): APPROVED SUNLIT CITY OPENING (PRESERVED)
    // ════════════════════════════════════════════════════════════════
    if (t < 13.50) {
      w.root.visible = true;
      skylineGroup.visible = true;
      arenaRoot.visible = false;
      bedroomRoot.visible = false;
      vaultRoot.visible = false;
      scene.fog = w.fog;

      for (const c of [victor, professor, zara, max, father, ...specs]) {
        c.root.visible = false;
        c.speak(null);
      }

      if (w.fog) {
        const dropK = smoothstep(3.0, 8.5, t);
        w.fog.near = lerp(300, 150, dropK);
        w.fog.far = lerp(1200, 680, dropK);
        w.fog.color.set('#80d0fd');
      }

      const walkStartX = 12.6;
      const walkEndX = 38.4;
      const walkStopT = 8.05;
      const walkU = cl(t / walkStopT, 0, 1);
      const eliX = lerp(walkStartX, walkEndX, walkU);
      const eliZ = 22.8;

      const noahX = 43.0;
      const noahZ = 20.8;

      const talkTurn = smoothstep(7.6, 8.5, t);
      const eliYaw = t < 9.3 ? lerp(90, 112, talkTurn) : lerp(112, 102, smoothstep(9.3, 10.0, t));

      let eliFace = 'smile';
      if (t >= 5.55 && t < 8.95) eliFace = t > 7.4 ? 'grin' : 'smile';
      else if (t >= 9.45 && t < 11.2) eliFace = 'oh';
      else if (t >= 11.2) eliFace = 'frown';

      d.show(eli, eliX, 0, eliZ, eliYaw, eliFace);

      if (t < walkStopT - 0.08) {
        const strideFade = 1 - smoothstep(walkStopT - 0.35, walkStopT - 0.08, t);
        eli.walk(t * 3.6 * 3.2, 34 * strideFade, 0);
        const headYaw = t < 6.8 ? Math.sin(t * 1.1) * 12 : lerp(Math.sin(t * 1.1) * 12, -4, smoothstep(6.8, 8.0, t));
        eli.pose({ head: [Math.sin(t * 2.1) * 3, headYaw, 0] });
      } else if (t >= 5.55 && t < 8.95) {
        const gWave = Math.sin((t - 5.55) * 4.8);
        eli.pose({
          head: [4 + Math.sin(t * 5) * 4, -6 + Math.sin(t * 2.5) * 5, Math.sin(t * 3) * 3],
          armR: [-42 + gWave * 18, -14],
          armL: [-18 + gWave * 8, 8],
          torso: [3, -4, 0],
        });
      } else {
        const reactT = smoothstep(10.5, 11.6, t);
        eli.pose({
          head: [lerp(2, -4, reactT), lerp(-6, -12, reactT), lerp(0, 6, reactT)],
          armL: [lerp(-8, -32, reactT), 12],
          armR: [lerp(-8, -32, reactT), -12],
          torso: [lerp(0, -3, reactT), -6, 0],
        });
      }

      let noahFace = 'neutral';
      if (t >= 6.8 && t < 9.45) noahFace = 'smile';
      else if (t >= 9.45 && t < 10.65) noahFace = 'laugh';
      else if (t >= 10.65) noahFace = 'grin';

      const noahYaw = lerp(-105, -72, smoothstep(6.2, 8.2, t));
      d.show(noah, noahX, 0, noahZ, noahYaw, noahFace);

      if (t >= 9.45 && t <= 13.15) {
        const laughBounce = t < 10.55 ? Math.abs(Math.sin((t - 9.45) * 14)) * 7 : 0;
        const talkSwing = Math.sin((t - 9.45) * 5.2);
        noah.pose({
          head: [-6 + laughBounce * 0.6, 8 + Math.sin(t * 3.1) * 6, Math.sin(t * 4) * 3],
          armR: [-48 + talkSwing * 22, -16],
          armL: [-16 - laughBounce * 1.5, 10],
          torso: [4 + laughBounce * 0.4, 8, 0],
        });
      } else {
        const wave = smoothstep(7.0, 7.6, t) * (1 - smoothstep(8.2, 8.8, t));
        noah.pose({
          head: [Math.sin(t * 1.8) * 3, Math.sin(t * 0.9) * 8, 0],
          armL: [-8 - wave * 82, 10 + wave * 28],
          armR: [-8 + Math.sin(t * 1.6) * 3, -6],
          torso: [Math.sin(t * 1.4) * 1.5, 6, 0],
        });
      }

      const m = mouthAt(S.mouth, t);
      if (t >= 5.45 && t <= 9.05) { eli.talking = true; eli.speak(m); } else eli.speak(null);
      if (t >= 9.40 && t <= 13.20) { noah.talking = true; noah.speak(m); } else noah.speak(null);

      if (t < 4.0) {
        const u = easeInOutCubic(t / 4.0);
        camPos = lerpVec([-116, 68, 66], [-24, 28, 28], u);
        camLook = lerpVec([28, 12, -16], [24, 5, 16], u);
        camFov = lerp(58, 52, u);
      } else if (t < 8.15) {
        const uPos = easeInOutCubic(cl((t - 4.0) / 2.25, 0, 1));
        const uLook = smoothstep(4.0, 5.0, t);
        const frontCam = [Math.min(41.2, eliX + 5.4), 4.35, 17.4];
        const frontLook = [eliX - 0.3, 3.95, 22.8];
        camPos = lerpVec([-24, 28, 28], frontCam, uPos);
        camLook = lerpVec([24, 5, 16], frontLook, uLook);
        camFov = lerp(52, 46, uPos);
      } else if (t < 9.55) {
        const u = smoothstep(8.15, 9.55, t);
        camPos = lerpVec([Math.min(41.2, eliX + 5.4), 4.35, 17.4], [40.6, 4.4, 17.0], u);
        camLook = lerpVec([eliX - 0.3, 3.95, 22.8], [38.4, 4.05, 22.8], u);
        camFov = 46;
      } else if (t < 11.75) {
        const u = smoothstep(9.55, 11.75, t);
        camPos = lerpVec([39.6, 4.4, 25.4], [39.8, 4.42, 25.2], u);
        camLook = lerpVec([43.0, 3.95, 20.8], [43.0, 3.95, 20.8], u);
        camFov = 45;
      } else {
        const u = smoothstep(11.75, 13.5, t);
        camPos = lerpVec([50.4, 4.5, 25.0], [50.0, 4.55, 25.1], u);
        camLook = lerpVec([40.4, 3.85, 21.4], [40.4, 3.85, 21.5], u);
        camFov = 54;
      }

      w.step(d, t, [[eliX, eliZ, 4.2], [noahX, noahZ, 4.2], [camPos[0], camPos[2], 3.8]]);

      eli.planned = true; noah.planned = true;
      eli.root.visible = true; noah.root.visible = true;
      env.state.camSmart = { pos: camPos, look: camLook };
      d.camFree(camPos, camLook, camFov);
      d.allowEmpty();
      S.mood('day', [camLook[0], 0, camLook[2]]);
      if (w.fog) w.fog.color.set('#80d0fd');
      scene.background = null;
      d.done();
      eli.root.visible = true; noah.root.visible = true;
      for (const c of [victor, professor, zara, max, father, ...specs]) c.root.visible = false;

    // ════════════════════════════════════════════════════════════════
    // ACT 2 & 3 (13.50 -> 39.45s): SUNLIT POWER TESTING ARENA
    // ════════════════════════════════════════════════════════════════
    } else if (t < 39.45) {
      w.root.visible = false;
      skylineGroup.visible = false;
      arenaRoot.visible = true;
      bedroomRoot.visible = false;
      vaultRoot.visible = false;
      scene.background = null;
      const uBreeze = smoothstep(30.0, 36.2, t);
      const uDusk = smoothstep(36.6, 39.45, t);
      S.arenaSun.intensity = lerp(2.65, 1.85, uBreeze) * lerp(1.0, 0.72, uDusk);
      S.arenaSun.color.copy(S.cSunDay).lerp(S.cSunCool, uBreeze * 0.65);
      S.arenaHemi.intensity = lerp(2.15, 1.78, uBreeze) * lerp(1.0, 0.85, uDusk);
      S.fogArena.color.copy(S.cFogDay).lerp(S.cFogBreeze, uBreeze).lerp(S.cFogDusk, uDusk);
      S.fogArena.near = lerp(120, 74, uBreeze);
      S.fogArena.far = lerp(460, 320, uBreeze);
      scene.fog = S.fogArena;

      father.root.visible = false;
      father.speak(null);
      const m = mouthAt(S.mouth, t);

      // Position Crowd Spectators around back semicircle (turn away & disperse after 36.2s)
      const disperseU = smoothstep(36.3, 39.2, t);
      specs.forEach((sp, i) => {
        const uData = sp.userData;
        const sx = AX + uData.lx + (uData.lx < 0 ? -disperseU * 4.5 : disperseU * 4.5);
        const sz = uData.lz - disperseU * 5.0;
        const yaw = uData.yaw + disperseU * (uData.lx < 0 ? -140 : 140);
        const face = t < 27.1 ? 'happy' : t < 31.8 ? 'shock' : t < 36.2 ? 'laugh' : 'smirk';
        d.show(sp, sx, 0, sz, yaw, face);
        if (disperseU > 0.05 && disperseU < 0.95) {
          sp.walk(disperseU * 14 + i, 28, 0);
        } else {
          const b = Math.sin(t * 4.5 + i * 1.1);
          sp.pose({
            armL: t < 27.0 ? [75 + b * 24, 18] : t < 36.2 ? [18 + b * 8, 16] : [10, 16],
            armR: t < 27.0 ? [75 - b * 24, 18] : [12, 16],
            head: [Math.sin(t * 2 + i) * 4, Math.sin(t * 1.5 + i) * 8, 0],
          });
        }
        sp.root.visible = true;
      });

      // ─ Beat 4 (13.50 -> 18.35): Professor Welcomes Teens (wide clear corridor to arch & Professor) ─
      if (t < 18.35) {
        d.show(professor, AX, 0, -4.4, 8, t < 16.5 ? 'grin' : 'happy');
        const g1 = Math.sin((t - 13.8) * 3.8);
        professor.pose({
          armL: [-48 + g1 * 14, 24],
          armR: [-52 - g1 * 16, -24],
          head: [2, Math.sin(t * 2.2) * 8, 0],
          torso: [3, Math.sin(t * 1.6) * 4, 0],
        });
        professor.talking = t >= 13.85 && t <= 18.22;
        professor.speak(professor.talking ? m : null);

        d.show(eli, AX - 4.4, 0, 1.8, 145, 'happy');
        eli.pose({ armL: [-12, 8], armR: [-12, -8], head: [-4, 10, 0] });
        d.show(victor, AX + 4.4, 0, 1.6, -145, 'smirk');
        victor.pose({ armL: [-34, -22], armR: [-34, 22], head: [0, -8, 0] });
        d.show(zara, AX + 6.4, 0, -0.8, -125, 'grin');
        zara.pose({ armL: [-28, 16], armR: [-10, -10] });
        d.show(max, AX - 6.4, 0, -0.8, 125, 'smile');
        max.pose({ armL: [-10, 10], armR: [-28, -16] });
        d.show(noah, AX - 5.2, 0, 3.6, 155, 'grin');
        noah.pose({ armL: [-16, 12], armR: [-16, -12] });

        const u1 = easeInOutCubic(smoothstep(13.50, 16.00, t));
        const u2 = smoothstep(16.00, 18.35, t);
        if (t < 16.00) {
          camPos = lerpVec([AX + 3.8, 11.8, 26.5], [AX + 0.8, 5.4, 10.6], u1);
          camLook = lerpVec([AX, 6.2, -5.0], [AX, 4.6, -4.4], u1);
          camFov = lerp(56, 48, u1);
        } else {
          camPos = lerpVec([AX + 0.8, 5.4, 10.6], [AX + 0.5, 4.8, 5.4], u2);
          camLook = [AX, 4.4, -4.4];
          camFov = lerp(48, 44, u2);
        }

      // ─ Beat 5 (18.35 -> 22.75): Victor 999 Flame Reveal (positive arm pitch thrusts flame forward-left cleanly!) ─
      } else if (t < 22.75) {
        const vT = t - 18.35;
        d.show(victor, AX + 1.2, 0, 0.4, -14, t < 20.6 ? 'laugh' : 'smirk');
        victor.pose({
          armR: [108 + Math.sin(t * 3.5) * 6, 26],
          armL: [18, 12],
          torso: [-4, -8, 0],
          head: [-4, t > 20.4 ? -12 : 4, Math.sin(t * 4) * 3],
        });
        d.still(victor);
        victor.talking = t >= 18.50 && t <= 22.66;
        victor.speak(victor.talking ? m : null);

        S.victorFlame.visible = true;
        victorFlameMod.update(S.victorFlame, { shotTe: vT, t });

        d.show(professor, AX - 2.6, 0, -4.0, 26, 'oh');
        professor.pose({ armL: [22, 16], armR: [28, 16] });
        d.show(eli, AX - 3.0, 0, 1.4, 72, t > 20.6 ? 'frown' : 'oh');
        eli.pose({ armL: [14, 10], armR: [14, 10], head: [-2, 18, 0] });
        d.show(zara, AX + 6.0, 0, -0.8, -68, 'shock');
        d.show(max, AX - 6.0, 0, -0.8, 68, 'shock');
        d.show(noah, AX - 4.8, 0, 2.8, 65, 'oh');

        S.hud.mode = 'scan999';
        S.hud.te = Math.max(0, t - 18.55);

        if (t < 20.65) {
          const u = smoothstep(18.35, 20.65, t);
          camPos = lerpVec([AX - 1.2, 3.7, 9.0], [AX - 1.0, 3.9, 8.2], u);
          camLook = [AX - 0.1, 4.15, 0.6];
          camFov = lerp(52, 50, u);
        } else {
          const u = smoothstep(20.65, 22.75, t);
          camPos = lerpVec([AX - 0.8, 4.2, 8.8], [AX - 1.0, 4.3, 8.0], u);
          camLook = lerpVec([AX - 0.7, 4.05, 0.9], [AX - 0.9, 4.05, 1.0], u);
          camFov = 50;
        }

      // ─ Beat 6 (22.75 -> 27.10): Zara & Max Powers -> Eli Steps Up (front-3/4 clear!) ─
      } else if (t < 27.10) {
        d.show(professor, AX - 2.4, 0, -4.2, 14, 'happy');
        professor.pose({ armL: [12, 10], armR: [12, 10] });
        d.show(victor, AX + 5.8, 0, 0.6, -75, 'smirk');
        victor.pose({ armL: [24, 16], armR: [24, 16] });
        d.show(noah, AX - 5.4, 0, 2.6, 52, 'oh');

        if (t < 24.45) {
          d.show(max, AX - 1.55, 0, 0.2, -8, 'grin');
          max.pose({ armR: [92, 8], armL: [20, 14], head: [-4, 8, 0] });
          d.still(max);
          S.maxOrb.visible = true;
          S.maxOrb.scale.setScalar(1.25);
          S.maxOrb.rotation.y = t * 5;

          d.show(zara, AX + 1.55, 0, 0.2, -12, 'happy');
          zara.pose({ armR: [92, 8], armL: [20, 14], head: [-4, -4, 0] });
          d.still(zara);
          S.zaraOrb.visible = true;
          S.zaraOrb.rotation.y = -t * 5;

          d.show(eli, AX - 5.2, 0, 2.2, 82, 'worried');

          const u = smoothstep(22.75, 24.45, t);
          camPos = lerpVec([AX - 0.4, 4.5, 13.6], [AX + 0.4, 4.5, 13.6], u);
          camLook = lerpVec([AX - 0.15, 3.8, 0.2], [AX + 0.15, 3.8, 0.2], u);
          camFov = 52;
        } else {
          d.show(max, AX - 5.8, 0, -0.6, 52, 'smile');
          d.show(zara, AX + 5.8, 0, -0.6, -52, 'smile');
          const walkU = cl((t - 24.45) / 1.85, 0, 1);
          const ex = lerp(AX - 4.0, AX, walkU);
          const ez = lerp(2.0, 0.3, walkU);
          const eyaw = lerp(68, 12, smoothstep(25.2, 26.8, t));
          d.show(eli, ex, 0, ez, eyaw, walkU < 0.85 ? 'worried' : 'nervous');
          if (walkU < 0.96) {
            eli.walk((t - 24.45) * 3.6 * 2.8, 30 * (1 - walkU * 0.4), 0);
          } else {
            eli.pose({
              armR: [62 * smoothstep(26.3, 27.1, t), 22],
              armL: [14, 10],
              head: [6, 0, 0],
            });
          }

          const uCam = smoothstep(24.45, 27.10, t);
          camPos = lerpVec([AX + 3.6, 4.5, 7.8], [AX + 1.4, 4.4, 6.8], uCam);
          camLook = [ex, 4.0, ez];
          camFov = lerp(50, 48, uCam);
        }

      // ─ Beat 7 (27.10 -> 31.85): ZERO Scan Shock (3/4 right shoulder forward brings ZERO dead-on inside portrait frame!) ─
      } else if (t < 31.85) {
        globalThis.FK_AUTOFIX = false;
        const zT = t - 27.10;
        d.show(eli, AX + 0.35, 0, 0.2, 24, t < 28.9 ? 'shock' : 'worried');
        const tremble = Math.sin(t * 14) * 2.5 * smoothstep(27.4, 28.2, t) * (1 - smoothstep(30.8, 31.8, t));
        eli.pose({
          armR: [88 + tremble, 6],
          armL: [14, 14],
          head: [4, -22 + tremble * 0.4, 2],
          torso: [2, -4, 0],
        });
        d.still(eli);
        eli.talking = t >= 27.50 && t <= 31.78;
        eli.speak(eli.talking ? m : null);

        S.zeroMark.visible = true;
        zeroMarkMod.update(S.zeroMark, { t, shotTe: zT });

        d.show(professor, AX - 2.6, 0, -3.8, 22, 'frown');
        professor.pose({ armL: [24, 14], armR: [24, 14] });
        d.show(victor, AX + 4.4, 0, 0.8, -72, 'grin');
        d.show(zara, AX + 5.8, 0, -0.6, -56, 'oh');
        d.show(max, AX - 5.8, 0, -0.6, 56, 'oh');
        d.show(noah, AX - 4.8, 0, 2.4, 62, 'shock');

        if (t >= 27.45) {
          S.hud.mode = 'scan0';
          S.hud.te = t - 27.45;
        }

        const u = smoothstep(27.10, 30.8, t);
        const jolt = t > 27.52 && t < 27.95 ? Math.sin(t * 58) * 0.08 : 0;
        camPos = lerpVec([AX - 0.35 + jolt, 4.4, 7.8], [AX - 0.25, 4.45, 7.0], u);
        camLook = [AX - 0.1, 4.05, 0.7];
        camFov = lerp(50, 48, u);

      // ─ Beat 8 (31.85 -> 36.20): Victor's Brutal Taunt (unobstructed two-shot) ─
      } else if (t < 36.20) {
        const laughB = Math.abs(Math.sin((t - 31.85) * 12)) * 6;
        d.show(victor, AX + 2.8, 0, 0.6, -68, t < 34.0 ? 'laugh' : 'smirk');
        victor.pose({
          armR: [76 + laughB * 1.4, 22],
          armL: [32, 18],
          head: [-6 + laughB * 0.5, -10, Math.sin(t * 6) * 4],
          torso: [4, -10, 0],
        });
        victor.talking = t >= 31.95 && t <= 36.08;
        victor.speak(victor.talking ? m : null);

        d.show(eli, AX - 0.8, 0, 0.2, 42, 'sad');
        eli.pose({
          armR: [68, 20],
          armL: [12, 8],
          head: [10, 12, 0],
          torso: [6, 4, 0],
        });
        d.still(eli);
        S.zeroMark.visible = true;
        zeroMarkMod.update(S.zeroMark, { t, shotTe: t - 27.10 });

        d.show(professor, AX - 2.6, 0, -4.0, 18, 'frown');
        d.show(zara, AX + 5.8, 0, -0.6, -54, 'smirk');
        d.show(max, AX - 5.8, 0, -0.6, 54, 'smirk');
        d.show(noah, AX - 4.6, 0, 2.4, 58, 'worried');

        const u = smoothstep(31.85, 36.20, t);
        camPos = lerpVec([AX + 1.0, 4.45, 8.2], [AX + 1.1, 4.45, 7.2], u);
        camLook = [AX + 1.0, 4.1, 0.4];
        camFov = 50;

      // ─ Beat 9 (36.20 -> 39.45): Crowd Leaves & Best Friend Noah Goes Quiet ─
      } else {
        const leaveU = smoothstep(36.20, 39.10, t);
        d.show(victor, AX + 3.2 + leaveU * 5.2, 0, 0.6 - leaveU * 4.5, -140, 'laugh');
        if (leaveU > 0.05) victor.walk(leaveU * 14, 28, 0);

        d.show(zara, AX + 5.8 + leaveU * 3.5, 0, -0.6 - leaveU * 4.2, -140, 'smirk');
        if (leaveU > 0.05) zara.walk(leaveU * 14 + 2, 26, 0);

        d.show(max, AX - 5.8 - leaveU * 3.5, 0, -0.6 - leaveU * 4.2, 140, 'smirk');
        if (leaveU > 0.05) max.walk(leaveU * 14 + 4, 26, 0);

        d.show(professor, AX - 2.6, 0, -4.4 - leaveU * 2.0, 170, 'neutral');

        d.show(eli, AX + 0.2, 0, 0.2, 18, 'sad');
        eli.pose({
          armL: [-8, 6],
          armR: [-10, -8],
          head: [18, -16, 0],
          torso: [8, 0, 0],
        });

        d.show(noah, AX - 3.6, 0, 2.2, 34, 'sad');
        noah.pose({
          armL: [-12, 8],
          armR: [-12, -8],
          head: [22, -16, 4],
          torso: [6, 8, 0],
        });

        if (t < 37.85) {
          const u = smoothstep(36.20, 37.85, t);
          camPos = lerpVec([AX + 0.2, 5.2, 8.6], [AX - 0.4, 6.4, 11.6], u);
          camLook = [AX, 3.8, 0.2];
          camFov = lerp(48, 52, u);
        } else {
          const u = smoothstep(37.85, 39.45, t);
          camPos = lerpVec([AX - 1.8, 4.4, 6.6], [AX - 2.2, 4.35, 5.8], u);
          camLook = [AX - 3.6, 4.10, 2.2];
          camFov = 45;
        }
      }

      for (const c of [eli, noah, victor, professor, zara, max]) c.root.visible = true;
      env.state.camSmart = { pos: camPos, look: camLook };
      d.camFree(camPos, camLook, camFov);
      d.allowEmpty();
      d.done();
      for (const c of [eli, noah, victor, professor, zara, max, ...specs]) c.root.visible = true;
      father.root.visible = false;

    // ════════════════════════════════════════════════════════════════
    // ACT 4 (39.45 -> 49.55s): MOONLIT BEDROOM — ZERO TILTS TO INFINITY
    // ════════════════════════════════════════════════════════════════
    } else if (t < 49.55) {
      globalThis.FK_AUTOFIX = false;
      w.root.visible = false;
      skylineGroup.visible = false;
      arenaRoot.visible = false;
      bedroomRoot.visible = true;
      vaultRoot.visible = false;
      scene.background = null;
      scene.fog = S.fogBedroom;

      for (const c of [noah, victor, professor, zara, max, father, ...specs]) {
        c.root.visible = false;
        c.speak(null);
      }

      // Sync wrist-tilt morph animation directly with spoken words ("locked sideways... into Infinity")
      const uLift = smoothstep(39.45, 41.20, t);
      const uTilt = smoothstep(45.20, 46.80, t);
      const uMorph = smoothstep(46.50, 48.10, t);
      const uSeal = smoothstep(47.10, 48.50, t);

      const eliFace = t < 41.8 ? 'sad' : t < 45.2 ? 'oh' : t < 47.4 ? 'shock' : 'determined';
      d.show(eli, BX + 0.4, 0, 1.4, 28, eliFace);

      // Angled 3/4 (+28° yaw) & mild spread (+8°) places glowing 0 -> ∞ squarely inside center-left foreground right beside Eli's face!
      const armPitch = lerp(66, 86, uLift);
      const armRoll = lerp(6, 8, uLift);
      eli.pose({
        armR: [armPitch, armRoll],
        armL: [14, 10],
        head: [lerp(10, -4, smoothstep(42.2, 46.8, t)), lerp(-16, -24, uLift), 0],
        torso: [lerp(4, -2, smoothstep(44.5, 47.5, t)), -4, 0],
      });
      d.still(eli);
      eli.speak(null);

      S.morphGlyph.visible = true;
      updateMorphGlyph(S.morphGlyph, uTilt, uMorph, t, 1.0 + uSeal * 0.4);

      if (uSeal > 0.02) {
        S.awakenedSeal.visible = true;
        awakenedSealMod.update(S.awakenedSeal, { t, shotTe: (t - 47.10) });
        S.awakenedSeal.scale.setScalar(0.26 + 0.44 * uSeal);
      }

      S.bedAura.intensity = lerp(1.0, 5.5, uMorph);

      eli.root.updateMatrixWorld(true);
      S.eliPalmAnchor.getWorldPosition(S.palmWorld);

      if (t < 44.00) {
        // Beat 10: Clear waist-up bedroom shot showing Eli's raised glowing '0' hand left + face & window right
        const u = smoothstep(39.45, 44.00, t);
        camPos = lerpVec([BX - 0.6, 4.4, 8.6], [BX - 0.3, 4.4, 7.8], u);
        camLook = [BX, 4.0, 2.0];
        camFov = lerp(50, 46, u);
      } else if (t < 48.10) {
        // Beat 11a: Unobstructed two-plane framing rotating 0 -> ∞ with comfortable left margin beside Eli's face!
        const u = smoothstep(44.00, 48.10, t);
        camPos = lerpVec([BX - 0.4, 4.4, 8.1], [BX - 0.3, 4.45, 7.4], u);
        camLook = lerpVec([BX - 0.25, 4.02, 2.0], [BX - 0.22, 4.05, 2.0], u);
        camFov = lerp(47, 43, u);
      } else {
        // Beat 11b: Radiant Infinity shockwave pullback revealing golden halo filling bedroom
        const u = easeInOutCubic(smoothstep(48.10, 49.55, t));
        const j = t < 48.55 ? Math.sin(t * 52) * 0.05 : 0;
        camPos = lerpVec([BX - 0.3 + j, 4.45, 7.4], [BX - 0.35, 4.45, 8.4], u);
        camLook = [BX - 0.15, 4.1, 1.8];
        camFov = lerp(43, 50, u);
      }

      env.state.camSmart = { pos: camPos, look: camLook };
      d.camFree(camPos, camLook, camFov);
      d.allowEmpty();
      d.done();
      eli.root.visible = true;
      for (const c of [noah, victor, professor, zara, max, father, ...specs]) c.root.visible = false;

    // ════════════════════════════════════════════════════════════════
    // ACT 5 (49.55 -> 56.70s): MANSION VAULT — INFINITY ALERT
    // ════════════════════════════════════════════════════════════════
    } else if (t < 56.70) {
      w.root.visible = false;
      skylineGroup.visible = false;
      arenaRoot.visible = false;
      bedroomRoot.visible = false;
      vaultRoot.visible = true;
      scene.background = null;
      scene.fog = S.fogVault;

      for (const c of [eli, noah, professor, zara, max, ...specs]) {
        c.root.visible = false;
        c.speak(null);
      }
      const m = mouthAt(S.mouth, t);

      if (t < 53.40) {
        // Beat 12: Father & Victor stunned as vault wall console screams INFINITY ∞ (3D wall screen unobstructed!)
        const fTurn = smoothstep(49.55, 51.0, t);
        d.show(father, VX - 2.4, 0, -4.4, lerp(140, 28, fTurn), t < 51.4 ? 'shock' : 'angry');
        father.pose({
          armR: [-58, -16],
          armL: [-22, 14],
          head: [-4, 14, 0],
          torso: [4, 12, 0],
        });
        father.talking = t >= 49.60 && t <= 53.34;
        father.speak(father.talking ? m : null);

        d.show(victor, VX + 2.4, 0, -2.6, -34, 'scared');
        victor.pose({
          armL: [-42, 18],
          armR: [-38, -18],
          head: [-4, -18, 0],
        });
        victor.speak(null);

        const u = smoothstep(49.55, 53.40, t);
        camPos = lerpVec([VX + 0.8, 4.65, 7.0], [VX + 0.3, 4.55, 6.0], u);
        camLook = [VX, 4.7, -5.0];
        camFov = 54;
      } else {
        // Beat 13: Imposing low-angle order from Father pointing fiercely forward (zero HUD over face!)
        d.show(father, VX - 2.0, 0, -4.2, 12, 'angry');
        const punch = Math.sin((t - 53.40) * 6.5) * 6;
        father.pose({
          armR: [84 + punch, 18],
          armL: [20, 12],
          head: [-6, -4, 0],
          torso: [8, 4, 0],
        });
        d.still(father);
        father.talking = t >= 53.50 && t <= 56.60;
        father.speak(father.talking ? m : null);

        d.show(victor, VX + 2.8, 0, -2.4, -38, 'shock');
        victor.pose({ armL: [-28, 14], armR: [-28, -14] });
        victor.speak(null);

        const u = smoothstep(53.40, 56.70, t);
        camPos = lerpVec([VX - 0.1, 3.25, 2.8], [VX - 0.6, 3.4, 1.8], u);
        camLook = [VX - 1.9, 4.25, -4.2];
        camFov = lerp(48, 44, u);
      }

      father.root.visible = true;
      victor.root.visible = true;
      env.state.camSmart = { pos: camPos, look: camLook };
      d.camFree(camPos, camLook, camFov);
      d.allowEmpty();
      d.done();
      father.root.visible = true;
      victor.root.visible = true;
      for (const c of [eli, noah, professor, zara, max, ...specs]) c.root.visible = false;

    // ════════════════════════════════════════════════════════════════
    // ACT 6 (56.70 -> 60.00s): GOLDEN EYES CLIMAX & CLIFFHANGER
    // ════════════════════════════════════════════════════════════════
    } else {
      globalThis.FK_AUTOFIX = false;
      w.root.visible = false;
      skylineGroup.visible = false;
      arenaRoot.visible = false;
      bedroomRoot.visible = true;
      vaultRoot.visible = false;
      scene.background = null;
      scene.fog = S.fogBedroom;

      for (const c of [noah, victor, professor, zara, max, father, ...specs]) {
        c.root.visible = false;
        c.speak(null);
      }

      const cT = t - 56.70;
      const headLift = smoothstep(56.70, 57.75, t);
      d.show(eli, BX + 0.35, 0, 1.2, 24, 'determined');
      eli.pose({
        armR: [88, 6],
        armL: [18, 16],
        head: [lerp(18, -4, headLift), -22, 0],
        torso: [0, 0, 0],
      });
      d.still(eli);
      eli.speak(null);

      S.morphGlyph.visible = true;
      updateMorphGlyph(S.morphGlyph, 1, 1, t, 1.6);
      S.awakenedSeal.visible = true;
      awakenedSealMod.update(S.awakenedSeal, { t, shotTe: 3.0 + cT });
      S.awakenedSeal.scale.setScalar(0.58);
      S.bedAura.intensity = 6.2;

      const uPush = easeInOutCubic(smoothstep(56.70, 59.85, t));
      camPos = lerpVec([BX - 0.35, 4.45, 8.6], [BX - 0.22, 4.55, 7.4], uPush);
      camLook = [BX - 0.2, 4.15, 1.5];
      camFov = lerp(50, 45, uPush);

      env.state.camSmart = { pos: camPos, look: camLook };
      d.camFree(camPos, camLook, camFov);
      d.allowEmpty();
      d.done();
      eli.root.visible = true;
      for (const c of [noah, victor, professor, zara, max, father, ...specs]) c.root.visible = false;

      // Exact lock camera first so neck projection is pixel-accurate for glowing eyes overlay!
      camera.fov = camFov;
      camera.near = 0.1;
      camera.far = 1600;
      camera.updateProjectionMatrix();
      camera.position.set(...camPos);
      camera.lookAt(...camLook);
      camera.updateMatrixWorld(true);
      eli.root.updateMatrixWorld(true);

      const neck = eli.joints?.neck;
      if (neck) {
        const pH = new T.Vector3(0, 0.72, 0.4).applyMatrix4(neck.matrixWorld).project(camera);
        const W = env.W || 1080;
        const H = env.H || 1920;
        S.eliHeadProj = {
          at: [(pH.x + 1) * 0.5 * W, (1 - pH.y) * 0.5 * H],
          r: Math.max(70, (W / 1080) * lerp(95, 155, uPush)),
        };
      }
      S.climaxActive = t >= 57.10;
      S.climaxTe = Math.max(0, t - 57.10);
    }

    // Re-lock exact camera post-d.done() across ALL acts
    camera.fov = camFov;
    camera.near = 0.1;
    camera.far = 1600;
    camera.updateProjectionMatrix();
    camera.position.set(...camPos);
    camera.lookAt(...camLook);
    camera.updateMatrixWorld(true);
    globalThis.FK_LOOK = camLook;
    env.state.look = camLook;

    // Position & orient hand-anchored world emblems cleanly toward final camera
    if (S.victorFlame.visible) {
      victor.root.updateMatrixWorld(true);
      S.victorPalmAnchor.getWorldPosition(S.victorPalmWorld);
      S.victorFlame.position.copy(S.victorPalmWorld);
      S.victorFlame.rotation.set(0, Math.atan2(camPos[0] - S.victorPalmWorld.x, camPos[2] - S.victorPalmWorld.z), 0);
    }
    if (S.zeroMark.visible || S.morphGlyph.visible || S.awakenedSeal.visible) {
      eli.root.updateMatrixWorld(true);
      S.eliPalmAnchor.getWorldPosition(S.palmWorld);
      if (S.zeroMark.visible) {
        S.zeroMark.position.copy(S.palmWorld);
        S.zeroMark.lookAt(camPos[0], camPos[1], camPos[2]);
      }
      if (S.morphGlyph.visible) {
        S.morphGlyph.position.copy(S.palmWorld);
        S.morphGlyph.lookAt(camPos[0], camPos[1], camPos[2]);
      }
      if (S.awakenedSeal.visible) {
        S.awakenedSeal.position.copy(S.palmWorld);
        S.awakenedSeal.lookAt(camPos[0], camPos[1], camPos[2]);
      }
    }

    if (camPos && S.sky) {
      dynamicSkyMod.updateDynamicSky(S.sky, { t, camPos });
      scene.background = null;
    }
  },

  render({ renderer, scene, camera, state }) {
    renderer.toneMapping = T.NoToneMapping;
    renderShot(renderer, scene, camera, { dof: state.dof });
  },

  overlay(env) {
    const { ctx, W, H, globalT: t, state: S } = env;
    grade(ctx, W, H, { look: env.state.tone ?? 'none' });

    if (S?.hud?.mode) {
      arenaMonitorMod.draw(ctx, { W, H, shotTe: S.hud.te, t, mode: S.hud.mode });
    }

    if (S?.climaxActive && S.eliHeadProj && t < 59.93) {
      eyesClimaxMod.draw(ctx, {
        W,
        H,
        shotTe: S.climaxTe,
        t,
        at: S.eliHeadProj.at,
        r: S.eliHeadProj.r,
        mode: 'glow',
      });
    }

    captions(env);

    // Subtle midnight-blue cliffhanger fade on last 2 frames (59.94 -> 60.00s) without harsh pure-black blackout
    if (t >= 59.94) {
      const uEnd = cl((t - 59.94) / 0.06, 0, 1);
      ctx.save();
      ctx.fillStyle = `rgba(12, 24, 62, ${lerp(0.18, 0.42, uEnd)})`;
      ctx.fillRect(0, 0, W, H);
      ctx.restore();
    }
  },
};
