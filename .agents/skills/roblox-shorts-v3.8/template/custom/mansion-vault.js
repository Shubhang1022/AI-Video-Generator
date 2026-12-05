// Opulent Billionaire Mansion Secret Vault for Scene 6 ("POWER LEVEL: INFINITY" console).
// High-contrast navy-violet vault marble, brushed gold columns, crimson velvet runner, and giant glowing mainframe monitor.
export default {
  kind: 'place',
  sky: ['#1e1b4b', '#3b0764'],
  hemi: ['#f1f5f9', 1.65],
  sun: ['#fde68a', 1.28],
  people: 0,
  build({ T }) {
    const root = new T.Group()
    const std = (color, roughness = 0.42, metalness = 0.35) =>
      new T.MeshStandardMaterial({ color, roughness, metalness })
    const glow = (color, intensity = 1.9) =>
      new T.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: intensity, roughness: 0.2 })

    // Polished dark indigo marble vault floor (walkable terrain)
    const floor = new T.Mesh(new T.BoxGeometry(52, 0.5, 52), std('#161b33', 0.35, 0.4))
    floor.position.set(0, -0.25, 0)
    floor.receiveShadow = true
    floor.userData.terrain = true
    root.add(floor)

    // Crimson ceremonial velvet floor runner + gold trim strips
    const runner = new T.Mesh(new T.BoxGeometry(7.2, 0.03, 24), std('#7f1d1d', 0.85, 0.05))
    runner.position.set(0, 0.015, 0)
    runner.userData.terrain = true
    root.add(runner)
    for (const sx of [-1, 1]) {
      const goldEdge = new T.Mesh(new T.BoxGeometry(0.22, 0.035, 24), glow('#f59e0b', 1.3))
      goldEdge.position.set(sx * 3.7, 0.018, 0)
      goldEdge.userData.terrain = true
      root.add(goldEdge)
    }

    // Vault architectural lower marble dado + panoramic penthouse sky bays behind & flanking console
    const wallMat = std('#1a2244', 0.46, 0.35)
    const backDado = new T.Mesh(new T.BoxGeometry(32, 3.6, 0.8), wallMat)
    backDado.position.set(0, 1.8, -12.8)
    const backHeader = new T.Mesh(new T.BoxGeometry(32, 0.9, 0.9), std('#1e293b', 0.38, 0.55))
    backHeader.position.set(0, 14.75, -12.8)
    const backTrim = new T.Mesh(new T.BoxGeometry(32, 0.24, 0.96), glow('#f59e0b', 1.25))
    backTrim.position.set(0, 14.2, -12.8)
    root.add(backDado, backHeader, backTrim)

    const skyGlassMat = new T.MeshBasicMaterial({
      color: '#60a5fa',
      transparent: true,
      opacity: 0.08,
      depthWrite: false,
      side: T.DoubleSide,
    })
    const backPanorama = new T.Mesh(new T.PlaneGeometry(31.2, 10.6), skyGlassMat)
    backPanorama.position.set(0, 8.9, -12.75)
    root.add(backPanorama)

    for (const mx of [-11.4, -8.2, 8.2, 11.4]) {
      const mullion = new T.Mesh(new T.BoxGeometry(0.32, 10.7, 0.38), std('#334155', 0.35, 0.6))
      mullion.position.set(mx, 8.9, -12.7)
      root.add(mullion)
    }

    for (const sx of [-1, 1]) {
      const sideDado = new T.Mesh(new T.BoxGeometry(0.8, 3.6, 26), wallMat)
      sideDado.position.set(sx * 16, 1.8, 0)
      const sideHeader = new T.Mesh(new T.BoxGeometry(0.9, 0.9, 26), std('#1e293b', 0.38, 0.55))
      sideHeader.position.set(sx * 16, 14.75, 0)
      const sideGlass = new T.Mesh(new T.PlaneGeometry(25.2, 10.6), skyGlassMat)
      sideGlass.position.set(sx * 15.9, 8.9, 0)
      sideGlass.rotation.y = (sx * -Math.PI) / 2
      root.add(sideDado, sideHeader, sideGlass)
    }

    // Fluted gold-trimmed marble pillars flanking vault
    for (const sx of [-1, 1]) {
      for (const pz of [-9.5, -2.5, 4.5]) {
        const pil = new T.Group()
        pil.position.set(sx * 12.2, 0, pz)
        const base = new T.Mesh(new T.BoxGeometry(2.4, 1.0, 2.4), std('#1f2937', 0.35, 0.6))
        base.position.y = 0.5
        const shaft = new T.Mesh(new T.BoxGeometry(1.6, 12.5, 1.6), std('#1e1b4b', 0.4, 0.45))
        shaft.position.y = 7.25
        const goldBand = new T.Mesh(new T.BoxGeometry(1.78, 0.4, 1.78), glow('#fbbf24', 1.6))
        goldBand.position.y = 11.2
        const neonV = new T.Mesh(new T.BoxGeometry(0.22, 11.0, 0.22), glow('#00f2fe', 1.7))
        neonV.position.set(-sx * 0.85, 7.0, 0)
        pil.add(base, shaft, goldBand, neonV)
        root.add(pil)
      }
    }

    // Giant Secret Vault Supercomputer & Console Monitor at back wall (z = -11.4)
    const consoleFrame = new T.Mesh(new T.BoxGeometry(15.2, 8.6, 1.2), std('#0f172a', 0.35, 0.6))
    consoleFrame.position.set(0, 7.2, -11.6)
    const bezel = new T.Mesh(new T.BoxGeometry(14.4, 7.8, 0.3), glow('#f59e0b', 1.5))
    bezel.position.set(0, 7.2, -10.95)
    root.add(consoleFrame, bezel)

    const cv = document.createElement('canvas')
    cv.width = 1024
    cv.height = 512
    const cx = cv.getContext('2d')
    cx.fillStyle = '#070b1a'
    cx.fillRect(0, 0, 1024, 512)
    // Cyber scan grid
    cx.strokeStyle = 'rgba(0, 242, 254, 0.16)'
    cx.lineWidth = 2
    for (let y = 32; y < 512; y += 32) {
      cx.beginPath(); cx.moveTo(0, y); cx.lineTo(1024, y); cx.stroke()
    }
    cx.strokeStyle = '#fbbf24'
    cx.lineWidth = 10
    cx.strokeRect(18, 18, 988, 476)
    cx.fillStyle = '#38bdf8'
    cx.font = 'bold 42px Arial, sans-serif'
    cx.textAlign = 'center'
    cx.fillText('CLASSIFIED ARCHIVE // ANCIENT MATCH', 512, 95)
    cx.fillStyle = '#fef08a'
    cx.font = '900 76px Arial, sans-serif'
    cx.fillText('POWER LEVEL:', 512, 195)
    cx.fillStyle = '#ffcf33'
    cx.font = '900 132px Arial, sans-serif'
    cx.fillText('INFINITY ∞', 512, 345)
    cx.fillStyle = '#ff2e93'
    cx.font = 'bold 34px Arial, sans-serif'
    cx.fillText('WARNING: LIMITER SEAL BROKEN', 512, 442)

    const tex = new T.CanvasTexture(cv)
    tex.colorSpace = T.SRGBColorSpace
    const screen = new T.Mesh(new T.PlaneGeometry(13.8, 7.2), new T.MeshBasicMaterial({ map: tex }))
    screen.position.set(0, 7.2, -10.75)
    root.add(screen)

    // Pedestal console desk right below main monitor (safely behind z = -8.2)
    const terminal = new T.Mesh(new T.BoxGeometry(8.5, 2.4, 2.0), std('#1e293b', 0.4, 0.5))
    terminal.position.set(0, 1.2, -9.2)
    const keys = new T.Mesh(new T.BoxGeometry(7.2, 0.15, 1.2), glow('#00f2fe', 1.4))
    keys.position.set(0, 2.45, -8.9)
    root.add(terminal, keys)

    // Gold & Cyan balanced vault spotlights so Victor & Father stand crisp and legible
    const goldKey = new T.PointLight('#fbbf24', 3.4, 48)
    goldKey.position.set(0, 8.5, 6)
    const cyanBack = new T.PointLight('#38bdf8', 2.6, 48)
    cyanBack.position.set(-7, 7, -4)
    const fillFront = new T.PointLight('#f8fafc', 2.4, 48)
    fillFront.position.set(6, 7, 10)
    root.add(goldKey, cyanBack, fillFront)

    return root
  },
}

