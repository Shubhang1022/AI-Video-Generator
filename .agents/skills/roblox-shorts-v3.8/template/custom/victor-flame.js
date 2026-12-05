// Blazing red power aura & rising stylized fire spires for Victor's "999" reveal (Scene 2).
export default {
  kind: 'thing',
  build({ T }) {
    const g = new T.Group()
    const parts = { tongues: [] }

    // Crimson glowing core orb in Victor's raised palm
    const orb = new T.Mesh(
      new T.OctahedronGeometry(0.28, 1),
      new T.MeshStandardMaterial({
        color: '#ff4d4d',
        emissive: '#ff1e00',
        emissiveIntensity: 3.0,
        roughness: 0.15,
      })
    )
    g.add(orb)
    parts.orb = orb

    // Swirling fire ring around aura
    const ring = new T.Mesh(
      new T.TorusGeometry(0.55, 0.06, 10, 32),
      new T.MeshStandardMaterial({
        color: '#ffb703',
        emissive: '#ff5400',
        emissiveIntensity: 2.6,
        roughness: 0.2,
      })
    )
    g.add(ring)
    parts.ring = ring

    // 8 stylized rising flame tongues
    for (let i = 0; i < 8; i++) {
      const cone = new T.Mesh(
        new T.ConeGeometry(0.14, 0.55, 6),
        new T.MeshStandardMaterial({
          color: i % 2 === 0 ? '#ff2a00' : '#ff9e00',
          emissive: i % 2 === 0 ? '#ff1e00' : '#ff7b00',
          emissiveIntensity: 2.8,
          transparent: true,
          opacity: 0.9,
        })
      )
      cone.userData.ang = (i / 8) * Math.PI * 2
      g.add(cone)
      parts.tongues.push(cone)
    }

    const fireLight = new T.PointLight('#ff4500', 4.5, 12)
    fireLight.position.set(0, 0.4, 0.3)
    g.add(fireLight)
    parts.fireLight = fireLight

    g.userData.parts = parts
    return g
  },
  update(root, { shotTe = 0, t = 0 }) {
    const g = root.userData.g ?? root
    const p = g.userData.parts ?? root.userData.parts
    if (!p) return
    const pulse = 0.88 + Math.sin(t * 14) * 0.16
    p.orb.rotation.y = t * 4.5
    p.orb.rotation.x = t * 2.2
    p.ring.rotation.z = t * 3.8
    p.ring.rotation.x = Math.PI * 0.35 + Math.sin(t * 5) * 0.25
    p.tongues.forEach((c, i) => {
      const a = c.userData.ang + t * 5.2
      const h = 0.22 + ((t * 2.6 + i * 0.18) % 0.65)
      c.position.set(Math.cos(a) * 0.42, h, Math.sin(a) * 0.42)
      c.scale.y = 0.7 + Math.sin(t * 12 + i) * 0.35
    })
    p.fireLight.intensity = 4.6 * pulse
  },
}

