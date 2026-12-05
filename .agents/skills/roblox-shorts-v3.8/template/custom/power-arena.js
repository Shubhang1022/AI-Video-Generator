// Futuristic colorful Roblox town & Power Ceremony Arena for 60s Remake.
// Central platform inside R < 15 is 100% clear walkable terrain; buildings, bleachers & scanner monolith arch frame outside.
export default {
  kind: 'place',
  sky: ['#2563eb', '#93c5fd'],
  hemi: ['#f0f9ff', 1.95],
  sun: ['#fffdf5', 2.25],
  people: 10,
  build({ T }) {
    const root = new T.Group()

    const std = (color, roughness = 0.5, metalness = 0.25, extra = {}) =>
      new T.MeshStandardMaterial({ color, roughness, metalness, ...extra })

    const glowMat = (color, intensity = 1.6) =>
      new T.MeshStandardMaterial({
        color,
        emissive: color,
        emissiveIntensity: intensity,
        roughness: 0.25,
        metalness: 0.12,
      })

    // Expansive bright sunlit arena plaza deck (walkable terrain)
    const ground = new T.Mesh(
      new T.CylinderGeometry(86, 88, 0.8, 48),
      std('#6f8bb8', 0.62, 0.14)
    )
    ground.position.set(0, -0.4, 0)
    ground.receiveShadow = true
    ground.userData.terrain = true
    root.add(ground)

    // Raised sleek cerulean-slate central ceremony pad (R = 14.8, ultra-thin 0.04)
    const centerPad = new T.Mesh(
      new T.CylinderGeometry(14.8, 15.1, 0.04, 64),
      std('#4664a3', 0.44, 0.24)
    )
    centerPad.position.set(0, 0.02, 0)
    centerPad.receiveShadow = true
    centerPad.userData.terrain = true
    root.add(centerPad)

    // Concentric vibrant cyber rings (flush terrain: cyan, magenta, violet)
    for (const [rIn, rOut, col, intens] of [
      [4.5, 4.82, '#00f2fe', 1.7],
      [8.6, 8.95, '#ff2e93', 1.4],
      [14.2, 14.75, '#06b6d4', 2.0],
    ]) {
      const ring = new T.Mesh(new T.RingGeometry(rIn, rOut, 64), glowMat(col, intens))
      ring.rotation.x = -Math.PI / 2
      ring.position.set(0, 0.046, 0)
      ring.userData.terrain = true
      root.add(ring)
    }

    // Radial neon cyber deck strips outside central stage (r = 15..52)
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2 + Math.PI / 8
      const strip = new T.Mesh(
        new T.BoxGeometry(0.28, 0.02, 36),
        glowMat(i % 2 === 0 ? '#06b6d4' : '#ff2e93', 1.2)
      )
      strip.position.set(Math.sin(a) * 33.5, 0.03, Math.cos(a) * 33.5)
      strip.rotation.y = a
      strip.userData.terrain = true
      root.add(strip)
    }

    // Futuristic energy monolith pillars circling stage outside R = 25.5 (keep front camera corridor clear)
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2 + Math.PI / 8
      if (Math.cos(a) > 0.55) continue // keep +Z camera lane unobstructed
      const pylon = new T.Group()
      pylon.position.set(Math.sin(a) * 25.5, 0, Math.cos(a) * 25.5)
      pylon.rotation.y = a + Math.PI

      const base = new T.Mesh(new T.BoxGeometry(2.6, 1.2, 2.6), std('#64748b', 0.45, 0.3))
      base.position.y = 0.6
      base.castShadow = true

      const shaft = new T.Mesh(new T.BoxGeometry(1.6, 12.2, 1.6), std('#475569', 0.38, 0.4))
      shaft.position.y = 6.7
      shaft.castShadow = true

      const neon = new T.Mesh(
        new T.BoxGeometry(0.36, 10.8, 0.16),
        glowMat(i % 2 === 0 ? '#00f2fe' : '#ff2e93', 2.0)
      )
      neon.position.set(0, 6.7, 0.85)

      const orb = new T.Mesh(
        new T.OctahedronGeometry(0.68, 0),
        glowMat(i % 2 === 0 ? '#38bdf8' : '#fbbf24', 2.3)
      )
      orb.position.set(0, 13.6, 0)

      pylon.add(base, shaft, neon, orb)
      root.add(pylon)
    }

    // Grand Power Ceremony Arch + Giant Mainframe Billboard at back (z = -18.5)
    const arch = new T.Group()
    arch.position.set(0, 0, -18.5)
    for (const sx of [-1, 1]) {
      const col = new T.Mesh(new T.BoxGeometry(2.8, 16.0, 2.8), std('#526588', 0.42, 0.35))
      col.position.set(sx * 10.2, 8.0, 0)
      col.castShadow = true
      const bar = new T.Mesh(new T.BoxGeometry(0.5, 14.5, 0.25), glowMat('#00f2fe', 2.2))
      bar.position.set(sx * 10.2, 8.0, 1.45)
      arch.add(col, bar)
    }
    const beam = new T.Mesh(new T.BoxGeometry(23.6, 3.6, 2.8), std('#3e5074', 0.4, 0.4))
    beam.position.set(0, 14.8, 0)
    const trim = new T.Mesh(new T.BoxGeometry(22.6, 0.4, 3.0), glowMat('#ff2e93', 2.0))
    trim.position.set(0, 12.9, 0)
    arch.add(beam, trim)

    // Crisp Scoreboard Canvas Sign
    const cv = document.createElement('canvas')
    cv.width = 1024
    cv.height = 224
    const cx = cv.getContext('2d')
    cx.fillStyle = '#0f172a'
    cx.fillRect(0, 0, 1024, 224)
    cx.strokeStyle = '#00f2fe'
    cx.lineWidth = 10
    cx.strokeRect(12, 12, 1000, 200)
    cx.fillStyle = '#fbbf24'
    cx.font = 'bold 54px Arial, sans-serif'
    cx.textAlign = 'center'
    cx.textBaseline = 'middle'
    cx.fillText('16TH BIRTHDAY CEREMONY', 512, 74)
    cx.fillStyle = '#e0f2fe'
    cx.font = '900 72px Arial, sans-serif'
    cx.fillText('POWER TESTING ARENA', 512, 152)
    const tex = new T.CanvasTexture(cv)
    tex.colorSpace = T.SRGBColorSpace
    const board = new T.Mesh(new T.PlaneGeometry(19.5, 4.2), new T.MeshBasicMaterial({ map: tex }))
    board.position.set(0, 14.8, 1.46)
    arch.add(board)

    // Stepped bleachers framing behind & sides (well clear of central pad)
    for (let step = 0; step < 3; step++) {
      const stand = new T.Mesh(
        new T.BoxGeometry(42, 1.5, 3.2),
        std(step % 2 === 0 ? '#5b7098' : '#7188b2', 0.52, 0.2)
      )
      stand.position.set(0, 0.75 + step * 1.5, 1.5 - step * 3.0)
      stand.receiveShadow = true
      arch.add(stand)
    }
    root.add(arch)

    // Futuristic sunlit Roblox town skyline towers ringing outer horizon (R = 46..68)
    const skylineCols = ['#7fa0d2', '#96b3de', '#cbd5e1', '#7c96c7']
    const accentCols = ['#00f2fe', '#ff2e93', '#fbbf24', '#38bdf8']
    for (let i = 0; i < 18; i++) {
      const a = (i / 18) * Math.PI * 2 + 0.15
      const rDist = 48 + (i % 3) * 8
      const h = 18 + (i * 7) % 24
      const w = 7 + (i % 3) * 2.5
      const tower = new T.Group()
      tower.position.set(Math.sin(a) * rDist, 0, Math.cos(a) * rDist)
      tower.rotation.y = a + Math.PI

      const body = new T.Mesh(new T.BoxGeometry(w, h, w), std(skylineCols[i % skylineCols.length], 0.55, 0.3))
      body.position.y = h / 2
      tower.add(body)

      // Glowing futuristic window bands
      for (let b = 0; b < 3; b++) {
        const band = new T.Mesh(
          new T.BoxGeometry(w + 0.15, 0.55, w + 0.15),
          glowMat(accentCols[(i + b) % accentCols.length], 1.5)
        )
        band.position.y = h * (0.3 + b * 0.28)
        tower.add(band)
      }
      root.add(tower)
    }

    // Crisp rim fill PointLights so cast colors pop warmly
    const fillL = new T.PointLight('#60a5fa', 2.8, 70)
    fillL.position.set(-14, 11, 14)
    const fillR = new T.PointLight('#f472b6', 1.8, 70)
    fillR.position.set(14, 11, 14)
    const frontWarm = new T.PointLight('#fde68a', 2.0, 50)
    frontWarm.position.set(0, 9, 12)
    root.add(fillL, fillR, frontWarm)

    return root
  },
}

