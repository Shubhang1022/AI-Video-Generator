// Screen overlay FX:
// 1. mode: "power0" -> Futuristic Power Scanner readout HUD ("POWER LEVEL: 0")
// 2. mode: "climax" -> Beat 4 & Closing Sequence:
//    - 3D world-space projected golden eyes locked directly onto Eli's face plate
//    - Arena light flicker pulses & Eli's glowing golden eyes
//    - Fast cinematic push-in toward Eli's glowing eyes (~5.85s-6.46s)
//    - Brief mysterious ancient golden rune symbol flash (~6.46s-6.72s)
//    - Sharp Cut to Black (#000000) (~6.72s-7.00s)

let SCRATCH = null
const getScratch = (W, H) => {
  if (!SCRATCH || SCRATCH.width !== W || SCRATCH.height !== H) {
    SCRATCH = document.createElement('canvas')
    SCRATCH.width = W
    SCRATCH.height = H
  }
  return SCRATCH
}

// Project Eli's actual 3D eye sockets from the Three.js scene graph, matching camera.js temporary push FOV
const projectPersonEyes = (at, W, H, r) => {
  const sc = globalThis.FK_SCENE, cam = globalThis.FK_CAMERA, T = globalThis.FK_THREE
  if (!sc || !cam || !T || !at) return null
  let best = null, bestDist = Infinity
  const v = new T.Vector3()
  sc.traverse((o) => {
    if (!o.userData?.person || !o.visible) return
    o.updateMatrixWorld(true)
    let hm = null; o.traverse((c) => { if (c.isMesh && c.geometry?.type === 'LatheGeometry') hm = c })
    if (hm) hm.getWorldPosition(v).project(cam)
    else v.set(0, 4.56, 0).applyMatrix4(o.matrixWorld).project(cam)
    const sx = (v.x + 1) * 0.5 * W, sy = (1 - v.y) * 0.5 * H
    const d = Math.hypot(sx - at[0], sy - at[1])
    if (d < bestDist) { bestDist = d; best = o }
  })
  if (!best || bestDist > Math.max(120, r * 2.5)) return null
  let neck = null
  best.traverse((c) => {
    if (c.isMesh && c.geometry?.type === 'LatheGeometry' && c.parent) neck = c.parent
  })
  if (!neck) return null
  neck.updateMatrixWorld(true)

  // Temporarily replicate camera.js shot push FOV (6% over first 1.3s) so projection matches rendered frame pixels
  const u = globalThis.FK_SHOTU ?? 0
  const x = Math.min(1, u / 1.3), ePush = 1 - (1 - x) * (1 - x)
  const fovSaved = cam.fov
  cam.fov = fovSaved * (1 - 0.06 * ePush)
  cam.updateProjectionMatrix()

  const pL = new T.Vector3(-0.145, 0.80, 0.571).applyMatrix4(neck.matrixWorld).project(cam)
  const pR = new T.Vector3(0.145, 0.80, 0.571).applyMatrix4(neck.matrixWorld).project(cam)

  cam.fov = fovSaved
  cam.updateProjectionMatrix()

  const lx = (pL.x + 1) * 0.5 * W, ly = (1 - pL.y) * 0.5 * H
  const rx = (pR.x + 1) * 0.5 * W, ry = (1 - pR.y) * 0.5 * H
  return { lx, ly, rx, ry, cx: (lx + rx) * 0.5, cy: (ly + ry) * 0.5 }
}

const drawGlowingEyes = (ctx, lx, ly, rx, ry, radius, alpha) => {
  ctx.save()
  ctx.globalAlpha = alpha

  ctx.save()
  ctx.globalCompositeOperation = 'screen'
  for (const [ex, ey] of [[lx, ly], [rx, ry]]) {
    const g = ctx.createRadialGradient(ex, ey, 0, ex, ey, radius * 4.2)
    g.addColorStop(0, 'rgba(255, 246, 195, 0.96)')
    g.addColorStop(0.28, 'rgba(255, 200, 35, 0.78)')
    g.addColorStop(0.62, 'rgba(255, 145, 0, 0.28)')
    g.addColorStop(1, 'rgba(255, 120, 0, 0)')
    ctx.fillStyle = g
    ctx.beginPath()
    ctx.arc(ex, ey, radius * 4.2, 0, Math.PI * 2)
    ctx.fill()

    const streak = ctx.createLinearGradient(ex - radius * 3.8, ey, ex + radius * 3.8, ey)
    streak.addColorStop(0, 'rgba(255, 200, 30, 0)')
    streak.addColorStop(0.5, 'rgba(255, 240, 150, 0.85)')
    streak.addColorStop(1, 'rgba(255, 200, 30, 0)')
    ctx.fillStyle = streak
    ctx.fillRect(ex - radius * 3.8, ey - radius * 0.22, radius * 7.6, radius * 0.44)
  }
  ctx.restore()

  for (const [ex, ey] of [[lx, ly], [rx, ry]]) {
    ctx.fillStyle = '#fff5bd'
    ctx.strokeStyle = '#ffae00'
    ctx.lineWidth = Math.max(2, radius * 0.24)
    ctx.beginPath()
    ctx.ellipse(ex, ey, radius * 0.52, radius * 0.84, 0, 0, Math.PI * 2)
    ctx.fill()
    ctx.stroke()
  }
  ctx.restore()
}

const drawMysteriousSymbol = (ctx, cx, cy, size, age) => {
  ctx.save()
  ctx.translate(cx, cy)

  const bgGlow = ctx.createRadialGradient(0, 0, size * 0.08, 0, 0, size * 1.45)
  bgGlow.addColorStop(0, 'rgba(255, 210, 48, 0.42)')
  bgGlow.addColorStop(0.5, 'rgba(255, 150, 0, 0.14)')
  bgGlow.addColorStop(1, 'rgba(0, 0, 0, 0)')
  ctx.fillStyle = bgGlow
  ctx.beginPath()
  ctx.arc(0, 0, size * 1.45, 0, Math.PI * 2)
  ctx.fill()

  ctx.shadowColor = '#ffd000'
  ctx.shadowBlur = size * 0.22

  ctx.save()
  ctx.rotate(age * 2.4)
  ctx.strokeStyle = '#ffcf33'
  ctx.lineWidth = Math.max(4, size * 0.038)
  for (let i = 0; i < 6; i++) {
    const a0 = (i / 6) * Math.PI * 2 + 0.12
    const a1 = ((i + 1) / 6) * Math.PI * 2 - 0.12
    ctx.beginPath()
    ctx.arc(0, 0, size * 0.85, a0, a1)
    ctx.stroke()
  }
  ctx.restore()

  ctx.save()
  ctx.rotate(-age * 1.8)
  ctx.strokeStyle = '#ffe985'
  ctx.lineWidth = Math.max(3, size * 0.028)
  for (let t = 0; t < 2; t++) {
    ctx.rotate(Math.PI / 3)
    ctx.beginPath()
    for (let k = 0; k < 3; k++) {
      const a = (k / 3) * Math.PI * 2 - Math.PI / 2
      const x = Math.cos(a) * size * 0.72
      const y = Math.sin(a) * size * 0.72
      if (k === 0) ctx.moveTo(x, y)
      else ctx.lineTo(x, y)
    }
    ctx.closePath()
    ctx.stroke()
  }
  ctx.restore()

  ctx.strokeStyle = '#ffffff'
  ctx.lineWidth = Math.max(6, size * 0.055)
  ctx.beginPath()
  ctx.ellipse(0, 0, size * 0.24, size * 0.34, 0, 0, Math.PI * 2)
  ctx.stroke()

  ctx.strokeStyle = '#ffd54a'
  ctx.lineWidth = Math.max(4, size * 0.04)
  ctx.beginPath()
  ctx.moveTo(-size * 0.26, size * 0.34)
  ctx.lineTo(size * 0.26, -size * 0.34)
  ctx.stroke()

  ctx.restore()
}

export default {
  kind: 'screen',
  draw(ctx, { W, H, shotTe = 0, at = null, r = 40, mode = 'climax' }) {
    const s = W / 1080

    if (mode === 'power0') {
      delete globalThis.FK_CAPTION
      const pop = shotTe < 0.16 ? 0.7 + (shotTe / 0.16) * 0.38 : Math.max(1, 1.08 - (shotTe - 0.16) * 0.8)
      ctx.save()
      ctx.translate(64 * s, H * 0.21)
      ctx.scale(pop, pop)
      ctx.beginPath()
      ctx.roundRect(0, 0, 420 * s, 128 * s, 20 * s)
      ctx.fillStyle = 'rgba(15, 23, 42, 0.92)'
      ctx.fill()
      ctx.lineWidth = 5 * s
      ctx.strokeStyle = '#ff2e63'
      ctx.stroke()

      ctx.fillStyle = '#38bdf8'
      ctx.font = `800 ${Math.round(28 * s)}px Arial, sans-serif`
      ctx.fillText('POWER SCANNER', 26 * s, 44 * s)

      ctx.fillStyle = '#ff4d6d'
      ctx.font = `900 ${Math.round(52 * s)}px Arial, sans-serif`
      ctx.fillText('LEVEL: 0', 26 * s, 102 * s)
      ctx.restore()
      return
    }

    const dur = typeof window !== 'undefined' && window.DUR ? window.DUR : 7.0
    const b4 = typeof window !== 'undefined' && window.BEATS?.[3] ? window.BEATS[3] : null
    const bStart = b4 ? b4.start : Math.max(0, dur - 2.58)
    const totalBeat = Math.max(1.8, dur - bStart)
    const rem = totalBeat - shotTe

    // Move "IMPOSSIBLE" caption safely below canvas once spoken word completes (~1.25s remaining)
    if (rem <= 1.25) globalThis.FK_CAPTION = { style: 'game', words: 1, y: 2.5 }
    else delete globalThis.FK_CAPTION

    // Phase D: Sharp Cut to Black (last 0.28s)
    if (rem <= 0.28) {
      ctx.save()
      ctx.setTransform(1, 0, 0, 1, 0, 0)
      ctx.fillStyle = '#000000'
      ctx.fillRect(0, 0, W, H)
      ctx.restore()
      return
    }

    // Phase C: Brief mysterious golden symbol flash (0.28s < rem <= 0.54s)
    if (rem <= 0.54) {
      const age = 0.54 - rem
      ctx.save()
      ctx.setTransform(1, 0, 0, 1, 0, 0)
      ctx.fillStyle = '#070913'
      ctx.fillRect(0, 0, W, H)
      drawMysteriousSymbol(ctx, W * 0.5, H * 0.48, Math.min(W, H) * 0.34, age)
      ctx.restore()
      return
    }

    const headR = Math.max(20 * s, r || 65 * s)
    const proj = projectPersonEyes(at, W, H, headR)
    const headX = proj ? proj.cx : (at ? at[0] : W * 0.38)
    const headY = proj ? proj.cy : (at ? at[1] - headR * 0.08 : H * 0.44)
    const lx = proj ? proj.lx : headX - headR * 0.22
    const ly = proj ? proj.ly : headY
    const rx = proj ? proj.rx : headX + headR * 0.22
    const ry = proj ? proj.ry : headY

    // Phase A (rem > 1.15s): Arena lights flicker + Eli's eyes begin glowing gold
    if (rem > 1.15) {
      const glowRamp = Math.min(1, Math.max(0.25, shotTe / Math.max(0.5, totalBeat - 1.15)))
      const wave = Math.sin(shotTe * 34)
      if (wave < -0.35) {
        ctx.save()
        ctx.fillStyle = 'rgba(10, 18, 46, 0.20)'
        ctx.fillRect(0, 0, W, H)
        ctx.restore()
      } else if (wave > 0.72) {
        ctx.save()
        ctx.globalCompositeOperation = 'screen'
        ctx.fillStyle = 'rgba(255, 215, 80, 0.14)'
        ctx.fillRect(0, 0, W, H)
        ctx.restore()
      }
      drawGlowingEyes(ctx, lx, ly, rx, ry, headR * 0.12, 0.55 + 0.45 * glowRamp)
      return
    }

    // Phase B (0.54s < rem <= 1.15s): Fast cinematic push toward Eli's glowing eyes (1.0x -> 3.8x)
    const pushWin = 1.15 - 0.54
    const p = Math.min(1, Math.max(0, (1.15 - rem) / pushWin))
    const e = 1 - Math.pow(1 - p, 3)
    const z = 1 + e * 2.8

    const sc = getScratch(W, H)
    const sx = sc.getContext('2d')
    sx.clearRect(0, 0, W, H)
    sx.drawImage(ctx.canvas, 0, 0)

    const targetAx = headX + (W * 0.5 - headX) * e
    const targetAy = headY + (H * 0.46 - headY) * e
    const tx = Math.min(0, Math.max(W - W * z, targetAx - headX * z))
    const ty = Math.min(0, Math.max(H - H * z, targetAy - headY * z))

    ctx.save()
    ctx.fillStyle = '#090e24'
    ctx.fillRect(0, 0, W, H)
    ctx.imageSmoothingEnabled = true
    ctx.imageSmoothingQuality = 'high'
    ctx.drawImage(sc, tx, ty, W * z, H * z)

    const vig = ctx.createRadialGradient(W * 0.5, H * 0.46, W * 0.18, W * 0.5, H * 0.46, H * 0.62)
    vig.addColorStop(0, 'rgba(255, 200, 40, 0)')
    vig.addColorStop(1, `rgba(12, 10, 24, ${0.32 + e * 0.35})`)
    ctx.fillStyle = vig
    ctx.fillRect(0, 0, W, H)
    ctx.restore()

    drawGlowingEyes(ctx, tx + lx * z, ty + ly * z, tx + rx * z, ty + ry * z, headR * 0.12 * z, 1.0)
  },
}
