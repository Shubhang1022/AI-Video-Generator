// Expanding golden energy shockwave rings & rising golden sparks across arena floor in Beat 4.
export default {
  kind: 'thing',
  build({ T }) {
    const g = new T.Group()
    const parts = { rings: [], motes: [] }

    // Radiant golden core disc right under stage center (anchors READ visibility inside camera view)
    const coreDisc = new T.Mesh(
      new T.CircleGeometry(1.15, 32),
      new T.MeshStandardMaterial({
        color: '#ffe57f',
        emissive: '#ffb703',
        emissiveIntensity: 2.6,
        transparent: true,
        opacity: 0.82,
      })
    )
    coreDisc.rotation.x = -Math.PI / 2
    coreDisc.position.y = 0.08
    g.add(coreDisc)
    parts.coreDisc = coreDisc

    // 3 concentric floor shockwave rings sweeping smoothly outward
    for (let i = 0; i < 3; i++) {
      const m = new T.MeshStandardMaterial({
        color: i === 0 ? '#fff6bd' : '#ffd038',
        emissive: '#ffaa00',
        emissiveIntensity: 3.0 - i * 0.35,
        transparent: true,
        opacity: 0.95,
        side: T.DoubleSide,
      })
      const ring = new T.Mesh(new T.RingGeometry(0.7, 1.08, 48), m)
      ring.rotation.x = -Math.PI / 2
      ring.position.y = 0.1 + i * 0.02
      g.add(ring)
      parts.rings.push(ring)
    }

    // 14 rising golden energy motes floating around stage
    for (let i = 0; i < 14; i++) {
      const shard = new T.Mesh(
        new T.OctahedronGeometry(0.16, 0),
        new T.MeshStandardMaterial({
          color: '#ffe47a',
          emissive: '#ffc300',
          emissiveIntensity: 2.8,
        })
      )
      shard.userData.ang = (i / 14) * Math.PI * 2
      shard.userData.rad = 1.6 + (i % 4) * 1.15
      shard.userData.spd = 1.3 + (i % 3) * 0.65
      g.add(shard)
      parts.motes.push(shard)
    }

    const burstLight = new T.PointLight('#ffcc33', 5.5, 36)
    burstLight.position.set(0, 2.8, 0)
    g.add(burstLight)
    parts.burstLight = burstLight

    g.userData.parts = parts
    return g
  },
  update(root, { shotTe = 0 }) {
    const g = root.userData.g ?? root
    const p = g.userData.parts ?? root.userData.parts
    if (!p) return

    p.rings.forEach((ring, idx) => {
      const delay = idx * 0.15
      const u = Math.max(0, shotTe - delay)
      const k = Math.min(1, u / 1.35)
      const radScale = 0.8 + k * 6.8
      ring.scale.set(radScale, radScale, 1)
      ring.material.opacity = u <= 0 ? 0 : Math.max(0.14, (1 - k * 0.72) * 0.95)
    })

    // Flickering golden energy surge light synced to arena flicker
    const flicker =
      shotTe < 0.9
        ? 3.2 + (Math.sin(shotTe * 34) > 0 ? 4.8 : -2.0)
        : 5.5 + Math.sin(shotTe * 8) * 1.0
    p.burstLight.intensity = Math.max(1.2, flicker)

    p.motes.forEach((m, i) => {
      const r = m.userData.rad + Math.min(3.5, shotTe * 2.2)
      const a = m.userData.ang + shotTe * 1.0
      m.position.set(
        Math.cos(a) * r,
        0.4 + ((shotTe * m.userData.spd + i * 0.25) % 3.6),
        Math.sin(a) * r
      )
      m.rotation.y = shotTe * 4 + i
      m.rotation.x = shotTe * 2
    })
  },
}
