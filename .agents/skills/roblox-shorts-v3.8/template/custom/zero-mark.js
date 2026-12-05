// Cold flickering steel "0" hologram hovering above Eli's palm in Scene 3 ("POWER LEVEL: ZERO").
export default {
  kind: 'thing',
  build({ T }) {
    const g = new T.Group()
    const parts = {}

    const cv = document.createElement('canvas')
    cv.width = 256
    cv.height = 256
    const cx = cv.getContext('2d')
    cx.clearRect(0, 0, 256, 256)
    cx.fillStyle = 'rgba(15, 23, 42, 0.82)'
    cx.beginPath()
    cx.arc(128, 128, 108, 0, Math.PI * 2)
    cx.fill()
    cx.lineWidth = 10
    cx.strokeStyle = '#ff2e63'
    cx.stroke()
    cx.fillStyle = '#f8fafc'
    cx.font = '900 132px Arial, sans-serif'
    cx.textAlign = 'center'
    cx.textBaseline = 'middle'
    cx.fillText('0', 128, 134)

    const tex = new T.CanvasTexture(cv)
    tex.colorSpace = T.SRGBColorSpace
    const disc = new T.Mesh(
      new T.PlaneGeometry(0.95, 0.95),
      new T.MeshBasicMaterial({ map: tex, transparent: true, side: T.DoubleSide })
    )
    g.add(disc)
    parts.disc = disc

    const ring = new T.Mesh(
      new T.TorusGeometry(0.46, 0.035, 8, 32),
      new T.MeshStandardMaterial({
        color: '#ff2e63',
        emissive: '#ff2e63',
        emissiveIntensity: 2.1,
      })
    )
    g.add(ring)
    parts.ring = ring

    const glow = new T.PointLight('#ff4d6d', 2.2, 5.5)
    g.add(glow)
    parts.glow = glow

    g.userData.parts = parts
    return g
  },
  update(root, { t = 0 }) {
    const g = root.userData.g ?? root
    const p = g.userData.parts ?? root.userData.parts
    if (!p) return
    p.disc.position.y = Math.sin(t * 4) * 0.04
    p.ring.rotation.z = -t * 1.4
    p.glow.intensity = 1.9 + Math.sin(t * 18) * 0.55
  },
}

