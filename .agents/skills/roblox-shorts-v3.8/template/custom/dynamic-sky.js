// Dynamic 60s Sky, Weather, Sun, Moon, Starfield & Drifting 3D Cloud System.
// Replaces static dark HDR sky replacement with crisp vibrant daytime azure skies,
// natural cloud thickening + breeze at 30-40s, deep-blue starry night with moon (40-50s),
// and subtle golden energy luminescence on clouds & horizon during Eli's awakening (47-60s).

function cl(x, a, b) {
  return Math.max(a, Math.min(b, x));
}

function lerp(a, b, t) {
  return a + (b - a) * t;
}

function smoothstep(a, b, x) {
  const u = cl((x - a) / Math.max(1e-5, b - a), 0, 1);
  return u * u * (3 - 2 * u);
}

function rngFactory(seed = 42) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Analytical C1-continuous wind phase integral so cloud drift speed-ups never jump frames.
// Speed = 1.0 rad_scale on [0..30], ramps cleanly to 2.75 on [30..39.45], settles to 0.72 at night.
function windPhase(t) {
  if (t <= 30.0) {
    return t * 1.0;
  }
  const base30 = 30.0;
  if (t <= 39.45) {
    const dt = t - 30.0;
    const u = cl(dt / 9.45, 0, 1);
    return base30 + dt * (1.0 + 1.05 * u);
  }
  const base39 = base30 + 9.45 * 2.05;
  const dtNight = t - 39.45;
  return base39 + dtNight * 0.75;
}

function makeSunGlowTexture(T) {
  const cv = document.createElement('canvas');
  cv.width = 256;
  cv.height = 256;
  const g = cv.getContext('2d');
  const rad = g.createRadialGradient(128, 128, 4, 128, 128, 124);
  rad.addColorStop(0.0, 'rgba(255, 252, 232, 0.98)');
  rad.addColorStop(0.16, 'rgba(254, 240, 178, 0.92)');
  rad.addColorStop(0.32, 'rgba(253, 224, 118, 0.45)');
  rad.addColorStop(0.62, 'rgba(186, 230, 253, 0.14)');
  rad.addColorStop(1.0, 'rgba(186, 230, 253, 0.0)');
  g.fillStyle = rad;
  g.fillRect(0, 0, 256, 256);
  const tex = new T.CanvasTexture(cv);
  tex.colorSpace = T.SRGBColorSpace;
  return tex;
}

function makeMoonDiscTexture(T) {
  const cv = document.createElement('canvas');
  cv.width = 256;
  cv.height = 256;
  const g = cv.getContext('2d');
  g.clearRect(0, 0, 256, 256);

  // Soft silver-ivory surface clipped inside circular mask
  g.save();
  g.beginPath();
  g.arc(128, 128, 116, 0, Math.PI * 2);
  g.clip();

  const base = g.createRadialGradient(98, 94, 14, 128, 128, 124);
  base.addColorStop(0.0, '#ffffff');
  base.addColorStop(0.55, '#eef4ff');
  base.addColorStop(0.88, '#cbd8ee');
  base.addColorStop(1.0, '#9fb7de');
  g.fillStyle = base;
  g.fillRect(0, 0, 256, 256);

  // Stylized gentle lunar maria/craters
  const craters = [
    [94, 96, 24, 0.14],
    [156, 108, 18, 0.12],
    [132, 162, 28, 0.13],
    [82, 148, 14, 0.11],
    [172, 144, 12, 0.10],
    [118, 68, 13, 0.09],
  ];
  for (const [cx, cy, r, a] of craters) {
    g.fillStyle = `rgba(110, 132, 172, ${a})`;
    g.beginPath();
    g.arc(cx, cy, r, 0, Math.PI * 2);
    g.fill();
  }
  g.restore();

  const tex = new T.CanvasTexture(cv);
  tex.colorSpace = T.SRGBColorSpace;
  return tex;
}

function makeMoonHaloTexture(T) {
  const cv = document.createElement('canvas');
  cv.width = 256;
  cv.height = 256;
  const g = cv.getContext('2d');
  const rad = g.createRadialGradient(128, 128, 16, 128, 128, 124);
  rad.addColorStop(0.0, 'rgba(219, 234, 254, 0.72)');
  rad.addColorStop(0.32, 'rgba(147, 197, 253, 0.34)');
  rad.addColorStop(0.68, 'rgba(96, 165, 250, 0.10)');
  rad.addColorStop(1.0, 'rgba(59, 130, 246, 0.0)');
  g.fillStyle = rad;
  g.fillRect(0, 0, 256, 256);
  const tex = new T.CanvasTexture(cv);
  tex.colorSpace = T.SRGBColorSpace;
  return tex;
}

export function buildDynamicSky({ T }) {
  const root = new T.Group();
  root.userData = { sky: true, fx: true };

  const rng = rngFactory(2026);

  // ── 1. CONTINUOUS GRADIENT SKY DOME ──
  const domeUniforms = {
    uZenith: { value: new T.Color('#1366d9') },
    uMid: { value: new T.Color('#3092f7') },
    uHorizon: { value: new T.Color('#80d0fd') },
    uGround: { value: new T.Color('#5a98d4') },
    uSunDir: { value: new T.Vector3(-0.34, 0.28, -0.89).normalize() },
    uSunGlow: { value: 0.24 },
    uClimaxGlow: { value: 0.0 },
    uClimaxColor: { value: new T.Color('#f59e0b') },
  };

  const domeMat = new T.ShaderMaterial({
    uniforms: domeUniforms,
    side: T.BackSide,
    depthWrite: false,
    fog: false,
    vertexShader: `
      varying vec3 vDir;
      void main() {
        vDir = normalize(position);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform vec3 uZenith;
      uniform vec3 uMid;
      uniform vec3 uHorizon;
      uniform vec3 uGround;
      uniform vec3 uSunDir;
      uniform float uSunGlow;
      uniform float uClimaxGlow;
      uniform vec3 uClimaxColor;
      varying vec3 vDir;

      void main() {
        vec3 d = normalize(vDir);
        float h = d.y;

        vec3 skyCol = mix(uHorizon, uMid, smoothstep(0.0, 0.22, h));
        skyCol = mix(skyCol, uZenith, smoothstep(0.20, 0.72, h));
        if (h < 0.0) {
          skyCol = mix(uHorizon, uGround, smoothstep(0.0, -0.22, h));
        }

        // Gentle atmospheric sun scatter
        float sunCos = max(dot(d, normalize(uSunDir)), 0.0);
        skyCol += vec3(1.0, 0.93, 0.76) * (pow(sunCos, 12.0) * 0.16 + pow(sunCos, 4.0) * 0.05) * uSunGlow;

        // Subtle golden atmospheric ripple on low sky near Eli's awakening (47-60s)
        float lowBand = exp(-abs(h - 0.05) * 10.0) * smoothstep(-0.08, 0.02, h);
        skyCol = mix(skyCol, skyCol + uClimaxColor * 0.28, lowBand * uClimaxGlow);

        gl_FragColor = vec4(skyCol, 1.0);
        #include <colorspace_fragment>
      }
    `,
  });

  const dome = new T.Mesh(new T.SphereGeometry(620, 40, 28), domeMat);
  dome.userData = { skyDome: true, sky: true, fx: true };
  dome.renderOrder = -10;
  root.add(dome);

  // ── 2. DAYTIME WARM SUN DISC + CORONA ──
  const sunGroup = new T.Group();
  sunGroup.userData = { fx: true };
  const sunTex = makeSunGlowTexture(T);
  const sunMat = new T.MeshBasicMaterial({
    map: sunTex,
    transparent: true,
    opacity: 0.95,
    depthWrite: false,
    fog: false,
  });
  const sunMesh = new T.Mesh(new T.PlaneGeometry(76, 76), sunMat);
  sunMesh.userData = { fx: true };
  sunGroup.add(sunMesh);
  sunGroup.position.copy(domeUniforms.uSunDir.value).multiplyScalar(540);
  sunGroup.lookAt(0, 0, 0);
  root.add(sunGroup);

  // ── 3. CRISP TWINKLING STARFIELD (NIGHTTIME ACTS 4-6) ──
  const starCount = 360;
  const starPos = new Float32Array(starCount * 3);
  const starSize = new Float32Array(starCount);
  const starPhase = new Float32Array(starCount);
  const starTint = new Float32Array(starCount * 3);

  const starPalette = [
    new T.Color('#ffffff'),
    new T.Color('#dbeafe'),
    new T.Color('#fef3c7'),
    new T.Color('#bfdbfe'),
  ];

  for (let i = 0; i < starCount; i++) {
    let az, el;
    if (i < 75) {
      // Extra crisp constellation cluster framed inside -Z bedroom/vault window vistas
      az = -Math.PI * 0.5 + (rng() - 0.5) * 0.95;
      el = 0.03 + rng() * 0.34;
    } else {
      az = rng() * Math.PI * 2;
      el = 0.04 + Math.pow(rng(), 0.72) * 1.15;
    }
    const r = 575;
    const ce = Math.cos(el);
    starPos[i * 3] = Math.cos(az) * ce * r;
    starPos[i * 3 + 1] = Math.sin(el) * r;
    starPos[i * 3 + 2] = Math.sin(az) * ce * r;

    starSize[i] = i % 7 === 0 ? lerp(9.0, 14.0, rng()) : lerp(4.2, 8.2, rng());
    starPhase[i] = rng() * Math.PI * 2;
    const c = starPalette[i % starPalette.length];
    starTint[i * 3] = c.r;
    starTint[i * 3 + 1] = c.g;
    starTint[i * 3 + 2] = c.b;
  }

  const starGeo = new T.BufferGeometry();
  starGeo.setAttribute('position', new T.BufferAttribute(starPos, 3));
  starGeo.setAttribute('aSize', new T.BufferAttribute(starSize, 1));
  starGeo.setAttribute('aPhase', new T.BufferAttribute(starPhase, 1));
  starGeo.setAttribute('aColor', new T.BufferAttribute(starTint, 3));

  const starUniforms = {
    uTime: { value: 0 },
    uAlpha: { value: 0 },
  };
  const starMat = new T.ShaderMaterial({
    uniforms: starUniforms,
    transparent: true,
    depthWrite: false,
    fog: false,
    blending: T.AdditiveBlending,
    vertexShader: `
      attribute float aSize;
      attribute float aPhase;
      attribute vec3 aColor;
      varying float vPhase;
      varying vec3 vColor;
      void main() {
        vPhase = aPhase;
        vColor = aColor;
        vec4 mv = modelViewMatrix * vec4(position, 1.0);
        gl_Position = projectionMatrix * mv;
        gl_PointSize = clamp(aSize * (580.0 / max(20.0, -mv.z)), 2.5, 16.0);
      }
    `,
    fragmentShader: `
      uniform float uTime;
      uniform float uAlpha;
      varying float vPhase;
      varying vec3 vColor;
      void main() {
        vec2 uv = gl_PointCoord - vec2(0.5);
        float dist = length(uv);
        if (dist > 0.5) discard;
        float core = smoothstep(0.5, 0.05, dist);
        float twinkle = 0.72 + 0.28 * sin(uTime * 2.6 + vPhase);
        gl_FragColor = vec4(vColor, core * core * twinkle * uAlpha);
        #include <colorspace_fragment>
      }
    `,
  });
  const stars = new T.Points(starGeo, starMat);
  stars.userData = { fx: true };
  stars.renderOrder = -8;
  root.add(stars);

  // ── 4. VISIBLE GLOWING NIGHT MOON (FRAMED IN BEDROOM WINDOW + PENTHOUSE SKY) ──
  const moonGroup = new T.Group();
  moonGroup.userData = { fx: true };
  const moonHaloMat = new T.MeshBasicMaterial({
    map: makeMoonHaloTexture(T),
    color: new T.Color('#dbeafe'),
    transparent: true,
    opacity: 0.0,
    depthWrite: false,
    fog: false,
    blending: T.AdditiveBlending,
  });
  const moonHalo = new T.Mesh(new T.PlaneGeometry(72, 72), moonHaloMat);
  moonHalo.userData = { fx: true };

  const moonDiscMat = new T.MeshBasicMaterial({
    map: makeMoonDiscTexture(T),
    color: new T.Color('#f8fafc'),
    transparent: true,
    opacity: 0.0,
    depthWrite: false,
    fog: false,
  });
  const moonDisc = new T.Mesh(new T.PlaneGeometry(29, 29), moonDiscMat);
  moonDisc.position.z = 0.5;
  moonDisc.userData = { fx: true };

  moonGroup.add(moonHalo, moonDisc);
  // Positioned right inside the unobstructed upper-right pane of Eli's bedroom window (+0.180, +0.172, -0.968)
  const moonDir = new T.Vector3(0.180, 0.172, -0.968).normalize();
  moonGroup.position.copy(moonDir).multiplyScalar(530);
  moonGroup.lookAt(0, 0, 0);
  moonGroup.renderOrder = -7;
  root.add(moonGroup);

  // ── 5. MULTI-LAYERED PUFFY 3D CLOUDS (FULL 360° + WINDOW HORIZON LAYER) ──
  const cloudsGroup = new T.Group();
  cloudsGroup.userData = { fx: true };

  const cloudUniforms = {
    uTopColor: { value: new T.Color('#eef6ff') },
    uBottomColor: { value: new T.Color('#9ac5f0') },
    uGoldRim: { value: 0.0 },
    uGoldColor: { value: new T.Color('#fbbf24') },
    uOpacity: { value: 0.90 },
  };

  const cloudMat = new T.ShaderMaterial({
    uniforms: cloudUniforms,
    transparent: true,
    depthWrite: true,
    fog: false,
    vertexShader: `
      varying vec3 vNormalW;
      void main() {
        vNormalW = normalize(mat3(modelMatrix) * normal);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform vec3 uTopColor;
      uniform vec3 uBottomColor;
      uniform float uGoldRim;
      uniform vec3 uGoldColor;
      uniform float uOpacity;
      varying vec3 vNormalW;
      void main() {
        float up = clamp(vNormalW.y * 0.5 + 0.5, 0.0, 1.0);
        vec3 col = mix(uBottomColor, uTopColor, smoothstep(0.15, 0.85, up));
        float underGlow = (1.0 - smoothstep(0.05, 0.72, up)) * uGoldRim;
        col = mix(col, uGoldColor, clamp(underGlow * 0.72, 0.0, 0.76));
        gl_FragColor = vec4(col, uOpacity);
        #include <colorspace_fragment>
      }
    `,
  });

  // Reusable puffy geometric shapes (stylized crisp Roblox-friendly faceted cumulus puffs)
  const puffGeoA = new T.DodecahedronGeometry(1.0, 1);
  const puffGeoB = new T.IcosahedronGeometry(1.0, 1);

  const cloudEntries = [];
  const totalClouds = 44;

  for (let i = 0; i < totalClouds; i++) {
    const cg = new T.Group();
    cg.userData = { fx: true };

    const isWindowBand = i >= 28;
    let az, baseY, radius, scaleFactor;
    if (!isWindowBand) {
      // Full 360° high/mid sky deck covering aerial opening, street scenes, and arena
      az = (i / 28) * Math.PI * 2 + (rng() - 0.5) * 0.16;
      radius = lerp(245, 360, rng());
      baseY = lerp(42, 108, rng());
      scaleFactor = lerp(0.9, 1.42, rng());
    } else {
      // Lower horizon & night-window band visible cleanly through bedroom & vault windows
      const wi = i - 28;
      if (wi < 8) {
        // Pre-positioned around -Z vista so clouds drift clearly across Eli's bedroom window & Vault panorama at 40-60s
        az = -Math.PI * 0.5 - 0.85 + ((wi - 3.5) / 3.5) * 0.36 + (rng() - 0.5) * 0.08;
      } else {
        az = ((wi - 8) / 8) * Math.PI * 2 + rng() * 0.3;
      }
      radius = lerp(265, 345, rng());
      baseY = lerp(20, 56, rng());
      scaleFactor = lerp(0.62, 0.96, rng());
    }

    const puffSpecs = [
      [0, 0.25, 0, 11.0, 6.2, 8.2, puffGeoA],
      [-8.5, -0.6, 1.2, 8.4, 5.2, 6.8, puffGeoB],
      [8.8, -0.4, -0.9, 8.8, 5.4, 7.0, puffGeoB],
      [-4.2, 3.0, -1.6, 7.4, 5.0, 6.4, puffGeoA],
      [4.4, 2.7, 1.4, 7.2, 4.8, 6.2, puffGeoA],
      [15.0, -1.5, 0.6, 5.8, 3.8, 5.0, puffGeoB],
    ];
    for (const [px, py, pz, sx, sy, sz, geo] of puffSpecs) {
      const m = new T.Mesh(geo, cloudMat);
      m.position.set(px, py, pz);
      m.scale.set(sx, sy, sz);
      m.rotation.set(rng() * 0.3, rng() * 0.8, 0);
      m.userData = { fx: true };
      cg.add(m);
    }

    cloudsGroup.add(cg);
    cloudEntries.push({
      group: cg,
      az0: az,
      radius,
      baseY,
      scale0: scaleFactor,
      speed: lerp(0.014, 0.028, rng()) * (isWindowBand ? 0.72 : 1.0),
      bobPhase: rng() * Math.PI * 2,
      isWindowBand,
    });
  }

  root.add(cloudsGroup);

  const C = {
    // Day sunny azure
    dayZen: new T.Color('#1366d9'),
    dayMid: new T.Color('#3092f7'),
    dayHor: new T.Color('#80d0fd'),
    dayGnd: new T.Color('#5a98d4'),
    // Day thickening / storm breeze clouds (30-37s)
    breezeZen: new T.Color('#174ea6'),
    breezeMid: new T.Color('#3474c9'),
    breezeHor: new T.Color('#7caad9'),
    breezeGnd: new T.Color('#527db0'),
    // Twilight transition (37-39.45s)
    duskZen: new T.Color('#122a6e'),
    duskMid: new T.Color('#224998'),
    duskHor: new T.Color('#446cb8'),
    duskGnd: new T.Color('#284178'),
    // Deep rich blue starry night (39.45-60s, never pitch black!)
    nightZen: new T.Color('#0c1e54'),
    nightMid: new T.Color('#1a3d88'),
    nightHor: new T.Color('#2e5ba8'),
    nightGnd: new T.Color('#182e66'),
    // Cloud tones
    cDayTop: new T.Color('#eff7ff'),
    cDayBot: new T.Color('#9ec7f2'),
    cThickTop: new T.Color('#c8d8ea'),
    cThickBot: new T.Color('#57729b'),
    cNightTop: new T.Color('#6f92d6'),
    cNightBot: new T.Color('#314f8d'),
    moonBlue: new T.Color('#dbeafe'),
    moonWarm: new T.Color('#fde68a'),
  };

  return {
    root,
    domeUniforms,
    cloudUniforms,
    starUniforms,
    sunGroup,
    sunMat,
    moonGroup,
    moonHaloMat,
    moonDiscMat,
    stars,
    cloudsGroup,
    cloudEntries,
    C,
  };
}

export function updateDynamicSky(skyObj, { t, camPos }) {
  const {
    root,
    domeUniforms,
    cloudUniforms,
    starUniforms,
    sunGroup,
    sunMat,
    moonGroup,
    moonHaloMat,
    moonDiscMat,
    stars,
    cloudEntries,
    C,
  } = skyObj;

  // Keep sky anchored horizontally on camera and track sky height cleanly during aerial opening
  const anchorY = cl((camPos[1] - 6.0) * 0.28, 0, 18);
  root.position.set(camPos[0], anchorY, camPos[2]);

  // Timeline weights
  const uBreeze = smoothstep(30.0, 36.2, t);
  const uDusk = smoothstep(36.6, 39.45, t);
  const uNight = t >= 39.45 ? 1.0 : smoothstep(38.2, 39.45, t);

  // Supernatural awakening glow on clouds/moon/horizon:
  // Builds during Act 4 transform (46.8-49.55s), subtle echo during Vault console alert (49.55-56.7s), strong climax (56.7-60s)
  let climaxAmt = 0;
  if (t >= 46.5 && t < 49.55) {
    climaxAmt = smoothstep(46.5, 48.8, t) * 0.92;
  } else if (t >= 49.55 && t < 56.70) {
    climaxAmt = 0.42 + 0.08 * Math.sin(t * 5.0);
  } else if (t >= 56.70) {
    climaxAmt = 0.85 + 0.15 * smoothstep(56.7, 59.4, t);
  }

  // Sky palette blend: Day -> Breeze -> Dusk -> Rich Midnight Blue Night
  domeUniforms.uZenith.value
    .copy(C.dayZen)
    .lerp(C.breezeZen, uBreeze)
    .lerp(C.duskZen, uDusk)
    .lerp(C.nightZen, uNight);
  domeUniforms.uMid.value
    .copy(C.dayMid)
    .lerp(C.breezeMid, uBreeze)
    .lerp(C.duskMid, uDusk)
    .lerp(C.nightMid, uNight);
  domeUniforms.uHorizon.value
    .copy(C.dayHor)
    .lerp(C.breezeHor, uBreeze)
    .lerp(C.duskHor, uDusk)
    .lerp(C.nightHor, uNight);
  domeUniforms.uGround.value
    .copy(C.dayGnd)
    .lerp(C.breezeGnd, uBreeze)
    .lerp(C.duskGnd, uDusk)
    .lerp(C.nightGnd, uNight);

  const dayVis = 1.0 - smoothstep(36.2, 39.2, t);
  const sunStrength = dayVis * (1.0 - 0.55 * uBreeze);
  domeUniforms.uSunGlow.value = lerp(0.15, 1.0, sunStrength);
  domeUniforms.uClimaxGlow.value = climaxAmt;

  // Sun visibility
  sunGroup.visible = sunStrength > 0.02;
  sunMat.opacity = 0.94 * sunStrength;

  // Stars & Moon (Acts 4, 5, 6: visible cleanly at night)
  const nightVis = smoothstep(38.0, 39.45, t);
  stars.visible = nightVis > 0.02;
  starUniforms.uTime.value = t;
  starUniforms.uAlpha.value = nightVis * 0.95;

  moonGroup.visible = nightVis > 0.02;
  moonDiscMat.opacity = nightVis;
  moonHaloMat.opacity = nightVis * (0.85 + 0.22 * climaxAmt);
  moonHaloMat.color.copy(C.moonBlue).lerp(C.moonWarm, climaxAmt * 0.35);

  // Cloud colors, density & horizontal drift
  cloudUniforms.uTopColor.value
    .copy(C.cDayTop)
    .lerp(C.cThickTop, uBreeze * (1.0 - uNight))
    .lerp(C.cNightTop, uNight);
  cloudUniforms.uBottomColor.value
    .copy(C.cDayBot)
    .lerp(C.cThickBot, uBreeze * (1.0 - uNight))
    .lerp(C.cNightBot, uNight);
  cloudUniforms.uGoldRim.value = climaxAmt * nightVis;
  cloudUniforms.uOpacity.value = lerp(0.91, 0.96, uBreeze) * (1.0 - uNight * 0.26);

  const wPhase = windPhase(t);
  const thicknessScale = 1.0 + uBreeze * 0.58 * (1.0 - uNight) + climaxAmt * 0.08;

  for (const ce of cloudEntries) {
    const az = ce.az0 + wPhase * ce.speed;
    const x = Math.cos(az) * ce.radius;
    const z = Math.sin(az) * ce.radius;
    const bob = Math.sin(t * 0.7 + ce.bobPhase) * 1.4;
    const sc = ce.scale0 * thicknessScale;
    ce.group.position.set(x, ce.baseY + bob, z);
    ce.group.scale.set(sc, sc * (1.0 + uBreeze * 0.14 * (1.0 - uNight)), sc);
    // Orient broad silhouette perpendicular to view ray
    ce.group.rotation.y = -az + Math.PI * 0.5;
  }
}

export default { buildDynamicSky, updateDynamicSky };
