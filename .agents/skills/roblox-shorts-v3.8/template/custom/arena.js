// Futuristic Roblox power-testing arena for "ZERO POWER GLITCH" test.
// Central platform inside R < 13 is 100% clear walkable terrain; cyber arches and scanner pylons frame behind it.
export default {
  kind: 'place',
  sky: ['#16265c', '#38bdf8'],
  people: 0,
  build({ T }) {
    const root = new T.Group()

    const std = (color, roughness = 0.52, metalness = 0.25, extra = {}) =>
      new T.MeshStandardMaterial({ color, roughness, metalness, ...extra })

    const glowMat = (color, intensity = 1.6) =>
      new T.MeshStandardMaterial({
        color,
        emissive: color,
        emissiveIntensity: intensity,
        roughness: 0.25,
        metalness: 0.1,
      })

    // Main futuristic arena deck (walkable terrain)
    const floor = new T.Mesh(
      new T.CylinderGeometry(72, 74, 0.8, 48),
      std('#1c2541', 0.65, 0.18)
    )
    floor.position.set(0, -0.4, 0)
    floor.receiveShadow = true
    floor.userData.terrain = true
    root.add(floor)

    // Raised flat glowing test platform center pad (ultra-thin 0.04)
    const centerPad = new T.Mesh(
      new T.CylinderGeometry(13.2, 13.5, 0.04, 48),
      std('#253256', 0.48, 0.28)
    )
    centerPad.position.set(0, 0.02, 0)
    centerPad.receiveShadow = true
    centerPad.userData.terrain = true
    root.add(centerPad)

    // Concentric cyber scanner floor rings (flush terrain)
    for (const [rIn, rOut, col, intens] of [
      [4.2, 4.5, '#00e5ff', 1.5],
      [7.8, 8.15, '#38bdf8', 1.2],
      [12.6, 13.15, '#00e5ff', 1.9],
    ]) {
      const ring = new T.Mesh(
        new T.RingGeometry(rIn, rOut, 64),
        glowMat(col, intens)
      )
      ring.rotation.x = -Math.PI / 2
      ring.position.set(0, 0.048, 0)
      ring.userData.terrain = true
      root.add(ring)
    }

    // Glowing cyber deck grid traces radiating outward
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2 + Math.PI / 8
      const strip = new T.Mesh(
        new T.BoxGeometry(0.24, 0.02, 40),
        glowMat('#2563eb', 1.0)
      )
      strip.position.set(Math.sin(a) * 33, 0.03, Math.cos(a) * 33)
      strip.rotation.y = a
      strip.userData.terrain = true
      root.add(strip)
    }

    // 8 futuristic energy monolith pillars placed cleanly outside stage (radius 18.5)
    for (let i = 0; i < 8; i++) {
      const a = (i / 8) * Math.PI * 2 + Math.PI / 8
      const px = Math.sin(a) * 18.5
      const pz = Math.cos(a) * 18.5
      const pylon = new T.Group()
      pylon.position.set(px, 0, pz)
      pylon.rotation.y = a + Math.PI

      const base = new T.Mesh(new T.BoxGeometry(2.4, 1.1, 2.4), std('#2c3a63', 0.5, 0.35))
      base.position.y = 0.55
      base.castShadow = true
      base.receiveShadow = true

      const shaft = new T.Mesh(new T.BoxGeometry(1.5, 11.5, 1.5), std('#1e293b', 0.42, 0.45))
      shaft.position.y = 6.3
      shaft.castShadow = true

      const neonFront = new T.Mesh(new T.BoxGeometry(0.32, 10.4, 0.14), glowMat('#00e5ff', 2.0))
      neonFront.position.set(0, 6.4, 0.78)

      const orb = new T.Mesh(new T.OctahedronGeometry(0.62, 0), glowMat('#38bdf8', 2.2))
      orb.position.set(0, 12.7, 0.2)

      pylon.add(base, shaft, neonFront, orb)
      root.add(pylon)
    }

    // Futuristic scanner archway & visible arena display behind center stage (z = -16.5)
    const arch = new T.Group()
    arch.position.set(0, 0, -16.5)
    for (const sx of [-1, 1]) {
      const col = new T.Mesh(new T.BoxGeometry(2.6, 14.5, 2.6), std('#243052', 0.45, 0.4))
      col.position.set(sx * 9.5, 7.25, 0)
      col.castShadow = true
      const bar = new T.Mesh(new T.BoxGeometry(0.45, 13.0, 0.22), glowMat('#00f2fe', 2.2))
      bar.position.set(sx * 9.5, 7.25, 1.35)
      arch.add(col, bar)
    }
    const headerBeam = new T.Mesh(new T.BoxGeometry(22.2, 2.8, 2.6), std('#18223d', 0.45, 0.4))
    headerBeam.position.set(0, 13.8, 0)
    const headerTrim = new T.Mesh(new T.BoxGeometry(21.4, 0.36, 2.8), glowMat('#00e5ff', 1.9))
    headerTrim.position.set(0, 12.5, 0)
    arch.add(headerBeam, headerTrim)

    // Arena scoreboard sign on arch beam
    const cv = document.createElement('canvas')
    cv.width = 1024
    cv.height = 192
    const cx = cv.getContext('2d')
    cx.fillStyle = '#0f172a'
    cx.fillRect(0, 0, 1024, 192)
    cx.strokeStyle = '#00e5ff'
    cx.lineWidth = 8
    cx.strokeRect(10, 10, 1004, 172)
    cx.fillStyle = '#e0f2fe'
    cx.font = 'bold 64px Arial, sans-serif'
    cx.textAlign = 'center'
    cx.textBaseline = 'middle'
    cx.fillText('POWER TESTING ARENA', 512, 96)
    const tex = new T.CanvasTexture(cv)
    tex.colorSpace = T.SRGBColorSpace
    const board = new T.Mesh(
      new T.PlaneGeometry(18.5, 3.3),
      new T.MeshBasicMaterial({ map: tex })
    )
    board.position.set(0, 13.8, 1.35)
    arch.add(board)

    // Stepped bleachers behind archway
    for (let step = 0; step < 3; step++) {
      const stand = new T.Mesh(
        new T.BoxGeometry(40, 1.4, 3.0),
        std(step % 2 === 0 ? '#1e293b' : '#283655', 0.6, 0.25)
      )
      stand.position.set(0, 0.7 + step * 1.4, -7.5 - step * 2.8)
      stand.receiveShadow = true
      arch.add(stand)
    }
    root.add(arch)

    // Balanced cool rim PointLights so 3D characters read crisply against navy cyber pad
    const fillL = new T.PointLight('#60a5fa', 2.4, 60)
    fillL.position.set(-12, 9, 12)
    const fillR = new T.PointLight('#38bdf8', 2.2, 60)
    fillR.position.set(12, 9, 12)
    root.add(fillL, fillR)

    return root
  },
}
