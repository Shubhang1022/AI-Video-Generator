// Scene 6 Climax: 3D-tracked glowing golden eyes on Eli's face + push zoom + brief ancient rune + cut to black.
let SCRATCH = null
const getScratch = (W, H) => {
  if (!SCRATCH || SCRATCH.width !== W || SCRATCH.height !== H) {
    SCRATCH = document.createElement('canvas')
    SCRATCH.width = W
    SCRATCH.height = H
  }
  return SCRATCH
}

const projectPersonEyes = (at, W, H, r) => {
  const sc = globalThis.FK_SCENE, cam = globalThis.FK_CAMERA, T = globalThis.FK_THREE
  if (!sc || !cam || !T || !at) return null
  let best = null, bestDist = Infinity
  const v = new T.Vector3()
  sc.traverse((o) => {
    if (!o.userData?.person || !o.visible) return
    o.updateMatrixWorld(true)
    let hm = null
    o.traverse((c) => { if (c.isMesh && c.geometry?.type === 'LatheGeometry') hm = c })
    if (hm) hm.getWorldPosition(v).project(cam)
    else v.set(0, 4.56, 0).applyMatrix4(o.matrixWorld).project(cam)
    const sx = (v.x + 1) * 0.5 * W, sy = (1 - v.y) * 0.5 * H
    const d = Math.hypot(sx - at[0], sy - at[1])
    if (d < bestDist) { bestDist = d; best = o }
  })
  if (!best || bestDist > Math.max(140, r * 2.8)) return null
  let neck = null
  best.traverse((c) => {
    if (c.isMesh && c.geometry?.type === 'LatheGeometry' && c.parent) neck = c.parent
  })
  if (!neck) return null
  neck.updateMatrixWorld(true)

  const u = globalThis.FK_SHOTU ?? 0
  const x = Math.min(1, u / 1.3), ePush = 1 - (1 - x) * (1 - x)
  const fovSaved = cam.fov
  cam.fov = fovSaved * (1 - 0.06 * ePush)
  cam.updateProjectionMatrix()

  const pL = new T.Vector3(-0.145, 0.785, 0.571).applyMatrix4(neck.matrixWorld).project(cam)
  const pR = new T.Vector3(0.145, 0.785, 0.571).applyMatrix4(neck.matrixWorld).project(cam)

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
    const g = ctx.createRadialGradient(ex, ey, 0, ex, ey, radius * 4.4)
    g.addColorStop(0, 'rgba(255, 250, 210, 0.98)')
    g.addColorStop(0.28, 'rgba(251, 191, 36, 0.82)')
    g.addColorStop(0.65, 'rgba(245, 158, 11, 0.30)')
    g.addColorStop(1, 'rgba(245, 158, 11, 0)')
    ctx.fillStyle = g
    ctx.beginPath()
    ctx.arc(ex, ey, radius * 4.4, 0, Math.PI * 2)
    ctx.fill()

    const streak = ctx.createLinearGradient(ex - radius * 4.0, ey, ex + radius * 4.0, ey)
    streak.addColorStop(0, 'rgba(251, 191, 36, 0)')
    streak.addColorStop(0.5, 'rgba(255, 245, 180, 0.9)')
    streak.addColorStop(1, 'rgba(251, 191, 36, 0)')
    ctx.fillStyle = streak
    ctx.fillRect(ex - radius * 4.0, ey - radius * 0.24, radius * 8.0, radius * 0.48)
  }
  ctx.restore()

  for (const [ex, ey] of [[lx, ly], [rx, ry]]) {
    ctx.fillStyle = '#fff9d6'
    ctx.strokeStyle = '#f59e0b'
    ctx.lineWidth = Math.max(2, radius * 0.25)
    ctx.beginPath()
    ctx.ellipse(ex, ey, radius * 0.54, radius * 0.88, 0, 0, Math.PI * 2)
    ctx.fill()
    ctx.stroke()
  }
  ctx.restore()
}

const drawAncientSymbol = (ctx, cx, cy, size, age) => {
  ctx.save()
  ctx.translate(cx, cy)

  const bgGlow = ctx.createRadialGradient(0, 0, size * 0.08, 0, 0, size * 1.45)
  bgGlow.addColorStop(0, 'rgba(251, 191, 36, 0.46)')
  bgGlow.addColorStop(0.5, 'rgba(245, 158, 11, 0.16)')
  bgGlow.addColorStop(1, 'rgba(0, 0, 0, 0)')
  ctx.fillStyle = bgGlow
  ctx.beginPath()
  ctx.arc(0, 0, size * 1.45, 0, Math.PI * 2)
  ctx.fill()

  ctx.shadowColor = '#fbbf24'
  ctx.shadowBlur = size * 0.24

  ctx.save()
  ctx.rotate(age * 2.2)
  ctx.strokeStyle = '#fbbf24'
  ctx.lineWidth = Math.max(4, size * 0.04)
  for (let i = 0; i < 6; i++) {
    ctx.beginPath()
    ctx.arc(0, 0, size * 0.85, (i / 6) * Math.PI * 2 + 0.12, ((i + 1) / 6) * Math.PI * 2 - 0.12)
    ctx.stroke()
  }
  ctx.restore()

  ctx.save()
  ctx.rotate(-age * 1.6)
  ctx.strokeStyle = '#fef08a'
  ctx.lineWidth = Math.max(3, size * 0.03)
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

  // True continuous lemniscate Infinity emblem (∞) inside emblem
  ctx.strokeStyle = '#ffffff'
  ctx.lineWidth = Math.max(6, size * 0.058)
  ctx.lineCap = 'round'
  ctx.lineJoin = 'round'
  ctx.beginPath()
  for (let i = 0; i <= 72; i++) {
    const a = (i / 72) * Math.PI * 2
    const denom = 1 + Math.sin(a) * Math.sin(a)
    const ix = (size * 0.42 * Math.cos(a)) / denom
    const iy = (size * 0.38 * Math.sin(a) * Math.cos(a)) / denom
    if (i === 0) ctx.moveTo(ix, iy)
    else ctx.lineTo(ix, iy)
  }
  ctx.closePath()
  ctx.stroke()
  ctx.restore()
}

export default {
  kind: 'screen',
  draw(ctx, { W, H, shotTe = 0, t = 0, at = null, r = 45, mode = 'glow' }) {
    const s = W / 1080
    const dur = typeof window !== 'undefined' && window.DUR ? window.DUR : 60.0
    const rem = Math.max(0, dur - t)

    if (mode === 'finale') {
      // Hide trailing caption once last word finishes (~1.25s remaining)
      if (rem <= 1.25) globalThis.FK_CAPTION = { style: 'game', words: 1, y: 2.5 }
      else delete globalThis.FK_CAPTION

      // Phase D: Crisp Cut to Black in last 0.35s
      if (rem <= 0.35) {
        ctx.save()
        ctx.setTransform(1, 0, 0, 1, 0, 0)
        ctx.fillStyle = '#000000'
        ctx.fillRect(0, 0, W, H)
        ctx.restore()
        return
      }

      // Phase C: Brief ancient infinity rune flash (0.35s < rem <= 0.65s)
      if (rem <= 0.65) {
        const age = 0.65 - rem
        ctx.save()
        ctx.setTransform(1, 0, 0, 1, 0, 0)
        ctx.fillStyle = '#090b1a'
        ctx.fillRect(0, 0, W, H)
        drawAncientSymbol(ctx, W * 0.5, H * 0.48, Math.min(W, H) * 0.34, age)
        ctx.restore()
        return
      }
    } else {
      delete globalThis.FK_CAPTION
    }

    const headR = Math.max(22 * s, r || 65 * s)
    const proj = projectPersonEyes(at, W, H, headR)
    const headX = proj ? proj.cx : (at ? at[0] : W * 0.5)
    const headY = proj ? proj.cy : (at ? at[1] - headR * 0.08 : H * 0.44)
    const lx = proj ? proj.lx : headX - headR * 0.22
    const ly = proj ? proj.ly : headY
    const rx = proj ? proj.rx : headX + headR * 0.22
    const ry = proj ? proj.ry : headY

    if (mode !== 'finale' || rem > 1.45) {
      const glowRamp = Math.min(1, Math.max(0.4, shotTe / 0.55))
      drawGlowingEyes(ctx, lx, ly, rx, ry, headR * 0.13, 0.72 + 0.28 * glowRamp)
      return
    }

    // Phase B (0.65s < rem <= 1.45s): Fast cinematic push toward Eli's glowing eyes (1.0x -> 3.4x)
    const pushWin = 1.45 - 0.65
    const p = Math.min(1, Math.max(0, (1.45 - rem) / pushWin))
    const e = 1 - Math.pow(1 - p, 3)
    const z = 1 + e * 2.4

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
    vig.addColorStop(1, `rgba(12, 10, 24, ${0.30 + e * 0.35})`)
    ctx.fillStyle = vig
    ctx.fillRect(0, 0, W, H)
    ctx.restore()

    drawGlowingEyes(ctx, tx + lx * z, ty + ly * z, tx + rx * z, ty + ry * z, headR * 0.13 * z, 1.0)
  },
}

