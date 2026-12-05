// Stylized Midnight Indigo Bedroom for Eli's Nighttime Scene (Scene 5).
// High-contrast midnight palette (#0f172a / #1e2948) with warm desk glow & silver moonlight so Eli reads crisply.
export default {
  kind: 'place',
  sky: ['#172554', '#312e81'],
  hemi: ['#e2e8f0', 1.72],
  sun: ['#bfdbfe', 1.15],
  people: 0,
  build({ T }) {
    const root = new T.Group()
    const std = (color, roughness = 0.58, metalness = 0.12) =>
      new T.MeshStandardMaterial({ color, roughness, metalness })
    const glow = (color, intensity = 1.6) =>
      new T.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: intensity, roughness: 0.3 })

    // Floor base (walkable terrain across entire studio bounds)
    const floor = new T.Mesh(new T.BoxGeometry(44, 0.5, 44), std('#2c243b', 0.65))
    floor.position.set(0, -0.25, 0)
    floor.receiveShadow = true
    floor.userData.terrain = true
    root.add(floor)

    // Cozy soft rug under center standing spot (flush thin, walkable terrain)
    const rug = new T.Mesh(new T.BoxGeometry(9.5, 0.04, 7.5), std('#312e6b', 0.85))
    rug.position.set(0, 0.02, 0.8)
    rug.receiveShadow = true
    rug.userData.terrain = true
    root.add(rug)
    const rugTrim = new T.Mesh(new T.BoxGeometry(8.8, 0.045, 6.8), std('#4338ca', 0.8))
    rugTrim.position.set(0, 0.022, 0.8)
    rugTrim.userData.terrain = true
    root.add(rugTrim)

    // Back bedroom wall segmented around a generous open sky window (aperture x: -0.2..5.6, y: 4.0..9.3, z: -10.5)
    const wallMat = std('#1e294b', 0.7)
    const backLeft = new T.Mesh(new T.BoxGeometry(13.8, 13.0, 0.6), wallMat)
    backLeft.position.set(-7.1, 6.5, -10.5)
    backLeft.receiveShadow = true
    const backRight = new T.Mesh(new T.BoxGeometry(8.4, 13.0, 0.6), wallMat)
    backRight.position.set(9.8, 6.5, -10.5)
    backRight.receiveShadow = true
    const backBottom = new T.Mesh(new T.BoxGeometry(5.8, 4.0, 0.6), wallMat)
    backBottom.position.set(2.7, 2.0, -10.5)
    backBottom.receiveShadow = true
    const backTop = new T.Mesh(new T.BoxGeometry(5.8, 3.7, 0.6), wallMat)
    backTop.position.set(2.7, 11.15, -10.5)
    backTop.receiveShadow = true
    root.add(backLeft, backRight, backBottom, backTop)

    for (const sx of [-1, 1]) {
      const side = new T.Mesh(new T.BoxGeometry(0.6, 13, 24), std('#1b2544', 0.72))
      side.position.set(sx * 14, 6.5, 1.2)
      side.receiveShadow = true
      root.add(side)
    }

    // Real open window casing, subtle translucent glass & sleek sill transom framing unobstructed moon/stars/clouds
    const frameMat = std('#334155', 0.42)
    const winW = 5.8
    const winH = 5.3
    const winX = 2.7
    const winY = 6.65
    const frameTop = new T.Mesh(new T.BoxGeometry(winW + 0.5, 0.28, 0.42), frameMat)
    frameTop.position.set(winX, winY + winH / 2 + 0.08, -10.35)
    const frameBot = new T.Mesh(new T.BoxGeometry(winW + 0.6, 0.32, 0.56), frameMat)
    frameBot.position.set(winX, winY - winH / 2 - 0.1, -10.32)
    const frameL = new T.Mesh(new T.BoxGeometry(0.28, winH + 0.2, 0.42), frameMat)
    frameL.position.set(winX - winW / 2 - 0.1, winY, -10.35)
    const frameR = new T.Mesh(new T.BoxGeometry(0.28, winH + 0.2, 0.42), frameMat)
    frameR.position.set(winX + winW / 2 + 0.1, winY, -10.35)

    const winGlassMat = new T.MeshBasicMaterial({
      color: '#93c5fd',
      transparent: true,
      opacity: 0.08,
      depthWrite: false,
      side: T.DoubleSide,
    })
    const winGlass = new T.Mesh(new T.PlaneGeometry(winW, winH), winGlassMat)
    winGlass.position.set(winX, winY, -10.38)
    const mullionV = new T.Mesh(new T.BoxGeometry(0.11, winH, 0.16), std('#1e293b'))
    mullionV.position.set(2.15, winY, -10.30)
    const mullionH = new T.Mesh(new T.BoxGeometry(winW, 0.12, 0.16), std('#1e293b'))
    mullionH.position.set(winX, 5.45, -10.30)
    root.add(frameTop, frameBot, frameL, frameR, winGlass, mullionV, mullionH)

    // Bed placed neatly along back-left wall (out of central standing radius)
    const bed = new T.Group()
    bed.position.set(-8.8, 0, -6.2)
    const frame = new T.Mesh(new T.BoxGeometry(5.2, 1.2, 7.2), std('#5b3a29', 0.65))
    frame.position.y = 0.6
    const mattress = new T.Mesh(new T.BoxGeometry(4.8, 0.7, 6.8), std('#e2e8f0', 0.7))
    mattress.position.y = 1.45
    const blanket = new T.Mesh(new T.BoxGeometry(4.9, 0.75, 4.8), std('#c81e2a', 0.65))
    blanket.position.set(0, 1.5, 1.0)
    const pillow = new T.Mesh(new T.BoxGeometry(3.4, 0.55, 1.4), std('#f8fafc', 0.75))
    pillow.position.set(0, 1.95, -2.3)
    const headboard = new T.Mesh(new T.BoxGeometry(5.2, 3.2, 0.45), std('#45291c', 0.6))
    headboard.position.set(0, 1.6, -3.5)
    bed.add(frame, mattress, blanket, pillow, headboard)
    root.add(bed)

    // Study desk + glowing amber lamp + blue PC screen along right wall (x = 9.8, z = -4.2)
    const desk = new T.Group()
    desk.position.set(9.8, 0, -4.2)
    const deskTop = new T.Mesh(new T.BoxGeometry(3.4, 0.25, 6.2), std('#6d4c3d', 0.5))
    deskTop.position.y = 2.6
    for (const [lx, lz] of [[-1.4, -2.8], [1.4, -2.8], [-1.4, 2.8], [1.4, 2.8]]) {
      const leg = new T.Mesh(new T.BoxGeometry(0.24, 2.55, 0.24), std('#334155', 0.4))
      leg.position.set(lx, 1.28, lz)
      desk.add(leg)
    }
    const monitor = new T.Mesh(new T.BoxGeometry(0.18, 1.8, 2.8), glow('#38bdf8', 1.2))
    monitor.position.set(0.6, 3.85, 0)
    const lampShade = new T.Mesh(new T.ConeGeometry(0.6, 0.9, 12), glow('#fbbf24', 2.2))
    lampShade.position.set(-0.4, 3.95, -2.1)
    const lampStem = new T.Mesh(new T.CylinderGeometry(0.08, 0.1, 1.1, 8), std('#475569'))
    lampStem.position.set(-0.4, 3.25, -2.1)
    desk.add(deskTop, monitor, lampShade, lampStem)
    root.add(desk)

    // Framed Power-Arena Poster on back-left wall
    const poster = new T.Mesh(new T.BoxGeometry(3.2, 4.2, 0.14), glow('#2563eb', 0.7))
    poster.position.set(-5.8, 6.4, -10.12)
    root.add(poster)

    // Warm golden ambient light + cool moonlight directional fill -> bright readable character lighting!
    const moonLight = new T.PointLight('#60a5fa', 3.2, 42)
    moonLight.position.set(3.2, 7.5, 4)
    const warmLamp = new T.PointLight('#fbbf24', 3.6, 36)
    warmLamp.position.set(6.5, 5.2, 2.5)
    const keyFill = new T.PointLight('#e2e8f0', 2.2, 40)
    keyFill.position.set(-5, 6.5, 9)
    root.add(moonLight, warmLamp, keyFill)

    return root
  },
}

